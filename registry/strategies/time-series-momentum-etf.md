# Time-series momentum across six assets, with ETFs in place of continuous futures

Draw `draw-1202023642`: a revise draw for `time-series-momentum` (monthly, a strategy that holds FX). It is a new trial in that family, and `time-series-momentum` stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum`

`time-series-momentum` (SPY, TLT, GC, CL, EURUSD and BTC-USD, `side: sign`, inverse-volatility weights, gross 1) is a candidate (DSR 0.996, StepM passes), but:

- **Costs take 59% of its Sharpe ratio** before costs, over Carver's limit of a third (`trading speed`).
- **It trails 1/N** of the same assets: a mean excess of −0.000185 a period, +4.8% a year net against +9.5%.
- **Its gold and oil legs are Yahoo's continuous front months**, which splice contracts with no adjustment (#464). Each roll is a price jump that no one could trade. It enters the returns, the momentum signal and the volatility weights. `time-series-momentum-long-nofut.md` cites a drag of 8.75% a year on Yahoo's futures sleeve.

The two revisions so far each changed several things at once. `time-series-momentum-long-nofut` dropped the shorts, the futures and BTC, and widened the universe, and is a paper trade. `time-series-momentum-futures-long` changed the universe to eight futures. So no test yet isolates the futures series.

## The claim

The original rule, with only its two continuous futures replaced by ETFs that hold the same assets, costs less and earns more after costs. The futures series' roll jumps, not the rule, cause most of its drag.

## The mechanism

An ETF's price already includes its own rolls and fees, so its return is one an investor earned, and it has no splice jump. Without the jumps, the 12-month sign is a cleaner trend signal, and the 63-day volatility behind the weights isn't inflated by roll days. So the rule should flip less often, and its gold and oil legs should be sized on their real risk.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`.
- `time-series-momentum.md`'s run and `time-series-momentum-long-nofut.md`'s analysis of the futures drag.

## The exact rule

- Tickers: SPY, TLT, **GLD** (in place of GC), **USO** (in place of CL, registered in this PR), EURUSD and BTC-USD.
- Everything else is `time-series-momentum`'s: monthly; each asset long if its 252-weekday-bar return is above zero and short if below (`side: sign`); inverse-volatility weights over 63 bars; gross 1.
- Benchmark: the default, 1/N of the same six.

USO starts in April 2006, and GLD in November 2004, so the rule holds those legs only from then. USO carries its own contango cost. That cost is real, and a holder of the futures would have paid it too.

## The result expected, and what refutes it

Expected: costs at or under a third of the Sharpe ratio, a higher net Sharpe ratio than `time-series-momentum`'s 0.45, and a mean excess over 1/N closer to zero.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio is at or below 0.45. The excess over 1/N may stay negative while BTC dominates 1/N, so that alone doesn't refute the claim about the futures drag.
