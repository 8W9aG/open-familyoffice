---
ticker: COT-6E-TFF
written: 2026-12-23T17:45:00Z
quarter: 2026Q4
data_through: 2026-12-18
driver: ""
summary: >-
  The CFTC's count of euro futures positions by type of trader, from the Traders in Financial
  Futures report. Nobody can trade it, and its profile reads the net position of leveraged
  money, such as hedge funds. Leveraged money was net short 79,224 contracts on 2026-12-18,
  after it sold through a quarter in which the euro fell. The one rule here that reads this
  report follows the asset managers instead, and it lost money.
sources:
  - "Registry dataset cftc-cot, symbol tff.6E (1,070 reports released from 2006-06-16 to 2026-12-18)"
  - "Registry dataset cftc-cot, symbol legacy.6E (the same 1,070 releases, for the comparison in section 3)"
  - "The CFTC's public reporting API, the source of cftc-cot, read on 2026-12-23 for the dates of the reports from 2026-11-01"
  - "Registry dataset yahoo-finance, series 6E=F"
  - registry/tickers/COT-6E-TFF.yaml
  - registry/tickers/COT-6E.yaml
  - registry/tickers/6E.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - "backtests/*.json for the units in section 6"
  - "EURUSD.md, section 7, for the euro's moves and the decisions of the FOMC and the ECB"
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/fx-liquidity.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
---

## 1. What it is

`COT-6E-TFF` is the open interest of the euro FX future, split by type of trader (`registry/tickers/COT-6E-TFF.yaml`). It comes from the Traders in Financial Futures (TFF) report of the Commodity Futures Trading Commission (CFTC). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `6E`, which trades on CME at 125,000 euros a contract (`registry/tickers/6E.yaml`).

**Definition.** The report is futures only (`open_familyoffice/data/macro/cot.py`). It has five groups of traders: dealers (`dealer`), asset managers (`asset`), leveraged money (`lev`), other reportables (`other`) and non-reportable traders (`nonrept`). Each has its long and its short positions, and the first four have spreads too. Our fetcher adds a net, long less short, for each of the first four. The ticker's `value_field` is `lev_net`, so the numbers block in section 4 reads the net position of leveraged money.

**An identity.** Each long contract has a short on its other side, so the five groups' nets add to zero. On 2026-12-18 they were −79,224 for leveraged money, +241,819 for asset managers, −190,456 for dealers, −9,971 for other reportables and +37,832 for non-reportable traders. So no group can sell unless another buys.

**Release.** The usual report gives the positions of a Tuesday. It comes out on the Friday after it at 15:30 ET, or later in a holiday week (`registry/datasets/cftc-cot.yaml`, <https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). The release days come from the CFTC's schedule page (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>), as `open_familyoffice/data/macro/cot_calendar.py` records them. The week of 2026-12-14 broke this pattern (section 3).

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. The report has no seasonal adjustment.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its TFF report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `tff.6E`, from the CFTC's public reporting API. The same dataset gives the legacy report for the euro from 1999 as `COT-6E` (`legacy.6E`), with commercial and non-commercial traders.

**History.** Our copy has 1,070 reports, released from 2006-06-16 to 2026-12-18.

**Backfill.** The CFTC published the TFF history back to June 2006 only on 2010-12-03 (`open_familyoffice/data/macro/cot.py`). So a rule can't know any report before that day: 234 of our bars carry that one time as the time they became known. A backtest on this series starts in December 2010, not in 2006.

**Two reports in one week.** The API gives reports for Monday 2026-12-14 and Wednesday 2026-12-16, and none for Tuesday 2026-12-15. The store has them at releases of Wednesday 2026-12-16 and Friday 2026-12-18. The other markets that we checked, such as `NQ`, `ES` and `GC`, have the same two bars. This run read no web pages, so it can't say whether this is a new schedule or one unusual week. A rule that counts its window in reports, such as 156 reports for three years, gets a shorter window if it continues. #3979 follows this up.

