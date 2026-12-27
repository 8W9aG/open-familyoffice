# The yen and the franc carry on with last week's move

Draw `draw-1213073216`: an explore draw for a weekly strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** The yen's and the franc's moves against the dollar carry on for about a week, so following last week's move beats bills.
- **Rule:** Each week, hold JPYUSD and CHFUSD in equal shares, each long after its own five-day return rose and short after it fell.
- **Result:** Return -4.6% a year against bills' +2.3% from 1996 to 2026, with a Sharpe of -0.73 and a drawdown of 83%; rejected.

## The claim

Each week, hold the Japanese yen (JPYUSD) and the Swiss franc (CHFUSD) against the US dollar, each in the direction of its own return over the last five daily bars, in equal shares. Over the span after 2020-01-01, this earns a Sharpe ratio above zero against bills, after spreads and carry.

## The mechanism

The yen and the franc are the two safe-haven currencies (Ranaldo and Söderlind 2010). Their large moves come from changes in risk appetite and in hedging: in a risk-off week, Japanese and Swiss investors bring money home and close the hedges on their foreign holdings, and carry traders close the short yen and franc positions that fund their trades. These flows do not all come on one day. Pension funds, life insurers and exporters change their hedge ratios at their own meetings and month ends, and a carry trader with a stop-loss closes only when the loss reaches it. So a move that starts in one week can carry on into the next. The investors who hedge or close late lose to the rule, because they buy or sell after the price has moved.

Against this, the pooled test of seven major pairs, `fx-majors-weekly-reversal`, found no reversal at one week: it returned +0.1% a year against bills' +2.3%. So the seven pairs, taken together, show neither a reversal nor a strong continuation. This thesis says only that the two havens continue, not every pair.

## The sources

- **The dependency graph's build as of 2020-01-01** (`all-2020-01-01`), the main source. Its sample end and its publication are both 2020-01-01. The draw suggested two of its edges:
  - `fred/DEXJPUS -> yahoo-finance/JPYUSD=X`: lag 5, sign −1, Granger, daily, q 1.5e-04. DEXJPUS is the Fed's noon New York rate in yen for one dollar, so its rise is a fall of JPYUSD. A sign of −1 then says that a yen move continues: a weaker yen five days ago predicts a weaker yen today.
  - `yahoo-finance/USDCHF=X -> yahoo-finance/CHFUSD=X`: lag 4, sign −1, Granger, daily, q 2.8e-13. USDCHF is the inverse of CHFUSD, so the edge says the same of the franc: a franc move four days ago predicts a move in the same direction today.
  - The build saw every day before 2020-01-01, so the span from then on is out of sample for both edges. The spec gives `source` with `published: 2020-01-01`.
- **Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies"** ([review](../../docs/literature/currency-momentum.md)). Currencies that rose over the last 1 to 12 months beat those that fell, across 48 currencies to January 2010, but the gain is mostly in minor currencies with high costs. It sorts across currencies by the month. It does not test one week, or the havens alone. So it is support for the direction only, not for this horizon.
- **Ranaldo and Söderlind (2010), "Safe haven currencies"**, for the havens' common behaviour. Open literature issue #1082.
- No source gives this rule. The step from the two edges to a weekly rule is this thesis's own, and no source's backtest is evidence here.

## What the dependency graph says

No ticker report covers JPYUSD or CHFUSD, so there is no section 4 to read. The thesis rests on the two edges above, from the build of 2020-01-01, and agrees with their signs. Both edges are a currency's own past move, quoted the other way up, predicting its later move. The earlier write-up `jpy-follows-gold-weekly` read the DEXJPUS edge as a likely artefact of the gap between the noon New York fix and Yahoo's close. A gap in timing would show at a lag of one day, not five, so this thesis reads it as a real continuation, and the test decides. The draw also suggested `fred/IR3TIB01USM156N -> CHFUSD=X`, which `chf-us-rate-easing` tested and rejected, `fred/DEXSZUS -> CHFUSD=X` (lag 4, sign −1), which says the same as the USDCHF edge, and `MO -> JPYUSD=X`, which has no clear mechanism. The rule names the two edges it reads and uses no other.

## The exact rule

