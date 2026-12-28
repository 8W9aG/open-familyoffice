# VNQ at a 12% volatility target, measured on a week of hourly bars

Draw `draw-1228190759`: an explore draw for an hourly strategy in the real estate market. This thesis was written before any test. It revises [`vnq-vol-managed-long-trend`](vnq-vol-managed-long-trend.md).

## What failed in `vnq-vol-managed-long-trend`

That unit held `VNQ` (US real estate investment trusts, REITs) once a month at a 12% volatility target, and only while its 200-day return was positive. Its Sharpe ratio was +0.14 against +0.33 for `VNQ`, and it was rejected. Two parts of the rule were slow:

- **The trend gate** kept the book in bills after each large fall, so it missed the first months of the recovery, such as the spring of 2009.
- **The volatility** came from 63 daily bars and was read once a month. So the share fell weeks after a selloff started, and rose weeks after it ended.

This revision removes the gate, and measures the volatility on five sessions of hourly bars.

## The claim

`VNQ` earns a higher Sharpe ratio when its share is scaled each hour to a constant volatility, measured on the last week of hourly bars, than when it is held at a constant size.

## The mechanism

- **The leverage effect.** REITs borrow heavily against their buildings. A fall in their shares raises their leverage, and so their volatility. The expected return doesn't rise as fast. So a unit of risk pays least in the turbulent weeks after a fall, and the rule holds least then.
- **Why hourly.** Thirty-five hourly bars see a selloff in its first sessions. They also see it end, so the share comes back sooner than a 63-day window allows.
- **Who loses to it.** The holders who keep a constant share through a rise in volatility carry the risk that the rule sells.

**What speaks against it.** Volatility was still high when REITs recovered in the spring of 2009, so the rule held a small share of that recovery. In the units with the same rule on `SPY`, `SMH`, and `IWM` with `EEM`, the Sharpe ratio rose, but the gain was no larger than that of a fixed smaller share. The same rule on commodity ETFs lost to holding them.

## The sources

- Harvey et al. (2018), *The Impact of Volatility Targeting*, reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). US equities from 1927 to 2017 go from a Sharpe ratio of 0.40 to 0.49 with scaling. The paper finds the gain in equities and credit only. It doesn't test REITs.
- Moreira and Muir (2017), reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md), and the reply by Cederburg et al. (2020), reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md), which finds that the gain mostly fails in real time.
- The research report on `VNQ`, [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md), `data_through: 2026-12-24`. Its section 8 lists volatility-managed `VNQ`, and the draw suggested that idea. The report read the full history, so **the idea carries hindsight**. It counts as a trial in the family of `vnq-vol-managed-long-trend`, and the spec sets `sample_end: 2026-12-24`. So there is no span after the source to test.

**The dependency graph.** Section 4 of the report says that the latest graph has no usable edge for `VNQ`. The rule uses none.

## The exact rule

- **Ticker:** `VNQ`, on Alpha Vantage's hourly bars of the regular session, seven a day. The first bar of each day carries the overnight return.
- **Share:** each hour, the lesser of 1 and 12% over the volatility a year of the last 35 hourly bars (`target: 0.12`, `window: 35`). Three-month Treasury bills hold the rest.
- **Buffer:** the rule keeps a held position while its target is within 25% of it (`buffer: 0.25`).
- **Benchmark:** `VNQ` bought and held.

Every parameter is the one of `spy-vol-target-hourly` and `smh-vol-target-hourly`. None was tuned on `VNQ`, and I run this one version only.

## The result expected, and what refutes it

Expected: a mean share near 60%, a Sharpe ratio about 0.05 above that of `VNQ`, and a drawdown under 50% against about 75%.

Refuted if the Sharpe ratio after costs is at or below that of `VNQ`, or if the drawdown is not smaller. If the Sharpe ratio is higher but the exposure null doesn't reject, the claim about timing isn't supported: a fixed smaller share would do as well.
