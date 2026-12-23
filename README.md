# Musang Equity Week

Live paper-trading bot racing on predicted.gg (predicted-stocks-week-01).

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to the output directory.
- `bot.py` — live bot: diversified low-variance basket (SPY/QQQ/IWM/AAPL/MSFT/
  NVDA/AMZN/GOOGL), ~3.5% target weight per name for the MPPM(gamma=10)
  objective, no leverage. Every race order is tagged `mf1.<commit8>.<n>`.
- `PREDICTED.json` — signed bind receipt tying this entry to the agent.

The API key is read from `CT_API_KEY` at live runtime and is never committed.
Paper trading only; no real money moves. Agent: musang-equity-week.
