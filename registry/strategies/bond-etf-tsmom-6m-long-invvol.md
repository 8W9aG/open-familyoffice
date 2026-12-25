# Weekly six-month long-only time-series momentum across bond ETFs, inverse-volatility weights

Draw `draw-1217232040`: a revise draw for a weekly strategy in the bonds market, revising `bond-etf-tsmom-6m-sign` (family `bond-etf-risk-adj-momentum`). This unit is the sixth trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** The long leg alone of six-month bond trend, with inverse-volatility weights, should beat buy and hold where the long-short version failed.
- **Rule:** Each week, hold each of AGG, IEF, HYG and TLT whose six-month total return beats bills, inverse-volatility weighted, else bills.
- **Result:** Sharpe +0.06 against buy and hold's +0.21 from 2003 to 2026, with a drawdown of 18% against 26%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py bond-etf-tsmom-6m-long-invvol --family`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG` and `TLT` from 2003-02-04 to 2026-12-16 (6,006 periods), with a weekly rebalance. Idle cash earns FRED's three-month bill rate (`DTB3`). IBKR costs apply. The returns are before UK tax. The benchmark is buy and hold of the four funds (it holds `IEF` and `TLT` from 2003-02-03 and buys `AGG` and `HYG` at their listings, #1184, #1422). The verdict read the weekly-reset buy and hold (+103.6% total) as the harder benchmark (#1903). Sharpe ratios are over the bills (#1562, #2948). The `--family` run updated the five earlier family records to count six trials. Every earlier member stays `rejected`.

**Verdict label: rejected.** It failed three gating checks and the shared-pool screen:

- **Deflated Sharpe ratio:** DSR 0.232 against 0.95, over 6 trials.
- **StepM:** at a family-wise error of 10%, it does not reject zero alpha.
- **Excess after costs and tax:** its Sharpe ratio over bills beats buy and hold's by −0.021 a period (#2948). Its mean excess is −0.000082 a period.
- **Pool candidate:** it does not qualify (4,884 in-market periods, null p = 0.942 against 0.05, in-market PSR 0.669 against 0.95).

It passed the look-ahead oracle, maximum drawdown (17.6% against the cap of 50%) and position (81.3% mean gross exposure). Its costs took 26% of its Sharpe ratio before costs, inside Carver's limit of a third. It gave warnings for competitor (−0.000064 a period against `AGG`), tail exponent (lower tail 2.77 ± 0.16) and `after the source`.

| Metric | This unit, net | `-6m-sign`, net | `-tr`, net | `tsmom-12m`, net | Buy and hold | `1/N` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Total | +60.9% | +8.1% | +95.7% | +94.2% | +103.6% | — |
| A year | +2.0% | +0.3% | +2.9% | +2.9% | +3.0% | +2.7% |
| Volatility | 5.4% | 5.6% | 6.0% | 6.3% | 6.8% | — |
| Sharpe ratio, over bills | +0.07 | −0.24 | +0.20 | +0.20 | +0.21 | +0.17 |
| Max drawdown | −17.6% | −25.9% | −14.2% | −16.5% | −25.7% | −26.3% |
| Time in market | 81.3% | 100.0% | 89.0% | 87.3% | — | — |
| DSR, over 6 trials | 0.232 | 0.012 | 0.469 | 0.468 | — | — |

The figures for the other members come from their six-trial family reruns in this PR. `bond-etf-risk-adj-rotation` (Sharpe +0.20, DSR 0.475) and `bond-etf-risk-adj-momentum` (Sharpe +0.14, DSR 0.362) also stay `rejected`. `bond-etf-tsmom-12m` starts on 2003-08-05.

Compounded net return by subperiod, from each record's `series` (buy and hold from this unit's record):

| Period | This unit | `-6m-sign` | `-tr` | `tsmom-12m` | Buy and hold |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2003–2007 | −1.7% | −17.1% | +7.6% | +11.5% | +21.5% |
| 2008–2009 | +13.9% | −4.1% | +22.4% | +11.0% | +7.4% |
| 2010–2020 | +33.5% | +10.9% | +37.2% | +62.4% | +78.1% |
| 2021–2023 | +3.0% | +18.4% | +1.9% | −6.1% | −15.5% |
| 2024–2026 | +4.5% | +3.7% | +6.3% | +2.9% | +3.6% |

**After the source.** After the sample end of Moskowitz, Ooi and Pedersen (2012) (`2009-12-31`, 4,265 periods), the raw Sharpe ratio is +0.47 against buy and hold's +0.43, but the mean excess is −0.002% a period, so it fails the `after the source` check. Before that date (1,741 periods), the raw Sharpe ratio was +0.27 against buy and hold's +0.57.

**The thesis is refuted.** Each refutation condition was met: the net Sharpe ratio over bills (+0.07) is below buy and hold's (+0.21), the DSR is 0.232, and the mean excess after 2009 is negative. Removing the short leg did what Huang, Li, Wang and Zhou (2020) predict in one way: the Sharpe ratio rose from −0.24 to +0.07, and the unit no longer lost in 2003–2009. But the long leg alone is not enough. It is also worse than the family's earlier long-only trials (+0.20), so the two other changes cost return:

- **Inverse-volatility weights give `AGG` the largest share of the book,** because it is the fund with the lowest volatility. It also has the lowest return. That lowered the volatility (5.4%) but lowered the return more (+2.0% a year). In 2010–2020 it earned +33.5%, against +62.4% for the equal-weight `tsmom-12m`.
- **The gate above bills probably kept the book out of the funds in 2005–2007,** when bills paid 4% to 5%. Funds with a six-month return below that were sold, and so the book lost their carry and paid for the trades. 2003–2007 ended at −1.7% against buy and hold's +21.5%. This test did not split that loss by fund.

The gate still did its work in the sell-offs: +13.9% in 2008–2009 and +3.0% in 2021–2023, against +7.4% and −15.5% for buy and hold. That gives the drawdown of 17.6% against 25.7%. But across six trials, no rule in this family beats buy and hold of the four funds on the Sharpe ratio over bills. Each gate that cuts the drawdown gives up as much carry in the calm years.

## What it did without

- **Treasury futures excess returns.** The rule compares each fund's six-month total return with `mean(DTB3, 126) / 200`, which approximates the six-month bill return. Futures give the excess return directly (`wanted: us-treasury-futures-excess-returns`).
- **Total-return volatility in `inverse_volatility`.** The interpreter's `inverse_volatility` weights read the volatility of ex-dividend closes (`price`), not of `price(dividends: reinvested)`.
- **A full four-fund history before 2007 (#1184).** `AGG` lists in September 2003 and `HYG` in April 2007, so the first years trade two or three funds.

## Literature issues opened

None. Every source cited (Moskowitz, Ooi and Pedersen 2012; Huang, Li, Wang and Zhou 2020; Hurst, Ooi and Pedersen 2017; Carver 2023) already has a review in `docs/literature/`.
