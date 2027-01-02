# Weekly six-month long-short time-series momentum across bond ETFs

Draw `draw-1215094825`: a revise draw for a weekly strategy in the bonds market, revising `bond-etf-risk-adj-momentum-tr` (family `bond-etf-risk-adj-momentum`). This unit is the fifth trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** Going long-short on six-month excess total return over bills with inverse-volatility sizing should let bond trend following beat buy and hold.
- **Rule:** Each week, go long or short AGG, IEF, HYG and TLT by six-month total return minus bills, inverse-volatility weighted at 1.0 gross.
- **Result:** Sharpe −0.29 against buy and hold's +0.21 from 2003 to 2026, with a drawdown of 28% against 26%; rejected.

## The claim

Each week, take a long or short position in each of `AGG`, `IEF`, `HYG` and `TLT` by the sign of its trailing six-month (126-bar) total return, with dividends reinvested, minus the approximate six-month three-month Treasury bill return (`DTB3` averaged over the same 126 observations, divided by 200). Weight the holdings on each side inversely by their trailing 126-bar daily return volatility, with total gross exposure fixed at 1.0 (unlevered). Going two-sided on excess total return over bills and sizing by inverse volatility should beat both `bond-etf-risk-adj-momentum-tr` and buy and hold of the four funds on net Sharpe ratio over bills after costs and UK tax.

## What failed before, and what this changes

All four earlier trials in the `bond-etf-risk-adj-momentum` family are `rejected` under decision rule version 11 (#2948), failing the deflated Sharpe ratio, StepM and `excess after costs and tax` checks:

- `bond-etf-risk-adj-momentum` (trial 1): 126-day ex-dividend close return over volatility, top 2, equal weights, `return > 0` gate. Net Sharpe +0.14 against buy and hold's +0.21, drawdown −11.7% against −25.7%, DSR 0.704.
- `bond-etf-risk-adj-momentum-tr` (trial 2, revised here): the same rule on total return (`dividends: reinvested`). Net Sharpe +0.20 against +0.21, return +2.9% a year against +3.0%, drawdown −14.2% against −25.7%, DSR 0.793.
- `bond-etf-tsmom-12m` (trial 3): every fund whose 252-day total return beats the 252-day mean bill rate, equal weights, long only. Net Sharpe +0.20 against +0.23, drawdown −16.5% against −25.7%, DSR 0.792.
- `bond-etf-risk-adj-rotation` (trial 4): trial 2's six-month risk-adjusted rank, top 2, equal weights, with the trend gate removed. Net Sharpe +0.20 against +0.21, drawdown −28.1% against −25.7%, DSR 0.801.

Trial 4 closed the long-only rotation hypothesis: dropping the gate recovered carry before 2008, but the relative rank added zero excess return and gave back the drawdown reduction. Trial 3 showed that a long-only 12-month excess-return filter still cannot beat buy and hold on Sharpe ratio, and enters and exits slower in crises than six-month momentum. Across all four trials, two structural choices from the time-series momentum literature were never tested:

1. **Long-only instead of two-sided (`side: sign`).** When inflation and policy tightening push yields up across the curve—most sharply in 2021–2023, when buy and hold lost 15.5% and `IEF`/`TLT` lost 25.9%—a long-only gate can only sit in bills, earning zero excess return over bills (`bond-etf-risk-adj-momentum-tr` returned +1.9% over 2021–2023). In Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017), time-series momentum shorts assets whose trailing excess return is negative, turning sustained bond bear markets into a direct source of excess return over bills.
2. **Equal weights and a zero threshold instead of inverse-volatility weights and excess return over bills.** `bond-etf-risk-adj-momentum-tr` divided return by volatility only in the cross-sectional rank, then sized winners equally—letting `TLT` (~15% volatility) dominate portfolio risk over `AGG` (~4% volatility) when both were held, while penalising `TLT` in the rank. It also gated on raw total return above zero, so when bills paid 4%–5% (2006–2007, 2023–2025), a fund lagging bills still looked positive. Moving volatility scaling from the rank into `weights: inverse_volatility` (over the same 126-bar window) balances risk across duration and credit without adding a new lookback parameter, and subtracting the six-month bill return aligns the signal's sign with excess return over bills.

