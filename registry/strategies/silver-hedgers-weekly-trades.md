# Silver for the week after the hedgers buy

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
