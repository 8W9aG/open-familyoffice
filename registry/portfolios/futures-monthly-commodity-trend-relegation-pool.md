# Commodity premium, futures trend, platinum and relegation bets, in one pool sized from the past

Draw `draw-1220153523` (explore, futures, monthly, a shared pool). The sections before *The result* were written and committed before the portfolio's one test.

## The claim

The commodity premium of Gorton and Rouwenhorst (2006) loses to bills after costs when it is held alone at a gross of 1 (`commodity-futures-equal-weight-index`: Sharpe +0.15, drawdown 62%). In one pool of capital with three other sources, each sized to the same small volatility from its own past, it becomes part of a mix whose Sharpe ratio over bills is above +0.50.

## The mechanism

- **Four sources that earn at different times.** The commodity index earns the premium for insurance that producers pay to hedgers' counterparties. `time-series-momentum-futures-slots` earns from trends in eight CME futures and sits in bills when they fall, which is when the index loses most. `platinum-cheap-against-gold` earns when platinum is cheap against gold, a relative price that the index does not hold. `football-relegation-sensitive-games` bets on teams that fight relegation on the last day, a source that has no tie to commodity prices.
- **Equal risk, not equal capital.** The index has a volatility near 15% a year, platinum near 22%, trend near 7% and the relegation bets near 2%. Equal capital would give the index and platinum almost all of the risk. Sizes from each member's own past volatility give each about the same share of the risk.
- **A shared pool.** Each member asks for capital only while it holds a position. The trend sleeve and the platinum gate are often in bills, and the relegation bets are placed on a few days each season, so the capital they don't use stays in bills and costs the others nothing.
- **Who loses:** the hedgers who pay the commodity premium, the late movers whom trend followers trade against, and the bookmakers whose odds don't price the last-day incentives.

## The sources

- **Gorton and Rouwenhorst (2006)**, *Facts and Fantasies about Commodity Futures*, the source of the index member. Its sample ends in 2004, and it was published in 2006 (from the member's spec).
- **Moskowitz, Ooi and Pedersen (2012)**, the source of the trend member (`docs/literature/time-series-momentum.md`).
- **Huang and Kilic (2019)**, the source of the platinum member.
- **Elaad, Kantor and Krumer (2018)**, the source of the relegation member.
- The pool's sizing rule is the one of `eight-sources-past-risk` (#3668, `pooling/past_sizes.py`). No source tests this mix, so the portfolio has no `source` and no after-the-source split. Each member's own record has its split.

## What the dependency graph says

The pool uses no edge of the dependency graph. Its members are fixed rules, and the pool's rule reads only their positions and their past returns.

## The suggestions not used

The draw suggested three strategies. The pool holds two of them: `commodity-futures-equal-weight-index` and `football-relegation-sensitive-games`. It leaves out `crypto-xtz-beats-bitcoin-hourly`, because it trades each hour, which doesn't fit the draw's monthly horizon, and because its drawdown was 99%. In its place the pool holds the two monthly futures rules that pass the harness's test for a shared pool (`pool_candidate` in their records): `time-series-momentum-futures-slots` and `platinum-cheap-against-gold`.

## The exact rule

- **Members:** `commodity-futures-equal-weight-index`, `time-series-momentum-futures-slots`, `platinum-cheap-against-gold` and `football-relegation-sensitive-games`.
- **Weighting:** `shared_pool`, with a budget of 1, so the pool borrows nothing. When the members ask for more than the budget, each request is scaled down pro rata.
- **Sizes:** each member's target volatility is 2% a year. Its size is the target over the volatility of its daily returns over the bills, from its first position to the day before the period starts.
- **Warm-up:** a member's size is 0 until 365 days after its first position, and its share stays in bills until then.
- **Changes:** a new size takes effect only when it is more than 5% away from the size in use. The pool pays the venue's cost of the money that each change moves.
- **No gates,** and no search: the members and the target were set once, before the test.

## Hindsight

The members were chosen with their records known: two by the draw, and two because their records pass the pool test. The pool's own sizes read only the past. Treat the result as one trial of a mix whose members are already known to earn or to lose.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of about +0.55 over the full run, with a maximum drawdown below 10%. With four members of near-zero correlation at equal risk, the pool's Sharpe ratio is about twice the mean of the members' Sharpe ratios (+0.15, +0.66, +0.43 and -0.11), which is +0.57. The pool will probably not beat the trend member alone (+0.66), because the index and the relegation bets earn less than it does.

The claim is refuted if the Sharpe ratio over bills is below +0.50, or if the verdict is rejected. The rules don't change after the test, whatever the result.
