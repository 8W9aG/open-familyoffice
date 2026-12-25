# Eight sources of return, with a bond rule at traded prices

Draw `draw-1225203254`: a revise draw for an hourly portfolio in the bonds market, on `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** The eight-source pool keeps its Sharpe ratio when its bond member trades at real hourly prices, not at a mutual fund's lagged price.
- **Rule:** Hold the eight sources at equal risk, sized from the past, with a rotation between HYG, TLT and bills as the bond member.
- **Result:** Sharpe +1.47 from 2000 to 2026, with a maximum drawdown of 8.8%; candidate.

## What this revises

The write-ups of `eight-sources-equal-risk` and its revision `eight-sources-past-risk` name the same weak point. High-yield bonds carry the most: 39% of the revision's return over bills and 33% of its risk. That member, `vwehx-lending-standards`, holds VWEHX, a mutual fund with one price a day. The fund's price can lag its bonds, and then its volatility looks lower than it is. A pool that sizes each member by its volatility gives such a member too much capital.

This portfolio starts from `eight-sources-past-risk`, whose sizes don't know the future. It changes one member. `hyg-tlt-rotation-spy-volatility-hourly` takes the place of `vwehx-lending-standards`. It holds exchange-traded funds of the same two bond premia at hourly traded prices.

## The claim

The pool doesn't need the fund's lagged price. With the bond member at traded prices, the pool's Sharpe ratio over bills, on monthly returns, is at least that of `eight-sources-past-risk` over the same months.

## The mechanism

- **An honest volatility gives an honest size.** The new member's volatility is 10.2% a year in its record, against 2.9% for the old one. So at the same target of 2% a year, it gets about 0.2 of the capital, where the old one got about 0.65. The pool leans less on one source, and it scales its members down less often.
- **The credit premium is still there.** While stocks are calm, the member holds high-yield bonds and earns their spread. The loser is the holder who sells credit late, after the volatility has risen.
- **It adds duration when stocks are turbulent.** It then holds long Treasuries, if they still move against stocks. Company quality and futures lose most at these times.

**The case against.** HYG moves with stocks by the hour, and TLT is close to the bonds that the futures member holds. So the new member can overlap more with the others than a lagged fund seems to. Its own record is also weak since 2020, with a Sharpe ratio of -0.10.

## The sources

- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.
- Lo (2002), `docs/literature/statistics-of-sharpe-ratios.md`: returns that are correlated from one day to the next make a Sharpe ratio annualised from daily returns wrong. So the test here reads monthly returns.
- Campbell, Sunderam and Viceira (2017), `docs/literature/campbell-sunderam-viceira-bonds.md`: the covariance of stocks and bonds changes sign over time. The new member's own thesis rests on it.

No source tests this combination, so there is no split at a source's date.

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` says that the latest build has no usable edge into TLT. HYG has no report. The change of member uses no edge, and the other seven members are as they were.

## The exact rule

- **Members:** `crypto-dollar-falling`, `kalshi-gdp-stock-quarter`, `football-odds-dispersion-named-books`, `gross-profitability-sp100`, `pre-fomc-drift-hourly`, `hyg-tlt-rotation-spy-volatility-hourly`, `futures-risk-parity-commodities-vol-target` and `gold-real-yield-shock-exit`, each by its own spec.
- **Sizes:** as in `eight-sources-past-risk`. A member's size is its target volatility over its volatility so far. The target is 2% a year, and two-thirds of that for company quality, futures and gold. The new member has the 2% of the one that it replaces.
- **Warm-up:** a member has no size until 365 days after its first position.
- **The pool:** a budget of 100% of the capital. When the members ask for more, each is scaled down pro rata. Idle capital is in bills. There are no regime gates.
- **The search:** 102 trials. They are the 101 of `eight-sources-past-risk`, and this one.
- **No other member, target or warm-up is tried.**

## Hindsight

- **The new member was chosen with its record known.** It is the only hourly bond rule in the registry that is not rejected. So the spec sets `chosen_by_results: 2026-12-26`, and the verdict can't be above candidate until later returns pass on their own.
- **The other seven were chosen with their records known too**, as the parent's write-up says.
- **I had seen the parents' results**, but no return of this pool or of any mix with the new member.

## The result expected, and what refutes it

The comparison starts on the first full month in which the new member has a size, in 2008. It reads `eight-sources-past-risk` on the same data, at the same time and with the same code. Before that month this pool has no bond member, so the full run says little about the claim.

Expected: a daily Sharpe ratio below that of `eight-sources-past-risk`, and a monthly one near it. The bond member's share of the risk should fall below a third. The verdict should be candidate, which is the cap.