**Gaps.** The numbers block counts four gaps of more than 21 days: 2013-09-27 to 2013-10-25, 2018-12-21 to 2019-02-01, 2023-01-27 to 2023-02-24 and 2025-09-26 to 2025-11-19. The dataset names the shutdowns of 2013, 2018-19 and 2025, and the ION incident in 2023, as the causes. After a gap the missed reports came out in a short time. When several came out at one time, the bar holds the latest. So a change across a gap can cover more than one week.

**Point in time.** A bar is at its release, not at the day of its positions. So the "Day of week" table of section 4 shows release days. Most are Fridays, and the Mondays are mostly holiday weeks.

**What our copy can't show.**

- **The rest of the currency market.** The report covers futures on one exchange. Positions in spot, forwards, swaps and options are not in it, so it is not the whole position of any group.
- **The traders' reasons.** The report gives the CFTC's class of each trader, not the purpose of a position. A leveraged fund that is short futures can be long euros elsewhere.
- **The two classes of speculator.** The legacy report's non-commercial group is not the same as leveraged money. From one report to the next, its net and `lev_net` have a correlation of 0.78. A rule on one is close to a rule on the other, but not equal to it.
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** `eurusd-asset-manager-flow` lists two under `wanted`. One is the TFF reports of the other CME currency futures, which are free. The other is CLS Group's FX flows by type of customer, which are paid and cover spot and forwards.

## 4. How it behaves

The numbers block reads `lev_net`, the net position of leveraged money, in contracts. Its "changes" are the change from one report to the next.

**Level.** Leveraged money was net short in 643 of the 1,070 reports. The highest net long is 93,501 contracts on 2007-05-18. The record net short is 170,230 on 2015-03-27. As a share of open interest, the extremes are +40% on 2007-09-21 and −48% on 2010-04-02. The open interest grew from a mean of about 208,000 contracts in 2007 to about 855,000 in 2026. So the same number of contracts is a much smaller share now: −79,224 on 2026-12-18 was −9.4% of open interest. A rule that compares levels over many years must divide by open interest.

**Largest fall.** The numbers block gives 263,731 contracts, from 2007-05-18 to 2015-03-27, and the series has not come back to its high. It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is −114 contracts a report, and the standard deviation is 12,027. The skew is 0.00 and the kurtosis is 4.16, against 3 for a normal distribution. The Hill tail exponents are 3.23 ± 0.44 for falls and 2.93 ± 0.40 for rises. So large changes come more often than under a normal distribution, and in both directions alike. The largest fall was 49,297 contracts on 2013-11-15, soon after the 2013 shutdown's catch-up. The largest rise was 44,801 on 2020-03-20, between two releases in which `6E` fell from 1.107 to 1.066.

**Persistence.** The lag-1 autocorrelation of the changes is +0.13, against a standard error of 0.031. So a week of selling tends to be followed by some more selling, but the link is weak. At lags 5 and 21 it is −0.05 and 0.00. The size of the changes persists more: the absolute changes have +0.14, +0.06 and +0.10 at the same lags.

**Calendar.** October has the lowest month mean, −2,674 ± 1,212, about 2.2 standard errors below zero. With twelve months to look at, one such month is no surprise. The next is May, 1.4 standard errors below zero. The day-of-week means show release days, and none is clear of its error.

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, no mean change is more than about 1.04 standard errors from zero. Condition 3 has only 21 reports.

**Benchmarks.** The correlations of the changes are −0.02 with SPY, −0.01 with AGG, −0.05 with GLD and +0.06 with BTC-USD. The beta to GLD is 1.8 standard errors below zero, and the others are nearer to zero.

**Who is on the other side.** The changes of `lev_net` have a correlation of −0.73 with those of the dealers' net, and of only +0.05 with those of the asset managers' net. So leveraged money trades mostly against the dealers, and the asset managers' trades are a separate flow.

