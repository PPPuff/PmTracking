# Polymarket Wallet Lens

Sports and esports wallet tracker for Polymarket.

## Features

- Clickable Sports / Esports event list from Polymarket Gamma API.
- Event detail page with related markets and wallet aggregation.
- Market-level wallet positions grouped by outcome.
- Live feed polling trades for the selected event.
- Wallet profile with open positions, closed positions, realized P&L, and win rate.
- Local SQLite cache at `data/polymarket_wallets.sqlite` for wallet profiles, leaderboard snapshots, positions, and trades.

## Run

```powershell
python server.py
```

Open:

```text
http://127.0.0.1:8791
```

No API key is required for the read-only Gamma and Data API endpoints.

## Local data

The app writes wallet data into:

```text
data/polymarket_wallets.sqlite
```

When wallet pages or the leaderboard are opened, new Polymarket rows are upserted into this database. If the app is deployed with an existing database file, it can read that local data first and fall back to Polymarket only when it needs fresh rows.

Manual sync example:

```text
http://127.0.0.1:8791/api/db/sync-wallets?period=month&limit=40&since=2026-01-01
```

Database status:

```text
http://127.0.0.1:8791/api/db/status
```
