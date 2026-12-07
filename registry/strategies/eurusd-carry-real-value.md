# Euro–dollar carry gated by five-year real value

Draw `draw-1207193941`: a revise draw of `eurusd-carry` for a monthly strategy in the fx market. This is trial 3 in `eurusd-carry`'s family, not a replacement. This thesis was written before any test.

## The claim

Carry on `EURUSD` suffers its worst losses when the higher-yielding currency is already overvalued in real purchasing-power terms. Holding `eurusd-carry`'s direction only when the pair's five-year real exchange-rate change agrees with carry, and holding three-month Treasury bills otherwise, avoids fighting fundamental reversion. The gated rule earns more than bills after costs, with a higher net Sharpe ratio and a smaller drawdown than `eurusd-carry`.

## What failed in `eurusd-carry`

Trial 1 (`eurusd-carry`) held the higher-rate side of `EURUSD` every month. Over 2003 to 2026 it earned +1.3% a year net with a Sharpe ratio of +0.01 and a max drawdown of −40.5%, and was rejected. It stayed fully invested even when the high-rate currency was stretched above purchasing-power parity and primed to fall.

Trial 2 (`eurusd-carry-calm-fx`) gated carry on `EURUSD`'s 21-day realized volatility below its 252-day median. That reactive filter cut volatility from 11.1% to 5.7% and drawdown from −40.5% to −23.3%, lifting net Sharpe to +0.07, yet it was still rejected. Volatility spikes only after a sell-off starts and misses slow, low-volatility depreciations of an overvalued carry currency.

This trial tests a distinct, ex-ante mechanism: fundamental real exchange-rate valuation.

## The mechanism

Uncovered interest parity fails on average, so holding the higher-yielding currency earns carry. That premium is fragile when the high-rate currency has appreciated far above its long-run real equilibrium. Real exchange rates mean-revert over multi-year horizons toward purchasing-power parity (Asness, Moskowitz and Pedersen 2013). When a high-rate currency is also expensive in real terms, carry traders sit exposed to a sharp reversal that wipes out years of rate differentials (Jordà and Taylor 2012).

Filtering carry on real valuation keeps the book in the trade only when both forces point the same way: positive carry earns interest while real undervaluation provides a valuation cushion. When carry and real value disagree, the rule steps aside into three-month Treasury bills. The investors who pay the premium are hedgers and carry buyers who chase yield without regard to real overvaluation.

## The sources

- Jordà, Ò. and Taylor, A. M. (2012). The carry trade and fundamentals: Nothing to fear but FEER itself. *Journal of International Economics* 88(1), 74–90 (September 2012, doi:10.1016/j.jinteco.2012.03.001; NBER Working Paper 15518). Conditioning currency carry on fundamental equilibrium exchange-rate misalignment removes most of the negative skewness and crash losses of naive carry. Sample end: December 2008 (`2008-12-31`, monthly data from January 1986 to December 2008). Published: 2012.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Defines currency value as minus the five-year real exchange-rate change (nominal spot change plus domestic-minus-foreign inflation).
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. *Journal of Financial Economics* 127(2), 197–225. Reviewed in `docs/literature/carry.md`. The source of `eurusd-carry`'s base carry signal.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718. Reviewed in `docs/literature/carry-fx-volatility.md`. The source of trial 2's volatility gate.

## The exact rule

- Ticker: `EURUSD` (Yahoo Finance daily close). Each held day earns the euro 3-month interbank rate less the US rate as carry, and a short pays it (#1081).
- Datasets (point-in-time FRED / ALFRED vintages, #1102):
  - `fred.DEXUSEU`: Federal Reserve H.10 daily USD-per-EUR noon buying rate, starting January 1999. Using `DEXUSEU` instead of Yahoo's `EURUSD` (which begins in December 2003) gives a full five-year lookback by early 2004, keeping the 2004 to 2008 span and the 2008 crisis in the test.
  - `fred.CP0000EZ19M086NEST`: Euro-area HICP, monthly, starting January 1996.
  - `fred.CPIAUCSL`: US CPI for all urban consumers, monthly, starting January 1947.
- Horizon: `monthly`, on daily bars.
- Family: `eurusd-carry` (trial 3 in the family).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters (canonical five-year horizons from Asness et al. 2013, zero tuning):
  - `spot_window: 1260` (five years of daily H.10 spot observations)
  - `cpi_months: 60` (five years of monthly CPI observations)
  - `zero: 0`
- Score: `carry` (euro-area 3-month interbank rate `IR3TIB01EZM156N` less US 3-month interbank rate `IR3TIB01USM156N`, read as known at each bar).
- Five-year real value of the euro against the dollar:
  `real_value = (0 − return(series(fred.DEXUSEU), spot_window)) − (return(series(fred.CP0000EZ19M086NEST), cpi_months) − return(series(fred.CPIAUCSL), cpi_months))`.
  Positive values mean the euro has depreciated in real terms over the past five years (euro undervalued). Negative values mean the euro has appreciated in real terms (euro overvalued, dollar undervalued).
- Gate (`when`): `(carry > $zero and real_value > $zero) or (carry < $zero and real_value < $zero)`.
  Hold `EURUSD` long when both carry and five-year real value favor the euro. Hold `EURUSD` short when both favor the dollar. Otherwise hold three-month Treasury bills.
- Sizing: `weights: equal`, `side: sign`.
- Source split: at Jordà and Taylor's sample end, `2008-12-31` (`published: 2012`).

## The result expected, and what refutes it

Expected: the book sits in Treasury bills roughly half the months, cuts max drawdown well below `eurusd-carry`'s −40.5%, earns positive mean excess over bills after costs, and beats `eurusd-carry`'s net Sharpe ratio (+0.01) while remaining positive after the `2008-12-31` sample end. Because one currency pair still lacks cross-sectional diversification, the net Sharpe ratio is expected to remain modest (roughly +0.15 to +0.40) and may still fall short of the 0.95 DSR bar over three family trials.

Refuted if any of the following hold:
- Mean excess return over three-month Treasury bills (`cash`) after costs is at or below zero.
- Net Sharpe ratio is at or below `eurusd-carry`'s +0.01.
- Deflated Sharpe ratio over the three family trials is below the harness's 0.95 level.
- Mean excess over bills after Jordà and Taylor's `2008-12-31` sample end is at or below zero.
