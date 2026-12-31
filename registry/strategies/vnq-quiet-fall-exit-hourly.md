# REITs at constant risk, but out for a week after a fall on ordinary volume, hourly

Draw `draw-1231040931`: a revise draw for an hourly strategy in the real estate market. It revises `etf-rod-intraday-momentum`, and it is trial 5 in that family. This thesis was written before any test.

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
