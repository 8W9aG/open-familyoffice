# Time-series momentum, long only and capped, on seven major currency pairs quoted both ways

Draw `draw-1209180356`: a revise draw for `time-series-momentum-long-capped-trend` (monthly), in the `time-series-momentum` family, with the market FX. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped-trend`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-weekday-bar return is positive, weighted inverse to their volatility and scaled to a gross of 1, each capped at a third, with the rest in bills. It is rejected: its DSR is 0.882 over the family's 14 trials, under the level 0.95, and its mean excess over 1/N after costs and tax is negative. After 2009, the end of Moskowitz, Ooi and Pedersen's sample, its Sharpe ratio was 0.75 against the benchmark's 0.79.

Its only currency is EURUSD. The same rule on currencies alone, `time-series-momentum-long-capped-fx`, holds EURUSD, GBPUSD, AUDUSD and NZDUSD, and it is rejected with a Sharpe ratio of −0.22. Its write-up gives two causes:

- **It can't hold the dollar.** All four pairs are a foreign currency in dollars, so the long-only rule can only bet against the dollar. In the dollar's long rise after 2011, it sat in bills, and it earned +0.4% a year against bills' +1.8%.
- **Costs took 43% of its Sharpe ratio before costs,** over Carver's limit of a third.

That unit left out USDJPY, USDCAD and USDCHF on purpose, because with `side: long` holding them holds the dollar. This trial puts them back, so that the dollar's side of a trend is one that the book can hold.

## The claim

The capped long-only trend rule, on the seven major pairs quoted both ways, earns above dollar bills after costs, and beats `time-series-momentum-long-capped-fx`. When the dollar trends up, the pairs quoted in dollars fall out and the pairs that quote the dollar (USDJPY, USDCAD, USDCHF) come in, so the book holds the dollar against yen, Canadian dollars or francs in place of bills.

## The mechanism

Moskowitz, Ooi and Pedersen find time-series momentum in each of their currency forwards, long and short. The usual story is slow-moving capital and under-reaction: central banks smooth rate paths, and hedgers and reserve managers trade for reasons other than return, so a currency's trend persists. They are who loses to it.

A long-only rule on pairs quoted one way keeps only one side of each trend. Quoting the dollar both ways gives the long-only rule both sides of the dollar's trend against yen, Canadian dollars and francs, and the foreign side against euros, pounds, Australian and New Zealand dollars. The cap at a third and the inverse-volatility weights stay, so no one pair can dominate the book.

Against it:

- Menkhoff, Sarno, Schmeling and Schrimpf find currency momentum mostly in minor currencies with high costs, not in majors.
- `fx-majors-tsmom` and its revisions, signed rules on the same seven pairs, are all rejected with negative Sharpe ratios. This rule differs from them only in that it never sells a pair: it holds the dollar against yen only through USDJPY, and the yen against the dollar never.
- Two held pairs can partly cancel. EURUSD and USDCHF held together are close to a euro-franc cross.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its data end in 2009, and it was published in 2012. The backtest splits at 2009.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies", reviewed in `docs/literature/currency-momentum.md`: the case against.

## The exact rule

`time-series-momentum-long-capped-trend`'s rule, with its tickers changed to EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCAD and USDCHF. At the start of each month, those of the seven whose return over the last 252 weekday bars is above zero (`zero: 0`) are held long, weighted inverse to their 252-bar volatility and scaled to a gross of 1, each share capped at a third (`third: 0.3333`), with the rest in bills. Each held pair earns or pays its short-rate gap (#1081). `family: time-series-momentum`. The benchmark is the default: 1/N of the seven, held long.

## The result expected, and what refutes it

Expected: a mean excess over bills after costs above 0, a net Sharpe ratio above `time-series-momentum-long-capped-fx`'s −0.22, and a verdict of rejected, because the majors' trend was weak in `fx-majors-tsmom` and the family now counts many trials.

Refuted if the mean excess over bills after costs is 0 or less, or the net Sharpe ratio is at or below −0.22. The verdict passes only if the DSR, over the family's trials, is at the harness's level.
