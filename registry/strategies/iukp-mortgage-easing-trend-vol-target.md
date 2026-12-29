# UK property ETF on mortgage easing, trend, and 12% volatility

Draw `draw-1229051158`: a revise draw for a quarterly strategy in the real estate market. This unit is trial 2 in the family of [`iukp-uk-mortgage-rate-easing`](iukp-uk-mortgage-rate-easing.md) (`family: iukp-uk-mortgage-rate-easing`). We commit this thesis before any test.

## Claim

Trial 1 (`iukp-uk-mortgage-rate-easing`) held `IUKP.L` at each quarter start whenever UK two-year fixed mortgage rates (`IUMBV34`) were flat or falling year over year, and three-month Treasury bills otherwise. That rule was rejected (net Sharpe +0.11 against `IUKP.L`'s +0.12 from 2013 to 2026, maximum drawdown -46.9% against -52.2%). It failed because non-rate macro shocks such as the June 2016 Brexit vote and the March 2020 Covid sell-off hit while mortgage rates were flat or falling, leaving the rule fully exposed to a 23.5%-volatility sector fund.

This revision adds two guards to the same quarterly `IUMBV34` easing filter: a 12-month price trend check (`return(price, 252) > 0`) and volatility scaling down to 12% annualized volatility over the trailing 63 trading days, with uninvested capital in three-month Treasury bills. We claim that gating out negative-trend regimes and scaling down during high-volatility stress lifts net Sharpe ratio above buy-and-hold `IUKP.L` and cuts maximum drawdown well below both buy-and-hold `IUKP.L` and trial 1.

## Mechanism

Goodhart and Hofmann (2008) show that tighter monetary and credit conditions depress property returns over multi-quarter horizons. In the UK, where borrowers rely on short-term fixed mortgages, flat or falling two-year mortgage rates (`IUMBV34`) remove the direct refinancing headwind on property valuations. However, Pierzak (2025) shows that falling rates do not protect listed real estate during recessions or macro crises: his Quadrant III (falling yields combined with weak growth) produces the worst four-quarter REIT losses (-20.0% average).

Combining the mortgage-easing gate with a 12-month time-series trend filter (Moskowitz, Ooi, and Pedersen 2012) exits `IUKP.L` when macro or currency shocks push the ETF into a sustained downtrend despite easing mortgage rates. Scaling the position down to a 12% annualized volatility target using trailing 63-day realized volatility (Moreira and Muir 2017) further cuts exposure during clustered crisis volatility, shifting capital into three-month Treasury bills when variance is high and expected return per unit of variance is low. Because the check runs quarterly, turnover and IBKR London fund costs stay low.

The main counter-mechanism is whipsaw and under-exposure. Requiring both easing mortgage rates and a positive 12-month return can keep the rule in bills during early V-shaped rebounds or during healthy economic expansions when mortgage rates rise alongside strong property rents.

## Sources

- **Main source for the revision (most recent split date):** Alan Moreira and Tyler Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4), pp. 1611–1644 ([`volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md)). Their sample ends in 2015 (`sample_end: 2015`, `published: 2017`). We split the backtest at `sample_end: 2015` so 2016–2026 is out of sample relative to all three papers used here.
- **Trend source:** Tobias J. Moskowitz, Yao Hua Ooi, and Lasse Heje Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2), pp. 228–250 ([`time-series-momentum.md`](../../docs/literature/time-series-momentum.md)), sample 1965–2009 (`sample_end: 2009`, `published: 2012`).
- **Family anchor source:** Charles Goodhart and Boris Hofmann (2008), "House prices, money, credit, and the macroeconomy", *Oxford Review of Economic Policy* 24(1), pp. 180–205 (ECB Working Paper No. 888, April 2008; `sample_end: 2006-12-31`, `published: 2008-04-01`; literature issue `#4633`).
- **Supporting sources in this repo:**
  - Edward F. Pierzak (2025) ([`reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md)), documenting that weak growth during falling-rate regimes drives the worst REIT losses.
  - Martin Hoesli and Elias Oikarinen (2012) ([`reits-real-estate-or-stocks.md`](../../docs/literature/reits-real-estate-or-stocks.md)) and Gunjan Banati, Leonie van Hofwegen, Sarah Wander, and Snjezana Tremblay (2015) ([`reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md)), on listed property's multi-quarter real estate link and interest-rate sensitivity.
- **Related units:** `iukp-uk-mortgage-rate-easing` (trial 1 in this family, rejected) and `uk-reits-credit-squeeze-exit-vol-target` (a separate family on individual UK REITs `LAND.L` and `BLND.L` that uses an `or` gate rather than an `and` gate).

## Dependency graph

`registry/graphs/all.json` records 0 edges with `IUKP.L` as either source or target, and `docs/tickers/IUKP.L.md` does not exist yet. This thesis uses no dependency-graph edges.

## Rule

- **Horizon:** `quarterly`.
- **Family:** `iukp-uk-mortgage-rate-easing` (trial 2).
- **Universe:** `IUKP.L` (iShares UK Property UCITS ETF, London Stock Exchange, priced in GBX and converted to USD by the harness, dividends reinvested).
- **Benchmark:** `IUKP.L` bought and held over the same dates.
- **Signals:**
  1. Monthly Bank of England quoted UK two-year fixed 75% loan-to-value household mortgage rate (`bank-of-england-rates.IUMBV34`), read point-in-time by its `known` date.
  2. Trailing 252-trading-day total return of `IUKP.L` (`return(price, lookback)`).
- **Condition:** At each quarterly rebalance, enter `IUKP.L` only when both conditions hold:
  `series(bank-of-england-rates.IUMBV34) <= lag(series(bank-of-england-rates.IUMBV34), year) and return(price, lookback) > $zero`.
  Otherwise hold three-month Treasury bills (`DTB3`).
- **Sizing:** Long only, no leverage. When active, scale `IUKP.L` down to a target annualized volatility of `target_vol: 0.12` estimated over the trailing `vol_window: 63` trading days, placing the uninvested remainder in three-month Treasury bills.
- **Parameters:** `year: 12`, `lookback: 252`, `vol_window: 63`, `target_vol: 0.12`, `zero: 0`.

## Expected and refuting results

- **Expected:** Net Sharpe ratio after IBKR London fund costs and UK tax beats buy-and-hold `IUKP.L` and trial 1 (`+0.11`). Maximum drawdown drops materially below trial 1's `-46.9%` and buy-and-hold's `-52.2%`. Exposure-matched null test shows positive timing skill (`p <= 0.05`), excess after costs and tax passes, deflated Sharpe ratio reaches 0.95 or higher across the 2-trial family, StepM rejects zero alpha, and post-2015 out-of-sample Sharpe beats buy-and-hold `IUKP.L`.
- **Refuted if:** Net Sharpe ratio fails to beat buy-and-hold `IUKP.L` after costs and UK tax, or excess after costs and tax fails. The thesis also fails if the double gate leaves too little exposure to earn positive excess return, if DSR over 2 trials falls below 0.95, if StepM fails to reject zero alpha, or if performance after 2015 lags buy-and-hold `IUKP.L`.
