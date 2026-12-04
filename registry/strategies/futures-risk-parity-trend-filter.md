# Futures risk parity with a trend filter

Draw `draw-1204203156`: a revise draw for `futures-risk-parity-unlevered` (weekly, futures). `futures-risk-parity-unlevered` stays published unchanged. This thesis was written before any test.

## What failed in `futures-risk-parity-unlevered`

It holds ES, NQ, ZN and ZB with weights inverse to their 60-day volatility at a gross of 1, and scales the book down to a 10% volatility. It was rejected: +1.7% a year, a Sharpe ratio over bills of +0.00, a drawdown of −22.7%, and 1/N's Sharpe ratio over the same span was +0.29. After the source's sample end (2010-12-31), its Sharpe ratio was +0.38 against 1/N's +0.67.

The family's two later members changed the weights' speed (`futures-risk-parity-slow-weights`) and added gold and copper (`futures-risk-parity-commodities`). Both stayed rejected. The write-ups found two causes:

- **Costs outside the rule.** Each roll pays a range-estimated spread (#1659), and a future's notional earns no bill rate here (#1129).
- **The mix itself.** Before costs, the four-contract book's Sharpe ratio was about 0.11. Risk parity weights Treasuries up, so the book held them at full weight through each long fall in bond prices, such as 2022's. It also held ES and NQ at full weight through 2008. No member of the family ever stood aside from a class that was falling.

## The claim

A trend filter fixes the second cause. Hold each contract only while its own past-year return is above 0, and leave the risk of a contract out of the book in cash. That rule cuts the drawdown of the family's book and raises its Sharpe ratio over bills, with the same four contracts.

## The mechanism

Time-series momentum: a futures contract's past-year excess return predicts the sign of its next month's return, in equity indexes, bond futures, currencies and commodities alike (Moskowitz, Ooi and Pedersen 2012). The cause they give is under-reaction to news at first, then over-reaction later. The losers are the investors who hold through a long fall, and the hedgers who pay a premium to move their risk. A futures price return is already an excess return over cash, so the filter reads the futures' own return, with no bill rate taken off.

Risk parity sets the size of each held contract. The trend filter decides whether to hold it. The two are close to independent. When a class falls for a year, as Treasuries did from 2021 to 2023, the filter takes it out, and the book's risk falls with it.

Two parts make the cash that the filter frees stay in cash:

- The `when` condition drops the contracts with a falling trend. The harness then shares the gross of 1 among the contracts held, so alone it would move all the risk into, say, ES and NQ.
- So the rule also scales the book down to a 7% volatility on its last 252 days, never up. With all four held, the family's 252-day book had a volatility of 6.7%, so this target seldom binds then. With only ES and NQ held, it cuts the gross to about a third, and the rest earns the bill rate. In this way, the book keeps about the risk budget of the family's full mix and puts the rest in bills. This also gives back some of the bill rate that #1129 takes from a full futures book.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum", *Journal of Financial Economics* 104(2), reviewed in `docs/literature/time-series-momentum.md`. Its sample ends on 2009-12-31, and it was published in 2012, as `time-series-momentum-bonds` gives. This is the main source, and the spec's `source`: the trend filter is the change that this revision tests.
- Asness, Frazzini and Pedersen (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`, for the risk-parity weights.
- Carver (2023), *Advanced Futures Trading Strategies*, reviewed in `docs/literature/advanced-futures-trading-strategies.md`, for the slow 252-day volatility estimate.
- The family's four runs.

## The exact rule

Each week, for each of ES, NQ, ZN and ZB:

1. Hold the contract long only when its price return over the last 252 daily bars is above 0 (`lookback: 252`, `zero: 0`).
2. Weight the held contracts inverse to the standard deviation of their last 252 daily changes (`vol_window: 252`), to a gross of 1.
3. Scale the book down to an annual volatility of 7% on its last 252 days (`target_vol: 0.07`), never up. The rest stays in cash at the bill rate.

Nothing is borrowed. `family: futures-risk-parity-vol-target`. The benchmark is 1/N of the four, held long. The parameters are set here, before the test. 252 days is Moskowitz, Ooi and Pedersen's one-year lookback, and slow-weights' window. The 7% target is just above the full book's 6.7%.

## The result expected, and what refutes it

Expected: a maximum drawdown no deeper than −15%, against −22.7% for `futures-risk-parity-unlevered` and −23.2% for slow-weights, and a net Sharpe ratio over bills above slow-weights' +0.07. After the source's sample end (2009-12-31), the Sharpe ratio on the check's own basis should be above slow-weights' +0.39. The rolls still pay the range-estimated spread (#1659). So the verdict may stay rejected against 1/N, whose Sharpe ratio was +0.42 over the same years.

Refuted if the maximum drawdown is not shallower than −22.7%, or if the net Sharpe ratio over bills is not above +0.07. The deflated Sharpe ratio over the family's 5 trials, below the harness's level, rejects the unit as usual.

A warning about the data: Yahoo's continuous futures are unadjusted, so each roll is a jump in the price (#464). A 252-day return includes four rolls, and the jumps can change its sign when the trend is weak.
