# Weekly six-month long-only time-series momentum across bond ETFs, inverse-volatility weights

Draw `draw-1217232040`: a revise draw for a weekly strategy in the bonds market, revising `bond-etf-tsmom-6m-sign` (family `bond-etf-risk-adj-momentum`). This unit is the sixth trial in that family. This thesis is committed before any test.

## The claim

Each week, hold long each of `AGG`, `IEF`, `HYG` and `TLT` whose trailing six-month (126-bar) total return, with dividends reinvested, is above the approximate six-month bill return (`DTB3` averaged over the same 126 observations, divided by 200). Weight the held funds inversely by their trailing 126-bar daily return volatility, at 1.0 gross exposure. When no fund qualifies, hold bills. Keeping the signal and the sizing of `bond-etf-tsmom-6m-sign` but dropping its short leg should beat buy and hold of the four funds on net Sharpe ratio over bills after costs and UK tax.

## What failed before, and what this changes

`bond-etf-tsmom-6m-sign` (trial 5) went long or short each fund by the sign of the same score. It was `rejected`, with a net Sharpe ratio over bills of −0.24 against buy and hold's +0.21, and a DSR of 0.011. Its subperiod table split the result in two. The short leg earned +18.4% in 2021–2023, when buy and hold lost 15.5%. But in every other period the short leg lost: −17.1% against +21.5% in 2003–2007, and +10.9% against +78.1% in 2010–2020. The write-up read this as the warning of Huang, Li, Wang and Zhou (2020): in time-series momentum the long leg carries the return, and the short leg adds nothing.

The four trials before it were long only, but each kept a choice that this unit changes:

- `bond-etf-risk-adj-momentum` and `-tr` (trials 1 and 2) ranked the funds by return over volatility, held the top two in equal shares, and gated on return above zero, not above bills.
- `bond-etf-tsmom-12m` (trial 3) held every fund above bills, but on a 12-month lookback and in equal shares, so `TLT` (about 14% volatility) carried most of the risk whenever it was held with `AGG` (about 4%).
- `bond-etf-risk-adj-rotation` (trial 4) had no gate.

So no trial has yet tested the long leg of trial 5 alone: the six-month excess-return gate with inverse-volatility weights. This unit removes the short leg and changes nothing else. It is the direct test of Huang et al.'s claim on this family: if the short leg was the only fault, the long leg alone should beat trial 5 by a wide margin and should beat buy and hold.

## The mechanism

Central banks move policy rates in multi-quarter cycles, and institutional bond holders adjust duration and credit exposure slowly, so trends in rates and credit spreads persist over months (Moskowitz, Ooi and Pedersen 2012; Hurst, Ooi and Pedersen 2017). Holding a fund only while its six-month excess return is positive keeps its coupon carry in trends, and moves the book to bills in sustained sell-offs, such as credit in 2008 and duration in 2022. Inverse-volatility weights keep `TLT` from carrying most of the book's risk, so each held fund adds a similar share of risk (Carver 2023).

Those who lose to it are holders who keep long duration through a tightening cycle, or high-yield credit through a default cycle. The cost is the carry given up in bills when a fund's trend is negative but its next months are not, and the trades at each switch.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. The review gives the sample as 1965 to 2009 and publication in 2012, with no exact day for either, so the spec sets `sample_end: 2009` and `published: 2012`, as the family's earlier trials do.
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time Series Momentum: Is It There? *Journal of Financial Economics* 135(3), 774–794. Reviewed in `docs/literature/time-series-momentum-is-it-there.md`. The source of the claim that the long leg carries the return.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. Reviewed in `docs/literature/century-of-trend-following.md`.
- Carver, R. (2023). *Advanced Futures Trading Strategies*. Reviewed in `docs/literature/advanced-futures-trading-strategies.md`. Used for inverse-volatility sizing and the trading-speed limit.
- The earlier family trials, `registry/strategies/bond-etf-risk-adj-momentum*.md`, `bond-etf-tsmom-12m.md`, `bond-etf-risk-adj-rotation.md` and `bond-etf-tsmom-6m-sign.md`. This revision was designed after reading their results, so the family's DSR counts all six trials.

## What the dependency graph says

`docs/tickers/TLT.md` (data through 2026-12-16) says the latest build has no usable edge into `TLT`. `AGG`, `IEF` and `HYG` have no report. The build as of 2020-01-01 in `registry/graphs/suggested-edges.json` has three edges into `HYG` (from two foreign three-month interbank rates, sign −1, and from `VWEHX`, sign +1) and none into the other three. This thesis uses none of these edges and sets no `edges`: the rule reads only each fund's own total return and FRED's `DTB3`.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG` and `TLT`, daily bars from Yahoo Finance.
- Dataset: FRED's three-month Treasury bill rate (`DTB3`), in percent a year.
- Horizon: `weekly`.
- Parameters: `window: 126`, `two_hundred: 200`.
- Score: `return(price(dividends: reinvested), window)`.
- Condition (`when`): `return(price(dividends: reinvested), window) > mean(series(fred.DTB3), window) / two_hundred`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: window`, default `gross: 1.0`. The funds that pass the condition share the full book in proportion to `1 / σ_126`. When none passes, the book is in bills.
- Benchmark: the harness's default (buy and hold of the four funds, and `1/N`), as in the earlier trials.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills after costs and UK tax above buy and hold's (about +0.21) and far above trial 5's −0.24; a maximum drawdown well below buy and hold's −25.7%, because the book goes to bills in 2008 credit and 2022 duration sell-offs; costs inside Carver's one-third limit; and a positive mean excess over buy and hold after the source's sample end (`2009-12-31`).

Refuted if the net Sharpe ratio over bills is at or below buy and hold's (failing `excess after costs and tax`), or if the deflated Sharpe ratio over the family's six trials is below 0.95, or if the edge fails after `2009-12-31`. A result near trial 3's (+0.20) would say that neither the six-month window nor the inverse-volatility weights change what a long-only trend gate gives on these four funds.
