# Commodity trend filter and gold on VIX spikes, equal weights, daily

Draw `draw-1203051104`: an explore draw for a daily portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## In brief

- **Claim:** The commodity trend filter and the gold VIX rule lose at different times, so an equal-weight mix beats each alone.
- **Rule:** Hold `commodity-etf-trend-filter` and `gold-vix-safe-haven` at half of the capital each, with daily rebalancing; idle cash earns bills.
- **Result:** Sharpe +0.08 against buy and hold's +0.29 from 2004 to 2026, with a drawdown of 33% against 56%; rejected.

## The claim

An equal-weight portfolio of the two daily commodity strategies in the registry has a higher net Sharpe ratio than each of the two strategies alone, and a smaller maximum drawdown than the trend filter alone:

- `commodity-etf-trend-filter`: Faber's (2007) trend filter on `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, checked each day. Each ETF has a fifth of the book while its close is above its 210-day mean.
- `gold-vix-safe-haven`: long `GLD` while the z-score of FRED `VIXCLS` over 252 days is above 1, otherwise bills (Baur and Lucey 2010).

Each strategy has half of the capital at all times (`weighting: equal`). When a strategy holds cash, its half earns three-month bills.

## The mechanism

- **The two sleeves lose at different times.** A trend filter loses in a sharp reversal: it holds an ETF that is above its mean when the price falls, and it sells only after the fall. Sharp reversals in commodities come with equity stress, as in 2008, 2011 and March 2020. In the same stress, the VIX z-score is high, so the second sleeve holds `GLD`, which is the commodity most often bought as a safe haven (Baur and Lucey 2010). So the second sleeve should earn in some of the periods when the first one loses.
- **The second sleeve is mostly in bills.** Its mean gross exposure was 10.6%, so it adds little risk. Half of the capital in it cuts the portfolio's volatility to approximately half of the trend filter's.
- **Fixed weights read no variance.** A windowed weighting would give most of the capital to the sleeve that is in bills, because its spread is near 0. Fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).
- **Orders on `GLD` net out.** Both sleeves trade `GLD`, so some of their orders cancel before costs. Each sleeve alone paid more than 40% of its gross Sharpe ratio in costs.

Who loses: holders of a commodity trend book that is not hedged against a sudden fall, and holders of gold who keep it through the long periods when it falls slowly with no stress.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It does not give a rule for these sleeves, so the spec has no `source` and the backtest has no split at a source's date.
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The source of the first sleeve, in `registry/strategies/commodity-etf-trend-filter.md`.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the second sleeve, in `registry/strategies/gold-vix-safe-haven.md`.

**A selection to declare.** These are the only two strategies in the registry that are in the commodities market and act each day, so I did not choose them from a larger set. But I know their results on the same 2004–2026 sample: the trend filter is `candidate` (net Sharpe +0.41, drawdown −36.2%), and the VIX sleeve is `rejected` (net Sharpe +0.20, drawdown −27.0%). So this test is not out of sample.

## The exact rule

