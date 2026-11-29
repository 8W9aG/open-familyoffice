# Place Your Bets? The Value of Investment Research on Reddit's Wallstreetbets

**Citation.** Daniel Bradley (University of South Florida), Jan Hanousek Jr. (University of Memphis), Russell Jame (University of Kentucky) and Zicheng Xiao (University of South Florida). `Place your bets? The value of investment research on Reddit's Wallstreetbets`. *Review of Financial Studies* 37(5), 2024, pp. 1409–1459. [doi.org/10.1093/rfs/hhad098](https://doi.org/10.1093/rfs/hhad098). Crossref gives the journal, volume, issue and pages, which match the issue. An earlier SSRN version had the title "Place Your Bets? The Market Consequences of Investment Research on Reddit's Wallstreetbets" ([doi.org/10.2139/ssrn.3806065](https://doi.org/10.2139/ssrn.3806065)). The PDF reviewed here is a manuscript dated October 2023, before the journal's typesetting. Its running head still has the earlier title. The paper names an editor and two referees, and gives no funding disclosure. The authors release no code or data.

**Status.** **Not applicable**, for a strategy. The paper finds that the signal stopped working after January 2021, and it tests no tradable strategy. Its lessons on a changed data source, and on point-in-time posts, go to #516 and to how the harness treats such signals.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 65 pages, with a text layer. I read the introduction, Sections 2 to 4 and the conclusion in full. I read Section 5 on price pressure and attention in part, and skimmed Section 6 on retail order imbalances. I didn't see the tables' layout or the figures, and I didn't read the Internet Appendix. The numbers below come from the text, which restates the tables' main estimates.

## Summary

**Claim.** Before the GameStop squeeze, due-diligence posts on r/wallstreetbets (WSB) predicted returns and cash-flow news. After it, they did not, as the forum filled with posts on short squeezes and attention-grabbing stocks.

**Method.**

- **Data.** Every WSB post from July 2018 to June 2021, scraped through the Pushshift API, which "collects new posts in almost real-time". It keeps posts that their authors deleted. The authors drop posts with no upvote beyond the author's own, to leave out posts that moderators deleted at once. Pushshift has no due-diligence reports from 13 April to 4 August 2020.
- **The signal.** Single-stock "Due Diligence" (DD) reports, which moderators check for some analysis and a clear buy or sell. The authors read each report by hand to code its ticker and its recommendation. Net DD is a stock's buy reports less its sell reports on a day.
- **Timing.** A report after trading hours takes the next trading day's date. The tests leave out the return of the report's own day (day 0).
- **The test.** Panel regressions of each stock's return over the next week or month on Net DD, across all firm-days. Controls are size, book-to-market, past returns and media sentiment, with day fixed effects. The standard errors cluster by firm and month. Non-research WSB posts and Seeking Alpha (SA) reports are the comparisons.
- **The break.** The GameStop event is 13 January 2021, its first day of extreme returns and volume. Pre-GME is July 2018 to 12 January 2021, and post-GME is 14 January to June 2021.
- **The cause.** A word list for price-pressure posts, such as "squeeze" and "short interest", built from about 100 reports that the authors read. Two measures of attention are the prior day's absolute return and the stock's recent WSB posts.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Sample | DD reports, firms, share that are buys (Table 1) | 5,015 reports, 906 firms, 88% buys |
| Reports per user | WSB against SA | 1.32 against 10.98 |
| Return per extra net buy report, pre-GME | One week, one month, full sample (Table 3) | 1.11%, 5.17% |
| The same, without GME and AMC | One week, one month | 0.91%, 2.33% |
| Post-GME, one month | Full sample, and without GME and AMC | −0.13% and −1.12%, neither different from zero |
| Return on the report's own day | Day 0, full sample (Table 4) | 0.88% |
| Pre-GME, by quarter of 2020 | One month, without GME and AMC (Figure 3) | 2.14% to 3.92% |
| Post-GME, by quarter | Q1 and Q2 of 2021, the same | −1.57% and −0.36% |
| Beating the earnings consensus | An extra buy report within five days of earnings, pre-GME (Table 7) | +4.22 points, against a mean of 60% |
| Share of price-pressure reports | Post-GME against pre-GME (Table 8) | +19.4 points, about +165% |
| Share of high-attention reports | Pre-GME against post-GME | 32.5% against 57.1% |
| WSB users | July 2018 against June 2021 (Figure 1) | 500,000 against 10.7 million |

## Where the claims go beyond the evidence

**The paper tests no tradable strategy.** Every result is a regression coefficient per report, over firm-days. The paper builds no portfolio and reports no Sharpe ratio, drawdown, turnover or cost. The covered stocks are young and volatile, with high short interest, so spreads and borrowing costs can be high. The authors say so for the retail-trading results: whether this "translates into better (or worse) trading performance" needs account-level data.

**A short pre-GME sample, and a gap in it.** The pre-GME period has 837 reports before the pandemic and 1,513 after it. Almost four months of 2020 are missing from the data. The authors grant that "the pre-GME time series is relatively short", and that they can't tell whether the result generalises.

**One break, dated by the event itself.** The split at 13 January 2021 is natural, but only hindsight gives its date. The estimates are stable in each quarter of 2020 and fall sharply after the break. That supports a break, not a slow decay. Still, a reader in real time could not have known the date.

**The authors built the word list on the sample.** The price-pressure words came from reading about 100 of the same reports. The test of the post-GME shift then uses the list on the whole sample.

**Hand coding.** The authors coded each report's ticker and recommendation by hand, because users mistype tickers, some on purpose. The coding is not released, so the signal can't be rebuilt from the paper.

**An inconsistency in the count.** The introduction gives 5,050 DD reports, and Section 2.3 and Table 1 give 5,015.

**Credit.** The authors test the obvious other stories: the pandemic, price pressure with a later reversal, and a decline across all social media. They find none explains the result. They compare WSB with Seeking Alpha over the same period, and with Seeking Alpha's own longer history.

## Use in this repo

**A signal whose source changed (point 1).** The paper's signal is not a stable property of the market. It is a property of a forum, and the forum changed when 10 million users joined. A backtest from 2018 to 2021 would average a signal that worked with one that didn't, and report that it works. The harness already guards against a strategy that decays after publication (`strategy-decay.md`, `post-publication-decay.md`). A changed source needs one more rule: when a strategy's data source changes in a known way, score it only on data after the change. Report the earlier data separately, and say so. The regime model of #328 fits regimes of the market from public factors, so it would not detect a change in a forum's users. The source's own history would show it, such as the users per month in the paper's Figure 1. That rule is a view here, not a decision. It would change how the harness chooses a strategy's sample. So it is a question for the maintainer, if a strategy ever uses a source like this.

**Point-in-time posts (point 2).** The paper used Pushshift, which collected posts within moments of posting and kept those that their authors later deleted. That is close to point in time, but not exactly. A reader in real time saw a deleted post only until its deletion. The upvote filter also uses a count that grew after posting. A backtest here would need each post's text and time as first collected, and its deletion time. #516 reviews whether the project can get such data now, and I added the paper's data choices to it as a comment.

**The strategy (point 3).** The paper's test suggests a rule, though the paper never runs it. Buy each stock with a net buy DD report at the close of the report's day. Hold it 21 trading days, at equal weights, beside the regression's controls. Before 2021 that earned about 2.3% a month per report outside GME and AMC, before costs. After January 2021 it earned nothing. So a unit built now would test a signal with no edge in the latest data. It would also need hand coding or a classifier for each report, and every choice in that classifier is a trial (#7). For these reasons, I haven't added it to #425.

**Against the other text work (point 4).** `loughran-mcdonald-dictionaries.md` shows that a word list must suit its domain. The paper's price-pressure words are such a list, but built from its own sample. `lazy-prices.md` finds slow drifts after changes in 10-K text, a source whose authors and rules stay the same. WSB is the opposite case: the source's authors changed, and the signal went with them. `narrative-economics.md` describes stories that spread like epidemics. The GameStop story is an example: it brought the users who changed the forum. #512 reviews Barber et al. on Robinhood users who buy attention-grabbing stocks, the behaviour that the paper finds in post-GME reports.

**For the maintainer.** One question, for later. If a strategy ever uses a source whose users or rules change, should the harness score it only on data after the latest known change? No strategy needs it now.