- Tickers: JPYUSD and CHFUSD. Benchmark: bills (cash).
- Rebalance: weekly, on daily bars.
- Score of each pair: its own return over its last 5 daily bars, `return(price, 5)`.
- Hold each pair with half of the book, long when its score is above zero and short when it is below. Each pair earns or pays its short-rate gap as carry (#1081). A long yen or franc mostly pays carry, and a short one earns it.
- No parameter was tuned. Five daily bars are one week, the edges' lags of four and five days fall inside it, and the draw's horizon is weekly.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.1 to +0.3, after 2020-01-01. Both edges are daily Granger results, and such edges keep only part of their size after the build that found them (`papers/graph-edges-out-of-time/`), so a small edge is the most that is likely.

Refuted if the net Sharpe ratio over bills after 2020-01-01 is not above zero, or if the harness's verdict on that window is `rejected`.

## The test

`uv run python scripts/backtest.py haven-fx-weekly-continuation`, on 2026-12-13. It ran on daily bars from 1996-11-12 to 2026-12-11 (7,819 bars), as the first trial of its family. CHFUSD joins when its Yahoo series starts, so the first years hold only JPYUSD.

## The result

**Verdict: `rejected`.** The verdict reads only the 1,807 days after the graph's build of 2020-01-01, because the build saw every day before it (#2744). On that window the deflated Sharpe ratio is 0.405 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The mean excess over bills after costs is −0.0025% a day, below zero.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year, 1996 to 2026 | −4.6% | +2.3% |
| Return a year, before 2020 | −6.5% | +2.1% |
| Return a year, from 2020 | +2.0% | +3.0% |
| Volatility, whole span | 9.4% | 0.2% |
| Sharpe ratio, whole span | −0.73 | |
| Largest drawdown, whole span | 82.5% | |
| Largest drawdown, from 2020 | 15.7% | |

The returns by window come from the record's daily series. The rule held a position on almost every day (mean gross exposure 99.96%), and its turnover was 21% a day of the book. The harness's trading-speed check says that its return before costs is not above zero, so costs take all of its Sharpe ratio. Its beta to the market is −0.03, and the five factors and momentum explain 0.5% of its variance.

**The after-source check.** After 2020-01-01 the rule's Sharpe ratio is +0.32 against cash, but its mean excess over bills is −0.003% a day: it earned +2.0% a year while bills paid +3.0%. So the edges did not hold after the build that found them.

**Did the thesis hold?** No. It is refuted on both of its tests: the mean excess over bills after 2020 is below zero, and the verdict on that window is `rejected`. The result before 2020 is worse than the result after it. The build saw those years and found a continuation at lags of four and five days, but a weekly rule that follows the whole last week lost 6.5% a year in them. So the two daily Granger edges do not become a weekly continuation even in the sample that found them. A Granger test at one lag reads a small part of the autocorrelation, and the other lags inside a week can cancel it. This agrees with `fx-majors-weekly-reversal`, which found no weekly pattern across seven pairs.

The largest single losses were on the days of the havens' largest jumps. On 2015-01-15, when the Swiss National Bank removed its floor under the euro, the rule lost 9.0% in one day, because the franc had fallen in the week before and the rule was short it. Two pairs of false-looking JPYUSD bars in 2008 (on 2008-10-08 and 09, and 2008-12-08 and 09) move the rule by about 5% and 8% each way, but each pair almost cancels, so they do not change the result.

## What the unit had to do without

- **A clean yen series before 2011.** The data check marks 2 suspect moves in JPYUSD, and its bad-tick check marks paired jumps of up to 18% in 2008 that look like false bars. They fall before the edge window, so they do not change the verdict.
- **Carry for the early yen.** The harness found no known rate for JPYUSD in 1,444 of its 7,803 held periods, so those periods earn or pay no carry.
- **Flows.** The mechanism is about slow hedging and repatriation flows, but the rule reads only the price. The dataset below would read the flows directly.

## Datasets that would make it better

The `wanted` entry in the spec asks for Japan's weekly portfolio flows. They would let the rule follow only the weeks with large, one-sided repatriation, where the mechanism should be strongest.

## Literature

The thesis cites Ranaldo and Söderlind (2010), which open issue #1082 already covers, and Menkhoff, Sarno, Schmeling and Schrimpf (2012), which `docs/literature/currency-momentum.md` reviews. No new source was read, because this run was unattended, so no literature issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -4.55% | -4.74% |
| Sharpe ratio, net | -0.727 | -0.750 |
| Maximum drawdown | -82.5% | -83.4% |
| Costs, of capital | 64.7% | 66.0% |
| Deflated Sharpe ratio | 0.413 | 0.373 |

The verdict does not change.
