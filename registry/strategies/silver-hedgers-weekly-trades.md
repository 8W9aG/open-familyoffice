# Silver for the week after the hedgers buy

## In brief

- **Claim:** Silver earns more in the week after commercial hedgers bought silver futures on net, and less after they sold.
- **Rule:** Each week, hold SLV long when the latest COT report shows the commercials' net long position rose, as a share of open interest, and short when it fell.
- **Result:** Sharpe -0.72 against SLV's +0.27 from 2006 to 2026, with a drawdown of 99.8% against 76%; rejected.

## The claim

When commercial hedgers in silver futures buy, on net, in the week of a Commitments of Traders report, silver earns more in the following week. When they sell, it earns less. So each week, hold SLV long after the latest released report shows the commercials' net long position rose, and short after it fell. The book earns more per unit of risk than holding SLV throughout.

## The mechanism

This is the short-term premium of Kang, Rouwenhorst and Tang. Over a week, most position changes come from impatient speculators who want to trade now, and the commercial hedgers take the other side. The hedgers trade against the price trend: they buy what has fallen and sell what has risen. Speculators who demand immediacy pay for it, so the price overshoots in the direction of their trade and reverts in the weeks after. A buyer on the hedgers' side earns the reversion. The ones who lose are the speculators who push the price to trade at once. This premium has the opposite sign to the slow hedging-pressure premium that soybean-hedging-pressure tested.

## The sources

- Kang, Rouwenhorst and Tang (2020), "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets", *Journal of Finance* 75(1), pp. 377–417 (RePEc's record). The publisher's page and SSRN refused the fetch. The working paper of 4 December 2016, from the conference page of the Pontifical Catholic University of Chile, was read. Its data "covers 26 commodities that are traded on four North American exchanges (NYMEX, NYBOT, CBOT, and CME) from 1994/01/02 to 2014/11/01". So the sample end is 2014-11-01, and the spec gives the publication as the year 2020.
  - The signal is the net trading measure Q: "the change in the net long position for commodity i from week t-1 to week t, normalized by the open interest at the beginning of week", for the commercials (hedgers) of the legacy report.
  - In their quintile sorts, the commodities that the hedgers bought most beat those they sold most by 0.21% in days 1–4, before the report is public, by 0.30% in days 5–10 (t = 3.62), after its release, and by 0.15% in days 11–20 (t = 1.23).
- Issue #1107 is the open literature issue for this paper.

## The exact rule

- Ticker: SLV, the iShares Silver Trust, which holds silver bullion.
- Signal series: `cftc-cot` symbol `legacy.SI`, the legacy report on COMEX silver futures: `comm_net` (commercials' long less short) and `open_interest`, in contracts. Each report is read only from its release.
- Score: Q, the change of `comm_net` from the report before (`lag` of `week: 1` report) to the latest report, over the open interest of the report before.
- Horizon: weekly. The rule acts once a week and holds to the next rebalance. The report comes out on Friday after the close, so the rule acts on the prices after it, which are the paper's days 5–10, after the release.
- Sizing: `side: sign`, all in SLV: long while Q is above 0, short while below.
- Benchmark: the default, SLV held long.

## The result expected, and what refutes it

Expected: a small edge, a net Sharpe ratio above that of SLV held long, from the reversion in the week after the speculators' trades. The paper's spread is across 26 markets and from both sides of a sort. One market, read by the sign of Q only, carries far more noise.

Refuted if the net Sharpe ratio is at or below that of SLV held long, or if the deflated Sharpe ratio is below the harness's level. SLV starts in April 2006, so about eight years are inside the paper's sample and twelve after it; the `after the source` check reads the twelve.

## The result

The harness ran the spec from 1 May 2006 to 2 December 2026, 5,181 daily bars, rebalanced once a week (`backtests/silver-hedgers-weekly-trades.json`). One trial.

| | The rule, net | SLV held long |
| --- | --- | --- |
| Return a year | -24.3% | +5.3% |
| Sharpe ratio | -0.70 | +0.27 |
| Volatility | 33.7% | 33.5% |
| Max drawdown | -99.8% | -76.3% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.001 against the level of 0.95. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs is below 0. The book is always in the market, long or short, and changes side about 21 times a year.

**Before costs.** The rule loses before costs too. An independent check outside the harness, on the same cached data, holds SLV for five days from the first close after each release, long when Q is above 0 and short when below. It gives a Sharpe ratio of -0.24 a year over the whole span, and -0.70 up to the source's sample end. Its position matches the harness's on 88% of the days. The others are the Mondays after a release, when the harness still holds the week before's side, because its weekly rule acts on Tuesday. The harness's gross loss is about 6% a year. Its costs add about 0.6% at each change of side, from its estimate of SLV's spread from daily ranges before 2024 (`open_familyoffice/costs/spreads.py`), so about 12% a year.

**After the source.** The `after the source` check splits at the sample end, 1 November 2014. Before it, over 2,143 bars, the rule's Sharpe ratio is -1.07 against SLV's +0.22. After it, over 3,038 bars, it is -0.32 against +0.41. So the edge didn't hold after the source's sample end, and it didn't hold inside the sample either.

**Did the thesis hold?** No. In silver alone, the week after the commercials bought was worse for silver, not better, inside the paper's sample and after it. The commercials' weekly trades are contrarian in the same week: Q's correlation with SLV's return over the Tuesday-to-Tuesday week of the report is -0.45. But the reversion the paper finds across 26 markets didn't come in the next week for silver. Its sign was the other way, a small continuation, and the costs of a weekly flip made it far worse.

## What it did without

- A cross-section. The paper sorts 26 futures each week, and its spread is between the quintile the hedgers bought most and the one they sold most. This rule reads one market, by the sign of Q only, so it trades every week whatever Q's size, and much of the paper's spread may be across markets, not in time. The grammar's `series` names one fixed symbol, so a rule on several ETFs can't read each one's own COT report. The soybean-hedging-pressure write-up names the same need: an operator that reads a ticker's own `legacy.<ticker>`.
- The days before the release. The paper's largest daily spread is in days 1–4 after the Tuesday measurement, before the report is public. No rule can trade those days.
- A future. SLV holds bullion, not the COMEX future that the report covers, so it pays no roll yield and its price follows the London fix. Yahoo's continuous `SI=F` has roll jumps (#464).
- The published version. The publisher's page and SSRN refused the fetch, so the working paper of 4 December 2016 was read in place of the 2020 article.

## Literature

- Issue #1107: Kang, Rouwenhorst and Tang (2020), already open. No new issue.
