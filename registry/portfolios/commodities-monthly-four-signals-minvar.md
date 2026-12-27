# Four commodity rules on labour, credit, gold and positioning, under shrunk minimum variance, monthly

Draw `draw-1226140705`: an explore draw for a monthly portfolio in the commodities market. This thesis was written before any test.

The draw suggested the strategies `commodities-unless-unemployment-jumps` and `polymarket-btc-weekly-momentum`, with `shrunk_min_variance` weighting. The portfolio takes the first strategy and the weighting. It leaves out `polymarket-btc-weekly-momentum` for two reasons, neither of which is its result. It bets on Bitcoin, not on commodities, and it decides each day on a weekly horizon, so the book would not be monthly.

## In brief

- **Claim:** Commodity rules on labour, credit, gold and positioning, under shrunk minimum variance, beat the best of them on Sharpe and each on drawdown.
- **Rule:** Hold the four rules at Ledoit-Wolf shrunk minimum-variance weights over 252 days; a rule in bills gets no capital, and the others share it.
- **Result:** Sharpe +0.48 against buy and hold's +0.09 from 2006 to 2026, with a drawdown of 67% against 75%; candidate.

## The members

Each member holds commodity funds long, or bills. Each one reads a different kind of information, and none reads its own funds' trend:

- `commodities-unless-unemployment-jumps` (labour, quarterly): `DBA`, `DBB`, `DBE`, `USO` and `SLV` in equal shares, unless the three-month mean of US unemployment is 0.5 points over its 12-month low and still rising. Its record is rejected (Sharpe +0.21 from 2006 to 2026). The draw suggested it.
- `industrial-commodities-lending-standards` (credit, quarterly): `DBE` and `DBB`, half each, while the Fed's survey of loan officers shows less net tightening than the survey before. Its record is candidate (Sharpe +0.43 from 2007 to 2026).
- `silver-cheap-against-gold` (relative price, monthly): `SLV` while the gold-to-silver ratio is above its three-year mean. Its record is candidate (Sharpe +0.40 from 2009 to 2026).
- `commodity-open-interest-growth` (positioning, quarterly): `DBA`, `DBE`, `DBB` and `SLV` in equal shares while the open interest of eight commodity futures has grown faster than its five-year mean. Its record is rejected (Sharpe +0.35 from 2006 to 2026).

**The choice carries hindsight.** I read a table of the results of every monthly and quarterly commodity unit before I chose the last three members, and each has a Sharpe ratio above its own benchmark's. So the spec sets `chosen_by_results: 2026-12-26`, and the verdict can be at most candidate until the returns after that date pass on their own.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance, the four rules give a book with a higher Sharpe ratio over cash than the best member alone on the same days, and a smaller maximum drawdown than each member alone.

## The mechanism

- **Commodity funds pay little when held all the time.** Gorton and Rouwenhorst (2006) find an equity-like premium up to 2004, but it is weak after 2004 (`docs/literature/commodity-futures-facts.md`). So a return above bills must come from the choice of when and what to hold.
- **The four signals fail at different times.** A jump in unemployment marks a fall in demand. A bank's easier standards mark new credit for production and trade. A high gold-to-silver ratio marks a time of high risk, when a procyclical metal should pay more. Fast growth of open interest marks new hedging demand by producers and users who expect activity to grow. They are published by different bodies at different times, so their errors should not all come together.
- **Capital goes to the rules that are in the market.** A price portfolio's weighting reads the returns of each rule's targets now. A rule that holds bills now has no spread, so it gets weight 0, and the other rules share all of the capital. So the book holds bills only when all four rules do.
- **Minimum variance then leans to the calmer holdings.** Among the active rules, it gives more to the broad baskets with `DBA` in them and less to silver alone, which has about twice their volatility.

**Why it might fail.** Three of the four rules hold `DBB` and `DBE`, and three hold `SLV`, so the rules are correlated when they are in the market together, and there is little risk to spread. The flow of capital to the active rules can also hurt: the labour rule is in the market about 89% of the time, so the book is almost never in bills. When the three other rules leave the market, all of their capital goes to the labour rule, and their exits are lost.

Who loses: holders of a fixed commodity allocation, who stay in through falls in demand and credit, and producers who pay to hedge when activity grows.

## The sources

- Ledoit and Wolf (2004), `docs/literature/honey-shrunk-covariance.md`: the shrinkage to constant correlation.
- Jagannathan and Ma (2003), `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint acts as a further shrinkage.
- DeMiguel, Garlappi and Uppal (2009), `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do not beat 1/N out of sample.
- Gorton and Rouwenhorst (2006), `docs/literature/commodity-futures-facts.md`: the premium on commodity futures.
- The members' sources: Lown and Morgan (2006) (#1628), Huang and Kilic (2019) (#2216) and Hong and Yogo (2012) (#1792).

No source tests this combination, so the spec has no `source`, and there is no split at a source's date.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` says that the latest build has no usable edge into `GLD`, and section 4 of `docs/tickers/DRTSCILM.md` says the same of `DRTSCILM`. The other funds have no report. `registry/graphs/suggested-edges.json` suggests no edge.

## The exact rule

