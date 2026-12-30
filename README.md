# AI Meme Hunter — MVP (paper-trading only)

A starter Solana meme-token scanner with:
- DexScreener latest token-profile feed + pair data
- configurable 2–24 hour pool-age filter
- transparent rule-based setup score (not a predictive AI model)
- Telegram signal alerts
- Streamlit web dashboard
- SQLite signal journal and paper-trade outcome tracking

**Important:** This starter does not place real trades and does not connect to a wallet.
A 50% win rate is a research target, not a promise. Run it in paper mode and evaluate
at least 100–200 closed signals after realistic fees/slippage before considering live execution.

## 1. Requirements
- Python 3.11+
- Telegram bot token (optional; create one with Telegram's official @BotFather)
- Your Telegram chat ID (optional)

## 2. Install
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env`. Never share your bot token or wallet seed phrase.

## 3. Run the scanner
```bash
python scanner.py
```
The scanner checks the DexScreener feed periodically, stores qualifying signals in
`meme_hunter.db`, and sends Telegram alerts if configured.

## 4. Run the dashboard
In a second terminal:
```bash
streamlit run dashboard.py
```

## 5. Hosting path
Start locally/free for development and paper trading. For continuous operation later,
move the scanner and dashboard to a VPS. Free hosts may sleep, impose request limits,
or lose local disk data; use persistent storage/backups for the database.

## Strategy notes
The score is deliberately explainable:
- pool age 2–24 hours
- minimum liquidity and volume
- buy/sell transaction balance
- positive short-term price momentum
- basic RSI calculated from observed price samples (only after enough samples exist)

This is a screening score, not a guarantee of safety. DexScreener market data alone cannot
verify bundled wallets, developer history, LP lock/burn status, mint/freeze authority,
or honeypot/sellability. Those checks require additional on-chain sources and simulation.
The MVP therefore labels security as **UNVERIFIED** and never claims a token is safe.

## Next development gates
1. Add Solana RPC/indexer-based holder, authority, LP and wallet-cluster checks.
2. Add OHLCV history and proper multi-timeframe indicators.
3. Backtest with fees, slippage, failed fills and survivorship bias controls.
4. Add human-approved execution only after validation; never store seed phrases in this app.
