# Half in put-writing, with gold and bond trend at a quarter each, and a trading buffer

Draw `draw-1227021731`: a revise draw for a portfolio in the options market. It revises `options-weekly-put-write-half-fixed-weights-buffer`, so it is the third trial of that line. The first is `options-weekly-put-write-commodities-bond-trend-hrp`. This thesis was written before any test.

## In brief

- **Claim:** Gold in place of commodity futures ends the roll costs, and lifts the mix above put-writing alone.
- **Rule:** Each week, hold half in put-writing, a quarter in a gold fund and a quarter in rising bonds, and skip small trades.
- **Result:** Sharpe +0.66 against buy and hold's +0.51 from 2002 to 2026, with a drawdown of 19% against 18%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-put-write-gold-bond-trend-buffer`, once, so the ledger counts 1 trial. The data is as known at 2026-12-27T02:19:09Z, from 2002-07-31 to 2026-12-24 (6,141 daily periods). The benchmark is the six tickers bought and held. The record is `backtests/portfolios/options-weekly-put-write-gold-bond-trend-buffer.json`.

**Verdict label: candidate.** Two checks keep it from "paper trade":

- **The excess check.** The monthly Sharpe ratio over bills, after costs and tax, is 0.030 above the benchmark's. The one-sided p is 0.26, against the level 0.10.
- **The member selection check.** Gold was chosen by its results, and no period ends after the choice on 2026-12-27.

The deflated Sharpe ratio is 0.999 against the level 0.95. A portfolio's spec can't name its family (#1554), so the record counts 1 trial and not this line's 3. With all three, it is 0.995.

**Did the thesis hold? Yes. All three claims hold by the point estimates, but no gap in Sharpe ratio is certain.** The hindsight in the choice of gold made the first two likely.

| Claim, from 2007-02-06 | Needed | Result |
| --- | --- | --- |
| 1. Sharpe ratio against the parent's | above +0.44 | Yes, +0.66 |
| 1. Costs a year | at most 0.5% | Yes, 0.22% |
| 2. Sharpe ratio against the put rule's | above +0.45 | Yes, +0.66 |
| 2. Maximum drawdown | below 22.3% | Yes, 19.2% |
| 3. Sharpe ratio against the book with gold's share in bills | above +0.53 | Yes, +0.66 |

The table is on the claim's span, from 2007-02-06 to 2026-12-24 (5,004 periods). Every book was run on the harness's simulator on the same data and at the same time, so each pays its own costs. The run of the portfolio gives the recorded return on every day. All rows are net of costs and before UK tax. The smaller books explain the result, and no choice was made from them.

| From 2007-02-06 | Total | A year | Volatility | Sharpe over bills | Max drawdown | Costs a year |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+270.3%** | **+6.8%** | **8.0%** | **+0.66** | **−19.2%** | **0.22%** |
| The parent | +158.4% | +4.9% | 7.8% | +0.44 | −23.3% | 1.47% |
| Without gold (its share in bills) | +160.9% | +4.9% | 6.4% | +0.53 | −15.0% | 0.21% |
| Without bonds (their share in bills) | +251.6% | +6.5% | 8.0% | +0.63 | −20.5% | 0.12% |
| Without put-writing (its share in bills) | +131.5% | +4.3% | 5.4% | +0.51 | −10.7% | 0.10% |
| The put rule alone | +268.5% | +6.8% | 13.1% | +0.45 | −33.5% | 0.24% |
| Gold alone | +416.9% | +8.6% | 18.3% | +0.46 | −45.6% | 0.00% |
| The bond rule alone | +84.3% | +3.1% | 6.3% | +0.27 | −16.5% | 0.45% |
| The benchmark | +163.8% | +5.0% | 7.2% | +0.49 | −18.3% | |
| Bills (`DTB3`) | +37.4% | +1.6% | | | 0.0% | |

The four expectations also came true: a Sharpe ratio of +0.52 to +0.68, costs below 0.4%, a drawdown of 16% to 22%, and a correlation of gold with the put rule below 0.2 (it was 0.03).

**The data can't separate the portfolio from the other books.** Each gap in Sharpe ratio has a 95% interval from a circular block bootstrap, with 5,000 draws in blocks of 63 days:

| The portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | ---: |
| The parent | +0.22 | −0.03 to +0.43 |
| The put rule alone | +0.22 | −0.08 to +0.47 |
| The book without gold | +0.13 | −0.13 to +0.35 |
| The book without bonds | +0.03 | −0.06 to +0.12 |

**Gold helped in 2008, not in every crash.** From 2007-10-10 to 2009-03-09 gold rose 23.9%, the put rule lost 31.4%, and the portfolio lost 7.5% against the parent's 16.0%. From 2020-02-20 to 2020-03-23 gold fell 3.6%, and the portfolio lost 15.2%, more than the 14.3% of the book without gold. So the mechanism has one crash behind it and one against it.

**Gold was not a help in each decade.**

| Sharpe over bills | 2007 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.60** | **+0.80** | **+0.59** |
| The parent | +0.20 | +0.52 | +0.52 |
| The book without gold | +0.29 | +0.82 | +0.41 |
| The put rule alone | +0.11 | +0.66 | +0.45 |
| Gold alone | +0.76 | +0.23 | +0.58 |
| The bond rule alone | +0.43 | +0.70 | −0.42 |

- From 2011-08-22 to 2015-12-17 gold lost 44.2%. The portfolio gained 14.0%, and the book without gold gained 31.1%.
- From 2026-01-30 gold lost 33.0%. The portfolio lost 5.2%, and the book without gold gained 5.2%.
- The gain does not rest on the boom of 2024 and 2025 alone. To the end of 2023, the Sharpe ratio is +0.63, against +0.54 without gold and +0.42 for the parent.

**The new benchmark is harder to beat.** The parent's benchmark was mostly futures that lost to their rolls, with a Sharpe ratio near +0.1. This one is gold, four bond funds and the options index, and it has +0.49 on the claim's span. So this portfolio is better than the parent on each measure of the claim and still gets a lower label. The parent's "paper trade" came partly from its weak benchmark, as its paper says.

**The verdict no longer rests on the futures' spread.** The parent's roll costs came from an estimate (#1659). This portfolio holds no futures, and its costs take 3% of its Sharpe ratio before costs.

**What could come next.** The bond rule adds only 0.03 to the Sharpe ratio, and it lost after 2020. A revision could ask whether it earns its place. That idea comes from this result, so it would be a new trial in this line. It was not run.

## What it had to do without

- **Option quotes before 2008.** The put rule's history starts in 2007, so the claim's span has one long bear market in stocks. `put-write-variance-ratio` lists the option chains from 1990 under `wanted`.
- **A period after the choice of gold.** Only returns after 2026-12-27 can test the choice.
- **Gold before 2004-11-18.** `GLD` starts then, and its share is in bills before that. The claim's span is not affected.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover three of the four papers that the thesis cites, and the open issue #1079 covers Baur and Lucey (2010). So I opened no literature issue. This was an unattended run, and no new source was read.
