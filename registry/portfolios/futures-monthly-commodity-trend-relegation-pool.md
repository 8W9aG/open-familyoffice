# Commodity premium, futures trend, platinum and relegation bets, in one pool sized from the past

Draw `draw-1220153523` (explore, futures, monthly, a shared pool). The sections before *The result* were written and committed before the portfolio's one test.

## In brief

- **Claim:** In a pool with futures trend, platinum and relegation bets at equal risk, the commodity premium sits in a mix with a Sharpe ratio over bills above +0.50.
- **Rule:** Hold four rules in one pool of capital, each sized to 2% volatility a year over its own volatility so far.
- **Result:** Sharpe +0.34 from 1997 to 2026, return +3.8% a year against bills' +2.2%, with a drawdown of 15%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --store <a clone of the portfolio store> --pull --betting futures-monthly-commodity-trend-relegation-pool`. There was one run. The record has 12,170 periods, from 1997-11-04 to 2026-12-17. The verdict is **paper trade**: the deflated Sharpe ratio is 0.985 over one trial, StepM rejects a zero alpha, and the drawdown is under the cap. The relegation member fails its own betting checks (log score, Brier score and closing line value against the closing odds), but those checks don't decide the pool's verdict.

| Net of costs | Pool |
| --- | --- |
| Return a year | +4.0% |
| Bills' return a year | +2.2% |
| Volatility a year | 4.6% |
| Sharpe ratio over bills | +0.40 |
| Maximum drawdown | 14.6% |
| Mean gross exposure | 35% |

The pool's Sharpe ratio over bills, by span, from its daily excess returns:

| Span | Sharpe ratio over bills |
| --- | --- |
| 1997 to 2026 | +0.40 |
| 2007 to 2026, after every member's warm-up | +0.39 |
| 2016 to 2026 | +0.52 |
| July 2021 to 2026 | about +0.2 |

Each member's mean share of the capital and its share of the pool's risk:

| Member | Capital used | Share of the risk |
| --- | --- | --- |
| `commodity-futures-equal-weight-index` | 11.9% | 27% |
| `time-series-momentum-futures-slots` | 17.6% | 30% |
| `platinum-cheap-against-gold` | 5.3% | 26% |
| `football-relegation-sensitive-games` | 0.02% | 17% |

The pool never asked for more than its budget, so it never scaled a request down.

**Did the thesis hold?** No. The pool's Sharpe ratio over bills is +0.40, below the +0.50 that the claim set, and below the +0.57 expected. It is also below the trend member's Sharpe ratio alone (+0.66). The sizes did share out the risk as planned: no member has more than 30% of it. But the commodity index and the relegation bets earn too little to add to the mix, and the three futures members are not independent. [The paper](../../papers/futures-monthly-commodity-trend-relegation-pool/README.md) measures this on daily returns (#3766). Correlations that the thesis took as zero give about two-thirds of the shortfall. The index and the trend sleeve move together mostly because both hold gold, copper and corn, but the record shows no clear gain without them. The trend and platinum members alone have a Sharpe ratio of +0.62. The member records in the pool match their own backtests (Sharpe ratios over bills of about +0.16, +0.61 and +0.39 for the index, trend and platinum), so no price member sat in bills because of a gap in the store.

The verdict of paper trade and the refuted claim are both true. The verdict asks whether the pool beats bills after costs with a deflated Sharpe ratio above 0.95. The claim asked for more.

## What the pool had to do without

- **Back-adjusted futures.** Yahoo's continuous front-month series roll on the provider's day. The harness back-adjusts them by ratio and charges each roll, but the roll jumps still enter each member's volatility and so its size. Recorded under `wanted`.
- **A shared start.** The trend member's record starts in 2001 and the platinum member's in 2004. The platinum rule took its first position only in January 2006, and then had 365 days of warm-up. So all four members are in the pool only from January 2007. An earlier version of this page said 2005 (#3766).

## Literature

The four members' sources are covered: Gorton and Rouwenhorst (2006) by `docs/literature/commodity-futures-facts.md`, Moskowitz, Ooi and Pedersen (2012) by `docs/literature/time-series-momentum.md`, Huang and Kilic (2019) by #2216, and Elaad, Kantor and Krumer (2018) by #1499. No new literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.1054 to 0.0829, and its one-sided p-value rises from 0.022 to 0.058, under the level of 0.10. The verdict is still "paper trade". The returns in the record and in the text above stay before tax.

**Note, 2026-12-31 (#5044): the verdict is now "candidate".** Two members were chosen because their records passed the pool test. The spec now says so with `chosen_by_results: 2026-12-20`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
