# Gold, out only when the dollar rises and gold is down on the year

Draw `draw-1213234512`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend-dxy`. This thesis is committed before any test.

## In brief

- **Claim:** A rising dollar is bad for gold only when gold is also down over the last 12 months.
- **Rule:** Each week, hold GLD if the US Dollar Index is below its 126-day mean or GLD's 252-day return is above 0, else bills.
- **Result:** Sharpe +0.38 against GLD's +0.50 from 2005 to 2026, with a drawdown of 46% against 46%; rejected.

## What failed in `gold-dollar-trend-dxy`

`gold-dollar-trend-dxy` holds `GLD` each week, unless the ICE US Dollar Index (`DX-Y.NYB`) is at or above its 126-bar mean and `GLD` is at or below its own 126-bar mean. Then it holds bills. Its record (`backtests/gold-dollar-trend-dxy.json`, 2005-05-24 to 2026-12-11) is a candidate. Its net Sharpe ratio is +0.52 against +0.53 for `GLD`, and its maximum drawdown is 49% against 46%. It fails `excess after costs and tax`, `competitor` and StepM.

- **The exits are too many, and too early.** The rule is out of gold in about 26% of weeks. Its write-up found that `GLD` still rose by 10.3 bps a week in those weeks, against 2.5 bps for bills. So most exits cost money.
- **The exits realise tax.** Each exit sells `GLD` and pays UK capital gains tax on the gain. The write-up found that this made the net drawdown deeper than that of `GLD`, although the drawdown before tax was shallower. (Correction, 2026-12-24, #3971: both drawdowns are before UK tax, so the tax does not explain the gap.)
- **A different exit asset did not help.** `gold-dollar-trend-long-dollar` held a short `EURUSD` position in place of bills. It only matched gold in those weeks, and its costs rose. So this revision keeps bills, and changes when the rule exits.

## The claim

A rising dollar is bad for gold only when gold is also in a downtrend on the horizon at which trends persist, 12 months. The parent's 126-bar test of gold's own trend also exits in the weeks when gold dips below its six-month mean but is still up on the year. In those weeks gold keeps its drift. So an exit that needs gold's 12-month return to be negative is out of gold less often, and in weeks that are weaker for gold. That gives a higher net return and a lower tax cost than the parent.

## The mechanism

- **Trends in gold persist for up to 12 months.** Moskowitz, Ooi and Pedersen (2012) find that in each of 58 futures, gold among them, the past 12 months' return predicts the next month's. Their main signal is the sign of the 12-month return. A six-month mean reacts faster, so it also reacts to dips inside a longer rise, which then continue upward.
- **The dollar's trend is the condition for the exit.** Gold is priced in dollars and pays no coupon. A rising dollar goes with tighter US money relative to the rest of the world (Capie, Mills and Wood 2005; Reboredo 2013). When that comes with a year of falling gold, the two markets agree, as in 2013 to 2015.
- **Fewer exits cost less.** Each exit that the rule does not make saves a sale, a purchase and a realised gain.
- **Who loses:** holders of gold who sit through a long bear market in a strong dollar, and short-term traders who sell gold on a dip inside a longer rise.

**The evidence against it.** The parent's write-up found that the exited weeks were the weakest of its four regimes, but still above bills. The 12-month test does not make the exit weeks fewer by design: a test on the 12-month return can also exit when gold is above its six-month mean, after a rebound inside a fall. `docs/literature/time-series-momentum-is-it-there.md` reviews a paper that finds the evidence for time-series momentum in single markets weak. One market, gold, has few long trends in 22 years.

**Hindsight.** I know the parent's result and its regime table, and that gold fell from 2011 to 2015 and rose strongly from 2024 to early 2026. The 12-month lookback comes from the main source, not from this sample. This run is the fourth trial of the family, and the family's DSR counts all four.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It is the main source, for the 12-month lookback. Its sample ends in 2009, and it was published in 2012. The paper's signal is the excess return over bills; this rule uses the price return, which differs from it by the bill rate.
- Capie, Mills and Wood (2005), #1126, and Reboredo (2013), #1127, for the link between gold and the dollar, as in the parent.
- `gold-dollar-trend-dxy` and `gold-dollar-trend-long-dollar` in this registry, for what failed.

No source tests this exact rule.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4: the latest build has no usable edge into `GLD`. So the thesis uses no edge, and it neither agrees nor disagrees with the graph.

## The exact rule

- **Ticker:** `GLD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`yahoo-finance` `DX-Y.NYB`, daily `Close`).
- **Horizon:** weekly, on daily bars.
- **Hold `GLD`** when `DX-Y.NYB` is below its 126-bar mean, or the return of `GLD` over the last 252 bars is above 0.
- **Hold bills** otherwise: when the dollar index is at or above its 126-bar mean and `GLD`'s 252-bar return is at or below 0.
- **Parameters:** `window: 126`, the parent's, not tuned. `lookback: 252`, the main source's 12 months, not tuned. `zero: 0`.
- **Sizing:** `weights: equal`, `side: long`. 100% `GLD` or 100% bills. Nothing is borrowed.
- **Benchmark:** `GLD` bought and held, as for the parent.

## The result expected, and what refutes it

Expected: more time in gold than the parent's 74%, lower costs and tax, a net Sharpe ratio above the +0.53 of `GLD`, a mean excess over `GLD` after costs and tax above 0, a maximum drawdown no deeper than that of `GLD`, and a DSR of at least 0.95 over four trials.

