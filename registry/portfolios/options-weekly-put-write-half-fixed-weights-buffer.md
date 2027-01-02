# Half in put-writing, with commodities and bond trend at a quarter each, and a trading buffer

Draw `draw-1225001704`: a revise draw for a weekly portfolio in the options market. It revises `options-weekly-put-write-commodities-bond-trend-hrp`, so it is the second trial of that line. This thesis was written before any test.

## In brief

- **Claim:** Fixed weights and a trading buffer halve the costs of the put-writing mix, and lift its Sharpe ratio above put-writing alone.
- **Rule:** Each week, hold half in put-writing, a quarter in commodity futures and a quarter in rising bonds, and skip small trades.
- **Result:** Sharpe +0.41 against buy and hold's +0.13 from 1997 to 2026, with a drawdown of 23% against 48%; paper trade.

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

The spec does not set `chosen_by_results` (#5044). The three members are the parent's unchanged: two were drawn, and the third is a rejected bond rule chosen by its rule. Only the weights and trading buffer changed, which is a second trial in the family (#1554), not a choice of members by their results.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-put-write-half-fixed-weights-buffer`, once, so the ledger counts 1 trial. The data is as known at the time, from 1997-10-30 to 2026-12-24 (7,345 daily periods). The benchmark is the 20 tickers bought and held. The record is `backtests/portfolios/options-weekly-put-write-half-fixed-weights-buffer.json`.

**Verdict label: paper trade.** Every check that decides the label passes. The deflated Sharpe ratio is 0.988 against the level 0.95. The monthly Sharpe ratio over bills, after costs and tax, is 0.062 above the benchmark's (one-sided p 0.056, against the level 0.10). A portfolio's spec can't name its family (#1554), so the record counts 1 trial and not this line's 2. With both, the deflated Sharpe ratio is 0.984.

**Did the thesis hold? No. Both claims are refuted.** The label tests the return against bills and the benchmark. The thesis tests it against the parent and the put rule.

| Claim, from 2007-02-06 | Needed | Result |
| --- | --- | --- |
| 1. Sharpe ratio against the parent's | above +0.23 | Yes, +0.44 |
| 1. Costs a year | at most 1.0% | **No**, 1.5% |
| 2. Sharpe ratio against the put rule's | above +0.445 | **No**, +0.442 |
| 2. Maximum drawdown | below 22.3% | **No**, 23.3% |

The table is on the claim's span, from 2007-02-06 to 2026-12-23 (5,006 periods). The parent was run again on the same data. The Sharpe ratios are the mean daily return over bills, divided by its standard deviation and annualised. All rows are net of costs and before UK tax. The mixes reset each day and pay no extra cost for that. They explain the result, and no choice was made from them.

| From 2007-02-06 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+157.8%** | **+4.9%** | **7.9%** | **+0.44** | **−23.3%** |
| The parent | +75.9% | +2.9% | 6.2% | +0.23 | −13.7% |
| The put rule alone | +268.2% | +6.8% | 13.1% | +0.45 | −33.5% |
| The commodity rule alone | +37.3% | +1.6% | 14.0% | +0.07 | −62.4% |
| The bond rule alone | +84.5% | +3.1% | 6.3% | +0.27 | −16.5% |
| The same weights with no buffer (mix) | +162.0% | +5.0% | 8.1% | +0.44 | −24.4% |
| Half in the put rule, half in bills (mix) | +134.8% | +4.4% | 6.5% | +0.45 | −17.4% |
| The benchmark | +50.3% | +2.1% | 10.8% | +0.10 | −47.7% |
| Bills (`DTB3`) | +37.4% | +1.6% | | | 0.0% |

**The gain over the parent is not certain.** The Sharpe ratio is 0.21 higher, with a 95% interval of −0.12 to +0.56, from a circular block bootstrap with blocks of 21 days. The gap to the put rule is −0.003, with an interval of −0.20 to +0.20. So the data can't tell the portfolio from the put rule on this measure.

**The other two members did not pay for their place.** Half in the put rule and half in bills has the same Sharpe ratio and a smaller drawdown, 17.4%. The commodities and bonds added 0.5 points of return a year over those bills, and enough risk to cancel it.

The five expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.15 to 0.30 above the parent's | Yes, 0.21 above |
| Sharpe ratio within 0.05 of the put rule's | Yes, 0.003 below |
| Costs of 0.7% to 1.2% a year | **No**, 1.5% |
| Drawdown of 18% to 24% | Yes, 23.3% |
| Fewer than half of the parent's trades | Yes, 156 a year against 988 |

**The buffer worked, but the rolls are the larger cost.** The fees on the fills fell from 1.0% of capital a year to 0.2%. The other costs, almost all of them rolls, rose from about 0.9% to 1.3%. Alone, the commodity rule pays 5.0% of its capital a year, and 4.6 points of that are rolls. The put rule pays 0.2%. The parent held 0.19 in commodities, and this portfolio holds 0.25. So the larger commodity weight took back part of what the buffer saved. The thesis named the rolls as a weak point, but its estimate of them was too low.

**The buffer did not raise the Sharpe ratio.** The mix with the same weights and no buffer has the same figure, +0.44. But that mix pays nothing for its daily reset, so it shows only that the buffer kept the portfolio close to its target at almost no cost. A run with no buffer would show the gain in full. It was not made, because the thesis allows no other rule.

| Sharpe over bills | 2007 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.19** | **+0.52** | **+0.52** |
| The parent | +0.25 | +0.44 | +0.04 |
| The put rule alone | +0.11 | +0.66 | +0.45 |
| The commodity rule alone | −0.03 | −0.29 | +0.55 |
| The bond rule alone | +0.43 | +0.70 | −0.42 |

**Most of the gain over the parent came after 2020.** The parent held much of its capital in bonds then. In 2022 the portfolio lost 1.6%, the parent lost 9.0% and the put rule lost 7.0%. In stock crashes the parent did better. From 2007-10-10 to 2009-03-09 the portfolio lost 16.1%, and the parent gained 2.9%. From 2020-02-20 to 2020-03-23 it lost 18.5%, against 6.1%.

**Idle bond capital was still a bad sign.** The bond rule was in bills on 10.5% of the days. The portfolio's volatility was 7.9% on those days and on the others, so the fixed weights removed the parent's jump in risk. But its Sharpe ratio was −0.62 on them, against +0.57. The spells are few, so the size of this effect is not well known.

**The label rests on a weak benchmark.** Of the 20 tickers, 15 are futures that lost to their rolls. The benchmark's Sharpe ratio over bills is +0.10 on the span. So the label says that the portfolio beats its own basket and bills. It does not say that it beats put-writing alone.

**The parent's record was corrected.** Its published benchmark was levered, because its record was made before the fix of #4138 merged. This PR replaces that record. The parent's verdict stays "candidate".

**What could come next.** The commodity rule could hold deferred contracts, which pay less to roll, or a commodity fund. That idea comes from this result, so it would be a new trial in this line. It was not run.

**A note from the paper, 2026-12-25 (#4195).** [The paper](../../papers/options-weekly-put-write-half-fixed-weights-buffer/README.md) ran smaller books and other costs on the harness. It changes two readings above, and no record:

- **The buffer did raise the Sharpe ratio, by a little.** The same weights with no buffer have +0.40 when they pay for their resets, against +0.44.
- **The roll costs rest on an estimated spread (#1659).** The harness has no quote for these futures. With a spread of three price steps, the Sharpe ratio from 2007 is +0.57, above the put rule's. But the check against the benchmark then fails (one-sided p 0.20), so the label would be "candidate".

## What it had to do without

- **Option quotes before 2008.** The put rule's history starts in 2007, so the claim's span has one long bear market in stocks. `put-write-variance-ratio` lists the option chains from 1990 under `wanted`.
- **Deferred futures contracts.** `commodity-futures-equal-weight-index` lists them under `wanted`. This result shows that they matter most: the rolls are the largest cost.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover all five sources that the thesis cites. So I opened no literature issue. This was an unattended run, and no new source was read. Issue #4195 asks for the paper that the verdict needs.