## The mechanism

Central banks move policy rates in multi-quarter cycles, and institutional bond holders—insurers, pension funds, banks and benchmarked mandates—adjust duration and credit exposure slowly. As a result, trends in both rates (`TLT`, `IEF`, `AGG`) and credit spreads (`HYG`) persist over intermediate horizons (Moskowitz, Ooi and Pedersen 2012; Hurst, Ooi and Pedersen 2017). A six-month horizon keeps the faster reaction that helped `bond-etf-risk-adj-momentum-tr` limit losses in 2008–2009 and 2021–2023 relative to the 12-month lookback in `bond-etf-tsmom-12m`.

Going short a bond ETF whose trailing six-month total return is below bills earns `bills - r_fund` less the broker's borrow fee (20 bp a year in the IBKR model). Those who lose to the rule are fixed-income investors who hold long duration through a policy tightening cycle or hold high-yield credit through a default-cycle widening, and—on the long side—investors who stay in cash or short duration while yields fall persistently.

There is an explicit counter-hypothesis in the literature. Huang, Li, Wang and Zhou (2020) find on 1985–2015 futures data that the long leg of time-series momentum carried the return while the short leg was statistically indistinguishable from zero. In a 2003–2020 falling-rate era, shorting bond ETFs on temporary six-month pullbacks could lose coupon carry, borrow fees and whipsaw costs that wipe out the gains from 2021–2023. This trial puts that trade-off to a clean test.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Sample: 1965 to 2009; published: 2012. No exact day is given for either in the review, so the spec sets `sample_end: 2009` and `published: 2012`. The paper uses a 12-month lookback on futures scaled to 40% volatility; this revision keeps the six-month (126-bar) lookback of `bond-etf-risk-adj-momentum-tr` and uses unlevered inverse-volatility weights on bond ETFs.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29. Reviewed in `docs/literature/century-of-trend-following.md`. Uses long-short trend positions with inverse-volatility risk scaling across horizons including shorter-than-12-month trends.
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time Series Momentum: Is It There? *Journal of Financial Economics* 135(3), 774–794. Reviewed in `docs/literature/time-series-momentum-is-it-there.md`. Gives the null hypothesis that short legs in time-series momentum add no return.
- Carver, R. (2023). *Advanced Futures Trading Strategies*. Reviewed in `docs/literature/advanced-futures-trading-strategies.md`. Used for inverse-volatility position sizing and the trading-speed cost limit.
- Earlier family trials: `registry/strategies/bond-etf-risk-adj-momentum.md`, `registry/strategies/bond-etf-risk-adj-momentum-tr.md`, `registry/strategies/bond-etf-tsmom-12m.md` and `registry/strategies/bond-etf-risk-adj-rotation.md`. Because this revision was designed after reading their results, it is not blind to them, and the family's DSR counts all five trials.

## What the dependency graph says