- Holdings: `commodity-etf-trend-filter` (`DBA`, `DBB`, `DBE`, `GLD`, `SLV`) and `gold-vix-safe-haven` (`GLD`, with FRED `VIXCLS`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `daily`, the horizon of the two holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two strategies on `GLD` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: annual volatility between 5% and 7%; a net Sharpe ratio between +0.35 and +0.50; a maximum drawdown smaller than −20%; and a correlation of the two sleeves' daily net returns below +0.3. The VIX sleeve's mean return is low, so the portfolio's Sharpe ratio may be only near the trend filter's. Costs may still take more than a third of the gross Sharpe ratio, so `trading speed` may fail.

Refuted if the portfolio's net Sharpe ratio is not higher than that of `commodity-etf-trend-filter` alone in the same run, or if its maximum drawdown is not smaller than half of the trend filter's.

## The result

The test: `open-familyoffice evaluate-portfolio commodities-daily-trend-vix-equal`, which runs `portfolios.evaluate_portfolio` on Yahoo Finance daily bars of `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, with FRED `VIXCLS` and `DTB3`, from 2004-11-19 to 2026-12-02 (5,543 daily periods, 22.0 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock costs and the quoted spreads, and the returns are before UK tax. The harness's benchmark is buy-and-hold of the five tickers, which is `GLD` alone until the other four start trading.

**Verdict label: rejected.** The look-ahead oracle and position (32.1% mean gross exposure) passed. The **deflated Sharpe ratio** failed narrowly (**DSR 0.948** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000280** a period. Warnings: `trading speed` failed, because costs take **49%** of the Sharpe ratio before costs; Yahoo survivorship (#231); a lower tail exponent of 1.98 ± 0.12 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

| Net, 2004-11-19 to 2026-12-02 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-daily-trend-vix-equal`** | **+73.2%** | **+2.5%** | **8.1%** | **+0.35** | **+0.12** | **−29.5%** |
| `commodity-etf-trend-filter` alone | +134.5% | +3.9% | 10.6% | +0.42 | +0.25 | −36.2% |
| `gold-vix-safe-haven` alone | +27.1% | +1.1% | 9.9% | +0.16 | −0.03 | −27.0% |
| Buy-and-hold of the five tickers | +644.9% | +9.6% | 18.4% | +0.59 | +0.49 | −45.6% |
| Cash (`DTB3`) | +49.5% | +1.8% | 0.2% | — | — | 0.0% |

I computed the rows from the portfolio's evaluation record: its daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The VIX sleeve's volatility here (9.9%) is higher than the 6.9% in its own write-up. Its total return and its drawdown match that write-up, so I record the difference but did not find its cause.

By calendar year:

| Year | Portfolio | Trend filter alone | VIX sleeve alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2005 | +2.0% | +5.2% | −1.1% | +17.8% | +3.2% |
| 2006 | −4.4% | +5.5% | −13.5% | +22.5% | +4.9% |
| 2007 | +9.9% | +9.7% | +10.1% | +30.5% | +4.6% |
| 2008 | +4.7% | −2.8% | +11.5% | +4.9% | +1.5% |
| 2009 | +3.4% | +8.5% | −1.5% | +24.0% | +0.2% |
| 2010 | +4.9% | +14.2% | −3.8% | +29.3% | +0.1% |
| 2011 | +2.7% | −1.6% | +6.9% | +9.6% | +0.1% |
| 2012 | −3.7% | −7.3% | +0.1% | +6.6% | +0.1% |
| 2013 | −9.7% | −7.2% | −12.2% | −28.3% | +0.1% |
| 2014 | −7.3% | −7.5% | −7.0% | −2.2% | +0.0% |
| 2015 | −1.2% | −2.6% | +0.2% | −10.7% | +0.1% |
| 2016 | +4.7% | +4.1% | +5.3% | +8.0% | +0.3% |
| 2017 | +0.1% | +0.2% | +0.3% | +12.8% | +0.9% |
| 2018 | +1.1% | −2.3% | +4.9% | −1.9% | +2.0% |
| 2019 | +1.3% | +2.0% | +0.7% | +17.9% | +2.1% |
| 2020 | +8.8% | +14.7% | +3.1% | +24.8% | +0.4% |
| 2021 | +6.7% | +14.9% | −0.8% | −4.1% | +0.0% |
| 2022 | −0.7% | +1.7% | −2.9% | −0.8% | +2.0% |
| 2023 | −1.5% | −7.6% | +5.2% | +12.7% | +5.2% |
| 2024 | +10.1% | +13.4% | +7.7% | +26.7% | +5.2% |
| 2025 | +21.1% | +23.6% | +18.7% | +63.7% | +4.2% |
| 2026 (to 2 December) | +6.8% | +15.9% | −2.5% | −16.6% | +3.6% |

The two sleeves' daily net returns have a correlation of +0.23. Each has a fixed weight of 0.5. The trend filter gives 79% of the portfolio's mean return and 53% of its risk; the VIX sleeve gives 28% of the return and 47% of its risk. These are the harness's contribution metrics. The two return shares sum to 107%; I did not find what takes the other 7%.

**Did the thesis hold? No.** It set two refutations, and both happened:

- The portfolio's net Sharpe ratio (+0.35) is lower than that of `commodity-etf-trend-filter` alone (+0.42).
- Its maximum drawdown (−29.5%) is not smaller than half of the trend filter's (−18.1%). It is only 6.7 points smaller than the trend filter's own drawdown.

Of the other expectations, the correlation held (+0.23, below +0.3) and the Sharpe ratio was in the range expected (+0.35, from +0.35 to +0.50). The volatility (8.1%) was above the range expected (5% to 7%), and `trading speed` failed, as the thesis said it might.

The mechanism held in part. In the stress years, the VIX sleeve did earn when the trend filter lost: 2008 (+11.5% against −2.8%), 2011 (+6.9% against −1.6%), 2018 (+4.9% against −2.3%) and 2023 (+5.2% against −7.6%). But the thesis was wrong that the VIX sleeve "adds little risk". It is in `GLD` only 11% of the time, but it holds all of its half in `GLD` then, at the times of highest volatility. So it gives 47% of the portfolio's risk for 28% of its return. It also lost in 2013 (−12.2%), when the trend filter lost too (−7.2%), and in 2006 (−13.5%), when the trend filter gained (+5.5%) and needed no hedge. The netting of `GLD` orders did not make costs small: they still take 49% of the gross Sharpe ratio, against 42% for the trend filter alone. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **A cheaper trend sleeve.** The trend filter is checked each day, so it pays 42% of its gross Sharpe ratio in costs. Faber's rule as he wrote it is checked each month (`commodity-etf-trend-filter` and its family). A portfolio with a monthly trend sleeve would act at the daily horizon of the VIX sleeve but trade much less.
- **An out-of-sample choice of sleeves.** These are the only two daily commodity strategies, but I knew their results on this same sample before I wrote the thesis.
- **The DB funds before 2007.** `DBA`, `DBB` and `DBE` start on 2007-01-05, so before that the trend filter holds only `GLD` and `SLV`, and the two sleeves overlap more.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`. Faber (2007) is #1185 and Baur and Lucey (2010) is #1079, both open.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.08% | +2.16% |
| Sharpe ratio, net | +0.068 | +0.077 |
| Maximum drawdown | -32.8% | -32.8% |
| Costs, of capital | 62.2% | 59.8% |
| Deflated Sharpe ratio | 0.624 | 0.641 |

The verdict does not change.
