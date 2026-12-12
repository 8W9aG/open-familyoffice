# High-yield bonds while financial conditions loosen

Draw `draw-1212042415`: an explore draw for a weekly strategy in the bonds market. The draw suggested AGG, VWEHX, IEF, HYG and TLT, with Yahoo Finance prices. This thesis was written before any test.

## The claim

Each week, hold HYG, the iShares high-yield corporate bond fund, when the Chicago Fed's National Financial Conditions Index (FRED `NFCI`) fell over its last 4 weekly values. Hold three-month Treasury bills when it rose or was flat. A fall in the NFCI is a loosening of US financial conditions. The claim is that high-yield bonds earn more per unit of risk in the weeks after a loosening than after a tightening. So the rule has a higher Sharpe ratio than HYG bought and held, and a smaller largest loss.

## The mechanism

The NFCI is a weighted mean of about a hundred measures of risk, credit and leverage in money markets, debt and equity markets and banking. A rise is a tightening: spreads widen, volatility rises, and lenders lend less. High-yield issuers depend on new credit to refinance. When credit tightens, their defaults rise and their bonds lose. A tightening also takes weeks to move through the high-yield market:

- High-yield bonds trade seldom, so their marks, and so the prices of the funds that hold them, follow news slowly. `hyg-total-return-trend` uses the same slow pricing with HYG's own price.
- Bond funds that lose money see outflows, and they sell bonds into a market that has few buyers. That selling goes on for weeks after the first losses.

So a tightening that the NFCI shows in the last 4 weeks should go on to lower HYG's returns in the next week. The investors who lose to the rule are holders of high-yield funds who stay in through a tightening, and the funds that sell late into it.

The rule reads the NFCI, not HYG's own price. The NFCI also reads equity volatility, money-market spreads and bank lending, so it can show a tightening before high-yield prices do. It also contains credit spreads, so part of the signal is the momentum of credit spreads themselves. The thesis does not separate those two parts.

## The sources

- No paper in `docs/literature/` tests the NFCI against high-yield bonds. This is an explore draw built from registered data and the literature already reviewed here, with no web search (an unattended run, #1528). So the spec sets no `source`, and there is no sample end or publication date to split at.
- `commodity-etfs-financial-conditions` used the same signal, the 4-week change of the NFCI against zero, to hold commodity ETFs. It was rejected (Sharpe +0.35 against +0.50). This unit takes that rule and its parameters unchanged, and puts the credit market in place of commodities, where the mechanism is more direct. It is a new unit on a new market, not a revision of that unit, so it names no `family`. The 4 weeks and the zero line are not tuned here.
- `hyg-lending-standards`: a quarterly rule on HYG that reads the Fed's survey of bank lending standards. It holds HYG when banks tighten less than before. The NFCI is a weekly, market-wide measure of the same credit cycle.

## What the dependency graph says

The graph's build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) has no edge from `fred/NFCI` onto HYG, VWEHX or any other tradable ticker. The draw suggested edges onto HYG from VWEHX (lag 5, sign +1, daily) and from the euro-area three-month rate (lag 4, sign −1, monthly). This thesis uses none of them. There is no research report on HYG or NFCI in `docs/tickers/`.

## The exact rule

- Ticker: HYG. Benchmark: HYG bought and held (the default).
- Horizon: weekly. The rule decides at the start of each week.
- Signal: FRED's `NFCI`, weekly, as known at each decision from its vintages. Its change over `weeks` = 4: the newest known value less the value 4 weeks before it.
- Hold HYG, with all the capital, when that change is less than `zero` = 0. Hold bills otherwise.

## The result expected, and what refutes it

- Expected: a Sharpe ratio above HYG's, and a largest loss well below HYG's 35%, because the rule should be out in the second half of 2008, in March 2020 and through 2022.
- Refuted if the Sharpe ratio after costs is not above HYG's, or if the largest loss is not smaller. A weekly switch costs more than the quarterly rules above, so costs matter.
