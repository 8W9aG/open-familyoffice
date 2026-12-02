# Time-series momentum, long only, with each asset capped at a third

Draw `draw-1202093335`: a revise draw for `time-series-momentum-long-only` (monthly), in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-only`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 12-month return is positive, weighted inverse to their volatility and scaled to a gross of 1. It is a candidate (net Sharpe ratio 0.64, DSR 0.997 over 6 trials), but:

- **Its drawdown was −47.8%**, deeper than the signed rule's −32.9%. It ran from 2000-03-24 to 2002-10-09, when SPY was the only one of the six trading, so the long-only book held all of it in SPY.
- **Its write-up names the cause in general:** with `side: long`, the held assets share the whole book, so a month with few uptrends concentrates the risk.
- **Its mean excess over the benchmark is still negative.**

## The claim

Capping each asset's share at a third keeps the book from concentrating when few assets trend up, with the rest of the book in bills. This cuts the drawdown well below −47.8% and keeps the net Sharpe ratio at or near 0.64.

## The mechanism

Time-series momentum sizes each asset on its own: in Moskowitz, Ooi and Pedersen, each position is scaled to its own risk, not to a share of what is left. `side: long` without a cap breaks that, so the book's risk rises exactly when trends are scarce, which is often when markets turn. A cap restores a ceiling on each asset's share. With six assets, a third binds only when two or fewer are held, so the cap changes little in most months.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts.
- `time-series-momentum-long-only`'s run.

## The exact rule

`time-series-momentum-long-only`'s rule with one addition: `cap: third`, with `third: 0.3333`. Each month, those of the six assets with a positive 252-weekday-bar return are weighted inverse to their 252-bar volatility, scaled to a gross of 1, and each share is capped at a third, with the rest in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a maximum drawdown no deeper than the signed rule's −32.9%, and a net Sharpe ratio of at least 0.60.

Refuted if the drawdown is deeper than −32.9%, or the net Sharpe ratio is below 0.60, or the deflated Sharpe ratio, over the family's trials, is below the harness's level.