**Regimes.** The yearly means show five spans:

- **2006 and 2007:** net long in every report, with a mean of 54,688 contracts in 2007.
- **2008 and 2009:** near balance, with means of 1,500 and 8,104.
- **2010 to 2016:** mostly short, in 283 of 364 reports. The mean was −82,859 in 2012 and −105,013 in 2015, and every report of 2015 and 2016 was net short. The record short came when `6E` closed at 1.092, against 1.352 at the record long of 2007.
- **2017 to 2022:** short on average in every year, with a mean of −94,713 in 2019 and between −17,000 and −35,000 in the other years. The asset managers' net long grew from a mean of 91,053 in 2017 to 305,245 in 2021, and the dealers took the other side.
- **2023 to 2026:** near balance. The yearly means are between −19,724 and +12,690, and the sign changed often.

## 5. What drives it

- **Carry.** A currency with a lower short rate costs money to hold. Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies, among other markets ([review](../literature/carry.md)). In our data the US rate is above the euro rate ([EURUSD](EURUSD.md), section 1). So funds that follow carry would be short the euro.
- **The unwind of carry trades.** Menkhoff, Sarno, Schmeling and Schrimpf find that carry loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). Then funds close their positions. The rise of 44,801 contracts on 2020-03-20 is a closed short in such a time, though one week proves nothing. Brunnermeier, Nagel and Pedersen (2008) on carry trades and currency crashes is an open issue (#1612).
- **Trend.** Past currency winners beat losers before costs, but on developed currencies the gain after spreads is small ([review](../literature/currency-momentum.md)). Funds that follow a trend sell after a fall, so their position can follow the price and not lead it.
- **Speculators and hedgers.** Tornell and Yuan (2012) ask whether positions in currency futures inform the spot rate. Their paper is the source of `eurusd-speculator-extremes`, and its review is an open issue (#1800).
- **Order flow.** Evans and Lyons (2002) on order flow and exchange rates is an open issue (#3330). A change in a futures position is a slow and partial view of that flow.
- **Liquidity.** Dealers take the other side of leveraged money (section 4). FX liquidity falls across pairs together in a crisis ([review](../literature/fx-liquidity.md)), so that service should cost most then.

Each source above has a review or an open issue, so this report opens no literature issue.

## 6. What the project knows

No strategy or portfolio uses `COT-6E-TFF` as a ticker, and none reads `lev_net` for the euro. One strategy reads its series, `tff.6E`:

- `eurusd-asset-manager-flow` holds `EURUSD` long when the asset managers' net share of open interest rose over four reports, and short when it fell. Rejected: −2.5% a year against bills' +1.6% from 2010 to 2026, with a Sharpe of −0.49. Its write-up says that it lost before costs too.

Two strategies read the legacy report's speculators on the same future:

- `eurusd-speculator-extremes` holds `EURUSD` with the speculators, each quarter, when their net share is more than one standard deviation from its three-year mean. Rejected: +3.1% a year against bills' +1.8% from 2003 to 2026, with a Sharpe of +0.19.
- `euro-futures-speculator-extremes-weekly` is its weekly revision on `6E`. Rejected: +3.1% a year against bills' +1.8% from 2002 to 2026, with a Sharpe of +0.24.

One strategy reads leveraged money in another market. `nasdaq-futures-leveraged-funds-short` holds `NQ` while leveraged funds' net position is below its three-year mean. It is a candidate, with a Sharpe of +0.69 against `NQ`'s +0.89 from 2010 to 2026.

**Earlier draws.** This is the first research draw on `COT-6E-TFF`. Earlier research draws took `COT-LE`, `COT-CL` and `COT-ZS`. The pattern in the euro rules is that following a group of traders earned little more than bills, or lost.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-18. The store has 13 reports in it.

- **Leveraged money sold.** Its net short grew from 39,265 contracts on 2026-10-02 to 81,580 on 2026-12-11, the largest since 2020-03-13. It was 79,224 on 2026-12-18.
- **The selling was both new shorts and closed longs.** Its shorts rose from 164,122 contracts on 2026-10-02 to 197,797 on 2026-11-06, and were 188,778 on 2026-12-18. Its longs fell from 124,857 to 109,554 between the first and the last report.
- **The asset managers sold, then bought back.** Their net long fell from 220,603 on 2026-10-02 to 144,925 on 2026-11-06, the lowest since 2019. By 2026-12-16 it was 246,047. So in December they bought while leveraged money stayed short.
- **The open interest set a record** of 1,008,995 contracts in the report released on 2026-12-16, for positions of 2026-12-14. The old record was 986,986, on 2025-12-23. Two days of positions later it was 846,693. The dealers' spreads fell from 172,696 to 6,789 between the two reports. This fits the end of the December contract, whose last trading day is two business days before the third Wednesday (`registry/tickers/6E.yaml`). So the record describes the roll, not new interest in the euro.
- **The euro fell.** `6E` closed at 1.1341 on 2026-09-30 and at 1.0697 on 2026-12-18. This is Yahoo's continuous front month, so it includes the roll to the March contract.
- **The central banks.** The FOMC raised its rate by 25 basis points on 2026-12-09, and `EURUSD` fell 1.19% on the bar of 2026-12-10. The ECB decided on 2026-12-17 ([EURUSD](EURUSD.md), section 7). The report released on 2026-12-11 holds positions of 2026-12-08, before the FOMC's decision. The report of 2026-12-16 is the first after it, and there the net short was 5,142 contracts smaller.

No source read gives the traders' reasons. `scripts/ticker_news.py` finds no `gdelt` series for this ticker, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** `open_familyoffice/data/macro/cot_calendar.py` gives Monday 2026-12-28 in place of Friday 2026-12-25, and holds no later days. It doesn't list the extra release of 2026-12-16, so more reports can come between (#3979).
- **Calendar check.** `CHECKED` is 2026-11-24, the last report whose release has a check against a source. `cot_calendar.py` needs the CFTC's 2027 schedule, which this run didn't read.
- **The roll.** The March 2027 contract stops trading two business days before the third Wednesday of March. The open interest and the dealers' spreads can jump again near it.
- **The FOMC.** The next scheduled statements are on 2027-01-27 and 2027-03-17 ([EURUSD](EURUSD.md), section 7).

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`. Settle #3979 first, because each rule counts its window in reports.

- **A crowded short in the euro.** Take leveraged money's net share of open interest. Hold `6E` long while it is more than one standard deviation below its mean of the last 156 reports, and else bills. This is the crowding idea of `nasdaq-futures-leveraged-funds-short` on the euro. It bets against the side of `euro-futures-speculator-extremes-weekly`, so count it as a trial in the family of `eurusd-speculator-extremes`. Source: Brunnermeier, Nagel and Pedersen (2008, #1612), which this report did not read. Refuted if the net Sharpe ratio is not above zero, or if fewer than 20 separate spells pass the gate. `data_through: 2026-12-18`.
- **Asset managers against leveraged money.** Hold `6E` against the asset managers' four-report change when leveraged money's change has the other sign. Else hold bills. The two flows are almost unrelated (section 4), so the pair may say more than either. Source: the contrarian reading in the write-up of `eurusd-asset-manager-flow`, and Evans and Lyons (2002, #3330), which this report did not read. Count it as trial 2 of that family. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-18`.
- **Short covering when volatility jumps.** Act when leveraged money is net short and VIXCLS is above its 90th percentile of the last 252 days. Then hold `6E` long for one week, and else bills. This tests whether closed shorts lift the euro. Source: Menkhoff, Sarno, Schmeling and Schrimpf ([review](../literature/carry-fx-volatility.md)). Refuted if the mean week is not above that of random weeks with the same exposure (permutation test). Also refuted if March 2020 alone gives the gain. `data_through: 2026-12-18`.
