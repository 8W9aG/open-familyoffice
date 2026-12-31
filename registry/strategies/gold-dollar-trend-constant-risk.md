# Gold, or the dollar in a tightening, held at a constant risk

Draw `draw-1231022712`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-rising-yield`. This thesis is committed before any test.

## What failed in `gold-dollar-trend-rising-yield`

`gold-dollar-trend-rising-yield` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year Treasury yield is above its own. Then it is short `EURUSD`. Its record (2005 to 2026) is a candidate with a Sharpe ratio of +0.60, against +0.53 for `GLD`. Its write-up found these faults:

- **The drawdown is too deep.** It is 52.7%, over the harness's cap of 50%, and deeper than that of `GLD`.
- **One day makes the gain over its own parent.** That day is 2008-09-17, when gold rose by 11% in the week after Lehman Brothers failed. Gold was then very volatile, and the strategy held 100% of it.
- **The two legs carry different risks.** It holds 100% of capital in either leg. The reports on the two tickers give a volatility of 18.4% a year for `GLD` and 9.1% for `EURUSD`. So the dollar leg has about half the risk of the gold leg, and the result is mostly gold's.

Five revisions have changed what the rule holds or when it leaves gold. None changed how much it holds. This revision changes only that.

## The claim

Scaled to a constant volatility, the same positions have a smaller maximum drawdown for each unit of volatility than at full size, and a Sharpe ratio that is no lower.

## The mechanism

- **Volatility clusters, and the mean return doesn't follow it.** Recent volatility says much about next week's risk and little about next week's return. A position cut when volatility is high gives up little expected return for each unit of risk that it removes.
- **The two legs get a similar risk.** Gold is held at about half of capital in a normal week, and the short euro at nearly all of it. So a dollar trend counts for as much as a gold trend.
- **Who loses:** nobody loses to the sizing itself. The return comes from the trends, whose losers are the parent's: hedgers and holders who adjust late. The sizing sells to those who hold gold at a fixed weight through a volatile time.

**The evidence against it.** The source finds that volatility scaling raises the Sharpe ratio of stocks and credit, but not of bonds, currencies or commodities. It finds a smaller left tail in every class. So this thesis expects a gain in the drawdown, and none in the Sharpe ratio. In this registry, `commodity-etf-vol-target-hourly` and `commodity-etf-vol-managed` are rejected, and neither beat its benchmark's Sharpe ratio. Gold's longest fall, from 2011 to 2015, was slow, and a volatility estimate does little in a slow fall.

**Hindsight.** The parent's record, its drawdown dates and its best day were known before this thesis. So were the two volatilities above, which read to December 2026. The target isn't chosen from them: it is the source's. A target of 10% must cut the drawdown in percent, because the book is smaller. So the claim is about the drawdown for each unit of volatility, which a smaller book alone doesn't change. This is the family's eighth trial, and the DSR counts all eight.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33. Reviewed in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017, and it was published in 2018. It is the main source, because the sizing is what this revision adds.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It is the parent's source, for the trends.

No source tests this exact rule.

## What the dependency graph says

Section 4 of the reports on `GLD` and `EURUSD` says that the latest build has no usable edge into either ticker. So the rule rests on no edge, and sets no `edges`. It takes no idea from those reports.

## The exact rule

- **Tickers:** `GLD` and `EURUSD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes) and FRED's two-year Treasury yield (`DGS2`, daily).
- **Horizon:** weekly, on daily bars.
- **The tightening regime:** as in the parent. The dollar index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year yield is above its own.
- **Direction:** as in the parent. Short `EURUSD` in the tightening regime, else long `GLD`.
- **Size:** the share at which the book's volatility on its last 60 bars is 10% a year, and at most 100%. Nothing is borrowed. The rest of the cash earns the bill rate.
- **Parameters:** `window: 126`, the parent's. `target: 0.10`, the source's. `risk_window: 60`: the source weighs days with a half-life of 20 days, whose mean age is about 29 days, and an equal-weighted window of 60 bars has the same mean age. `buffer: 0.25`, the value in `commodity-etf-vol-target-hourly`: a held share stays while its target is within 25% of it, to save costs. None is tuned.
- **Benchmark:** `GLD` bought and held, as in the parent.

## The result expected, and what refutes it

The comparisons use each member's record from the same family run. "Drawdown for each unit of volatility" is the maximum drawdown over the annual volatility. Expected: a volatility near 10%, a drawdown below 35%, a Sharpe ratio within 0.05 of the parent's, and a return a year below that of `GLD`, because the book is smaller.

The thesis is refuted if any of these is true:

- The drawdown for each unit of volatility isn't below the parent's.
- The net Sharpe ratio is below the parent's.
- The net Sharpe ratio isn't above that of `GLD`.
- Without its best day against `GLD`, scaled to the same volatility, the Sharpe ratio isn't above that of `GLD` on the same days. Then the gain still rests on one day.

A gap in the Sharpe ratio is called a gain only if a paired block bootstrap puts it above 0 at the 5% level. The parent's conditions asked only for the sign of each gap, and that was too weak.