The thesis is refuted if any of these is true:

- The mean excess over `GLD` after costs and tax is 0 or less.
- The net Sharpe ratio is not above that of `GLD`.
- In the weeks when this rule holds bills, `GLD` earns more than bills before costs.

If the net Sharpe ratio is also below the parent's +0.52, the six-month test of gold's trend was the better one.

## The result

The test: `scripts/backtest.py gold-dollar-trend-12m --family`, on Yahoo Finance's daily closes of `GLD` and `DX-Y.NYB` from 2005-11-22 to 2026-12-11 (5,296 periods), rebalanced weekly. The run starts later than the parent's, because the 252-bar return needs a year of bars. Idle cash earns the three-month bill rate (`DTB3`), and IBKR costs apply. The returns are before UK tax.

**Verdict label: rejected.** The DSR is 0.902 against the level of 0.95, over four trials. The mean excess over `GLD` after costs and tax is −0.000181 a period, and StepM doesn't reject zero alpha.

| Metric | This strategy | `gold-dollar-trend-dxy` | `GLD` bought and held |
| --- | --- | --- | --- |
| Span | 2005-11 to 2026-12 | 2005-05 to 2026-12 | same as this strategy |
| A year | +6.9% | +8.8% | +9.6% |
| Volatility | 16.8% | 15.5% | 18.6% |
| Sharpe ratio | +0.38 | +0.52 | +0.50 |
| Max drawdown | −45.7% | −49.1% | −45.6% |
| Time in market | 79% | 74% | 100% |
| Costs, summed, of capital | 22% | 33% | none |

Costs took 7% of the Sharpe ratio before costs, inside Carver's limit of a third. So the rule did exit less often and cost less, as expected. But its exits came at the wrong times.

**The weeks, regime by regime.** This is a separate calculation on the same closes, before costs and tax (`GLD` from 2005 to 2026, 1,098 weeks). Each week starts at the close of its first trading day. The signal reads the closes up to the day before, and the dollar index only from days before that day.

| Weeks | Count | `GLD`, bps a week | Bills, bps a week | t of `GLD` less bills |
| --- | --- | --- | --- | --- |
| This rule holds bills | 225 | +24.0 | +1.7 | +1.35 |
| This rule holds `GLD` | 873 | +20.3 | +3.8 | +1.91 |
| The parent holds bills | 284 | +10.0 | +2.4 | +0.48 |
| The parent holds bills, this rule holds `GLD` | 115 | −9.2 | +3.4 | −0.46 |
| This rule holds bills, the parent holds `GLD` | 56 | +26.6 | +1.8 | +0.79 |
| Both hold bills | 169 | +23.2 | +1.7 | +1.10 |

- **The swap went the wrong way.** The 115 weeks in which gold was below its six-month mean but still up on the year were the weakest weeks for gold, at −9.2 bps a week. The parent was out of gold in them, and this rule was in. The 56 weeks that this rule added to the exits, with gold down on the year but above its six-month mean, earned +26.6 bps a week. So the six-month test caught the turns that the 12-month test missed, and the 12-month test exited after the rebounds had started.
- **Gold rose in the exit weeks.** In the weeks when this rule held bills, `GLD` earned +24.0 bps a week, more than its mean of +21.1 over all weeks. That is the third refutation condition. By span, the exits lost to gold in 2006 to 2009 (17 weeks, +168 bps a week for gold), 2016 to 2021 (78 weeks, +29 bps) and 2022 to 2026 (34 weeks, +23 bps). They helped only in 2010 to 2015 (96 weeks, −5 bps).
- **The differences are noise.** No t-statistic in the table reaches 2. The family has four trials, and none of them separates the weeks reliably.

**After the source.** After the end of the sample of Moskowitz, Ooi and Pedersen (2009-12-31), the Sharpe ratio is +0.44 against +0.50 for `GLD`, and the mean excess is −0.000067 a period. Before it, the Sharpe ratio is +0.66 against +0.92. So the rule had no edge over `GLD` on either side of the date.

**The thesis is refuted** on all three conditions. The mean excess over `GLD` is below 0, the Sharpe ratio is below that of `GLD`, and `GLD` earned more than bills in the weeks the rule held bills. The Sharpe ratio is also below the parent's +0.52, so the six-month test of gold's trend was the better one. In this family, gold's own 12-month trend does not mark weak weeks for gold.

## The family

The family was rerun, because this run is its fourth trial. No verdict changed. `gold-dollar-trend` stays rejected (DSR 0.878), `gold-dollar-trend-dxy` stays a candidate (DSR 0.969), and `gold-dollar-trend-long-dollar` stays a candidate (DSR 0.985).

## What it did without

- **The excess return over bills.** The source's signal is the 12-month return over bills. This rule uses the price return. The two differ by up to about 5% a year at the highest bill rates, so a few weeks near zero could change sides.
- **Futures.** The source tests gold futures. `GLD` holds bullion and charges a fee, and its record starts in November 2004. So the 252-bar return has its first value only in late 2005, and the 2005 to 2009 rise has few exit weeks.
- **A long sample.** One market has few long trends in 21 years. The exit weeks fall in a few long episodes, so their counts overstate the independent evidence.

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012) is reviewed in `docs/literature/`, and #1126 and #1127 cover the other two papers.
