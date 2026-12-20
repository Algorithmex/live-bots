# Algorithmex live bots: daily journal

A daily copy of the public page [algorithmex.ai/live](https://algorithmex.ai/live), where four trading bots trade on demo accounts.

- Each bot started with $10,000 on a demo account.
- The bots use live Hyperliquid prices.
- Every position is recorded, including the losing ones.
- Demo accounts, not real money.

## Current state

<!-- LIVE:START -->
Data time: 2026-12-20 12:41 UTC. Copy saved: 2026-12-20 12:42 UTC.

| Bot | Market | Trading since | Deposit | Equity | Result | Open positions | Closed positions |
|---|---|---|---:|---:|---:|---:|---:|
| BTC Swing 2/5 | BTC | 9 Dec 2026 | $10,000.00 | $10,404.25 | +$404.25 (+4.04%) | 1 | 0 |
| HYPE Breakout | HYPE | 9 Dec 2026 | $10,000.00 | $10,181.47 | +$181.47 (+1.81%) | 0 | 1 |
| TriBalance | BTC · HYPE · altcoins | 1 Dec 2026 | $10,000.00 | $10,849.31 | +$849.31 (+8.49%) | 1 | 4 |
| TriBalance Max | BTC · HYPE · altcoins | 6 Dec 2026 | $10,000.00 | $10,165.06 | +$165.06 (+1.65%) | 1 | 1 |

Equity includes the current result of open positions. All positions are listed in [JOURNAL.md](JOURNAL.md).
<!-- LIVE:END -->

The numbers in this journal are taken at the close of the last 4-hour candle. The page recalculates them with the live price, so they can differ slightly.

## What is in this repository

| Path | Content |
|---|---|
| `JOURNAL.md` | All open and closed positions of each bot |
| `data/latest.json` | The latest copy of the data |
| `data/YYYY/YYYY-MM-DD.json` | One copy for each day |
| `scripts/snapshot.py` | The script that makes the copy |

## How it works

Once a day, GitHub Actions runs `scripts/snapshot.py`. The script reads the same public data that the page shows and saves it here. Each copy is a separate commit with a date, so the history of this repository shows what was recorded on each day.

This repository contains results only. It does not contain the code of the bots or the rules of their strategies.

## How to read the results

A few days or weeks do not show how a trading bot performs. It takes three months or more. Short periods include drawdowns and losing positions.

Past results do not guarantee future results. Not investment advice.
