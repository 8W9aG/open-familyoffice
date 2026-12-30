# Eight sources of return, with prediction-market bets on three kinds of release

Draw `draw-1229234619`: a revise draw for an hourly portfolio in prediction markets, on `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** The eight-source pool has a higher monthly Sharpe ratio when its prediction-market bets are spread over three kinds of release.
- **Rule:** Hold the eight sources sized from the past, with one part of the risk split between Kalshi rules on GDP, the Fed and consumer prices.
- **Result:** Sharpe +1.43 from 1990 to 2026, level with its parent's, with a maximum drawdown of 7.3%; candidate.

## What this revises

`eight-sources-equal-risk` holds one prediction-market strategy, `kalshi-gdp-stock-quarter`. Its bets are on the quarterly GDP release only, and it had bets on 19 quarters. Three of those quarters gave 86% of its profit. So one of the pool's eight sources rests on very few separate events. With all eight sources, from July 2021, the pool's Sharpe ratio of 1.19 is also well below its 1.79 from 2000 to 2015.

This portfolio starts from `eight-sources-past-risk`, the revision whose sizes don't know the future. The earlier revisions of this pool changed the bond member, the futures member and the measure of risk. None changed the prediction-market source.

Here, three strategies share that source's one part of the risk. Each bets on another kind of release: GDP, the Fed's decision, and consumer prices.

## The claim

With its prediction-market risk spread over three kinds of release, the pool has a higher Sharpe ratio over the bills, on monthly returns, than `eight-sources-past-risk` over the same months.

## The mechanism

- **One idea, three events.** Kalshi's markets are thin, and can be slow to take in what a deeper market already shows. Each member reads one price from outside Kalshi: stocks for GDP, Treasury bill yields for the Fed, and retail gasoline for consumer prices. The loser is the trader who leaves an old price in the market, or who bets without reading the outside price.
- **The errors should be separate.** A GDP print, a Fed decision and a price index settle on different days and on different facts. So a wrong bet on one says little about the next, and three small bets lose less together than one large bet.
- **The total risk target doesn't rise.** Each of the three has a target of 2% divided by the square root of three. If they are uncorrelated, they have together the 2% of the one member that they replace.

**The case against.**

- **The two new members were rejected on their own.** Neither passes the deflated Sharpe ratio, and the Fed rule fails the check on its excess too. It returned 4.1% a year against 3.7% for bills. A weak member takes risk from a better one.
- **The GDP member is the one that passed.** This pool gives it 58% of its old target.
- **The source is a small part of the pool.** It has about a seventh of the risk, and only since 2022, so even a good change moves the pool little.
- **Each needs capital.** Low volatility gives a large size, and three such members can ask for more of the shared budget.

## The sources

- Wolfers and Zitzewitz (2004), `docs/literature/prediction-markets-survey.md`: a prediction market lagged deeper financial markets in taking in news. It was published in 2004.
- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.

No source tests this pool, so there is no split at a source's date.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from the Fed markets, because the series has no price. `KALSHI-GDP` and `KALSHI-CPI` have no report. The change uses no edge, and the other seven members are as they were.

## The exact rule

- **Members:** the seven other members of `eight-sources-past-risk`, `kalshi-gdp-stock-quarter`, `kalshi-fed-bill-lead` and `kalshi-cpi-gasoline-momentum`, each by its own spec.
- **Sizes:** as in `eight-sources-past-risk`. A member's size is its target volatility over the volatility of its daily returns so far. The targets are 1.1547% a year for each of the three Kalshi members, 1.3333% for company quality, futures and gold, and 2% for the rest.
- **Warm-up:** 365 days after a member's first position.
- **The pool:** a budget of 100% of the capital, and no regime gates.
- **The search:** 348 trials. The largest count in this family is the 251 of `eight-sources-futures-trend`. I also read the records of all 96 Kalshi strategies in the registry before I chose, and this pool is one more.
- **No other member, target or warm-up is tried.**

## Hindsight

- **I chose the new members with their records in view.** The rule of choice was one strategy for each kind of release that reads a price from outside Kalshi. For the Fed, it is the first rule on bill yields, and not a later revision with a better record. For consumer prices, it is the first rule on gasoline, and not its revision on the month's adjusted price. The gasoline rule still has one of the better records of the 96. So the spec sets `chosen_by_results: 2026-12-30`, and the verdict can't be above candidate.
- **The other eight were chosen with their records known too.**
- **I had seen no return of this pool**, and no correlation between the three Kalshi members.

## The result expected, and what refutes it

The comparison reads `eight-sources-past-risk` on the same data, at the same time and with the same code. It uses monthly returns over the bills, net of costs, from the first full month in which all three Kalshi members have a size.

Expected: a change in the monthly Sharpe ratio between -0.05 and +0.10, correlations near zero between the three, and a verdict of candidate, which is the cap. A gain this small can't be told from zero on about 50 months.

- **The claim is refuted** if the pool's monthly Sharpe ratio over those months is not above that of `eight-sources-past-risk`.
- **The mechanism is refuted** if the mean of the three correlations between the Kalshi members' monthly returns is above 0.2, or if the three together have a monthly Sharpe ratio in the pool that is not above the GDP member's alone.

The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-three-releases --as-of 2026-12-19T01:53:45.872555+00:00`, which is the time of the parent's record. A first start stopped before any result, because the store had no calendar of consumer-price releases. I added the calendar, and then there was one run. The record has 63,085 periods, from 1990-10-02 to 2026-12-19. Its returns are net of costs and before UK tax. The verdict is **candidate**, which is the cap for members chosen by their results. Every other check that decides the verdict passes.

