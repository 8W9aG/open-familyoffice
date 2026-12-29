# Selling a fund short during its rights offering (2026-12-29)

`who-pays-us.md` fixed the rule RO1 before its test. It sells a fund short from after the record date until the rights expire, and then buys it for 21 sessions. This page has its result, and a harder second test of its first half.

## Result of RO1: fails

197 offers of 111 funds since 2003. Two funds have no prices.

| Monthly, after costs | From 2003 | t | From 2018 | From 2023 | Trades | Mean trade | Trades that gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **RO1, both legs** | **+0.22** | **1.1** | **+0.33** | **+0.46** | 279 | | |
| Short leg alone | +0.73 | 3.6 | +1.36 | +1.30 | 139 | +2.0% | 72% |
| Long leg alone | -0.63 | -3.1 | -1.01 | -0.95 | 140 | -1.3% | 32% |

RO1 needed +0.6 from 2018, so it fails. Its rule said that neither leg can pass alone. The price doesn't recover after the offer. It goes on falling.

## RO2: the short leg alone, fixed before its test

The short leg was chosen after its result was seen, so its figures above prove nothing alone. RO2 is the second trial of this family. Its trades are those of RO1's short leg, with no change to the entry, the exit, the hedge or the size. All of these are needed to pass:

1. **Offers that nobody has seen.** The search for filings failed for some forms in 2008, 2009 and 2014, and the first list has no offer from 2009. The same search is run again for those years. The mean hedged gain of the new offers must be above 0.
2. **Not just a fund that falls.** The same short trade in the same fund, at the same length, 60 and 120 sessions before the entry, must gain less than half as much.
3. **Not one day.** The gain must not come only from the first session after the entry, which would point to a price that still held the rights.
4. **Real costs.** Half of each fund's measured spread (SEC Rule 605) plus the commission with its minimum of USD 1, on a book of USD 100,000. The broker's own borrow fees replace the 10% where a history can be found. If none can be found, 10% stays, and 20% is the stress.
5. **The bar:** a monthly Sharpe ratio from 2018 of +0.9 or more, a t-statistic of 3 or more on the whole sample, and a ratio above 0 from 2023.
6. **Portfolio:** P19 is P18 with RO2 at the same 0.75% risk and past-only sizes. The figure to beat is +1.79.

**The main doubt, known now:** the shares may not be available to borrow while an offer runs, or only at a high fee. Free prices can't show that.

## How the unseen offers are chosen, fixed before their returns are read

- The repeat of the search for 2008, 2009 and 2014, and a read of the preliminary filings (N-2 and N-2/A), gave only 9 new offers. That is too few.
- The first search asked for the words "over-subscription privilege". Some funds use other words. The two Cornerstone funds, CLM and CRF, sell rights almost every year, and the first list has neither. So the search is run again with four other wordings.
- **An offer is new** when its fund has no offer in the first list that expires within 75 days of it.
- **It must be a real offer:** the filing gives the terms, such as "one share for every three rights". Its record date must not be more than 30 days before the filing, because such a filing is a general one, and its date is that of a dividend. Operating companies are left out.
- **The test:** the same trade as RO2, with the same costs and a fee of 10%. The mean hedged gain must be above 0. The t-statistic is also given.
