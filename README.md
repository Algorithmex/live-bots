# Algorithmex live bots: daily journal

A daily copy of the public page [algorithmex.ai/live](https://algorithmex.ai/live), where four trading bots trade on demo accounts.

- Each bot started with $10,000 on a demo account.
- The bots use live Hyperliquid prices.
- Every position is recorded, including the losing ones.
- Demo accounts, not real money.

## Current state

<!-- LIVE:START -->
The first copy has not been saved yet.
<!-- LIVE:END -->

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
