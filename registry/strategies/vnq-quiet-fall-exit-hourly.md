# REITs at constant risk, but out for a week after a fall on ordinary volume, hourly

Draw `draw-1231040931`: a revise draw for an hourly strategy in the real estate market. It revises `etf-rod-intraday-momentum`, and it is trial 5 in that family. This thesis was written before any test.

## In brief

- **Claim:** A fall of REITs on ordinary volume is news that goes on, so leaving them for the week after it raises the Sharpe ratio.
- **Rule:** Hold VNQ at 12% volatility, but bills for five sessions after a session's fall of over one standard deviation on ordinary volume.
- **Result:** Sharpe +0.07 against VNQ's +0.30 from 2004 to 2026, with a drawdown of 25% against 75%; rejected.

## What failed in the family

`etf-rod-intraday-momentum` held `VNQ`, `SMH` and `SPYD` for the last half-hour of each day, in the direction of the day so far. Three revisions followed, and all four units are `rejected`. Their write-ups name these faults:

- **The first two traded every day** for a move of under 1 bp, and costs took far more than that.
- **`vnq-late-selloff-rebound-hourly`** bought `VNQ` for a week after a 2% fall. It held bills for 79% of the hours, so it gave up the premium of REITs. A fixed line of 2% put most of its signals in crises, at full size.
- **`vnq-lags-spy-selloff-switch-hourly`** measured the fall against `SPY`. Falls in REITs alone were often news about credit, and the news went on.
- **None could tell forced selling from news.** The last write-up says not to try another price rule before the family has a measure of the selling itself.

This revision reads such a measure, and changes the rest to match:

| Fault | Change |
| --- | --- |
| Price alone can't separate forced selling from news | Read the volume of the day of the fall, with its closing half-hour |
| The book sat in bills and lost the premium | Hold `VNQ` by default, and leave it only after a fall that looks like news |
| A fixed line put the signals in crises | Measure the fall in units of the month's volatility |
| Full size in the most volatile weeks | Scale the holding to a constant volatility |

## The claim

A fall of `VNQ` on heavy volume is partly price pressure, and it comes back. A fall on ordinary volume is news, and REITs are slow to take it in. So leaving `VNQ` for the week after a fall on ordinary volume gives a higher Sharpe ratio after costs than holding it always, at the same constant risk.

## The mechanism

- **Forced sellers leave a trace in volume.** Leveraged funds, option dealers and funds that meet redemptions must trade after a fall, most of all at the close. In the model of Campbell, Grossman and Wang (1993), the buyers on the other side ask for a lower price, and earn it back. A fall from public news needs little trade, because everybody marks the price down together.
- **Why the news may go on.** Buildings are valued by appraisal and seldom trade, so news about rents and credit reaches their prices slowly. The model itself says only that a quiet fall doesn't reverse. That it continues is my extension, and it is the weakest step here.
- **Who loses to it.** Holders who treat each fall as a discount, and buy the quiet ones too.
- **Why it may fail.** If quiet falls neither reverse nor continue, the rule gives up a week of the premium each time, and pays two trades and tax on the gains.

## The sources

- **Campbell, Grossman and Wang (1993)**, "Trading Volume and Serial Correlation in Stock Returns", reviewed in [`docs/literature/review-4118.md`](../../docs/literature/review-4118.md). In US stocks from 1962 to 1988, the daily autocorrelation of returns falls as volume rises. The review warns that a decrease need not cross zero, and that raw share volume can't separate redemptions from news.
- **Harvey et al. (2018)**, reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md), for the constant volatility.
- **Baltussen, Da, Lammers and Martens (2021)**, the family's source, for the forced trades at the close. Issue #1070 asks for its review. This run was unattended and read no paper.

**What was known before the test.** The rule carries hindsight, so the spec sets `sample_end: 2026-12-24`, the last day of the records that shaped it, and there is no later span to test:

- `vnq-vol-target-hourly` holds `VNQ` with the same volatility rule and is a `candidate`, with a Sharpe ratio of +0.49 against +0.31 for `VNQ`. So this rule could beat `VNQ` by its size alone. **The test of the claim is therefore against `vnq-vol-target-hourly`,** not only against the benchmark.
- `vnq-late-selloff-rebound-hourly` found that `VNQ` earned more after large falls than at other times until 2021, and less from 2022. It did not read volume.
- `xbi-high-volume-reversal` and `bond-etf-heavy-selling-rebound-hourly` buy after falls on heavy volume. Both are `rejected`. Neither tests what follows a quiet fall.

I did not look at the volume of `VNQ`, or at returns after quiet falls, before I wrote this.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). The rule reads only the price and volume of `VNQ`, and uses no edge.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of its registered source, Alpha Vantage, seven a session.
- **When it looks:** at the 09:30 bar of each session, New York time. The newest seven bars are then the whole session before, from close to close, with the closing half-hour that the earlier trials could not read. The order fills at 10:30.
- **The fall:** the total return over those 7 bars, over the standard deviation of the last 147 one-bar total returns (21 sessions), is below −2.65. Seven independent bars have a standard deviation of √7 ≈ 2.65 bars, so this is one standard deviation of a session.
- **Ordinary volume:** the mean volume over the 7 bars is at most 1.25 times its mean over the 147 bars.
- **The exit:** when both hold, the book is in three-month Treasury bills for 35 bars (five sessions). A new quiet fall in that time starts the count again.
- **Otherwise:** `VNQ` at the share that gives a volatility of 12% a year on the last 35 bars, at most 1, with a held position kept while its target is within 25% of it. These three values are those of `vnq-vol-target-hourly`.
- **Benchmark:** `VNQ` bought and held.
- After an early close or a missing bar, the seven bars reach a little into the day before.
- The values are a session, a month, a week, one standard deviation and a round number. None was tuned, and I run this one version only.

