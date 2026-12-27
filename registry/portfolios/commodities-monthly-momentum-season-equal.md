# Commodity sector momentum and commodity seasonality, equal weights, monthly

Draw `draw-1204135916`: an explore draw for a monthly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## In brief

- **Claim:** Commodity sector momentum and commodity seasonality rank on different information, so an equal-weight mix beats each alone.
- **Rule:** Hold `commodities-etf-momentum` and `commodity-futures-same-season` at half of the capital each, rebalanced each month; idle cash earns bills.
- **Result:** Sharpe -0.07 against buy and hold's +0.29 from 2000 to 2026, with a drawdown of 54% against 54%; rejected.

## The claim

An equal-weight portfolio of two monthly commodity strategies that rank on different information has a higher net Sharpe ratio than each strategy alone, and a smaller maximum drawdown than each strategy alone:

- `commodities-etf-momentum`: cross-sectional sector momentum on `GLD`, `SLV`, `DBA`, `DBB` and `DBE`. Each month it holds long up to the two ETFs with the highest 252-day return, if that return is above zero, weighted inversely by 63-day volatility and capped at 50% each. Unfilled slots earn bills.
- `commodity-futures-same-season`: cross-sectional return seasonality on eight CME commodity futures (`CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`). Each month it holds long the two with the highest return over the next three calendar months in the past five years, and short the two lowest.

Each strategy has half of the capital at all times (`weighting: equal`).

## The mechanism

- **The two sleeves rank on different information.** Momentum ranks on the last year's return. Seasonality ranks on returns in the same season of earlier years, and skips the last year. Keloharju, Linnainmaa and Nyberg report that return seasonalities are distinct from momentum and from the other known factors. So the two sleeves' returns should have a correlation near zero.
- **The two sleeves have different market exposure.** The momentum sleeve is long-only, so it loses when all commodities fall together, as in 2008, 2014 and 2015. The seasonal sleeve is long-short in equal shares, so a fall of all commodities together cancels in it. So the seasonal sleeve should not lose in the same months as the momentum sleeve.
- **Fixed weights read no variance.** Both sleeves have a volatility of approximately 15% to 17%, so equal weights give approximately equal risk. Fixed halves also avoid an estimated covariance, which on two sleeves adds error and no information (DeMiguel, Garlappi and Uppal 2009).

