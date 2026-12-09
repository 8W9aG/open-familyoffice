# Crude oil held overnight, through USO

Draw `draw-1209091107`: an explore draw (`strategies`, `commodities`, `hourly`). This thesis is committed before any test.

## The claim

Crude oil earns its return outside US trading hours. So a holder of USO from the US close to the next morning beats bills after costs and tax, and USO's US daytime session earns nothing.

## The mechanism

WTI futures trade almost all day on CME Globex, but USO trades only in US hours. So USO's close-to-open return holds the Asian and European sessions of crude: OPEC and Middle East news, and Asian and European demand. Two published results say that returns are not spread evenly over the day:

- Boyarchenko, Larsen and Whelan find that the return of S&P 500 futures accrues in the night, around the European open. They link this to dealers who must hold inventory that customers sold at the US close, and who are paid for that risk overnight.
- Blose, Gondhalekar and Kort find the same split in gold: GLD, COMEX gold and London gold earn their return overnight, and the US day earns about zero.

If crude has the same premium for risk held across the US close, the overnight holder takes it, and the holder in US hours pays for intraday selling by hedgers. The one who loses is the trader who sells at the US close and buys back in the morning.

USO also pays the contango roll of front-month WTI, which was large from 2009 to 2020. That loss falls on the fund's daily NAV, so the overnight holder may pay a part of it that a buy-and-hold holder pays in full.

## The sources

- Boyarchenko, N., Larsen, L. C. and Whelan, P. (2023). The overnight drift. *Review of Financial Studies* 36(9). CEPR discussion paper DP14462. The main source for the mechanism. It studies equity index futures, not crude, so the backtest has no split at its date: this unit sets no `sample_end`.
- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. Literature issue #1165.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns (`docs/literature/overnight-intraday-tug-of-war.md`), which warns that a daily close-to-open round trip is sensitive to costs.
- `precious-metals-overnight-gld` in this registry: the same rule on GLD, rejected on a short sample (DSR 0.888).

## The exact rule

- Ticker: `USO`, hourly bars from Alpha Vantage back to 2006 (#1360).
- Each trading day, hold USO from the 15:30 ET bar (`clock(America/New_York) >= 15.5`, so it fills at the 16:00 ET close) through the overnight session and the 09:30 ET opening bar, and exit at the 10:30 ET close.
- Hold bills (`DTB3`) at every other hour.
- Parameter: `close_hour: 15.5`, copied from `precious-metals-overnight-gld`, not fitted.
- Benchmark: cash (`DTB3`). The harness checks USO buy and hold as the competitor.

## The result expected, and what refutes it

Expected: the overnight bar earns more than the US daytime bars, and the rule beats bills after costs and tax, with a drawdown well below USO's (more than 90% since 2008).

Refuted if the return after costs and tax is at or below bills, or if the deflated Sharpe ratio is below 0.95. USO pays a range-estimated spread, as it has no quoted spread, so costs at the open may be large. If the overnight bar's gross mean is not above the daytime bars' mean, the mechanism is refuted too, whatever the costs.
