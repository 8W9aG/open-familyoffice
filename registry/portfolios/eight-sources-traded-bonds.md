# Eight sources of return, with a bond rule at traded prices

Draw `draw-1225203254`: a revise draw for an hourly portfolio in the bonds market, on `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's first test.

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