- **The claim is refuted** if the pool's monthly Sharpe ratio over those months is below that of `eight-sources-past-risk`.
- **The mechanism is refuted** if the new member gives more than a third of the pool's risk over those months.

The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-traded-bonds --as-of 2026-12-19T01:53:45.872555+00:00`, which is the time of the parents' records. There was one run. The record has 60,325 periods, from 2000-01-03 to 2026-12-19. Its returns are net of costs and before UK tax. The verdict is **candidate**, which is the cap for members chosen by their results. Every other check that decides the verdict passes.

**The claim is refuted.** The new member first has a size on 2008-07-23, so the comparison starts in August 2008. Over those months, the pool's monthly Sharpe ratio is 1.46, against 1.60 for `eight-sources-past-risk`. The gap is not a sure one: its 95% interval runs from -0.42 to +0.14.

I ran `eight-sources-past-risk` again on the same data, at the same time and with the same code. The table compares the two from August 2008.

| August 2008 to December 2026 | This pool | `eight-sources-past-risk` |
|---|---:|---:|
| Monthly Sharpe ratio over bills | +1.46 | +1.60 |
| Daily Sharpe ratio over bills | +1.55 | +1.79 |
| Return over bills a year | +7.0% | +8.0% |
| Volatility a year, from monthly returns | 4.8% | 5.0% |
| Maximum drawdown | 8.8% | 7.2% |
| The bond member's share of the risk, daily | 17% | 22% |
| The bond member's share of the risk, monthly | 20% | 36% |

This table splits the monthly Sharpe ratio. The interval is a 95% interval of the difference, from a paired block bootstrap with blocks of three months.

| Period | This pool | `eight-sources-past-risk` | Difference |
|---|---:|---:|---:|
| August 2008 to 2012 | +2.28 | +2.74 | -0.46 (-1.74 to +0.58) |
| 2013 to 2019 | +1.31 | +1.09 | +0.22 (-0.22 to +0.70) |
| 2020 to 2026 | +1.16 | +1.37 | -0.21 (-0.45 to +0.01) |

**The mechanism holds.** The new member gives well under a third of the pool's risk.

- **The fund's lag did hide risk.** From August 2008, the old member's volatility is 2.9% a year from daily returns and 4.3% from monthly ones. Its weekday returns have a correlation of +0.25 with those of the day before. For the new member, the figures are 10.9%, 11.8% and +0.02.
- **So the old pool's bond bet was larger than its size said.** By month, VWEHX gives 36% of that pool's risk, above the third that `eight-sources-equal-risk` set as its limit. The daily figure of 22% hides this.
- **An honest size did not pay for a weaker rule.** By month, the new member's own Sharpe ratio is 0.51, against 0.76 for the old one.

**Where the gap comes from.** Two years stand out. In 2009, the old pool earned 27% over bills and this one 13%. The old member held high-yield bonds while credit recovered and returned 32%. The new one returned 14%, at a much smaller size. In 2022, the old pool earned 4% over bills and this one nothing. The new member held HYG or TLT while both fell, and lost 18%.

**The expectations.** The daily Sharpe ratio is below the parent's, the bond member's share is below a third, and the verdict is candidate, as expected. The monthly gap is smaller than the daily one, 0.14 against 0.24, so part of the old pool's lead was the lag.

## What weakens the result

- **The test is weak.** With 221 months, a difference of 0.14 can't be told from zero. The result doesn't show that either member is better.
- **Two things changed at once.** The new member has another price source and another rule. So the test can't say how much of the gap is the lag. The same lending-standards rule on HYG would separate them, and `hyg-lending-standards` is that rule. It would be a new trial in this family.
- **The full run is not comparable with the parents'.** This pool starts in 2000, and has no bond member until July 2008.
- **The rerun is not the parent's record exactly.** Its Sharpe ratio over the full run is 1.41, against the recorded 1.42. The published data for company quality in 2011 and 2012 has changed since that record. Each member's monthly returns here match its own current record.
- **The football member still fails two checks.** Its forecasts are worse than the closing odds. These checks don't decide the verdict.

## What would change this

Keep `eight-sources-past-risk` as the better estimate of the pool, but read its risk from monthly returns. A size rule that reads the volatility of monthly returns, or corrects for the lag, would give VWEHX about a third less capital. That is a new trial, and it needs a change to the pool's grammar.

## What it had to do without

- **A traded price of high-yield bonds before 2007.** HYG starts in April 2007, so the test holds one credit crisis and not the five cycles that VWEHX covers. `hyg-lending-standards` already lists an index under `wanted`, so this spec adds none.

## Literature

The two papers that the thesis cites have reviews in `docs/literature/`. So I opened no literature issue.
