# Half in put-writing, with gold and bond trend at a quarter each, and a trading buffer

Draw `draw-1227021731`: a revise draw for a portfolio in the options market. It revises `options-weekly-put-write-half-fixed-weights-buffer`, so it is the third trial of that line. The first is `options-weekly-put-write-commodities-bond-trend-hrp`. This thesis was written before any test.

## What failed, and what this revision changes

The parent holds half in put-writing, a quarter in 15 commodity futures and a quarter in rising bond funds. Both claims of its thesis were refuted:

- **Costs.** They were 1.5% of capital a year, against a limit of 1.0%. Rolls of the futures were most of them.
- **The commodities did not pay for their place.** The [paper](../../papers/options-weekly-put-write-half-fixed-weights-buffer/README.md) ran the same book with the commodity share in bills. Its Sharpe ratio was +0.53, against the portfolio's +0.44, and its drawdown was 15.0% against 23.3%.
- **The roll costs rest on an estimated spread** (#1659), so the verdict does too.

This revision makes one change: `passive-gld`, which buys and holds the gold fund `GLD`, replaces the commodity rule. `GLD` holds gold bars and no futures, so it pays no roll. The other two members, the three weights and the buffer of 0.25 stay as they are, so the test is of the replacement only.

**Hindsight.** The new member was chosen with knowledge of its results, so the spec sets `chosen_by_results: 2026-12-27`. I knew these things before I wrote this thesis:

- Alone, `GLD` had a Sharpe ratio over bills of +0.50 from 2004 to 2026, with a drawdown of 46%. The commodity rule had +0.07 from 2007.
- `GLD` rose in 2008, when the put rule had its largest loss. Its correlation with `SPY` was 0.075 (`docs/tickers/GLD.md`, `data_through: 2026-12-10`).
- With those figures and the volatilities of the members, I worked out by hand a Sharpe ratio of about +0.60 for the new mix from 2007.

So a higher Sharpe ratio than the parent's is likely from the choice alone. It is weak evidence for the future. I have not computed any return of the new mix from data.

## The claim

Each point is judged from 2007-02-06, the first day that the put rule holds `CBOE-PUT`, as for the parent. The Sharpe ratios are over bills and net of costs, before UK tax.

1. **Against the parent:** the portfolio has a higher Sharpe ratio, and its costs are at most a third of the parent's 1.5% a year.
2. **Against the put rule alone:** the portfolio has a higher Sharpe ratio, and a maximum drawdown below two thirds of the put rule's 33.5%, so below 22.3%. The parent failed this claim.
3. **Gold earns its place:** the portfolio has a higher Sharpe ratio than the same book with the gold share in bills. This is the hardest of the three, because the parent's commodities failed it.

## The mechanism

- **Put-writing** is paid by investors who insure against a fall in stocks. It loses when stocks crash.
- **Bond trend** is paid for the risk of rising yields, while bond prices rise. It loses when yields turn upwards before the trend does.
- **Gold** pays no income, and no holder owes its buyer a premium. Its place here rests on when it pays, not on how much. Investors who leave stocks and currencies in a crisis buy it, and it gains when real yields fall. Commodity futures do not have that property: demand for oil and metals falls in the same recessions that hurt the put seller.

So the claim is about the sum of three risks with low correlation, not about a new source of return.

**The weak points:**

- Gold's return from 2007 to 2026 was high. Nothing in the mechanism says that it will stay high.
- Gold fell by 46% from 2011 to 2015, and again by about a third in 2026. A quarter of the book takes that.
- When real yields rise fast, all three members can lose together, as in 2022.

## The sources

- Baur and Lucey (2010), as `docs/tickers/GLD.md` describes it: the paper separates a hedge, with no correlation to stocks on average, from a safe haven, with none in a crash. Its review is open as #1079. This run read no web page, so I did not read the paper itself.
- `docs/tickers/GLD.md`, section 8: the idea "gold as the hedge in a stock portfolio". Its `data_through` is 2026-12-10, so the whole test is in its sample.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: out of sample, simple fixed weights usually do at least as well as optimised weights.
- Bollerslev, Tauchen and Zhou (2009), reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`, for the put rule.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, for the bond rule.

No source tests this combination, and a portfolio's spec has no `source` field, so there is no `after the source` split.

## What the dependency graph says

The reports of `GLD` and `TLT` say that the latest build has no usable edge into either. `CBOE-PUT` has no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members and weights:** `put-write-variance-ratio` at 0.50, `passive-gld` at 0.25 and `bond-etf-tsmom-12m` at 0.25, each with the parameters of its registered spec. A member in bills keeps its share in bills. No other set of weights is run.
- **Buffer:** 0.25 on the net weights, the parent's. No other buffer is run.
- **Horizon:** weekly, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

From 2007-02-06, I expect:

1. A Sharpe ratio between +0.52 and +0.68. My best guess is +0.60.
2. Costs below 0.4% of capital a year.
3. A maximum drawdown between 16% and 22%.
4. A correlation below 0.2 between the daily returns of gold and of the put rule.

A claim is refuted if any part of it fails. The verdict label can be "candidate" at best, because of `chosen_by_results`. The rule will not change after the test, whatever the result.
