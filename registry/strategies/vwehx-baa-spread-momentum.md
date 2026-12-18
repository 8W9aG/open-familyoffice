# High-yield bonds while the Baa spread is not widening, checked monthly

Draw `draw-1218022143`: an explore draw for a monthly strategy in the bonds market. This thesis was written before any test.

## The claim

At the start of each month, hold the Vanguard High-Yield Corporate Fund (VWEHX) when Moody's Baa corporate bond yield less the 10-year Treasury yield (FRED `BAA10Y`) is at or below its level 21 daily values earlier. Hold three-month Treasury bills otherwise. From 1986 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown.

## The mechanism

A credit spread that widens is a fall in the risk-bearing capacity of the investors who hold credit. Gârleanu and Pedersen ([margin-based asset pricing](../../docs/literature/margin-based-asset-pricing.md)) model this: when the shadow cost of capital rises, assets with high margins, such as high-yield bonds, must offer a higher return, so their prices fall first. That cost does not jump back in one day. Funding crises such as 1990, 1998, 2001–2002, 2008, 2020 and 2022 widened spreads for months. So a spread that widened over the last month is a sign that the selling is not finished.

High-yield funds also price their bonds slowly. Their holdings trade rarely, and the net asset value of a fund such as VWEHX follows the market with a lag. So a widening that is already in the Baa spread may not yet be all in the fund's price.

Ilmanen ([Expected Returns](../../docs/literature/expected-returns-ilmanen.md)) says that credit earns its premium by losing in bad times. The rule tries to keep the premium in calm months and to step out while a bad time continues. The investors who lose to it are the holders who must sell high yield late in a widening, such as funds that meet redemptions.

## The sources

- Gârleanu and Pedersen (2011), reviewed in `docs/literature/margin-based-asset-pricing.md`, for the mechanism only. It tests the CDS-bond basis from 2005 to 2009, not a rule on fund returns.
- Ilmanen, *Expected Returns* (2011), reviewed in `docs/literature/expected-returns-ilmanen.md`, for the credit premium as a crash-risk premium.
- `crypto-baa-calm` uses the same gate, weekly, on BTC-USD and ETH-USD. `hyg-baa-wide-easing` uses a one-quarter change of `BAA10Y` with a level test, quarterly, on HYG. No source tests this exact rule on a high-yield fund, so the gate and its 21-day window are the unit's own. No source gives a sample end or a publication date for this rule, so the spec sets no `source`, and the harness has no after-the-source split.

## What the dependency graph says

VWEHX has no ticker report. In the build as of 2020-01-01, the usable edges onto VWEHX are from SPY and IVV (lag 2 days, positive), and from `CPIAUCSL` (lag 3 months, negative). The graph has no usable edge from `BAA10Y` to VWEHX or to HYG. So the thesis uses none of the graph's edges. It does not disagree with them: the SPY edge says that equity falls lead the fund, and spreads widen when equities fall.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `series(fred.BAA10Y) <= lag(series(fred.BAA10Y), month)`, with `month: 21`, about one month of daily values. The spread is read as it was known then.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Not tuned: the window is one month, the rebalance period of the rule, and the same as `crypto-baa-calm`'s 20 values within one.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own, and a smaller largest loss, over 1986 to now. The rule should be out of the fund for much of late 1998, 2000–2002, late 2007 to early 2009, March 2020 and 2022.

Refuted: if the net Sharpe ratio is not above VWEHX bought and held, if the largest loss is not smaller, or if the harness gives a `rejected` verdict.

A note on the venue: Vanguard does not let an investor buy a fund within 30 days of a redemption. A monthly rule can come back after 28 to 31 days, so a few re-entries could break that rule. The harness does not model it. The write-up will count them.