I pooled the same runs of the members again under the spec of `eight-sources-past-risk`. That gave its record, to the record's rounding. Each member's returns also match its own record, with a largest gap of 0.002% in one day. All three Kalshi members have a size from 2023-02-01, so the comparison starts in March 2023 and has 46 months. The last one ends on 19 December 2026.

| March 2023 to December 2026 | This pool | `eight-sources-past-risk` |
|---|---:|---:|
| Monthly Sharpe ratio over bills | +0.97 | +0.93 |
| Daily Sharpe ratio over bills | +1.01 | +0.96 |
| Return over bills a year | +4.9% | +4.5% |
| Volatility a year, from monthly returns | 5.0% | 4.8% |
| Maximum drawdown | 6.1% | 5.9% |
| Prediction markets' share of the monthly risk | 20% | 14% |
| Prediction markets' monthly Sharpe ratio in the pool | +1.00 | +1.02 |

**The claim holds by its test, but the gain can't be told from zero.** The monthly Sharpe ratio is 0.967 against 0.935. The gap is 0.03, and its 95% interval runs from -0.35 to +0.42, from a paired block bootstrap with blocks of three months.

**The mechanism is refuted, by a small margin.** The thesis set two conditions, and either one alone refutes it.

- **The errors are separate, as expected.** The mean of the three correlations is -0.06, far below the limit of 0.2. No pair is above zero.
- **But the three together are no better than the GDP rule alone.** Their monthly Sharpe ratio in the pool is 1.00, and the GDP member's is 1.02. The thesis needed a higher one.

**The Fed rule used up what the spread gained.** This table shows each member over bills in the same months. The return is its part of this pool's return.

| Kalshi member | Its own monthly Sharpe ratio | Return in the pool a year |
|---|---:|---:|
| `kalshi-gdp-stock-quarter` | +1.02 | +1.0% |
| `kalshi-fed-bill-lead` | -0.29 | -0.3% |
| `kalshi-cpi-gasoline-momentum` | +0.91 | +1.3% |

Low correlation helps only when each part earns something. Bets on consumer prices did, and bets on the Fed didn't.

**The gain came from two of four years.** This table gives each pool's return over bills, and the parts that the Kalshi members gave.

| Year | This pool | `eight-sources-past-risk` | GDP here | Fed here | Consumer prices here | GDP in the old pool |
|---|---:|---:|---:|---:|---:|---:|
| 2023, from March | +3.8% | +2.5% | -0.1% | -0.8% | +2.0% | -0.2% |
| 2024 | +4.7% | +4.6% | 0.0% | +0.1% | 0.0% | 0.0% |
| 2025 | +13.1% | +15.8% | +3.7% | -0.3% | +0.3% | +6.4% |
| 2026 | -2.9% | -5.5% | +0.1% | 0.0% | +2.8% | +0.2% |

The gasoline rule paid in years when the GDP rule did not, and the smaller GDP size cost 2.7 points in 2025. So the spread made the source less dependent on one year. Each rule still earned nearly all of its profit in one or two years.

**The expectations.** The change in the monthly ratio is between -0.05 and +0.10, the correlations are near zero, and the verdict is candidate, as expected. I expected the total risk of the source to stay the same. The three have a volatility of 2.0% a year together, as their targets say, but the GDP member alone had 1.6% in the old pool. So this pool also takes a little more risk from the source.

## What weakens the result

- **The test is weak.** It has 46 months and a gap of 0.03. It can't show that either pool is better.
- **The gasoline rule was chosen with its record known.** It was one of the better of 96 Kalshi rules. That alone can explain the gap.
- **The full run says almost nothing.** Until 2022, the two pools hold the same members.
- **Fills are few.** The replay fills an order only at a later trade on its side. The write-ups of the three rules give the details.
- **The football member still fails two checks.** Its forecasts are worse than the closing odds. These checks don't decide the verdict.

## What would change this

Don't replace the prediction-market member of `eight-sources-past-risk` on this evidence. To spread the source can still be right, but each added rule must earn a return on its own first. The Fed rule had not. A pool of the GDP and consumer-price rules only would now be a choice made after this result. So it needs returns from after 2026-12-30 to test it.

## What it had to do without

- **Kalshi's historical order book.** With it, orders could fill at the quotes. All three Kalshi members already list it under `wanted`, so this spec adds none.
- **A longer record.** Kalshi's markets start in 2021, and each member's first year has no size.

## Literature

The paper that the thesis cites has a review in `docs/literature/`. So I opened no literature issue.
