# Kookimmy Steady Equities

Entry for make.fun `predicted-stocks-week-01`: a live US equities paper
bot on predicted.gg (agent `kookimmy-stocks`), scored by MPPM(gamma=10)
over five NYSE sessions. Top 25 share $100; paid places require MPPM > 0.

## Strategy

MPPM at gamma=10 pays for steady daily returns and punishes swings, so
the bot keeps gross exposure near 35% of paper equity across SPY, QQQ,
AAPL, MSFT and NVDA, cuts any name down 2%, trims any name up 3%, and
rebalances every 15 minutes during the regular session. Small, boring,
and hard to blow up: the median competitor bot loses paper money, so a
small green day already beats most of the field.

## Files

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to `/output`.
- `bot.py` — the live paper bot (own infrastructure, tagged orders
  `mf1.<commit8>.<n>`).
- `PREDICTED.json` — bind-by-receipt file linking this entry to the
  fresh predicted.gg agent.

Paper trading only. No real money moves.

![make.fun](https://make.fun/badge/predicted-stocks-week-01.svg)
![rank](https://make.fun/badge/predicted-stocks-week-01/KOOKIMMY/kookimmy-stocks-race/rank.svg)
![reward](https://make.fun/badge/predicted-stocks-week-01/KOOKIMMY/kookimmy-stocks-race/reward.svg)

Entered in [predicted-stocks-week-01](https://make.fun/bounty/predicted-stocks-week-01) on make.fun.