## The result expected, and what refutes it

Expected: bills for 15% to 30% of the hours because of the exit, a Sharpe ratio a little above the +0.49 of `vnq-vol-target-hourly`, and a drawdown below its 35%.

Refuted if either of these is true:

- The Sharpe ratio after costs is at or below that of `vnq-vol-target-hourly`. Then the exit adds nothing, whatever the verdict against `VNQ`.
- `VNQ` earned as much or more in the hours that the exit left it as in the other hours.

The write-up also compares the weeks after heavy falls with the weeks after quiet falls. If the two don't differ, volume does not separate pressure from news here.

## The result

The test: `scripts/backtest.py vnq-quiet-fall-exit-hourly`, on 38,865 hourly bars from 2004-11-11 to 2026-12-30. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Three checks failed that decide it, besides the pool check:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 5 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.112 below that of `VNQ` (one-sided p = 0.96).

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source. The last column is the record of `vnq-vol-target-hourly`, the same rule with no exit. It starts a month earlier and ends two days earlier.

| Metric | Strategy | VNQ bought and held | No exit |
| --- | ---: | ---: | ---: |
| Total | +58.4% | +299.4% | +388.9% |
| A year | +2.1% | +6.5% | +7.4% |
| Volatility | 9.7% | 24.5% | 12.5% |
| Sharpe ratio | +0.07 | +0.30 | +0.49 |
| Max drawdown | −25.0% | −74.8% | −34.7% |

- **Time in REITs:** 62% of the hours, with a mean share of 48%. The exit held bills for 38.5% of the hours, above the 15% to 30% expected.
- **Costs:** they summed to 21.9% of capital, and took 23% of the Sharpe ratio before costs. The rule with no exit paid 8.7%.
- **Chance:** random holdings with the same exposure did as well or better 91% of the time.
- **Factors:** the alpha against the five factors and momentum is −1.6% a year, with a standard error of 1.9%.

## What followed the falls

I computed this section after the test, from the record's series and the volume of the same bars. My rebuilt exit agrees with the record's empty hours on 99.3% of the bars. The returns are those of `VNQ` over the bills, before the rule's costs.

Of 5,567 sessions, 831 fell by more than the line: 511 on ordinary volume and 320 on heavy volume. The standard errors allow for falls that share a month.

| The five sessions after | Mean | Standard error |
| --- | ---: | ---: |
| A quiet fall | +0.51% | 0.20% |
| A heavy fall | +0.16% | 0.30% |
| Any session | +0.14% | 0.09% |

The next table gives basis points an hour.

| Period | Hours that the exit left | Other hours |
| --- | ---: | ---: |
| All | 1.31 | −0.15 |
| To 2021 | 1.39 | 0.08 |
| From 2022 | 1.04 | −0.98 |
| 2008, 2009 and 2020 | 2.45 | −2.03 |
| All other years | 1.07 | 0.09 |

I moved the pattern of the exit to 4,000 random start points. Only 0.9% of them left hours with a gap as high as this one. So the exit left the better hours, and in each period above.

## Did the thesis hold?

**No. Both refutations came true, and the sign is the opposite of the claim.** The Sharpe ratio is 0.42 below that of `vnq-vol-target-hourly`. On their shared months, the gap in the monthly Sharpe ratio is −0.40 a year, and a paired block bootstrap (blocks of six months, 4,000 draws) gives it a standard error of 0.15. `VNQ` earned more in the hours that the exit left it than in the others.

- **The weak step failed.** The thesis added to the model of Campbell, Grossman and Wang (1993) that news in REITs goes on. It didn't. After a quiet fall, `VNQ` came back.
- **Volume did not separate pressure from news.** The model expects the larger rebound after heavy falls. Here the quiet falls had the larger one, but the two differ by 0.35 points, which is about one standard error. So the test doesn't show a difference, in either direction.
- **The line between quiet and heavy may be the wrong one.** Raw volume counts all trades. The review of the paper warned that it can't separate a redemption from a trade on news.

**After the source.** The spec sets the source's end at 2026-12-24, so only 21 bars come after it. That is too few to judge.

**For the family.** Five trials now read the day's fall in REITs. Buying `VNQ` after quiet falls would fit the table above, but I found that split after the result. It would be a sixth trial on the same bars, and a rebound of 0.51% a week with a standard error of 0.20% would not pass the deflated Sharpe ratio of this family. I would not try it, nor another line for the volume, before the assets of the leveraged funds are registered.

## What it did without

- **The forced flow itself.** The spec lists the daily assets of `DRN` and `DRV` under `wanted`. They give the size of the trade that the funds must do at the close.
- **Turnover.** The paper divides volume by the shares outstanding and removes its trend. The rule compares volume with its own month, which removes a slow trend, but not a sudden creation of shares.

## Literature issues

None opened. Campbell, Grossman and Wang (1993) and Harvey et al. (2018) have their pages, and #1070 asks for the review of Baltussen et al. (2021).
