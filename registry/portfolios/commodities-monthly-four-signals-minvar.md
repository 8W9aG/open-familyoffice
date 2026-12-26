# Four commodity rules on labour, credit, gold and positioning, under shrunk minimum variance, monthly

Draw `draw-1226140705`: an explore draw for a monthly portfolio in the commodities market. This thesis was written before any test.

The draw suggested the strategies `commodities-unless-unemployment-jumps` and `polymarket-btc-weekly-momentum`, with `shrunk_min_variance` weighting. The portfolio takes the first strategy and the weighting. It leaves out `polymarket-btc-weekly-momentum` for two reasons, neither of which is its result. It bets on Bitcoin, not on commodities, and it decides each day on a weekly horizon, so the book would not be monthly.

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
