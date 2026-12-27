# The drawn commodity rules under inverse-volatility weights, weekly

Draw `draw-1223021857`: an explore draw for a weekly portfolio in the commodities market. This thesis was written before any test.

The draw suggested `commodity-momentum`, `commodity-open-interest-growth`, `crypto-absolute-momentum-quarterly`, `gold-after-five-year-yield-falls`, `gold-dollar-trend` and `kalshi-macro-favourites`, with `inverse_volatility` weighting. The weighting is the draw's own.

## In brief

- **Claim:** Inverse-volatility weights give the three drawn commodity rules a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Each week, hold `gold-dollar-trend`, `commodity-momentum` and `commodity-open-interest-growth` in inverse proportion to the volatility of their positions over 252 days, with no capital for a rule in bills.
- **Result:** Sharpe -0.17 against the equal-weight book's +0.34 from 2000 to 2026, with a drawdown of 76% against 64%; rejected.

## The members

The rule that chooses the members does not read their results: every suggested strategy that trades commodities and does not act more often than weekly. They are:

- `gold-dollar-trend` (weekly): holds `GLD` while the broad dollar index is below its 126-day mean, and bills otherwise.
- `commodity-momentum` (quarterly): holds the best of `CL`, `GC`, `HG` and `SI` by 252-day return long, and the worst short, in equal halves.
- `commodity-open-interest-growth` (quarterly): holds `DBA`, `DBE`, `DBB` and `SLV` in equal shares while the open interest of eight commodity futures grows faster than its five-year mean, and bills otherwise.

`gold-after-five-year-yield-falls` acts daily, so it would make the portfolio daily. The other two suggestions trade crypto and Kalshi contracts, which are other markets. No portfolio holds any of the three members.

Each member's own backtest is rejected, and its result was known when this thesis was written: a Sharpe ratio over bills of +0.26, −0.49 and +0.36, in the order above.

## The claim

With weights in inverse proportion to each member's volatility, the three rules give a portfolio whose Sharpe ratio over cash is higher than that of each member alone in the same run.

## The mechanism

- **Three signals from three kinds of data.** The dollar's trend, the rank of past commodity returns and the growth of futures open interest come from different series. So the members should gain and lose at different times.
- **A long and short member offsets a part of the long ones.** `commodity-momentum` is short one commodity at all times. When all commodities fall, its short half can gain while the two long rules lose.
- **Equal risk keeps the wildest member small.** Crude oil makes `commodity-momentum` more volatile than the gold rule. Inverse volatility gives it less capital than equal weights would.

Who loses: hedgers who pay to sell forward, and holders of gold and commodities who stay in while the dollar rises or open interest shrinks. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

