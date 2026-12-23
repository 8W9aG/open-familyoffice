# The quarterly bond rules in a capped shared pool

Draw `draw-1223160735`: an explore draw for a quarterly portfolio in the bonds market. This thesis was written before any test.

The draw suggested `haven-fx-after-es-shock-hourly`, `kalshi-cpi-gasoline-month-maker`, `soccer-loss-short` and `tlt-cross-asset-exit-unless-steep`, with `shared_pool` weighting. The weighting is the draw's own. Only the last suggestion trades bonds each quarter. It belongs to the family of `tlt-cross-asset-momentum`, a member below. The first two act each hour or trade event contracts, and the third is a bet on soccer matches. No quarterly portfolio in the registry holds only bonds, so this one takes the quarterly bond rules as a group.

## The members

The rule that chooses the members does not read their results. From each family of quarterly strategies that trade only bond funds, take the earliest member that has held a position. The later members of a family are revisions made after a result, so taking one would select on results. That gives eleven rules:

| Member | Holds | While |
| --- | --- | --- |
| `agg-easing-cycle` | AGG | the three-month bill yield is below its value six months before |
| `ief-breakeven-trend` | IEF | 10-year breakeven inflation is below its value a year before |
| `ief-real-yield-value` | IEF | the 10-year real yield is above its five-year mean |
| `ief-stock-bond-hedge` | IEF | its one-year correlation with SPY is negative |
| `tlt-cross-asset-momentum` | TLT | its one-year return is above SPY's |
| `tlt-unemployment-trend` | TLT | unemployment is above its value a year before |
| `hyg-baa-spread-value` | HYG | the Baa spread is above its five-year mean |
| `hyg-lending-standards` | HYG | banks tightened loan standards less than in the last survey |
| `hyg-uk-rate-easing` | HYG | the UK three-month rate has not risen over six months |
| `vwehx-cpi-easing` | VWEHX | inflation is slowing |
| `vwehx-curve-inversion-exit` | VWEHX | the yield curve was not inverted in the last year |

`hyg-baa-spread-value` is the second member of its family. The first, `hyg-credit-spread-value`, never held a position, because its series is too short.

**Hindsight.** Each member's own result was known when this thesis was written. Ten are rejected, and `vwehx-curve-inversion-exit` is a paper trade. Several rules were themselves written with knowledge of the falling yields of 2002 to 2020. The rule above does not remove that hindsight.

## The claim

The pool of eleven weak timing rules has a higher Sharpe ratio over bills than its bond funds held all the time, and a smaller maximum drawdown.

## The mechanism

- **Each signal is a noisy vote on one of two premia.** Six rules time the term premium (Treasuries and AGG), and five time the credit premium (high yield). They read different data: policy rates, inflation, real yields, stock returns, unemployment, spreads, bank surveys and the curve. If their errors are partly independent, the average of the votes is more accurate than one vote.
- **The two premia pay at different times.** The term rules hold bonds in recessions, when high yield defaults. The credit rules hold high yield in recoveries, when Treasuries fall.
- **A shared pool turns votes into exposure.** With a cap of 0.2, five active rules fill the capital. With fewer, the rest stays in bills. With more, all are scaled down. So the portfolio holds the most bonds when many signals agree, and few when most say no. Equal weights would hold a rule's eleventh in bills even when most of the others are active.

Who loses: holders who must keep duration or credit at all times, such as index funds, insurers and pension funds, and those who sell high yield after losses.

**The weak point.** The rules for one fund are bets on one asset. If their signals agree because they all follow one business cycle, eleven votes are only two or three. And nothing here forecasts a rise in yields such as 2022, except the inflation, unemployment and stock-bond rules.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample. The pool estimates no weights.
- Carver (2015), reviewed in `docs/literature/systematic-trading-carver.md`: combine many weak forecasts with fixed weights, and let their sum set the size of the position.
- Welch and Goyal (2008), reviewed in `docs/literature/welch-goyal-equity-premium.md`: single predictors of the equity premium mostly fail out of sample. It is a reason to expect little from each member.
- The members' own sources, as each member's spec gives them.

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

Section 4 of `docs/tickers/TLT.md` reports no usable edge into TLT in the latest build. AGG, HYG, IEF and VWEHX have no research report. Two members rest on edges of the build as of 2020-01-01: `hyg-uk-rate-easing` (`IR3TIB01GBM156N` to HYG) and `vwehx-cpi-easing` (`CPIAUCSL` to VWEHX). The portfolio uses them only through these members, and adds no edge of its own.

## The exact rule

- **Members:** the eleven strategies above, each with the parameters of its registered spec.
- **Weighting:** `shared_pool` with `cap: 0.2`. Each active member asks for 0.2 of the capital, and an idle member asks for nothing. When the requests sum to more than 1, each is scaled down pro rata. The cap is set so that five active rules, about half of the eleven, fill the capital. No other cap is run.
- **Horizon:** quarterly, as for every member.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.
- **Benchmark:** the harness's own, the members' tickers bought and held. SPY is a ticker of two members, which only read it, so the benchmark may hold it too. The write-up says whether it does.

## The result expected, and what refutes it

I expect these four things:

1. The Sharpe ratio over bills is between +0.3 and +0.6, near that of the members that trade high yield.
2. The maximum drawdown is below 20%.
3. Before 2002 only the two VWEHX rules can trade, so the exposure there is at most 0.4.
4. The verdict is `rejected` or `candidate`, not `paper trade`, because the benchmark's Sharpe ratio is hard to beat with an exposure this low.

The claim is refuted if the portfolio's Sharpe ratio over bills is not above the benchmark's, or if its drawdown is not smaller. If the first part fails only because the benchmark holds SPY, the write-up says so, and the claim still counts as refuted by the harness's test. The rule will not change after the test, whatever the result.
