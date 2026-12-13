# Gold, out only when the dollar rises and gold is down on the year

Draw `draw-1213234512`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend-dxy`. This thesis is committed before any test.

## What failed in `gold-dollar-trend-dxy`

`gold-dollar-trend-dxy` holds `GLD` each week, unless the ICE US Dollar Index (`DX-Y.NYB`) is at or above its 126-bar mean and `GLD` is at or below its own 126-bar mean. Then it holds bills. Its record (`backtests/gold-dollar-trend-dxy.json`, 2005-05-24 to 2026-12-11) is a candidate. Its net Sharpe ratio is +0.52 against +0.53 for `GLD`, and its maximum drawdown is 49% against 46%. It fails `excess after costs and tax`, `competitor` and StepM.

- **The exits are too many, and too early.** The rule is out of gold in about 26% of weeks. Its write-up found that `GLD` still rose by 10.3 bps a week in those weeks, against 2.5 bps for bills. So most exits cost money.
- **The exits realise tax.** Each exit sells `GLD` and pays UK capital gains tax on the gain. The write-up found that this made the net drawdown deeper than that of `GLD`, although the drawdown before tax was shallower.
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