None of `AGG`, `IEF`, `HYG` or `TLT` has a ticker research report in `docs/tickers/`. In `registry/graphs/suggested-edges.json` (the build as of 2020-01-01), three Granger edges target `HYG` (`fred/IR3TIB01GBM156N -> yahoo-finance/HYG` at lag 5 monthly, sign −1; `fred/IR3TIB01EZM156N -> yahoo-finance/HYG` at lag 4 monthly, sign −1; `yahoo-finance/VWEHX -> yahoo-finance/HYG` at lag 5 daily, sign +1), and none targets `AGG`, `IEF` or `TLT`. This thesis uses none of those edges and sets no `edges`: the rule reads only each fund's own total return and FRED's `DTB3`.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG` and `TLT`, daily bars from Yahoo Finance.
- Dataset: FRED's three-month Treasury bill rate (`DTB3`), in percent a year.
- Horizon: `weekly`.
- Parameters: `window: 126`, `two_hundred: 200`.
- Score: `difference(return(price(dividends: reinvested), window), ratio(mean(series(fred.DTB3), window), two_hundred))`. The second term approximates the six-month (0.5-year) bill return from the 126-observation mean of `DTB3`.
- Condition (`when`): none.
- Sizing: `weights: inverse_volatility`, `side: sign`, `window: window`, default `gross: 1.0` (unlevered). Funds with positive score are held long and funds with negative score are held short; each side's gross budget is proportional to its share of held tickers (`k_side / k_total`), and within each side weights are proportional to `1 / σ_126` (the 126-bar daily close return volatility).
- Benchmark: the harness's default (buy and hold of the four funds and `1/N`), matching all four earlier trials in the family.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills above `bond-etf-risk-adj-momentum-tr`'s +0.20 and above buy and hold's +0.21, passing the version-11 `excess after costs and tax` check; a positive net return in 2021–2023 well above `bond-etf-risk-adj-momentum-tr`'s +1.9% as short positions capture the bond bear market; a smaller maximum drawdown than buy and hold's −25.7%; trading costs inside Carver's one-third speed limit; and positive mean excess over buy and hold after the source's sample end (`2009-12-31`).

Refuted if the net Sharpe ratio over bills is at or below buy and hold's (failing `excess after costs and tax`), or not above `bond-etf-risk-adj-momentum-tr`'s +0.20; or if the deflated Sharpe ratio over the family's five trials stays below 0.95 (which keeps the verdict `rejected`); or if short-leg whipsaws in 2003–2020 outweigh the 2021–2023 short gains (confirming Huang et al. 2020 on bond ETFs); or if the edge fails after `2009-12-31`.

## The result

The test: `uv run python scripts/backtest.py bond-etf-tsmom-6m-sign --family`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG` and `TLT` from 2003-02-04 to 2026-12-14 (6,004 periods), with a weekly rebalance. Idle cash and short-sale proceeds earn FRED's three-month bill rate (`DTB3`). IBKR costs and the 20 bp a year default short-borrow fee apply; returns are before UK tax because the harness's tax model does not cover short positions. The benchmark is buy and hold of the four funds (holding `IEF` and `TLT` from 2003-02-03 and buying `AGG` and `HYG` at their listings, #1184, #1422), with weekly-reset buy and hold (+104.3% total) as the hardest benchmark (#1903). Sharpe ratios are over the bills (#1562, #2948). The `--family` run updated all four earlier family records to count five trials; every earlier member remains `rejected`.

**Verdict label: rejected.** It failed three gating checks and the shared-pool screen:

- **Deflated Sharpe ratio:** DSR 0.011 against 0.95, over 5 trials.
- **StepM:** at a family-wise error of 10%, it does not reject zero alpha.
- **Excess after costs and tax:** Sharpe ratio over bills beats buy and hold's by −0.027917 a period (#2948); mean excess is −0.000109 a period.
- **Pool candidate:** does not qualify (6,004 in-market periods, null p = 1.000 vs 0.05, in-market return −0.005%, in-market PSR 0.123 vs 0.95).

It passed look-ahead oracle and position (100.1% mean gross exposure, 100% time in market). It also triggered warnings on trading speed (costs took 65% of the Sharpe ratio before costs, above Carver's one-third limit), competitor (−0.000083 a period against `AGG`), tax (before tax on short positions), borrow fee (flat 0.20% a year default) and `after the source`.

| Metric | This unit, net (before tax) | `-tr`, net | `-rotation`, net | Buy and hold | `1/N` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Total | +7.8% | +95.6% | +103.6% | +104.3% | — |
| A year | +0.3% | +2.9% | +3.0% | +3.0% | +2.8% |
| Volatility | 5.6% | 6.0% | 6.9% | 6.8% | — |
| Sharpe ratio, over bills | −0.24 | +0.20 | +0.21 | +0.21 | +0.17 |
| Max drawdown | −25.9% | −14.2% | −28.1% | −25.7% | −26.3% |
| Time in market | 100.0% | 89.0% | 100.0% | — | — |
| DSR, over 5 trials | 0.011 | 0.458 | 0.467 | — | — |

The figures for `-tr` and `-rotation` come from their five-trial family reruns in this PR. The other two members (`bond-etf-risk-adj-momentum` at Sharpe +0.14, DSR 0.351; `bond-etf-tsmom-12m` at Sharpe +0.20, DSR 0.456) also stayed `rejected`.

Compounded net return by subperiod (from each record's `series`):

| Period | This unit | `-tr` | `-rotation` | Buy and hold |
| --- | ---: | ---: | ---: | ---: |
| 2003–2007 | −17.1% | +7.6% | +21.0% | +21.5% |
| 2008–2009 | −4.1% | +22.4% | +24.6% | +7.4% |
| 2010–2020 | +10.9% | +37.2% | +53.2% | +78.1% |
| 2021–2023 | +18.4% | +1.9% | −18.4% | −15.5% |
| 2024–2026 | +3.4% | +6.3% | +8.0% | +4.0% |

**After the source.** After the sample end of Moskowitz, Ooi and Pedersen (2012) (`2009-12-31`, 4,263 periods), the strategy's raw Sharpe ratio is +0.38 against buy and hold's +0.43, with a mean excess of −0.004% a period—so it fails the `after the source` check. Before `2009-12-31` (1,741 periods), the raw Sharpe ratio was −0.49 against buy and hold's +0.57 (mean excess −0.029% a period).

**The thesis is decisively refuted.** Every refutation condition was met: net Sharpe over bills (−0.24) fell far below both buy and hold (+0.21) and `bond-etf-risk-adj-momentum-tr` (+0.20), DSR fell to 0.011, and the rule trailed buy and hold after 2009. The subperiod table explains why with unusual clarity. The short leg worked exactly as intended in the 2021–2023 rate shock (+18.4% net against −15.5% for buy and hold and +1.9% for `-tr`). Everywhere else—especially 2003–2007 (−17.1% vs +21.5%), 2008–2009 (−4.1% vs +7.4%, where shorting credit and Treasuries got caught in the violent 2009 reversal) and 2010–2020 (+10.9% vs +78.1%)—shorting bond ETFs on six-month dips suffered severe whipsaws while paying away coupon carry, borrow fees and weekly turnover costs. Even before UK tax, those 18 years of short-leg losses erased the 2021–2023 windfall and drove the full-sample return to +0.3% a year, below bills.

This confirms the warning in Huang, Li, Wang and Zhou (2020) on bond ETFs: the short leg of simple time-series momentum destroys risk-adjusted return over the full cycle. Across all five trials in the `bond-etf-risk-adj-momentum` family—close vs total return, six-month vs 12-month lookbacks, gated vs always-invested, equal vs inverse-volatility sizing, and long-only vs long-short—no variant beats buy and hold on Sharpe ratio over bills. Long-only gating cuts drawdowns in exchange for carry; removing the gate loses the drawdown cut; adding shorts turns mild pullbacks into losses that outweigh even the historic 2022 bond bear market.

## What it did without

- **Realised ETF borrow fees.** Shorts pay the IBKR default of 20 bp a year (`wanted: historical-etf-borrow-rates`). In 2008–2009 and 2020, `HYG` borrow fees rose well above 20 bp, so actual net returns on short credit legs would be worse still.
- **UK tax on short positions.** The harness's tax module does not model short positions, so the reported figures are before tax while buy and hold is after tax; that flatters this unit and still leaves it far behind.
- **Treasury futures excess returns.** Comparing `AGG`/`IEF`/`HYG`/`TLT` six-month total returns against `mean(DTB3, 126) / 200` approximates the six-month bill return and pays ETF borrow fees; futures (`wanted: us-treasury-futures-excess-returns`) trade excess returns directly without borrow fees.
- **Total-return volatility in `inverse_volatility`.** The interpreter's `inverse_volatility` weights compute 126-bar daily return volatility from ex-dividend closes (`price`) rather than `price(dividends: reinvested)`.
- **A full four-fund history before 2007 (#1184).** `AGG` lists in September 2003 and `HYG` in April 2007, so the first years trade two or three Treasury/aggregate funds.

## Literature issues opened

None. Every source cited (Moskowitz, Ooi and Pedersen 2012; Hurst, Ooi and Pedersen 2017; Huang, Li, Wang and Zhou 2020; Carver 2023) already has a review in `docs/literature/`.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +0.27% to +0.03%, and the daily Sharpe ratio over bills went from -0.246 to -0.289. The figures above, other than those in the summary, are from earlier runs.
