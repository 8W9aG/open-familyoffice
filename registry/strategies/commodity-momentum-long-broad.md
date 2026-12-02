# Long-only multi-sector commodity futures momentum, held a quarter

Draw `draw-1202005842`: a revision draw for a quarterly strategy in the futures market, revising `commodity-momentum`. This thesis is committed before any test.

## The claim

At the start of each quarter, rank seven liquid CME Group commodity futures across metals, grains, and livestock — gold (`GC`), silver (`SI`), copper (`HG`), corn (`ZC`), Chicago wheat (`ZW`), soybeans (`ZS`), and live cattle (`LE`) — on their trailing 252-day (~12-month) return. Hold long up to the top three contracts (`holdings: 3`) whose 252-day return is strictly positive, weighted inversely by their 63-day volatility and capped at 34% per contract (`cap: 0.34`) so any unfilled slots earn three-month Treasury bills (`DTB3`). Benchmark directly against `cash` (`DTB3`).

This revision addresses four concrete failures diagnosed in `commodity-momentum` (−97.0% total, −12.5%/yr, DSR 0.008, `tax` failed, costs 66.7% of capital):

1. **Forced shorting in a secular bull market.** `commodity-momentum` held 50% long and 50% short every quarter regardless of trend, losing money in 21 of 26 calendar years, incurring short-borrow fees, and failing the `tax` check (short positions are outside the UK tax rules). Switching to `side: long` with an absolute-momentum gate (`return(price, 252) > 0`) eliminates short-squeeze blowups, lets sidelined slots earn Treasury bills during broad commodity bear markets, and brings UK tax into scope.
2. **A narrow, metal-heavy universe plus `CL`'s negative close.** `commodity-momentum` ranked only four contracts (`CL`, `GC`, `HG`, `SI`), two of which were precious metals and one of which (`CL`) recorded a negative close of −37.63 on 2020-04-20 that broke percentage-return math and caused its 1/N benchmark to drop −45.2% in a single day. Excluding `CL` and adding four high-volume CBOT/CME agricultural and livestock contracts (`ZC`, `ZW`, `ZS`, `LE`) broadens cross-sectional breadth to seven contracts across three distinct sectors, closer to Miffre and Rallis (2007) and Shen, Szakmary and Sharma (2007).
3. **Unscaled risk across contracts.** Equal-weighting high-volatility contracts (silver, copper) beside calmer ones (gold, live cattle) concentrated variance in the noisiest leg; 63-day inverse-volatility weights balance risk across holdings.
4. **Honest benchmark.** Benchmarking against `cash` (`DTB3`) tests whether long-only commodity momentum adds net return over Treasury bills, rather than measuring against an unadjusted continuous-futures 1/N series distorted by roll gaps.

## The mechanism

Miffre and Rallis (2007), Shen, Szakmary and Sharma (2007), and Gorton and Rouwenhorst (2006) show that commodity futures with strong trailing 12-month returns tend to be in tight-inventory regimes (backwardation), where commercial producers pay a risk premium to hedge forward output and supply-demand shocks propagate slowly across harvest and production cycles. Combining relative ranking (`top: 3`) with an absolute trend gate (`return > 0`, as in Moskowitz, Ooi and Pedersen, 2012) avoids buying contracts in prolonged oversupply/contango regimes and rotates into Treasury bills when few commodities are trending upward.

## The sources

- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (literature issue #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets. *Journal of Futures Markets* 27(3), 227–256. Only its abstract and indexed summaries were read here; a literature issue will be opened for a full review.
- Gorton, G. and Rouwenhorst, K. G. (2006), reviewed in `docs/literature/commodity-futures-facts.md`.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), reviewed in `docs/literature/time-series-momentum.md`.

## The exact rule

- Tickers: `GC`, `SI`, `HG` (existing COMEX tickers) plus `ZC` (CBOT corn), `ZW` (CBOT wheat), `ZS` (CBOT soybeans), and `LE` (CME live cattle), registered in this PR using Yahoo Finance continuous front-month series.
- Horizon: `quarterly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 252`, `vol_window: 63`, `holdings: 3`, `cap: 0.34`, `zero: 0.0`.
- Signal (`score`): `return(price, lookback)`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: inverse_volatility`, `window: vol_window`, `side: long`, `top: holdings`, `cap: cap` (long up to the top 3 positive-momentum contracts, inverse-vol weighted, max 34% each, remainder in three-month Treasury bills).

## The result expected, and what refutes it

Expected: a dramatic improvement over `commodity-momentum`'s −12.5%/yr loss — positive net return over `cash` (`DTB3`), substantially lower volatility and drawdown, UK tax passing, and costs well below `commodity-momentum`'s 66.7% of capital. However, Yahoo Finance's continuous front-month futures remain unadjusted for roll gaps (#464), which historically create substantial downward drag in contango-prone grains (`ZC`, `ZW`, `ZS`) and metals; if that unadjusted roll drag outweighs the gross momentum signal, net returns over cash may still fall short of the 0.95 deflated Sharpe ratio and StepM gates.

Refuted if mean net excess return over `cash` is at or below zero, if gross quarterly returns on selected top-3 positive-momentum contracts do not outperform non-selected contracts before costs, or if the deflated Sharpe ratio fails the harness's 0.95 level.
