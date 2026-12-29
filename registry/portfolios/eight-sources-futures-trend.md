# Eight sources of return, with a futures member that can leave a falling market

Draw `draw-1229202117`: a revise draw for a daily portfolio in the futures market, on `eight-sources-past-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** The eight-source pool has a higher monthly Sharpe ratio when its futures member can leave a falling market.
- **Rule:** Hold the eight sources sized from the past, with a daily 50/200-day trend in six financial futures as the futures member.
- **Result:** Sharpe +1.45 from 1990 to 2026, level with its parent's, with a maximum drawdown of 7.3%; candidate.

## What this revises

`eight-sources-past-risk` holds eight strategies in one pool of capital, each sized from its own past volatility. Its write-up names a weak point: with all eight sources, from July 2021, its Sharpe ratio of 1.00 is below that of its best member alone. A pool gains little from members that lose together.

Three of its members overlap: company quality holds stocks, one member holds gold, and `futures-risk-parity-commodities-vol-target` is always long stock, bond, gold and copper futures. The pool gives each of the three two-thirds of a full share of the risk for that reason. The two earlier revisions of this eight-member pool changed the bond member and the measure of risk. Neither changed the futures member.

This portfolio changes that one member. `futures-dual-ma-trend-financial-slots` takes its place. Each day it holds each of six financial futures only while the 50-day mean price is above the 200-day mean, and bills otherwise.

## The claim

With a futures member that leaves markets in a downtrend, the pool has a higher Sharpe ratio over the bills, on monthly returns, than `eight-sources-past-risk` over the same months.

## The mechanism

- **The old member can't leave.** It is long all six contracts at all times. When stocks and bonds fall together, as in 2022, it loses on both, while company quality loses too.
- **The new member can.** Long falls take a contract's 50-day mean below its 200-day mean, and the slot goes to bills. So the member should lose less in the months when the rest of the pool loses, and its correlation with the rest should be lower.
- **Who pays.** Investors who rebalance into falling markets, and hedgers who pay to be rid of a price risk. News reaches prices slowly while they trade.

**The case against.**

- **The timing is not proven.** Random timing with the same exposure does as well in about one draw in ten (`exposure null p-value` of 0.101). The climb over all strategies keeps such a rule out, because its limit is 0.05. Huang, Li, Wang and Zhou find that such profits come mostly from the assets' mean returns.
- **The new member is long only too.** While stocks and gold rise, it holds the same contracts as the old one. A sharp fall, as in March 2020, comes before the slow signal turns.
- **It has no copper, and it has the euro.** So two things change at once: the timing and the contracts.

## The sources

- Hurst, Ooi and Pedersen (2017), `docs/literature/century-of-trend-following.md`: trend rules paid in each decade of their sample, and did well in most of the largest falls of a stock and bond portfolio. The sample ends in 2016. Its rule is long and short, and this one is long only.
- Huang, Li, Wang and Zhou, `docs/literature/time-series-momentum-is-it-there.md`, for the case against.
- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.

No source tests this pool, so there is no split at a source's date.

## What the dependency graph says

`docs/tickers/ZB.md` and `docs/tickers/NQ.md` say that the latest build has no usable edge for either. The change uses no edge, and the other seven members are as they were.

## The exact rule

- **Members:** `crypto-dollar-falling`, `kalshi-gdp-stock-quarter`, `football-odds-dispersion-named-books`, `gross-profitability-sp100`, `pre-fomc-drift-hourly`, `vwehx-lending-standards`, `futures-dual-ma-trend-financial-slots` and `gold-real-yield-shock-exit`, each by its own spec.
- **Sizes:** as in `eight-sources-past-risk`. A member's size is its target volatility over the volatility of its daily returns so far. The target is 2% a year, and two-thirds of that for company quality, futures and gold. The new member keeps the two-thirds of the one that it replaces, so that only the member changes.
- **Warm-up:** 365 days after a member's first position.
- **The pool:** a budget of 100% of the capital, and no regime gates.
- **The search:** 251 trials. The largest count in this family is the 250 of `fifteen-sources-new-listings`, and this is one more.
- **No other member, target or warm-up is tried.**

## Hindsight

- **The new member was chosen with its record known.** It is the only strategy on futures alone with the verdict "paper trade", and its Sharpe ratio is +0.74 against the old member's +0.70. So the spec sets `chosen_by_results: 2026-12-29`, and the verdict can't be above candidate.
- **Its six contracts were chosen after its parent's result was read**, as its write-up says.
- **The other seven were chosen with their records known too.**
- **I knew one fact about the mix.** `docs/analyses/portfolio-headroom.md` says that no strategy outside the live portfolio has both a Sharpe ratio of 0.7 or more and a weekly correlation under 0.15 with it. So this member's correlation with a close relative of this pool is at least 0.15. I had seen no return of this pool, and no estimate of it.

## The result expected, and what refutes it

The comparison reads `eight-sources-past-risk` on the same data, at the same time and with the same code. It uses monthly returns over the bills, net of costs, from the first full month in which both futures members have a size.

Expected: a gain in the monthly Sharpe ratio of up to 0.10, a smaller loss in 2022, and a verdict of candidate, which is the cap. The futures member has about a tenth of the risk, so a large gain isn't possible, and a gain this small can't be told from zero.

- **The claim is refuted** if the pool's monthly Sharpe ratio over those months is not above that of `eight-sources-past-risk`.
- **The mechanism is refuted** if the new member's monthly return has a correlation with the rest of the pool that is not below the old member's.

The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-futures-trend --as-of 2026-12-19T01:53:45.872555+00:00`, which is the time of the parent's record. There was one run. The record has 63,084 periods, from 1990-10-02 to 2026-12-19. Its returns are net of costs and before UK tax. The verdict is **candidate**, which is the cap for members chosen by their results. Every other check that decides the verdict passes.

