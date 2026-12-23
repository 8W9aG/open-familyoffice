# The yen and the franc carry on after US CPI and payrolls

Draw `draw-1223004201`: an explore draw for a daily strategy in the FX market. This thesis was written before any test.

## The claim

On the day of a US CPI or Employment Situation release, the yen and the franc move against the dollar with the news. That move carries on over the next week. So a rule that holds each currency for five days in the direction of its own release-day move earns more than bills, after spreads and carry.

## The mechanism

- **The news is about US rates.** CPI and payrolls are the two monthly releases that say most about the Fed's next steps. The yen and the franc have low short rates of their own, so their price in dollars moves with the expected US rate.
- **Some of the flow is slow.** Brooks, Katz and Lustig (2018) find that US Treasury yields drift in the direction of the surprise for days after an FOMC decision. They explain it by bond-fund investors who act late and dealers with little capital to absorb the flow. If yields also drift after CPI and payrolls, the two currencies follow. Hedgers who change their hedge ratios at set dates, and carry traders who close only at a stop-loss, add to the slow flow.
- **Who loses.** The investors and hedgers who trade in the days after the release, at prices that already moved.
- **The case against.** Spot FX is one of the most liquid markets, and scheduled news can be priced in minutes. Then the release-day move holds all of the news, and nothing is left for a rule that enters a day later. Andersen, Bollerslev, Diebold and Vega (2003) study that speed (open issue #1375). Also, `haven-fx-weekly-continuation` followed every week's move in the same two currencies and was rejected. This thesis says only that a move made by scheduled news continues, not every move.

## The sources

- **Brooks, Katz and Lustig (2018), "Post-FOMC announcement drift in U.S. bond markets"**, NBER Working Paper 25127, is the main source, for the mechanism only. `metals-post-fomc-drift` records its baseline sample end, 2008-10-29, and its publication year, 2018. #1139 holds its review. It studies Treasury yields after FOMC decisions. It does not test currencies, CPI or payrolls.
- **Event studies** ([review](../../docs/literature/event-studies.md)). An event-driven rule may class an event only by what is known before the trade. Here the sign is the pair's own release-day return, known at that day's close, before the order.
- No source gives this rule. The step from yields after the FOMC to currencies after CPI and payrolls is this thesis's own.

This was an unattended run, so no web page was read. The dates above come from the write-up of `metals-post-fomc-drift`.

## What the dependency graph says

No ticker report covers `JPYUSD` or `CHFUSD`, so there is no section 4 to read. The draw suggested edges from the build of 2020-01-01. Two of them, `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1) and `USDCHF=X -> CHFUSD=X` (lag 4, sign −1), say that each currency's own move continues four or five days later. The thesis agrees with their signs. It doesn't rest on them: `haven-fx-weekly-continuation` tested them and was rejected. So the spec names no edge.

## The exact rule

- **Tickers:** `JPYUSD` and `CHFUSD`, daily. **Benchmark:** bills (`cash`).
- **Events:** `macro-calendar`'s `release.10` (CPI) and `release.50` (the Employment Situation), at 08:30 ET.
- **The release bar** is the daily bar that closes at 00:00 UTC after the release: a release came in the 24 hours before its close.
- **Score:** over the last 5 bars, the count of release bars on which the pair rose, less the count of those on which it fell.
- **Side:** long when the score is above zero, short when it is below, and bills when it is zero. When two releases fall within 5 bars and the pair moved opposite ways, they cancel.
- **Timing:** the rule acts after the release day's close, fills at the next day's close, and holds for 5 bars. So it doesn't earn the release day or the day after it.
- **Sizing:** equal shares of the pairs held, so one pair alone gets the whole book.
- **Parameters:** `day_hours: 24` and `hold: 5`, one trading week. They were set before the test, and no other value is tried.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.1 to +0.3, with a position on about half of the days.

Refuted if the net Sharpe ratio over bills isn't above zero over the whole sample, or if the mean excess over bills after 2008-10-29 isn't above zero. Also refuted if random exposure of the same size does as well (the harness's exposure test).
