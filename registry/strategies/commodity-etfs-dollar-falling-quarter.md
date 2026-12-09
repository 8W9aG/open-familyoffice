# Commodity ETFs after the broad dollar falls, held a quarter

Draw `draw-1209110050`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## The claim

A fall in the US dollar is followed by a rise in commodity prices. So, at the start of each quarter, hold five commodity ETFs if the Fed's broad dollar index fell over the last quarter, and hold bills if it rose. This earns more of the commodities' return per unit of risk than holding the five all the time.

## The mechanism

Most commodities are priced in dollars. When the dollar falls, a commodity costs less in other currencies. So demand from outside the US goes up, and producers outside the US get less for each barrel or bushel, so they supply less. Both push the dollar price up. Stocks and contracts are slow to adjust, so the move in the dollar price can take more than one quarter to complete. Those who lose to the rule are commodity holders who are slow to price the dollar's fall, and the producers who hedge or sell forward at a price that is out of date.

## The sources

- Akram, Q. F. (2008). Commodity prices, interest rates and the dollar. Norges Bank Working Paper 12/2008, published 21 August 2008. Later in *Energy Economics*, 31(6), 2009. Only the working paper's abstract was read. It says that the analysis "is based on structural VAR models estimated on quarterly data over the period 1990q1–2007q4", and that "a decline in the dollar leads to a surge in commodity prices." Sample end: 2007q4 (2007-12-31). Published: 2008-08-21.
- The abstract does not state a lag for the dollar's effect, or say that a quarter's fall forecasts the next quarter. The one-quarter lead, the broad index and the five ETFs are this test's choices, not the paper's.
- The related unit `commodity-currencies-lead-commodities` reads commodity exporters' currencies each day, after Chen, Rogoff and Rossi (2010). It was rejected. This unit reads a different series (the broad dollar, not three commodity currencies), on a different clock (each quarter, not each day), after a different source. So it is a new idea, not a revision of that unit.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), USO (crude oil) and SLV (silver).
- Signal: FRED's nominal broad US dollar index, `DTWEXBGS` (daily, from 2006), as known at each bar.
- Horizon: quarterly. The rule acts at the start of each quarter and holds for the quarter.
- Hold each ticker while `return(series(fred.DTWEXBGS), lookback) < 0`, with `lookback: 63` of the series' daily values, about one quarter.
- Sizing: equal weights, long only, capped at a fifth. The signal is the same for all five, so the book holds all five or only bills.
- No parameter is tuned. The 63-value window is one quarter, to match the paper's quarterly data.

## The result expected, and what would refute it

- Expected: a Sharpe ratio above that of the five held long all the time (the benchmark), with a smaller drawdown, from 2007 to 2026. It should also hold after the source's date, 2008-08-21, because almost the whole sample is after it.
- Refuted: a Sharpe ratio at or below the benchmark's, or an edge that is only in the 2008 crash, when the dollar rose and commodities fell together.
