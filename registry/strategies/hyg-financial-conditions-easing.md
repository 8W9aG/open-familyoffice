# High-yield bonds while financial conditions loosen

Draw `draw-1212042415`: an explore draw for a weekly strategy in the bonds market. The draw suggested AGG, VWEHX, IEF, HYG and TLT, with Yahoo Finance prices. This thesis was written before any test.

## In brief

- **Claim:** High-yield bonds earn more per unit of risk in the weeks after US financial conditions loosen.
- **Rule:** Each week, hold HYG while the Chicago Fed's NFCI fell over its last 4 weekly values, else bills.
- **Result:** Sharpe -0.02 against HYG's +0.25 from 2007 to 2026, with a drawdown of 22% against 35%; rejected.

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

## The test

`uv run python scripts/backtest.py hyg-financial-conditions-easing`, run on 2026-12-12 over 4,947 daily bars from 2007-04-17 to 2026-12-11. The spec is `registry/strategies/hyg-financial-conditions-easing.yaml`, with no code of its own. The numbers below come from `backtests/hyg-financial-conditions-easing.json`.

| | The rule, after costs | HYG bought and held |
| --- | --- | --- |
| Return a year | +1.2% | +3.7% |
| Volatility | 6.3% | 10.8% |
| Sharpe ratio | −0.02 | +0.25 |
| Largest loss | 21.8% | 35.2% |

- Verdict: **rejected**. The deflated Sharpe ratio is 0.46 against the level of 0.95, over one trial. StepM does not reject a zero alpha. The mean excess over HYG after costs and tax is negative.
- The rule held HYG for 60% of the time. In those weeks it earned less than HYG's average week, and the exposure null puts it at the 6th percentile (p = 0.94): random holdings with the same time in the market did better in 94% of draws. So the signal did not choose the better weeks. It chose slightly worse ones.
- Costs take 36% of the Sharpe ratio before costs, over Carver's limit of a third. But the rule loses before costs too: its in-market return is below HYG's.
- The largest loss is smaller, as expected, because the rule was out of HYG for much of the tightening in late 2008 and in March 2020. But it was also out for much of the rebounds that followed them. Its return fell by more than its risk, so the Sharpe ratio is lower.

## Did the thesis hold?

No. Both of its tests fail: the Sharpe ratio after costs is below HYG's, so the thesis is refuted, even though the largest loss is smaller. A tightening in the last 4 weeks did not go on to lower HYG's returns in the next week, after costs. A likely reason is that the NFCI contains credit spreads and equity volatility, so its 4-week change is high just after HYG has already fallen, when high-yield bonds are cheap and often rebound. That is the same problem that the thesis of `hyg-lending-standards` gives for a rule on the level of a credit signal. HYG's best weeks come soon after its worst, and a 4-week change of the NFCI is still positive then.

This result agrees with `commodity-etfs-financial-conditions`, which used the same rule on commodity ETFs and was also rejected. Together they do not support a weekly NFCI gate on risky assets at these parameters. The quarterly credit rules on HYG (`hyg-lending-standards`, `hyg-baa-wide-easing`) did better on the Sharpe ratio, which suggests that a credit-cycle signal needs a slower horizon than a week. That is a hypothesis for a later draw, not a result of this one.

There is no `source`, so there is no `after the source` check.

## What it had to do without

- **The NFCI's vintages start in 2017.** The harness reads the NFCI as it was known at each week from FRED's vintages. The first vintage in the pull is 2017-09-08, so for 2007 to 2017 the rule reads values as revised in 2017. The NFCI's weights are estimated again each week, so those early values are not the ones known then. That look-ahead should help the rule, and the rule still failed.
- **HYG from 2007.** The sample has two long tightenings, 2008 and 2022, and the short one of 2020. VWEHX has prices from 1980, but a mutual fund does not allow a weekly switch: Vanguard limits round trips within 30 days (`vwehx-200-day-trend-30-day-out`).
- **Estimated spreads.** HYG's quoted spreads in the registry start in 2024, so the costs before then come from a range-based estimate, which is widest in the crises around which this rule switches most.

## Datasets that would help

Recorded under `wanted` in the spec: HYG's quoted spreads before 2024, which would measure the cost of the switches in 2008 and 2020 directly. This would not change the verdict, because the rule loses before costs too.

## Literature issues

None opened. The thesis cites no outside source. The only sources it names are units in this registry.