- Holdings: the four members, each run by its own spec.
- Weighting: `shrunk_min_variance`, `window: 252` daily returns, the window of the registry's other portfolios under this weighting. It was fixed before the test and is not tuned.
- Orders are netted across the members before costs. The rest of the harness's settings are the defaults.

## The result expected, and what refutes it

Expected: the book is in the market more than 90% of the time, with a volatility of 14% to 18%. I expect its Sharpe ratio over cash to be between the labour rule's and the lending rule's, so I expect the claim to fail, because the weighting gives the capital of the rules that left to the rule that seldom leaves.

Refuted if, on the days that all members share, the book's Sharpe ratio over cash is not above the best member's, or if its maximum drawdown is not smaller than each member's.

## The result

The test: `scripts/backtest_portfolios.py --only commodities-monthly-four-signals-minvar`, on a store of its own, filled for this run. It has 5,210 daily periods from 2006-04-11 to 2026-12-24. Each member's figures in this run match its own record.

**Verdict label: candidate. The thesis did not hold.** Its Sharpe ratio is above the best member's by an amount that is within the noise, and its drawdown is larger than that of three of the four members.

Returns are net of costs and before UK tax. The Sharpe ratios are over the bill rate, from daily returns.

| 2006 to 2026 | A year | Volatility | Sharpe ratio over cash | Max drawdown | Mean weight |
| --- | --- | --- | --- | --- | --- |
| The book | +9.2% | 17.5% | +0.49 | −67.1% | |
| 1/N of the same four | +6.7% | 11.6% | +0.47 | −37.0% | 0.25 each |
| `commodities-unless-unemployment-jumps` | +3.9% | 17.6% | +0.21 | −71.6% | 0.35 |
| `commodity-open-interest-growth` | +5.3% | 11.7% | +0.36 | −32.0% | 0.40 |
| `industrial-commodities-lending-standards` | +6.5% | 13.6% | +0.40 | −29.6% | 0.16 |
| `silver-cheap-against-gold` | +7.8% | 19.8% | +0.39 | −53.9% | 0.09 |
| Buy and hold of the funds | +1.5% | 20.5% | +0.09 | −74.9% | |

- **The Sharpe test is a tie.** Over the whole record the book leads the best member, the lending rule, by 0.09, with a 90% interval of −0.26 to +0.42 (2,000 circular block bootstrap samples of 63 days). The silver rule can first trade in May 2009. From then on, when all four members can trade, the lead is 0.01 (+0.45 against +0.44), with an interval of −0.36 to +0.39.
- **The drawdown test fails.** The book fell 67.1% from 2011-04-27 to 2020-03-18, and did not pass its old peak until 2022-03-02. In that window the labour rule fell 69%, the silver rule 46%, the positioning rule 20% and the lending rule 12%. This alone refutes the claim, and it also fails the harness's cap of 50%.
- **The weighting is the cause.** At 1/N the same four rules give almost the same Sharpe ratio (+0.47) with a drawdown of 37.0%, which passes the cap. At 1/N, a rule that leaves the market takes its quarter of the capital to bills, so the mean gross exposure is 59%. Under this weighting its capital goes to the rules that stay, so the exposure is 90%. The labour rule stays through a long bear market, because US unemployment fell throughout it.
- **The rules are not independent.** From May 2009 the correlations of their excess returns are between +0.22 and +0.59, and the book's correlation with the labour rule is +0.88. So there was little risk to spread, as the thesis feared.
- **The expected cause was partly wrong.** The thesis expected the days with the labour rule alone to be poor. The book held it alone on 11.5% of days, and earned +25% a year over bills on them, with a standard error of 14 points. So the loss did not come from those days as a group. It came from the full exposure that the weighting keeps on.
- **The harness's checks.** The deflated Sharpe ratio is 0.985 over 1 trial, which does not count the choice of members. StepM rejects zero alpha. The monthly Sharpe gap over the benchmark after UK tax is 0.055, with a one-sided p-value of 0.14, above the level of 10%. Costs take 6% of the Sharpe ratio before costs. The `member selection` check fails, as it must, because no return after 2026-12-26 exists yet.
- **By period.** The book's Sharpe ratio over cash is +0.83 up to April 2009, −0.07 from May 2009 to 2015, +0.41 from 2016 to 2019 and +0.94 from 2020.

There is no `after the source` check, because the spec has no `source`.

What to take from this: this form of minimum variance does not suit rules whose value is in leaving the market. A revision should let an idle rule's capital rest in bills, as fixed weights do. It would be a new trial, chosen with this result known.

## What it had to do without

- The three members added to the draw's own were chosen with their results known, so the Sharpe ratios above are flattered by the choice.
- The funds start in 2006 and 2007, so the sample has one long commodity bear market and two US recessions. Back-adjusted futures from the 1980s are under `wanted`.

## Literature

No new issue was opened. Each source has a page in `docs/literature/` or an open issue: #1628, #1792 and #2216. No web search was made in this unattended run.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +9.19% | +9.24% |
| Sharpe ratio, net | +0.478 | +0.481 |
| Maximum drawdown | -67.1% | -67.1% |
| Costs, of capital | 33.7% | 27.5% |
| Deflated Sharpe ratio | 0.985 | 0.986 |

The verdict does not change.