**The weak point.** The weighting gives capital only to members that hold something. When both gates are off, `commodity-momentum` gets all of the capital, because it is always in the market. It is the member with the negative Sharpe ratio. So the portfolio is never in bills, and it gives the most capital to its worst member when the other two see no reason to hold commodities.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample. So a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them: Capie, Mills and Wood (2005) (#1126), Miffre and Rallis (2007) (#1071) and Hong and Yogo (2012) (#1792).

No source tests this combination, so the spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` and of `docs/tickers/CL.md` reports no usable edge into either ticker in the latest build. The other tickers have no research report. The portfolio uses no graph edge.

## The exact rule

- **Members:** the three strategies above, each with the parameters of its registered spec.
- **Weighting:** `inverse_volatility`, with `window: 252`. At each decision, a member's volatility is that of the positions it holds now, over the last 252 daily bars. A member in bills has weight 0, and the others share its capital. No other window is run.
- **Horizon:** weekly, the finest horizon of the members. Each quarterly member keeps its positions between its own decisions, and the weights are set again each week.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

Expected: the claim does not hold. I expect these four things:

1. The portfolio's Sharpe ratio over cash is between −0.2 and +0.3, below that of `commodity-open-interest-growth`.
2. `commodity-momentum` has the largest mean weight, because it is the only member that is always in the market.
3. The mean pairwise correlation of the members' daily returns is below +0.3.
4. The verdict is `rejected`.

The claim is refuted if the portfolio's Sharpe ratio over cash is not above that of every member alone in the same run. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only commodities-weekly-drawn-rules-invvol`, once, so the ledger counts 1 trial. The data is as known at the time, from 2000-08-24 to 2026-12-16 (6,618 daily periods). The benchmark is the equal-weight book of the nine tickers, reset weekly. The record is `backtests/portfolios/commodities-weekly-drawn-rules-invvol.json`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.187 against the level 0.95, over 1 trial. StepM does not reject zero alpha. The monthly Sharpe ratio over bills is below the benchmark's, and the maximum drawdown of 76.2% is over the cap of 50%. The result is before tax, because the tax rules here don't cover shorts.

| Net of costs, full run | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **−47.6%** | **−2.4%** | **17.2%** | **−0.17** | **−76.2%** |
| `gold-dollar-trend` alone | +239.3% | +4.8% | 11.1% | +0.30 | −31.3% |
| `commodity-momentum` alone | −93.5% | −9.9% | 21.9% | −0.45 | −94.7% |
| `commodity-open-interest-growth` alone | +240.5% | +4.8% | 10.3% | +0.32 | −31.9% |
| The equal-weight book | +464.2% | +6.8% | 18.5% | +0.35 | −64.1% |
| Bills (`DTB3`) | +64.6% | +1.9% | | | 0.0% |

The members' rows are their returns alone on the portfolio's days, from the same record. The gold rule and the open-interest rule first trade in July 2006, and are in bills before. From 2006-07-05, the portfolio's Sharpe ratio over bills is −0.25, against +0.34, −0.54 and +0.36 for the members in the table's order.

**The thesis did not hold.** The portfolio beats only `commodity-momentum`, and is far below the other two members. The four expectations were right:

1. The Sharpe ratio over bills, −0.17, is in the expected range of −0.2 to +0.3, at its low end.
2. `commodity-momentum` has the largest mean weight, 0.66. The gold rule has 0.20 and the open-interest rule 0.14.
3. The mean pairwise correlation is +0.22. The members do move apart: gold and open interest +0.38, gold and momentum +0.18, momentum and open interest +0.09.
4. The verdict is `rejected`.

**Why it lost.** The weak point that the thesis named caused the loss. I split the days by whether the two gated rules held anything. This split was made after the test, so it explains the result and proves no new rule:

| Days | Number | Mean return over bills, a year | Sharpe over bills |
| --- | ---: | ---: | ---: |
| Both gated rules in bills, momentum in the market | 2,824 | −8.2% | −0.38 |
| At least one gated rule in the market | 3,513 | +1.2% | +0.08 |

On the first kind of day, the portfolio is `commodity-momentum` with all of the capital. Low correlations cannot repair that, because there is nothing to mix with. The weights add to 1 whenever one member is in the market. So a gate that goes to bills does not reduce the portfolio's risk. It moves the capital to the member that has no gate.

**Fixed thirds lost less.** The harness also ran the same members at 1/N, where a member in bills keeps its third in bills. That mix has a Sharpe ratio over bills of −0.08, a volatility of 10.1% and a drawdown of 48.6%. So it also fails, because the momentum rule loses in it too. The weighting made a bad mix worse, but it is not the only cause.

**Costs.** Costs sum to 143% of capital over the 26 years, about 5.4% of capital a year, against 97% at 1/N. The mean turnover is 2.4% a period. The portfolio's Sharpe ratio before costs is just above 0, and costs take 121% of it.

**Where it lost.** The drawdown runs from 2011-08-22 to 2021-03-08. The worst years are 2026 to 12-16 (−33.6%), 2020 (−23.3%), 2018 (−22.3%) and 2014 (−22.1%). In 2026 the momentum rule alone lost 50.4% while the open-interest rule gained 23.3%.

## What it had to do without

- **A long sample with all three rules.** The dollar index and the commodity ETFs start both gated rules in July 2006, so the first six years test one member.
- **A family for portfolios (#1554).** A revision that uses a shared pool, where a member in bills leaves its capital in bills, would be a second trial of this family.

The members' own specs list the datasets that would make them better. The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover Maillard, Roncalli and Teïletche (2010) and DeMiguel, Garlappi and Uppal (2009). Open issues cover the members' sources: #1126, #1071 and #1792. So I opened no literature issue.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −0.17 to −0.18, and the largest drawdown stays at 76.2%. The verdict stays *rejected*. The rerun has 4 fewer days than the first record, because the local store lacks them. The text above keeps the figures of the earlier run.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). The new run ends on 2026-12-22, not 2026-12-16: both are as of the same time, but the earlier run's local prices lacked the last days. The earlier run is of 2026-12-23, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.50% | -2.30% |
| Sharpe ratio, net | -0.178 | -0.166 |
| Maximum drawdown | -76.2% | -76.2% |
| Costs, of capital | 146.6% | 146.3% |
| Deflated Sharpe ratio | 0.181 | 0.197 |

The verdict does not change.