Who loses: holders of a long-only commodity book through a broad commodity fall, and traders who buy or sell commodity futures on a fixed calendar each year (hedgers and index rolls), whose flows the seasonal sleeve trades against.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It does not give a rule for these sleeves, so the spec has no `source` and the backtest has no split at a source's date.
- Bakshi, G., Gao, X. and Rossi, A. G. (2019). Understanding the sources of risk underlying the cross section of commodity returns. The source of the momentum sleeve, in `registry/strategies/commodities-etf-momentum.md` (#1161).
- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2016). Return seasonalities. The source of the seasonal sleeve, in `registry/strategies/commodity-futures-same-season.md` (#1651).

**A selection to declare.** The draw suggested `commodities-etf-momentum`. I chose the second sleeve from the six monthly commodity strategies in the registry that no portfolio holds. The other four (`commodities-breakeven-trend`, `commodities-breakeven-trend-confirmed`, `time-series-momentum-long-commodities` and `commodity-futures-same-month`) are long-only trend or inflation rules on the same five ETFs, or the costlier first member of the seasonal family. I chose the seasonal sleeve because it is the only one that ranks on different information and is market-neutral. I know both sleeves' results on the same 2005–2026 sample: momentum is `rejected` (net Sharpe +0.29, drawdown −53.6%), and seasonality is `rejected` (net Sharpe −0.10, return −0.8% a year, drawdown −62.6%, and costs take 258% of its Sharpe ratio before costs). So this test is not out of sample.

## The exact rule

- Holdings: `commodities-etf-momentum` (`GLD`, `SLV`, `DBA`, `DBB`, `DBE`) and `commodity-futures-same-season` (`CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `monthly`, the horizon of the two holdings.
- Costs and tax: each sleeve's own venue costs, UK tax regime, `DTB3` risk-free rate.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a correlation of the two sleeves' daily net returns between −0.2 and +0.2; annual volatility between 9% and 13%; a maximum drawdown between −25% and −40%. The seasonal sleeve loses money after costs, so the portfolio's mean return is approximately half of the momentum sleeve's excess over bills less half of the seasonal sleeve's loss against bills. I expect a net Sharpe ratio over cash between −0.05 and +0.20, so I expect the verdict `rejected`. The claim is about diversification, so it can hold on drawdown and fail on Sharpe.

Refuted if the portfolio's net Sharpe ratio is not higher than that of `commodities-etf-momentum` alone in the same run, or if its maximum drawdown is not smaller than that of each sleeve alone, or if the two sleeves' daily net returns have a correlation above +0.3.

## The result

The test: `open-familyoffice evaluate-portfolio commodities-monthly-momentum-season-equal`, which runs `portfolios.evaluate_portfolio` on Yahoo Finance daily bars of `GLD`, `SLV`, `DBA`, `DBB` and `DBE`, and of Yahoo's continuous front-month series of `CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS` and `LE`, with FRED `DTB3`, from 2000-07-18 to 2026-12-04 (6,650 weekday periods, 26.4 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers costs and the quoted spreads. The run is before tax, because the seasonal sleeve holds shorts, which the UK tax rules here don't cover. The momentum sleeve first trades on 2005-12-02 and the seasonal sleeve on 2005-10-04, so the two are in bills before that. The harness's benchmark is buy-and-hold of the thirteen tickers.

**Verdict label: rejected.** The look-ahead oracle and position (68.3% mean gross exposure) passed. The **deflated Sharpe ratio** failed (**DSR 0.744** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000041** a period. **Tax** failed, because the seasonal sleeve holds shorts. Warnings: `trading speed` failed, because costs take **52%** of the Sharpe ratio before costs; `futures roll` (#464), because the eight futures are unadjusted; the default borrow fee (#554); a lower tail exponent of 2.46 ± 0.13 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

| Net, 2000-07-18 to 2026-12-04 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-monthly-momentum-season-equal`** | **+103.7%** | **+2.7%** | **10.4%** | **+0.31** | **+0.13** | **−44.1%** |
| `commodities-etf-momentum` alone | +242.7% | +4.8% | 15.4% | +0.38 | +0.26 | −53.5% |
| `commodity-futures-same-season` alone | −3.8% | −0.1% | 13.5% | +0.06 | −0.09 | −62.5% |
| Buy-and-hold of the thirteen tickers | −0.2% | −0.0% | 27.0% | +0.13 | +0.06 | −73.8% |
| Cash (`DTB3`) | +65.4% | +1.9% | — | — | — | 0.0% |

From 2005-12-02, when both sleeves trade, the order is the same: the portfolio has a Sharpe ratio over cash of +0.13, the momentum sleeve +0.29 and the seasonal sleeve −0.12. I computed the rows from the portfolio's evaluation record: its daily net returns, each holding's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252.

By calendar year, from the first year in which a sleeve trades:

| Year | Portfolio | Momentum alone | Seasonality alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2005 | +6.3% | +4.4% | +8.2% | +5.0% | +3.2% |
| 2006 | −3.3% | +13.7% | −19.0% | +57.6% | +4.9% |
| 2007 | +20.7% | +14.0% | +26.6% | +38.8% | +4.6% |
| 2008 | +8.0% | −19.8% | +37.5% | −26.6% | +1.5% |
| 2009 | +23.3% | +19.2% | +26.8% | −9.9% | +0.2% |
| 2010 | +13.4% | +20.1% | +6.4% | +43.5% | +0.1% |
| 2011 | −6.5% | −9.3% | −4.8% | −11.6% | +0.1% |
| 2012 | −2.8% | −5.8% | +0.9% | +8.8% | +0.1% |
| 2013 | +1.9% | +2.5% | +1.1% | −33.5% | +0.1% |
| 2014 | −10.7% | −13.1% | −8.8% | −7.3% | +0.0% |
| 2015 | −8.6% | −10.7% | −6.9% | −17.5% | +0.1% |
| 2016 | −6.8% | −7.9% | −6.2% | −10.7% | +0.3% |
| 2017 | +1.1% | +13.4% | −10.0% | −1.2% | +0.9% |
| 2018 | +3.3% | −12.4% | +20.9% | +8.7% | +2.0% |
| 2019 | +6.9% | +10.0% | +3.0% | +3.9% | +2.1% |
| 2020 | −4.3% | +21.2% | −26.7% | +16.5% | +0.4% |
| 2021 | +4.2% | +13.2% | −4.3% | +16.8% | +0.0% |
| 2022 | +13.5% | +12.6% | +13.8% | +2.8% | +2.0% |
| 2023 | −7.4% | −5.8% | −9.4% | −28.6% | +5.2% |
| 2024 | +13.6% | +17.9% | +8.5% | −10.3% | +5.2% |
| 2025 | +35.5% | +78.4% | +1.5% | −8.0% | +4.2% |
| 2026 (to 4 December) | −22.7% | −5.0% | −39.0% | +7.4% | +3.6% |

The two sleeves' daily net returns have a correlation of +0.04. Each has a fixed weight of 0.5. The momentum sleeve gives 90% of the portfolio's mean return and 57% of its risk; the seasonal sleeve gives 12% of the return and 43% of its risk. These are the harness's contribution metrics.

**Did the thesis hold? No.** It set three refutations, and one happened:

- The portfolio's net Sharpe ratio over cash (+0.13) is lower than that of `commodities-etf-momentum` alone (+0.26). This refutes the claim.
- Its maximum drawdown (−44.1%) is smaller than that of each sleeve alone (−53.5% and −62.5%). This part held.
- The sleeves' correlation (+0.04) is below +0.3. This part held.

Of the other expectations, the volatility (10.4%), the Sharpe ratio over cash (+0.13) and the correlation were in the ranges expected, and the verdict was `rejected`, as expected. The drawdown (−44.1%) was deeper than the range expected (−25% to −40%).

The mechanism held in part. The sleeves are nearly uncorrelated, and in 2008, the year of the broad commodity fall that the thesis named, the seasonal sleeve gained +37.5% when momentum lost −19.8%; in 2018 it gained +20.9% against −12.4%. But in the slow fall of 2014 to 2016 the long-short sleeve lost each year too (−8.8%, −6.9%, −6.2%), so it did not cancel that fall. Diversification can't turn a sleeve that loses against bills into one that adds return: the seasonal sleeve's Sharpe ratio over cash is −0.09, so half of the capital in it halves the portfolio's excess return and cuts its risk by less. Its drawdown runs from August 2011 to November 2026, and in 2026 it lost −39.0%, which gave the portfolio its own worst year. Costs take 52% of the portfolio's Sharpe ratio before costs, most of them from the seasonal sleeve, whose costs alone took 258% of its own. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **Back-adjusted futures.** The seasonal sleeve reads Yahoo's unadjusted front-month series, so a roll gap that falls in the same month each year can look like a seasonal return (#464). The `norgate-futures` dataset, already wanted by `commodity-futures-same-season`, would remove this.
- **An out-of-sample choice of sleeves.** I knew both sleeves' results on this sample before I wrote the thesis.
- **A shorter common sample.** The DB funds start in 2007 and the seasonal sleeve needs five years of history, so the two sleeves trade together only from late 2005, and the momentum sleeve holds only `GLD` and `SLV` until 2007.
- **Tax on the shorts.** The UK tax rules here don't cover short positions, so the run is before tax.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`. Bakshi, Gao and Rossi (2019) is #1161 and Keloharju, Linnainmaa and Nyberg (2016) is #1651, both open.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.57% | +0.59% |
| Sharpe ratio, net | -0.075 | -0.073 |
| Maximum drawdown | -54.0% | -54.0% |
| Costs, of capital | 134.3% | 133.7% |
| Deflated Sharpe ratio | 0.350 | 0.354 |

The verdict does not change.
