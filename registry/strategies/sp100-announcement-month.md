# S&P 100 stocks in the weeks around their expected results

Draw `draw-1216063652`: an explore draw for a weekly strategy in the equities market. This thesis is committed before any test.

## The claim

A stock earns more in the weeks when it is expected to announce its quarterly results than in other weeks. Each week, hold in equal shares the S&P 100 members that are in such a window. The strategy beats 1/N of the same members after costs and tax.

## The mechanism

Frazzini and Lamont (2007, #1365) report an earnings announcement premium: stocks earn more in the months when they are expected to announce. The announcement month can be predicted from the earlier announcements, so the rule needs no knowledge of the news. Their explanation is attention. An announcement draws the attention of investors who buy rather than sell, because few of them hold short positions. So demand rises before and at the announcement, and the price rises with it. A second reason is risk: results news is a risk that cannot be diversified away completely, so the holders of a stock at its announcement get paid for it.

The losers are the investors who buy on attention at the announcement and pay the higher price, and the holders who sell before the announcement to avoid its risk.

## The sources

- **Frazzini and Lamont (2007),** "The Earnings Announcement Premium and Trading Volume", NBER Working Paper 13090, literature issue #1365. No review of it is in `docs/literature/`, and this unattended run reads no external page. So this thesis gives its publication year from the citation, 2007, and gives no sample end. It does not guess one.
- **The research report on ABBV,** section 8, via `docs/tickers/ABBV.md`, with `data_through: 2026-12-09`. It proposes this idea, and says that results days moved `ABBV` three times as much as other days (section 4). That is a read of the full history of one stock, so the idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-09`, and the test counts as a trial.
- **[Post-earnings drift](../../docs/literature/post-earnings-drift.md)** and `pead-sp100-next-announcement` (rejected). That unit held the members with a positive surprise from 80 to 100 days after their last release. This unit holds every member near its release, whatever its last surprise, and it is a new family: its mechanism is the premium at the announcement, not the drift after a surprise.

## What the dependency graph says

The graph gives no edge to this rule. The ABBV report (section 4) describes the results days as events, not as edges from a series. The rule reads only each member's own release dates. It does not agree or disagree with an edge, and it names none.

## The rule

- **Universe:** the 157 tickers of `pead-sp100-sue`. A ticker is a candidate only while it is a member of the S&P 100 as known then (`member(sp100) > 0`).
- **Window:** `since(earnings)` counts the calendar days since the member's latest 8-K Item 2.02 release with a seasonal EPS change, as known then. Releases come about 91 days apart. A member is in its window when the count is from 70 to 120 days (the weeks before the next release), or from 0 to 6 days (the week of and after the release). So the strategy holds a member through its release and for about one week after.
- **Sizing:** equal weights over the members in their window, long only. Three-month Treasury bills when none qualify.
- **Horizon:** weekly.
- **Parameters:** `open_day: 70`, `close_day: 120`, `after_day: 6`. These are fixed here and are not tuned. The idea in the report uses the month of the release a year before. This rule uses the latest release a quarter before, which the grammar can read, and which also follows a company whose calendar changed in the year.
- **Benchmark:** 1/N buy-and-hold of the universe, as for the other S&P 100 units.

## The result expected, and what refutes it

About a third of the members are in their window at a time, so the strategy holds about 30 stocks. Expected: a Sharpe ratio above that of 1/N of the members, with a similar drawdown, because the premium adds return without removing the market's risk. The weekly turns cost more than buy-and-hold.

Refuted if its Sharpe ratio after costs and tax does not beat 1/N of the members, or if the deflated Sharpe ratio is under 0.95.
