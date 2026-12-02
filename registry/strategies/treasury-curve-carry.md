# Monthly US Treasury duration timing on yield-curve carry

Draw `draw-1202113702`: an explore draw for a monthly strategy in the bonds market. This thesis is committed before any test.

## The claim

At the start of each month, compare the 10-year constant-maturity US Treasury yield (`fred.DGS10`) against the three-month US Treasury bill yield (`fred.DTB3`). Hold intermediate and long US Treasury ETFs (`IEF` and `TLT`) in equal 50/50 shares whenever the yield curve is positively sloped (`DGS10 > DTB3`, positive duration carry), and step into three-month Treasury bills (`DTB3`) whenever the yield curve is flat or inverted (`DGS10 <= DTB3`, negative duration carry).

The claim is that this zero-parameter economic carry gate harvests the US Treasury term premium during upward-sloping curves while avoiding negative-carry rate-hike inversions, beating unconditional 1/N buy-and-hold of `IEF` and `TLT` after costs and UK tax with lower volatility, smaller drawdowns, and minimal turnover.

## The mechanism

Under the expectations hypothesis of the term structure, a steeper yield curve should be offset by rising future yields so long and short bonds earn equal expected returns. Fama and Bliss (1987) and Campbell and Shiller (1991) famously refuted that prediction across decades of US Treasury data: when long-term yields exceed short-term rates, long-term bonds reliably earn higher subsequent excess returns—both from higher coupon carry and from roll-down along an upward-sloping curve—whereas flat or inverted yield curves forecast weak or negative excess returns on duration. Koijen, Moskowitz, Pedersen and Vrugt (2018, `docs/literature/carry.md`) generalise this mechanism as **bond carry**, reporting a 0.52 Sharpe ratio on 10-year government bond carry across 1983–2012.

Unlike `bond-risk-premia` (which fits a rolling five-year Cochrane–Piazzesi four-yield regression to `TLT`), this rule uses **zero estimated coefficients and zero free parameters**: the economic threshold is literally `DGS10 - DTB3 > 0`. Because the 10Y–3M spread crosses zero only a handful of times per decade, turnover and transaction costs should remain negligible (well within Carver's one-third speed limit).

There is a clear economic counter-hypothesis: yield-curve inversions (`2006–2007`, `2019`) frequently precede recessions in which the Federal Reserve cuts rates aggressively, triggering flight-to-safety rallies in `IEF` and `TLT` before the curve un-inverts. Conversely, during an inflationary tightening cycle (`2022–2024`), stepping into ~5% `DTB3` bills while the curve is deeply inverted shields capital from heavy duration losses. Testing 2002–2026 directly pits the negative-carry protection mechanism against missed recession-rally risk.

## The sources

- Campbell, J. Y. and Shiller, R. J. (1991). Yield spreads and interest rate movements: A bird's eye view. *The Review of Economic Studies* 58(3), 495–514. <https://doi.org/10.2307/2298008>. Only its citation and headline finding (yield spreads positively predict excess bond returns, contradicting the expectations hypothesis) were read here; a literature issue will be opened for a full review.
- Fama, E. F. and Bliss, R. R. (1987). The information in long-maturity forward rates. *American Economic Review* 77(4), 680–692. <https://www.jstor.org/stable/1811559>. Only its citation and headline finding (forward-spot spreads forecast excess Treasury bond returns) were read here; a literature issue will be opened for a full review.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry (`docs/literature/carry.md`, already reviewed), defining bond carry as the yield spread over the short rate plus roll-down.
- Cochrane, J. H. and Piazzesi, M. (2005). Bond risk premia (`docs/literature/bond-risk-premia.md`, already reviewed), providing context on yield-curve return predictability.
- Zero fitted parameters: the economic break-even carry threshold `DGS10 > DTB3` is fixed before testing.

## The exact rule

- Tickers: `IEF` (iShares 7–10 Year Treasury Bond ETF, Nasdaq, regulated) and `TLT` (iShares 20+ Year Treasury Bond ETF, Nasdaq, regulated, quoted spread 1 bp since 2001-04-09), Yahoo Finance daily bars from 2002-07-30.
- Datasets: `fred.DGS10` (10-year Treasury constant-maturity yield) and `fred.DTB3` (3-month Treasury bill secondary-market rate), both point-in-time via FRED/ALFRED.
- Horizon: `monthly` (rebalanced at the start of each month).
- Signal (`score`): `price`.
- Condition (`when`): `series(fred.DGS10) > series(fred.DTB3)` (hold duration only while 10-year Treasury yields strictly exceed 3-month Treasury bills).
- Sizing: `weights: equal`, `side: long` (50% `IEF` and 50% `TLT` when the curve is positively sloped; 100% three-month Treasury bills `DTB3` when flat or inverted).
- Benchmark: the default, 1/N buy-and-hold of `IEF` and `TLT`.

## The result expected, and what refutes it

Expected: ultra-low turnover and transaction costs (well under Carver's one-third limit), lower volatility and smaller maximum drawdown than unconditional 1/N buy-and-hold of `IEF` and `TLT`, and positive gross excess return during positive-slope months (`DGS10 > DTB3`) relative to inverted months (`DGS10 <= DTB3`). Whether net excess over 1/N buy-and-hold clears zero and DSR ≥ 0.95 depends on whether avoiding the 2022–2024 inversion losses outweighs any missed pre-recession rallies in 2006–2007 and 2019 (plus UK CGT on exit).

Refuted as a tradable strategy if mean excess return over 1/N buy-and-hold of `IEF` and `TLT` after costs and UK tax is at or below zero, if `DSR` fails 0.95, or if costs exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical bond-carry signal if `IEF`/`TLT` gross excess returns over `DTB3` during positively sloped months (`DGS10 > DTB3`) fail to exceed those during inverted months (`DGS10 <= DTB3`).
