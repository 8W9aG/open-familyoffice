# VNQ at a 12% volatility target, measured on a week of hourly bars

Draw `draw-1228190759`: an explore draw for an hourly strategy in the real estate market. This thesis was written before any test. It revises [`vnq-vol-managed-long-trend`](vnq-vol-managed-long-trend.md).

## In brief

- **Claim:** Scaling REITs each hour to a constant volatility, measured on a week of hourly bars, earns a higher Sharpe ratio than holding them.
- **Rule:** Each hour, hold VNQ at the share that gives 12% volatility on 35 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.49 against VNQ's +0.31 from 2004 to 2026, with a drawdown of 35% against 75%; rejected.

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

## The result

The test: `scripts/backtest.py vnq-vol-target-hourly`, on 38,987 hourly bars from 2004-10-08 to 2026-12-24. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Two checks decide it, besides the pool check:

- **The deflated Sharpe ratio** is 0.944 against the level 0.95, over the family's 2 trials.
- **The excess after costs and UK tax** is too small. The monthly Sharpe ratio over the bills is only 0.0044 above that of `VNQ` (one-sided p = 0.46).

StepM on alpha passes, and so does the cap of 50% on the drawdown.

The figures in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +346.5% | +328.9% |
| A year | +7.0% | +6.8% |
| Volatility | 12.5% | 24.5% |
| Sharpe ratio | +0.46 | +0.31 |
| Sortino ratio | +0.64 | +0.44 |
| Max drawdown | −35.5% | −74.8% |

- **Share:** the mean share of `VNQ` was 73%, above the 60% expected.
- **Costs:** they summed to 30.8% of capital over 22 years, and took 7% of the Sharpe ratio before costs.
- **Factors:** the alpha against the five factors and momentum is +1.3% a year, with a standard error of 2.2%.
- **The exposure null doesn't reject** (p = 0.47). Random shares with the same profile earned as much on average.
- **The family:** `vnq-vol-managed-long-trend` was rerun with 2 trials. Its deflated Sharpe ratio fell from 0.737 to 0.573, and it is still `rejected`.

## Where the gain came from

I computed this section after the test, from the hourly returns in the record. It is hindsight. The Sharpe ratios are annual, from monthly returns over the bills, net of costs and before UK tax.

| Period | Mean share | Sharpe, strategy | Sharpe, VNQ | Total, strategy | Total, VNQ |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 73% | +0.46 | +0.33 | +346% | +329% |
| 2004 to 2006 | 82% | +1.54 | +1.48 | +61% | +67% |
| 2007 to 2009 | 44% | −0.29 | −0.19 | −7% | −33% |
| 2010 to 2017 | 80% | +0.69 | +0.78 | +87% | +143% |
| 2018 to 2026 | 75% | +0.26 | +0.22 | +60% | +58% |

- **It rests on one crisis.** From 2010 to 2026, both Sharpe ratios are +0.46. The gain over the whole span comes from the small share in 2007 to 2009, when the risk was highest and the return was negative.
- **It missed much of the recovery,** as the thesis feared. From 7 March to the end of 2009, `VNQ` gained 122% and the rule 26%, with a mean share of 35%.
- **The gap is within noise.** Before tax, the gap in the monthly Sharpe ratio is 0.13 a year. A paired block bootstrap (blocks of six months, 4,000 draws) gives it a standard error of 0.12, and 20% of the draws are at or below zero.
- **UK tax takes most of it.** After tax, the harness's gap of 0.0044 a month is about 0.02 a year. The rule sells parts of its holding each time that volatility rises, and so pays tax on gains that a holder defers.

## Did the thesis hold?

**In part, and too weakly to use.** Neither refutation came true: the Sharpe ratio after costs is above that of `VNQ`, and the drawdown is less than half as large. But the claim about timing isn't supported, because the exposure null doesn't reject.

**A correction to the thesis.** It says that without a rejection by the null, "a fixed smaller share would do as well". That is wrong for the Sharpe ratio. A fixed share of `VNQ` with bills has the same Sharpe ratio over the bills as `VNQ` itself. The null compares mean returns only. So the rule's mean return was that of a fixed 73% share, but its risk was lower: a volatility of 12.5% against 18.0%, and a drawdown of 36% against 61%, for that fixed share before costs. What the rule adds is steadier risk, not a better return.

**Against the parent,** the faster measure and no gate did better: a Sharpe ratio of +0.46 against +0.14. The two units differ in the gate, the window, the horizon and the buffer, so this doesn't show which change helped.

**After the source.** The idea comes from a report that read the data to 2026-12-24, so there is no later span to judge.

I would not tune the target, the window or the buffer to pass the deflated Sharpe ratio. The check after tax would still fail, and each try is one more trial.

## What it did without

- **The spread of VNQ.** `registry/tickers/VNQ.yaml` has no quoted spread, so the harness estimates it from hourly ranges, which is probably too high. The spec lists quoted spreads under `wanted`. A smaller cost could move the deflated Sharpe ratio past its level, but the check after tax needs a far larger gap.
- **An earlier REIT crash.** `VNQ` starts in 2004, so the test holds one deep fall in property and one short one, in 2020.

## Literature issues

None opened. Each source has its page in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Return a year, net | +6.97% | +7.40% |
| Sharpe ratio, net | +0.456 | +0.488 |
| Maximum drawdown | -35.5% | -34.7% |
| Costs, of capital | 30.8% | 8.7% |
| Deflated Sharpe ratio | 0.944 | 0.960 |

The verdict changes from `rejected` to `candidate`.

## Rerun with a third trial in the family (2027-01-02)

`vnq-two-trend-bear-exit` joined the family `vnq-vol-managed-long-trend`, so the deflated Sharpe ratio now counts 3 trials. It fell from 0.960 to 0.936, below the level 0.95. The returns are the same.

The verdict changes from `candidate` to `rejected`.
