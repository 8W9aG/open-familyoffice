# Futures risk parity with a trend filter

Draw `draw-1204203156`: a revise draw for `futures-risk-parity-unlevered` (weekly, futures). `futures-risk-parity-unlevered` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** A 12-month trend filter, with the risk of a contract that is out kept in cash, cuts the drawdown of unlevered futures risk parity and raises its Sharpe ratio.
- **Rule:** Each week, hold ES, NQ, ZN and ZB long while each one's 252-day return is above 0, weighted inverse to their 252-day volatility and scaled down to a 7% volatility.
- **Result:** Sharpe +0.52 against the benchmark's +0.65 from 2001 to 2026, with a drawdown of 14% against 26%; candidate.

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

## The result

The test: `scripts/backtest.py futures-risk-parity-trend-filter --family`, on Yahoo's daily continuous ES, NQ, ZN and ZB futures from 2001-09-25 to 2026-12-03 (6,365 periods), with idle cash at the three-month bill rate and UK tax. The 252-day lookback starts the run on the same day as `futures-risk-parity-slow-weights`. The run also reran the family's four other members, so each counts 5 trials. All four stay rejected, and their records are committed with this one.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.499 against the level 0.95, over the family's 5 trials. StepM doesn't reject a zero alpha, and the mean excess over 1/N after costs and tax is −0.021% a period.

| Metric | This revision, net | `futures-risk-parity-slow-weights`, net | `futures-risk-parity-unlevered`, net | 1/N, this run |
| --- | --- | --- | --- | --- |
| Span | 2001-09-25 to 2026-12-03 | 2001-09-25 to 2026-12-03 | 2000-12-19 to 2026-12-03 | 2001-09-25 to 2026-12-03 |
| A year | +2.5% | +2.0% | +1.7% | +3.8% |
| Volatility | 6.7% | 6.7% | 6.5% | |
| Sharpe ratio over bills | +0.13 | +0.07 | +0.00 | +0.42 |
| Max drawdown | −12.0% | −23.2% | −22.7% | −30.1% |
| Mean gross exposure | 73% | 100% | 99% | |
| Turnover a year | about 510% | about 68% | about 137% | |
| Costs, share of capital | 46.6% | 41.5% | 42.6% | |
| DSR, over 5 trials | 0.499 | 0.366 | 0.193 | |

After the source's sample end (2009-12-31), the Sharpe ratio on the check's own basis is +0.53 against 1/N's +0.72. Before it, +0.15 against +0.13. The mean excess over 1/N after the date is below 0, so the edge didn't hold after the source. The thesis compared this with slow-weights' +0.39 after the source, but that number was split at 2010-12-31, Asness, Frazzini and Pedersen's sample end. So the two aren't on the same span, and that comparison was not a fair test.

**The thesis held against its own test.** The drawdown fell by about half, to −12.0% against −22.7% for `futures-risk-parity-unlevered`, inside the −15% that the thesis expected. The Sharpe ratio over bills rose to +0.13, above slow-weights' +0.07. Neither stated refutation happened. It is the family's shallowest drawdown, and its Sharpe ratio is second only to `futures-risk-parity-commodities`' +0.28, which holds two more contracts.

**But it still trails 1/N, and the costs grew.** 1/N of the same four contracts had a Sharpe ratio of +0.42, more than three times this rule's. The book held 73% of its gross on average, so it took less risk for a smaller return, and the Sharpe ratio rose only a little. The filter and the volatility target trade a lot: about 510% of the book a year, against slow-weights' 68%. The costs took 36% of the Sharpe ratio before costs, over Carver's limit of a third. This run doesn't separate how much of the turnover comes from the filter's flips and how much from the target's weekly rescaling. The rolls also still pay the range-estimated spread (#1659), and a future's notional still earns no bill rate here (#1129).

**What a further revision could test.** A buffer on the volatility target, so that it rescales only when the book's volatility moves well past 7%, would cut the turnover that this run shows. Carver buffers positions for this reason (`docs/literature/advanced-futures-trading-strategies.md`). The same filter on `futures-risk-parity-commodities`' six contracts would test whether it adds to the third class.

## What it did without

- **Quoted futures spreads.** Each roll pays the range estimate (#1659). Recorded `databento-cme-globex` under `wanted`.
- **The bill rate on the futures' notional.** The harness funds a future from cash (#1129). Here the cash that the filter and the target free earns the bill rate, so this rule pays less of that bias than the family's full books.
- **Adjusted futures.** Yahoo's continuous series are unadjusted, so each roll is a price jump in the returns and in the 252-day return that the filter reads (#464's warning).

## Literature issues opened

- Clare, Seaton, Smith and Thomas (2016), "The trend is our friend: Risk parity, momentum and trend following in global asset allocation", which tests risk parity with a trend filter across asset classes: #2033.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.53, against +0.30 before, and the DSR is 0.981, against 0.763. The verdict moves from "rejected" to "candidate".
