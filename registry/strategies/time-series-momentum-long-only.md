# Time-series momentum, long only, with ETFs and year-long volatility weights

Draw `draw-1202050727`: a revise draw for `time-series-momentum` (monthly, a strategy that holds crypto). It is a new trial in that line of revisions, and every earlier unit stays published unchanged. This thesis was written before any test.

## What failed so far

`time-series-momentum-slow-weights`, the best of the line so far (SPY, TLT, GLD, USO, EURUSD and BTC-USD, `side: sign`, weights inverse to 252-bar volatility), is a candidate. Its record now shows costs at 32% of its Sharpe ratio, within the limit, after #1198 gave these tickers quoted spreads. What still fails is the excess over 1/N: −0.000187 a period, with a net Sharpe ratio of 0.48 against 1/N's 0.62.

## The claim

Its short positions earn nothing and cost money. So the same rule held long only, with each asset in the book when its 12-month return is positive and out when negative, earns more, and comes closer to 1/N.

## The mechanism

Huang, Li, Wang and Zhou (2020) find that time-series momentum's profit comes from its long legs, and that its short legs aren't significant. Assets with a positive risk premium, such as stocks, bonds, gold and BTC over this sample, drift up on average, so a short position fights that drift even after a negative year. Dropping the shorts keeps the trend signal's protection, being out of a falling asset, without paying the premium away.

## The sources

- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`: the long legs earn 0.34% a month for TSM, against short legs that aren't significant.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- `time-series-momentum-long-nofut` is long only too, but it also changed the universe. So it can't say which change helped. This unit changes only the side.

## The exact rule

`time-series-momentum-slow-weights`'s rule with one change: `side: long` in place of `side: sign`. Each month, the assets among SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero are held, weighted inverse to their volatility over the last 252 bars, scaled to a gross of 1. Assets with a negative return are out. With none positive, the book is in bills. Benchmark: 1/N of the six.

With `side: long`, the held assets share the whole book, so when fewer trend up, each holds more. In the signed rule, each asset held a fixed share of the risk.

**A family.** `side` is part of the rule's shape, so this hashes to a new family, and its DSR counts 1 trial (#1217).

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than `time-series-momentum-slow-weights`'s 0.48, and a mean excess over 1/N closer to zero.

Refuted if the net Sharpe ratio is at or below 0.48, or the deflated Sharpe ratio is below the harness's level.
