#!/usr/bin/env python3
"""Save a daily copy of the public data shown on https://algorithmex.ai/live.

The script reads the same public data that the page shows, keeps a fixed
list of fields, and writes:

  data/latest.json            the latest copy
  data/YYYY/YYYY-MM-DD.json   one copy for each day (UTC date)
  JOURNAL.md                  all open and closed positions of each bot
  README.md                   the table between the LIVE markers

Standard library only. If the data cannot be read or looks wrong,
the script stops with an error and changes nothing.
"""
import datetime
import json
import os
import pathlib
import sys
import urllib.request

URL = os.environ.get("LIVE_URL", "https://algorithmex.ai/pult/showcase/data")
PAGE = "https://algorithmex.ai/live"
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Only these fields are saved: the ones that the page itself shows.
# A new field on the server does not get here by itself.
BOT_KEYS = ("id", "name", "coins_en", "deposit", "start", "equity")
OPEN_KEYS = ("coin", "side", "t", "entry", "px", "pnl")
CLOSED_KEYS = ("coin", "side", "t_in", "t_out", "entry", "exit", "pnl")

START, END = "<!-- LIVE:START -->", "<!-- LIVE:END -->"
SIDES = {"long": "Long", "short": "Short", "both": "Long + short"}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def fetch():
    request = urllib.request.Request(
        URL,
        data=b"{}",
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "algorithmex-live-bots"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read().decode("utf-8")
    except Exception as error:  # network error, HTTP error, timeout
        fail("cannot read %s: %s" % (URL, error))
    try:
        return json.loads(raw)
    except ValueError:
        fail("the answer is not JSON (first 80 characters: %r)" % raw[:80])


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def pick(source, keys):
    return {key: source.get(key) for key in keys}


def build(data, now):
    bots = data.get("bots") if isinstance(data, dict) else None
    if not isinstance(bots, list) or not bots:
        fail("no bots in the data")
    result = []
    for bot in bots:
        if not isinstance(bot, dict) or not bot.get("id") or not bot.get("name"):
            fail("a bot without id or name")
        if not is_number(bot.get("deposit")) or not is_number(bot.get("equity")) or bot["deposit"] <= 0:
            fail("bot %s: deposit or equity is not a number" % bot.get("id"))
        item = pick(bot, BOT_KEYS)
        item["open"] = [pick(p, OPEN_KEYS) for p in bot.get("open") or [] if isinstance(p, dict)]
        item["closed"] = [pick(p, CLOSED_KEYS) for p in bot.get("closed") or [] if isinstance(p, dict)]
        result.append(item)
    return {
        "saved_at": now.strftime("%Y-%m-%dT%H:%MZ"),
        "source": PAGE,
        "updated": data.get("updated"),
        "bots": result,
    }


# ---------- text helpers ----------

def day(stamp):
    """2026-12-09T07:17Z -> 9 Dec 2026"""
    try:
        y, m, d = (int(x) for x in str(stamp)[:10].split("-"))
        return "%d %s %d" % (d, MONTHS[m - 1], y)
    except (ValueError, IndexError):
        return str(stamp or "")


def moment(stamp):
    """2026-12-09T07:17Z -> 2026-12-09 07:17"""
    return str(stamp or "").replace("T", " ").rstrip("Z")


def number(value):
    if not is_number(value):
        return ""
    text = ("%.6f" % abs(value)).rstrip("0").rstrip(".")
    whole, _, tail = text.partition(".")
    whole = "{:,}".format(int(whole))
    sign = "−" if value < 0 else ""
    return sign + whole + ("." + tail if tail else "")


def money(value, signed=False):
    if not is_number(value):
        return ""
    sign = "−" if value < 0 else ("+" if signed and value > 0 else "")
    return "%s$%s" % (sign, "{:,.2f}".format(abs(value)))


def percent(value):
    sign = "−" if value < 0 else ("+" if value > 0 else "")
    return "%s%.2f%%" % (sign, abs(value))


def cell(value):
    return str(value if value is not None else "").replace("|", "/").replace("\n", " ")


def table(header, align, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(align) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(cell(x) for x in row) + " |")
    return "\n".join(lines)


def side(value):
    return SIDES.get(value, cell(value))


# ---------- documents ----------

def summary(snapshot):
    rows = []
    for bot in snapshot["bots"]:
        change = bot["equity"] - bot["deposit"]
        rows.append((
            bot["name"], bot.get("coins_en"), day(bot.get("start")),
            money(bot["deposit"]), money(bot["equity"]),
            "%s (%s)" % (money(change, True), percent(change / bot["deposit"] * 100)),
            len(bot["open"]), len(bot["closed"]),
        ))
    head = ("Bot", "Market", "Trading since", "Deposit", "Equity", "Result", "Open positions", "Closed positions")
    align = ("---", "---", "---", "---:", "---:", "---:", "---:", "---:")
    updated = moment(snapshot.get("updated") or snapshot["saved_at"])
    return "\n".join([
        "Data time: %s UTC. Copy saved: %s UTC." % (updated, moment(snapshot["saved_at"])),
        "",
        table(head, align, rows),
        "",
        "Equity includes the current result of open positions. "
        "All positions are listed in [JOURNAL.md](JOURNAL.md).",
    ])


def journal(snapshot):
    out = [
        "# Journal of positions",
        "",
        "A copy of the public page [algorithmex.ai/live](%s). Demo accounts, not real money." % PAGE,
        "",
        "Data time: %s UTC. Copy saved: %s UTC." % (
            moment(snapshot.get("updated") or snapshot["saved_at"]), moment(snapshot["saved_at"])),
        "",
        "\"Long + short\" means that the bot holds a long and a short position at the same time.",
    ]
    for bot in snapshot["bots"]:
        out += ["", "## " + cell(bot["name"]), ""]
        out.append("Market: %s. Trading since %s. Deposit %s. Equity %s." % (
            cell(bot.get("coins_en")), day(bot.get("start")), money(bot["deposit"]), money(bot["equity"])))
        out += ["", "### Open positions", ""]
        if bot["open"]:
            rows = [(p.get("coin"), side(p.get("side")), moment(p.get("t")), number(p.get("entry")),
                     number(p.get("px")), money(p.get("pnl"), True)) for p in bot["open"]]
            out.append(table(
                ("Coin", "Side", "Opened (UTC)", "Entry price", "Current price", "Current result"),
                ("---", "---", "---", "---:", "---:", "---:"), rows))
        else:
            out.append("No open positions.")
        out += ["", "### Closed positions", ""]
        if bot["closed"]:
            closed = sorted(bot["closed"], key=lambda p: str(p.get("t_out") or ""), reverse=True)
            rows = [(p.get("coin"), side(p.get("side")), moment(p.get("t_in")), moment(p.get("t_out")),
                     number(p.get("entry")), number(p.get("exit")), money(p.get("pnl"), True)) for p in closed]
            out.append(table(
                ("Coin", "Side", "Opened (UTC)", "Closed (UTC)", "Entry price", "Exit price", "Result"),
                ("---", "---", "---", "---", "---:", "---:", "---:"), rows))
        else:
            out.append("No closed positions yet.")
    out += ["", "Past results do not guarantee future results. Not investment advice.", ""]
    return "\n".join(out)


def readme(text, block):
    if START not in text or END not in text or text.index(START) > text.index(END):
        fail("README.md has no %s ... %s markers" % (START, END))
    before = text[: text.index(START) + len(START)]
    after = text[text.index(END):]
    return before + "\n" + block + "\n" + after


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    snapshot = build(fetch(), now)

    readme_path = ROOT / "README.md"
    new_readme = readme(readme_path.read_text(encoding="utf-8"), summary(snapshot))
    new_journal = journal(snapshot)

    # Everything is ready: only now write the files.
    daily = ROOT / "data" / now.strftime("%Y") / (now.strftime("%Y-%m-%d") + ".json")
    daily.parent.mkdir(parents=True, exist_ok=True)
    daily.write_text(dump(snapshot), encoding="utf-8")
    (ROOT / "data" / "latest.json").write_text(dump(snapshot), encoding="utf-8")
    (ROOT / "JOURNAL.md").write_text(new_journal, encoding="utf-8")
    readme_path.write_text(new_readme, encoding="utf-8")
    print("Saved %s: %d bots" % (daily.relative_to(ROOT), len(snapshot["bots"])))


if __name__ == "__main__":
    main()