I ran `eight-sources-past-risk` again on the same data, at the same time and with the same code. It gave its record exactly. Both futures members have a size from 2002-09-06, so the comparison starts in October 2002.

| October 2002 to December 2026 | This pool | `eight-sources-past-risk` |
|---|---:|---:|
| Monthly Sharpe ratio over bills | +1.59 | +1.57 |
| Daily Sharpe ratio over bills | +1.79 | +1.76 |
| Return over bills a year | +7.8% | +7.4% |
| Volatility a year, from monthly returns | 4.9% | 4.7% |
| Maximum drawdown | 7.3% | 7.2% |
| The futures member's share of the monthly risk | 15% | 17% |
| Its correlation with the rest of the pool, monthly | +0.39 | +0.36 |
| Its own monthly Sharpe ratio | +0.79 | +0.72 |

**The claim holds by its test, but the gain can't be told from zero.** The monthly Sharpe ratio is 1.589 against 1.575. The gap is 0.01, and its 95% interval runs from -0.09 to +0.11.

**The mechanism is refuted.** The new member moves with the rest of the pool slightly more than the old one does, not less: +0.39 against +0.36. The two figures are close, so the safe reading is that the change didn't lower the overlap. The new member's correlation is +0.45 with company quality and +0.47 with the gold member. For the old one, both are +0.49. A long-only trend rule holds stocks and gold in most months, which is when the pool holds them too.

This table splits the monthly Sharpe ratio. The interval is a 95% interval of the difference, from a paired block bootstrap with blocks of three months. The last two spans overlap.

| Period | This pool | `eight-sources-past-risk` | Difference |
|---|---:|---:|---:|
| October 2002 to 2008 | +1.59 | +1.77 | -0.17 (-0.40 to +0.01) |
| 2009 to 2016 | +1.61 | +1.61 | 0.00 (-0.15 to +0.13) |
| 2017 to 2026 | +1.58 | +1.47 | +0.11 (-0.05 to +0.28) |
| July 2021 to 2026, with nearly all eight sources | +1.10 | +0.96 | +0.14 (-0.07 to +0.42) |

**The order of the periods matches no steady edge.** The pool was behind up to 2008, level to 2016 and ahead after. No interval excludes zero.

**2022 went as expected.** Over the bills, this pool earned 7.2% and the old one 3.6%. The futures member lost 1.3 points of the pool's capital in place of 4.1. That year gives much of the lead since July 2021. In 2008, the new member gained 0.4 points and the old one lost 1.4.

**The loss in the pool's bad months is only a little smaller.** Take the tenth of months in which the other members did worst. The new member lost 1.0% a month in them, and the old one 2.0%. But the new member has about half the volatility, so the pool holds more of it: 0.23 of its capital at the end of the run, against 0.13. At those sizes, the losses are 0.22% and 0.26% of the pool a month.

**The pool ran short of capital less often.** It scaled its members down in 3.3% of periods, against 5.6%. The new member holds less gross exposure for the same risk, so the others keep more of theirs.

**The expectations.** The gain is under 0.10, the loss of the futures member in 2022 is smaller, and the verdict is candidate, as expected. I also expected a lower correlation, and that was wrong.

## What weakens the result

- **The new member was chosen because its record was better.** Its own monthly Sharpe ratio is 0.79 here, against 0.72. That alone can explain a gap of 0.01.
- **Two things changed at once.** The new member has the timing, and it also has the euro in place of copper. The test can't say how much each gave.
- **The timing isn't proven.** Random timing with the same exposure does as well in about one draw in ten, as the member's write-up says.
- **The members have hindsight.** All eight were chosen with these years known.
- **The full run says little.** Until 2002, the two pools hold the same members.
- **The football member still fails two checks.** Its forecasts are worse than the closing odds. These checks don't decide the verdict.

## What would change this

Don't replace the futures member of `eight-sources-past-risk` on this evidence. A trend rule that also sells short could have a lower correlation with the rest, because it would gain in a long fall, not only stand aside. This test says nothing about such a rule, and it would need its own thesis and test first.

## What it had to do without

- **Contract-level futures.** The bars are Yahoo's continuous front months, whose roll days Yahoo doesn't state. The new member's spec already lists Norgate's data under `wanted`, so this spec adds none.

## Literature

The two papers that the thesis cites have reviews in `docs/literature/`. So I opened no literature issue.
