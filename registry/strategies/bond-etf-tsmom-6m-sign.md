# Weekly six-month long-short time-series momentum across bond ETFs

Draw `draw-1215094825`: a revise draw for a weekly strategy in the bonds market, revising `bond-etf-risk-adj-momentum-tr` (family `bond-etf-risk-adj-momentum`). This unit is the fifth trial in that family. This thesis is committed before any test.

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
