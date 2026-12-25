# Half in put-writing, with commodities and bond trend at a quarter each, and a trading buffer

Draw `draw-1225001704`: a revise draw for a weekly portfolio in the options market. It revises `options-weekly-put-write-commodities-bond-trend-hrp`, so it is the second trial of that line. This thesis was written before any test.

## What failed, and what this revision changes

The parent holds the same three rules under hierarchical risk parity (HRP). It is a candidate, but its thesis was refuted. From 2007-02-06, its Sharpe ratio over bills is +0.23, against +0.45 for the put rule alone. Its write-up names three faults:

- **Costs.** They take 2.0% of capital a year. The 15 futures make about 770 small trades a year, because the portfolio resets each weight every week.
- **The moves of the weights.** HRP changes the weights each week. The members at fixed weights, equal to the mean of those weights, had a Sharpe ratio of +0.46.
- **The capital of an idle member.** When the bond rule goes to bills, HRP gives its capital to the put rule and to commodities. The portfolio was most volatile on those days.

This revision makes two changes:

1. **The weights are fixed,** at one half, one quarter and one quarter. No estimate moves them, and an idle member's capital stays in bills. This addresses the second and third faults.
2. **The portfolio has a trading buffer of 0.25.** It leaves a held position alone when its target differs from it by at most a quarter of its size. This addresses the first fault.

## The members

- `put-write-variance-ratio`, weight 0.50 (weekly): holds `CBOE-PUT` at a share of min(1, VIX² / RV²), where RV is the realised volatility of `SPY` over 21 days. The rest is in bills.
- `commodity-futures-equal-weight-index`, weight 0.25 (monthly): holds 15 commodity futures long in equal shares.
- `bond-etf-tsmom-12m`, weight 0.25 (weekly): holds, in equal shares, each of `AGG`, `IEF`, `HYG` and `TLT` whose 12-month total return is above that of bills, and bills otherwise.

The members are the parent's, so the test is of the weights and the trading only.

**Hindsight.** I read the parent's write-up before I wrote this thesis, so I know these things about the claim's span:

- The put rule had the best Sharpe ratio of the three, +0.45. Commodities had +0.07 and the bond rule +0.27. A larger weight for the put rule is thus known to help on this sample. It is no evidence here.
- The members at a third each had a Sharpe ratio of +0.39 and a drawdown of 22.3%, with no buffer.
- From the members' volatilities and correlations in that write-up, I worked out by hand that the new weights give a Sharpe ratio of about +0.45 with no buffer. That equals the put rule's. So the second claim below rests on the buffer and on little else.

I have not computed any return of the new mix from data.

## The claim

Each point is judged from 2007-02-06, the first day that the put rule holds `CBOE-PUT`. The Sharpe ratios are over bills and net of costs.

1. **Against the parent:** the portfolio has a higher Sharpe ratio, and its costs a year are at most half of the parent's 2.0%.
2. **Against the put rule alone:** the portfolio has a higher Sharpe ratio, and a maximum drawdown below two thirds of the put rule's.

## The mechanism

Each member is paid for a different risk. The put seller is paid by investors who insure against a crash in stocks. The holder of commodity futures is paid by producers who hedge. The holder of bonds is paid the term premium, while yields fall.

- **Why put-writing gets half.** It is the only member in the draw's market, and the others are there to diversify it. HRP reads only the variance, so it gave the most capital to bonds, which have the lowest variance and not the highest premium.
- **Why fixed weights.** An estimate of the covariance changes each week, and each change costs a trade. Fixed weights read no returns, so they fit nothing.
- **Why a buffer.** The cost of a small trade is certain, and its gain is close to zero when the held weight is close to the target. The equal shares of the 15 futures carry no forecast, so a late reset loses little.

**The weak points:**

- Half of the capital is in a rule that loses when stocks crash, and commodities fell with stocks in 2008. So the drawdown must be larger than the parent's 13.7%.
- The buffer can't reduce the cost of the rolls, which is about half of the parent's costs. The portfolio pays rolls on what it holds.
- A buffer keeps winners for longer, so the 15 futures drift away from equal shares.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: out of sample, simple fixed weights usually do at least as well as optimised weights, and always trade less.
- Gârleanu and Pedersen (2013), reviewed in `docs/literature/dynamic-trading-transaction-costs.md`: with trading costs, the best policy trades only part of the way towards its target. A buffer is a simpler rule with the same aim, and it is not their rule.
- Bollerslev, Tauchen and Zhou (2009), reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`: implied variance above realised variance predicts higher stock returns.
- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: commodity futures earned a premium with a low correlation with stocks up to 2004.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the last 12 months' excess return predicts the next month's.

No source tests this combination, and a portfolio's spec has no `source` field, so there is no `after the source` split.

## What the dependency graph says

The parent's thesis read the reports of `TLT`, `ZC` and `NG`: the latest build has no usable edge into any of them. `CBOE-PUT` has no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members and weights:** the three strategies above at 0.50, 0.25 and 0.25, each with the parameters of its registered spec. No other set of weights is run.
- **Buffer:** 0.25 on the net weights. It is the most common buffer in the registry's specs. No other buffer is run.
- **Horizon:** weekly, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

On the claim's span, I expect these five things:

1. The Sharpe ratio is above the parent's +0.23, by 0.15 to 0.30.
2. The Sharpe ratio is within 0.05 of the put rule's +0.45, on either side. My best guess is +0.47.
3. The costs are between 0.7% and 1.2% of capital a year.
4. The maximum drawdown is between 18% and 24%. The limit of the claim is 22.3%, so this point can fail.
5. The portfolio makes fewer than half of the parent's trades a year.

The first claim is refuted if the Sharpe ratio is not above the parent's, or the costs are above 1.0% a year. The second is refuted if the Sharpe ratio is not above the put rule's, or the maximum drawdown is not below two thirds of the put rule's. The rule will not change after the test, whatever the result.
