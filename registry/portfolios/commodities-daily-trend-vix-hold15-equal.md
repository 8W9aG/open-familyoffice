# Commodity trend filter and gold held 15 days after VIX spikes, equal weights

Draw `draw-1209004841`: a revise draw for `commodities-daily-tsmom-vix-equal`, a daily-horizon draw in the commodities market. This thesis was committed before any test.

`commodities-daily-tsmom-vix-equal` was rejected, with a Sharpe ratio over cash of +0.06. It is itself a revision of `commodities-daily-trend-vix-equal` (+0.12, rejected). Two things failed in it:

- **Its monthly sleeve did not trade monthly.** A portfolio acts at the finest horizon of its sleeves and asks each sleeve for its targets each time (#2068, open). So the monthly trend rule was rebalanced each day, and costs took 51% of the Sharpe ratio before costs.
- **Its VIX sleeve earned less than bills.** `gold-vix-safe-haven` trades each time the VIX z-score crosses 1. Alone, it has a Sharpe ratio over cash of −0.03, and costs take 58% of its Sharpe ratio before costs. Neither portfolio changed it.

This revision answers both. Each of its sleeves has a daily horizon of its own, so #2068 can't change how it trades. And its VIX sleeve is `gold-vix-safe-haven-hold15`, which holds gold for 15 days after a spike and trades much less.

## In brief

- **Claim:** A gold sleeve that holds for 15 days after a VIX spike costs less than one that trades each crossing, so the trend and gold mix earns more over cash.
- **Rule:** Hold `commodity-etf-trend-filter` and `gold-vix-safe-haven-hold15` at half of the capital each, with daily rebalancing; idle cash earns bills.
- **Result:** Sharpe +0.15 against buy and hold's +0.29 from 2004 to 2026, with a drawdown of 36% against 56%; rejected.

## The claim

An equal-weight portfolio of `commodity-etf-trend-filter` and `gold-vix-safe-haven-hold15` has a higher net Sharpe ratio over cash than both earlier portfolios of this family, because its VIX sleeve pays much less in costs and holds gold through the whole safe-haven window.

## The mechanism

- **The hedge trades less.** The first VIX rule sells gold when the z-score falls below 1, and buys again when it rises. The 15-day hold keeps the position through those crossings. In the sleeves' own records, turnover is 1.8% of the book a day against 5.1%, and costs take 17% of the Sharpe ratio before costs against 58%.
- **The hedge lasts as long as the effect.** Baur and Lucey (2010) find that gold is a safe haven for about 15 trading days after equity stress. The first rule often leaves before that.
- **The trend filter needs the hedge in sharp reversals.** Faber's filter waits for a price to cross its 210-day mean, so it loses in a sudden fall. In `commodities-daily-trend-vix-equal`, the VIX sleeve earned in 2008, 2011, 2018 and 2023, when the trend filter lost.
- **Fixed weights read no variance.** The VIX sleeve is in bills about two thirds of the time, so a windowed weighting could give it weight 0 or nearly all of the capital. Equal fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: investors who sell gold too early after a stress, and those who hold commodities through long declines. The lower costs take no edge from anyone: the portfolio only pays less to market makers.

**What works against it.** The 15-day hold is in `GLD` 34% of the time, against 11% for the first rule. The trend filter also holds `GLD` while gold's trend is up. So the two sleeves overlap more, and should diversify each other less.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). The reason for the fixed weights. It gives no rule for these sleeves, and a portfolio's spec has no `source`, so the backtest has no split at a source's date.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the VIX sleeve, in `registry/strategies/gold-vix-safe-haven-hold15.md` (#1079).
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The source of the trend sleeve, in `registry/strategies/commodity-etf-trend-filter.md` (#1185).
- The records of `commodities-daily-trend-vix-equal` and `commodities-daily-tsmom-vix-equal`, and their write-ups.

**A selection to declare.** I chose both sleeves with their results known on this same sample. In their own records to 2026-12-03, `commodity-etf-trend-filter` has a Sharpe ratio over cash of +0.25 and `gold-vix-safe-haven-hold15` of +0.12. Before I chose, I read the records of the seven daily strategies in the registry that hold only commodities. These two have the highest Sharpe ratios of the seven. So this test is not out of sample. It is also the third portfolio of its line, and the harness judges each portfolio as one trial, so its DSR is too generous.

## The exact rule

- Holdings: `commodity-etf-trend-filter` (each day, long each of `DBA`, `DBB`, `DBE`, `GLD` and `SLV` whose close passes Faber's 210-day filter, the rest in bills) and `gold-vix-safe-haven-hold15` (each day, long `GLD` when the z-score of FRED `VIXCLS` over 252 days was above 1 on at least one of its last 15 values, otherwise bills), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: daily, the horizon of both holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two sleeves on `GLD` net out before costs.
- Benchmarks: the harness's benchmarks of the five tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over cash between +0.15 and +0.25; costs below a third of the Sharpe ratio before costs, so `trading speed` passes; annual volatility between 8% and 11%; a correlation of the two sleeves between +0.3 and +0.6; and a maximum drawdown between −25% and −40%. The verdict will be `rejected`: the portfolio holds much less gold than its benchmark in a sample where gold rose strongly, so the mean excess over the benchmark should be below 0.

Refuted if the net Sharpe ratio over cash is not above +0.12, the better of the two earlier portfolios, or if costs take a third or more of the Sharpe ratio before costs. If it is above +0.12 but not above the trend filter alone on the same days, the cheaper hedge helps the portfolio, but the hedge is still not worth its half of the capital.

## The result

The test: `scripts/backtest_portfolios.py --only commodities-daily-trend-vix-hold15-equal`, which runs `portfolios.evaluate_portfolio` on Yahoo Finance daily bars of `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, with FRED `VIXCLS` and `DTB3`, from 2004-11-19 to 2026-12-08 (5,547 daily periods, 22.0 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock costs and the quoted spreads, and the returns are before UK tax. The verdict read buy and hold of the five tickers as its benchmark, which is `GLD` alone until the other four start trading. I ran the spec once and changed nothing after the run.

**Verdict label: rejected.** The look-ahead oracle and position (40.9% mean gross exposure) passed. The **deflated Sharpe ratio** failed (**DSR 0.825** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000300** a period. `trading speed` passed: costs take **30%** of the Sharpe ratio before costs, within the limit of a third. One warning failed: the lower tail exponent is 2.01 ± 0.12 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

| Net, 2004-11-19 to 2026-12-08 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-daily-trend-vix-hold15-equal`** | **+105.3%** | **+3.3%** | **9.4%** | **+0.40** | **+0.20** | **−34.2%** |
| `commodities-daily-trend-vix-equal` (to 2026-12-04) | +72.5% | +2.5% | 8.1% | +0.35 | +0.12 | −29.5% |
| `commodities-daily-tsmom-vix-equal` (to 2026-12-04) | +55.1% | +2.0% | 8.5% | +0.28 | +0.06 | −30.1% |
| `commodity-etf-trend-filter` alone | +132.3% | +3.9% | 10.6% | +0.41 | +0.24 | −36.2% |
| `gold-vix-safe-haven-hold15` alone | +77.5% | +2.6% | 12.5% | +0.27 | +0.12 | −37.1% |
| Buy and hold of the five tickers | +676.4% | +9.7% | 18.4% | +0.60 | +0.50 | −45.6% |
| Cash (`DTB3`) | +49.6% | +1.8% | 0.2% | — | — | 0.0% |

I computed the rows from the portfolios' records: the daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252.

By calendar year:

| Year | Portfolio | Trend filter alone | 15-day VIX sleeve alone | Buy and hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2005 | +5.1% | +5.2% | +5.0% | +17.8% | +3.2% |
| 2006 | −2.1% | +5.5% | −9.3% | +22.5% | +4.9% |
| 2007 | +19.6% | +9.7% | +30.6% | +30.5% | +4.6% |
| 2008 | +4.9% | −2.8% | +12.0% | +4.9% | +1.5% |
| 2009 | +3.9% | +8.5% | −0.9% | +24.0% | +0.2% |
| 2010 | +4.7% | +14.2% | −4.1% | +29.3% | +0.1% |
| 2011 | +0.7% | −1.6% | +2.5% | +9.6% | +0.1% |
| 2012 | −3.7% | −7.3% | +0.1% | +6.6% | +0.1% |
| 2013 | −10.4% | −7.2% | −13.6% | −28.3% | +0.1% |
| 2014 | −6.0% | −7.5% | −4.6% | −2.2% | +0.0% |
| 2015 | −4.3% | −2.6% | −5.9% | −10.7% | +0.1% |
| 2016 | +5.9% | +4.1% | +7.7% | +8.0% | +0.3% |
| 2017 | +0.3% | +0.2% | +0.6% | +12.8% | +0.9% |
| 2018 | −0.4% | −2.3% | +1.7% | −1.9% | +2.0% |
| 2019 | +4.3% | +2.0% | +6.7% | +17.9% | +2.1% |
| 2020 | +13.5% | +14.7% | +12.0% | +24.8% | +0.4% |
| 2021 | +7.6% | +14.9% | +0.9% | −4.1% | +0.0% |
| 2022 | +2.6% | +1.7% | +3.6% | −0.8% | +2.0% |
| 2023 | −1.4% | −7.6% | +5.2% | +12.7% | +5.2% |
| 2024 | +13.2% | +13.4% | +13.5% | +26.7% | +5.2% |
| 2025 | +26.0% | +23.6% | +28.3% | +63.7% | +4.2% |
| 2026 (to 8 December) | −3.8% | +14.9% | −20.3% | −13.0% | +3.6% |

**Did the thesis hold? Its claim did, but the gain is not distinguishable from noise.** Neither refutation happened:

- The Sharpe ratio over cash is +0.20, above the +0.12 and +0.06 of the two earlier portfolios.
- Costs take 30% of the Sharpe ratio before costs, against 46% and 51% in their current records. Turnover is 2.5% of the book a day, against 4.1% and 4.3%.

Each other expectation was met too: the volatility (9.4%), the sleeves' correlation (+0.32), the drawdown (−34.2%) and the verdict.

Three things limit what that shows:

- **The gain may be chance.** The gain over `commodities-daily-trend-vix-equal` on the same days is +0.08. A paired bootstrap with blocks of 21 days and 1,000 draws gives it a standard error of 0.08 and a 90% interval from −0.07 to +0.21. Much of it is one year: the 15-day sleeve earned +30.6% in 2007. Without 2007, the two Sharpe ratios over cash are +0.14 and +0.10.
- **The hedge is still not worth its half.** The trend filter alone has +0.24 on the same days, more than the portfolio's +0.20. That is the weaker outcome that the thesis named. The bootstrap interval of this difference is wide too, from −0.27 to +0.19. The VIX sleeve gives 56% of the portfolio's risk and 46% of its return.
- **The return over cash is recent.** To the end of 2015 the portfolio's Sharpe ratio over cash is +0.00, and from 2016 it is +0.44. Gold's rise in 2024 and 2025 is in the second span. I chose this split after the run, so it describes the result and tests nothing.

The hedge still earned when the trend filter lost, in 2008 (+12.0% against −2.8%), 2011 (+2.5% against −1.6%), 2018 (+1.7% against −2.3%) and 2023 (+5.2% against −7.6%). But the longer hold also keeps gold through its own falls. In 2026 the sleeve lost 20.3% while the trend filter gained 14.9%. In 2013 both lost.

## What it did without

- **The monthly trend sleeve.** This revision avoids #2068 and does not fix it. The thesis of `commodities-daily-tsmom-vix-equal`, a trend sleeve that trades monthly beside a daily hedge, is still untested.
- **An out-of-sample choice of sleeves.** I chose both sleeves from seven, knowing their results on this sample. The DSR counts one trial, not the three portfolios of this line or the seven sleeves, so it is too generous. It fails even so.
- **The DB funds before 2007.** `DBA`, `DBB` and `DBE` start on 2007-01-05, so before that the trend filter holds only `GLD` and `SLV`.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`. Baur and Lucey (2010) is #1079 and Faber (2007) is #1185.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.81% | +2.88% |
| Sharpe ratio, net | +0.145 | +0.153 |
| Maximum drawdown | -35.7% | -35.7% |
| Costs, of capital | 48.9% | 46.0% |
| Deflated Sharpe ratio | 0.752 | 0.764 |

The verdict does not change.
