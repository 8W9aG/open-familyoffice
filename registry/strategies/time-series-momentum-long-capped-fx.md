# Time-series momentum, long only and capped, on four currencies against the dollar

Draw `draw-1204023810`: a revise draw for `time-series-momentum-long-capped` (monthly), in the `time-series-momentum` family, with the market FX. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-weekday-bar return is positive, weighted inverse to their volatility and scaled to a gross of 1, with each share capped at a third and the rest in bills. Under decision rule version 6 (#1562) it is rejected:

- **Its DSR over the excess over bills is 0.948,** under the level 0.95. Much of its Sharpe ratio of 0.88 was the bill rate it held when the cap bound, and the bill rate no longer counts as skill.
- **StepM doesn't reject a zero alpha,** and its mean excess over 1/N after costs and tax is negative.

So the cap cut the drawdown, but the book's return above bills was too small to pass. The draw asks for the same rule in FX.

## The claim

In currencies, the capped long-only trend rule earns above dollar bills. Each of the four pairs quoted as a foreign currency in dollars (EURUSD, GBPUSD, AUDUSD, NZDUSD) is held long only while it trends up, so the book holds a foreign currency, and earns its short rate, only while that currency gains on the dollar. When it doesn't, the book sits in dollar bills.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in each of their currency forwards. The usual story is slow-moving capital and under-reaction: central banks smooth rate paths and hedgers move slowly, so a currency's trend persists. The long side of a currency trend is also the side that usually earns the higher short rate, since currencies that gain often do so with rising rates. The loser is the hedger or reserve manager who trades for reasons other than return.

In the cross-asset unit, the bill rate earned most of what the cap held back. Here the held position itself earns a short-rate gap (#1081), and sitting out is the dollar side of the same trade. So the test asks whether the trend's timing of the dollar adds anything above bills.

Against it: Menkhoff, Sarno, Schmeling and Schrimpf find currency momentum mostly in minor currencies with high costs, not in majors. `fx-majors-tsmom` and its revisions, signed rules on seven majors, are all rejected with negative Sharpe ratios.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its data end in 2009, and it was published in 2012. The backtest splits at 2009.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", reviewed in `docs/literature/currency-momentum.md`: the case against.

## The exact rule

`time-series-momentum-long-capped`'s rule, with only its tickers changed to EURUSD, GBPUSD, AUDUSD and NZDUSD. Each month, those of the four whose return over the last 252 weekday bars is positive are held long, weighted inverse to their 252-bar volatility and scaled to a gross of 1, each share capped at a third (`third: 0.3333`), with the rest in bills. Each held pair earns or pays its short-rate gap. `family: time-series-momentum`. The benchmark is the default: 1/N of the four, held long. The pairs quoted the other way (USDJPY, USDCAD, USDCHF) are left out, because with `side: long` holding them would hold the dollar, and the grammar can't invert a quote.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 on the excess over bills, a maximum drawdown no deeper than 1/N's, and a verdict of rejected, because the majors' trend was weak in `fx-majors-tsmom` and the family now counts many trials.

Refuted if the mean excess over bills after costs is 0 or less, or the drawdown is deeper than 1/N's. The verdict passes only if the DSR, over the family's trials, is at the harness's level.
