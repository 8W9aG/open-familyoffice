# Silver follows a large session of emerging-market stocks, hour by hour

## Thesis

This unit revises `slv-follows-eem-hourly`, a new trial in its family. That unit held `SLV` long or short each hour with the sign of `EEM`'s return over the last 7 hourly bars. It was rejected (Sharpe -4.59 against SLV's +0.27). Its write-up found two faults:

1. **Turnover.** The sign of a rolling 7-bar return changes about once a session, so the rule turned over 0.27 of the book each bar. The cost of each flip, 3 to 5 bp a bar at the estimated spread, was more than the gross edge of about 1.4 bp a bar. The capital fell to ruin.
2. **Small moves carry no edge to trade.** Most of the flips came on small `EEM` moves, near 0, where the sign is mostly noise.

This revision addresses both. It takes a side only after a large `EEM` session, and it holds the side for at most one session. Otherwise it holds bills.

**Claim.** After a large move of emerging-market stocks (`EEM`) over the last session, silver (`SLV`) moves the same way in the next hours. A rule that holds `SLV` on the side of each large `EEM` session, and bills otherwise, earns more, after costs, than `SLV` bought and held.

**Mechanism.** The same as the parent's. Silver is half a precious metal and half an industrial input. `EEM` is a fast, liquid read of world growth and of the demand of emerging economies for industrial metals. If the silver market takes that news in more slowly than the stock market, silver catches up with a lag. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) show that such positive cross-autocorrelation gives about half the profit of a short-horizon strategy in US stocks. A large move carries more news than a small one, so the catch-up after it should be larger than the cost of a trade. The trader who loses is the one who trades silver at a price that hasn't yet taken in the news in stocks.

**Sources.**

- **The dependency graph's build as of 2020-01-01 (`all-2020-01-01`).** Its edge `yahoo-finance/EEM -> yahoo-finance/SLV` is a Granger edge on daily returns, at a lag of 1 day and a positive sign, with q 2.7e-04 (`registry/graphs/suggested-edges.json`). The build saw data up to 2020-01-01, and was published on that date. So the span from 2020-01-01 is out of sample. An edge is a hypothesis, not a result (`docs/soundness.md` O10).
- Lo and MacKinlay (1990), for the mechanism only.
- The parent's write-up, which found the edge before costs up to 2020 (gross Sharpe +0.83) and gone after it (+0.01). That finding is in this unit's hindsight: the revision is counted as a trial in the family.

**What the dependency graph says.** The same build has `SLV` predicted at a lag of 1 day, with a positive sign, by `EEM`, `QQQ` and `NQ=F`. The thesis agrees with these edges and rests on the `EEM` edge. No research report on `SLV` or `EEM` exists in `docs/tickers/`.

**The rule.** On Alpha Vantage's hourly bars (back to 2006), 7 bars to a regular session.

- Each hour, read `z`: `EEM`'s return over the last 7 bars (one session), over the standard deviation of its one-bar returns over the last 140 bars (20 sessions).
- A session's return has a standard deviation of about √7 ≈ 2.65 times that of one bar. So `z` above 2.65 is a session up by more than one standard deviation, and below -2.65 one down by more.
- Hold `SLV` long when `z` goes above 2.65, and keep it until `z` is at or below 0, or until 7 bars pass with no bar above 2.65. Short is the mirror image. This is `band(z, 2.65, 0, 7)` with `side: sign`.
- Otherwise hold three-month Treasury bills.
- `EEM` is only read (`reads`), never held. The benchmark is `SLV` bought and held.
- The lines are not tuned: one session standard deviation to open, the sign of the move to close, and one session to hold, the lag of the daily edge. This is one trial.

**Expected result.** Far less turnover than the parent, so a gross edge before 2020 that survives costs. The rule is out of the market in most hours, so it should have a smaller drawdown than `SLV`.

**What refutes it.** A Sharpe ratio not above `SLV`'s after costs over the full span. Or, after 2020-01-01 (the build's date), a mean excess return over `SLV` that is not above 0: then the edge did not hold out of sample.
