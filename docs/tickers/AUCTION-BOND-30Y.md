---
ticker: AUCTION-BOND-30Y
written: 2026-12-11T07:30:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The calendar of the US Treasury's 30-year bond auctions: one bar at each auction's close,
  with the amount offered and whether the auction reopens an earlier bond. Nobody can trade
  it. It tells a rule when new long-bond supply comes and how large it is. Our copy has every
  auction from November 1979, and since 2010 one each month. The strategies that time
  `TLT` around these auctions were all rejected, because the price pattern in the papers
  was weak after their samples ended.
sources:
  - "Registry dataset macro-calendar, series auction.bond-30y (289 auctions, 1979-11-01 to 2026-12-10)"
  - registry/tickers/AUCTION-BOND-30Y.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/auctions.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py TLT, run on 2026-12-11 for the sessions in section 7"
  - https://home.treasury.gov/news/press-releases/sb0678
  - https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/most-recent-quarterly-refunding-documents
  - https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf
  - https://home.treasury.gov/system/files/221/TentativeAuctionScheduleQ42026.xml
  - https://www.treasurydirect.gov/auctions/how-auctions-work/
---

## 1. What it is

`AUCTION-BOND-30Y` is the series of US Treasury auctions of the 30-year nominal bond. It is
not a price. Each bar is one auction, at the close of competitive bids. It has two values
(`registry/datasets/macro-calendar.yaml`). `offering` is the amount offered in billions of
dollars. `reopening` is 1 when the auction adds to a bond issued earlier, and 0 for a new bond.
A reopening counts with its first issue, so each 30-year bond keeps one key, `bond-30y`.

The Treasury sells the bond in a single-price auction. TreasuryDirect states that "all
successful bidders get the same rate, yield, or discount margin as the highest accepted bid".
One competitive bidder can get at most 35% of the offering
(https://www.treasurydirect.gov/auctions/how-auctions-work/). The Treasury announces each
auction about a week before it. The 30-year bond's auctions close at 1:00 p.m. ET: the
November 2026 refunding statement gives this time for the 30-year bond of 12 November 2026
(https://home.treasury.gov/news/press-releases/sb0678).

The Treasury now sells a new 30-year bond in February, May, August and November, and
reopens it in the other eight months. The tentative auction schedule marks the eight
reopenings with "R" (https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf).
The refunding statement of 4 November 2026 gives $25 billion for the new bond of November
2026. It gives $22 billion for each reopening of December 2026 and January 2027. It also says:
"Treasury anticipates maintaining nominal coupon and FRN auction sizes for the next several
quarters" (https://home.treasury.gov/news/press-releases/sb0678).

The series is untradable. It has no venue, no trading costs and no tax treatment. A rule uses
it to time a position in a tradable ticker, such as `TLT`.

## 2. Who runs it

Not applicable. The publisher is the US Department of the Treasury, through its Fiscal Data
service and TreasuryDirect (section 1).

## 3. The data

`macro-calendar` builds the series in `open_familyoffice/data/macro/auctions.py` from two Treasury
sources. Fiscal Data's `auctions_query` covers every auction since 31 October 1979, but it
stopped updating in October 2026. TreasuryDirect's `auctioned` list is current but keeps about
18 months. When an auction is in both, the series takes TreasuryDirect's row
(`registry/datasets/macro-calendar.yaml`).

Faults and limits:

- **Times.** The bar's time is the close of competitive bids in ET. Of the 289 bars, 288 are
  at 13:00 ET (17:00 or 18:00 UTC, by daylight saving time). One, on 13 September 2012, is at 15:30 UTC. Where a
  source gives no close time, the dataset assumes 13:00 for notes and bonds.
- **When it is known.** A bar is known from 17:00 ET on its announcement's day. The Treasury
  usually announces at 11:00, but the sources give the day only, so the rule is late, never
  early. In our copy the lead from the known time to the auction is 2.8 to 14.9 days, with a
  median of 6.9 days.
- **No revisions.** An auction's offering does not change after it, so the series has no
  vintages to keep.
- **Gaps.** The data has no 30-year auction in 2000, and none from 9 August 2001 to 9
  February 2006, 1,645 days. It has none from 8 May 2008 to 12 February 2009, and only one
  in 1994. These are gaps in issuance, not in the data. Our sources state no reason for them,
  so this report gives none.
- **No price.** `scripts/ticker_profile.py AUCTION-BOND-30Y` prints no numbers block, because
  the profile reads a `value` field and this series has `offering` and `reopening` only. So
  this page has no chart and no table of statistics. The counts in this report come from the
  stored series.
- **What it can't show.** The series has no auction result. The dataset defines
  `result.bond-30y`, with the high yield, the bid-to-cover ratio and the shares of indirect
  bidders, direct bidders and dealers, known only at the close. No unit reads it yet, so the
  Volume has no copy of it. Neither source gives the tail against the when-issued yield, which
  is the usual measure of a weak auction. Neither keeps the tentative schedule as it was
  first published.

## 4. How it behaves

The series is a calendar of supply. It has 289 auctions from 1 November 1979 to 10 December
2026.

- **1979 to 1993:** up to four auctions a year, in February, May, August and November. The
  sizes grew from $2 billion in 1979 to $10 billion or more an auction from 1990.
- **1994 to 2008:** one to three auctions a year, with the gaps of section 3.
- **2009:** ten auctions, the change to a monthly cycle.
- **2010 to 2026:** twelve auctions a year, four new bonds and eight reopenings. The total
  offered was $168 billion a year from 2010 to 2015. It was $156 to $157 billion in 2016
  and 2017. It then rose to $182 billion in 2018, $204 billion in 2019, $251 billion in 2020
  and $296 billion in 2021, the largest year. It fell to $241 billion in 2022 and $240
  billion in 2023. It was $275 to $276 billion a year from 2024 to 2026.
- **Now:** since February 2024 each new bond is $25 billion and each reopening $22 billion,
  with no change through 10 December 2026.

These are descriptions of the series, not tests.

The dependency graph has no edge from or to `AUCTION-BOND-30Y`: the graph reads price and
level series, and this series has neither.

## 5. What drives it

The size and the timing of each auction are the Treasury's choice. Its quarterly refunding
statement sets the sizes for the coming quarter and gives guidance for later quarters
(https://home.treasury.gov/news/press-releases/sb0678). The tentative auction schedule sets
the dates (https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf). So the
series moves only when the deficit, or the Treasury's choice of how much to borrow at long
terms, changes.

The project reads the series for one mechanism. Dealers buy the new supply at the auction
and sell it on over the following days. So prices fall before an auction and recover after it.

- Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of
  Financial Studies. `registry/strategies/tlt-post-auction.md` gives its sample end, June
  2008, and its finding on the 5-year and 10-year notes. Literature issue #1376 is open.
- Fleming, Liu and Nguyen (2026), "Intraday Price Pressure and Order Flow Around U.S.
  Treasury Auctions", Federal Reserve Bank of New York Staff Report 1188.
  `registry/strategies/tlt-auction-intraday-pressure.md` gives its sample end, 31 July 2024,
  and its finding that the pressure was largest from 2007 to 2014 and smaller after 2014.
  Literature issue #1810 is open.

`docs/literature/` has no review of either paper yet.

## 6. What the project knows

Four strategies read this series, all on `TLT` and all in the `tlt-post-auction` family:

- `tlt-post-auction`: `TLT` from the day of each 10-year, 20-year or 30-year auction and five
  days after it, else bills. Rejected. Before the paper's sample end its Sharpe ratio was
  +1.50 against `TLT`'s +0.62. After it, +0.27 against +0.19, with a mean excess over `TLT`
  below 0.
- `tlt-auction-cycle`: adds a short in the five days before each auction. Rejected.
- `tlt-long-bond-post-auction`: the long leg after 20-year and 30-year auctions only.
  Rejected, with a Sharpe ratio of +0.02 against `TLT`'s +0.15.
- `tlt-auction-intraday-pressure`: on each auction day, short `TLT` from 10:30 to 12:30 ET and
  long from 13:30 to 16:00 ET. Rejected. The two legs earned about 7 bps an auction to 2014,
  about the trades' cost from 2015, and lost after the paper's sample end.

So the long-bond auction cycle failed on `TLT` after each source's sample, as both papers'
own later years suggest. No earlier draw chose this ticker for research. No portfolio reads it.

## 7. This quarter

### The quarter's news

The quarter had three 30-year auctions, all as the schedule gave them:

| Auction | Kind | Offering | `TLT` that session | Less `SPY` |
|---|---|---:|---:|---:|
| 2026-10-08 | reopening | $22 billion | +0.93% | +1.36% |
| 2026-11-12 | new bond | $25 billion | −1.48% | −1.13% |
| 2026-12-10 | reopening | $22 billion | +0.59% | +3.52% |

The offerings come from the stored series. The returns come from
`scripts/ticker_news.py TLT`. Each auction closed at 1:00 p.m. ET, during the session, so
the same session took the result. Each return is the whole session's, so it holds all the
day's other news too.

The refunding statement of 4 November 2026 kept the sizes the same and said the Treasury
expects to keep them "for the next several quarters". It also planned buybacks of up to $70
billion of off-the-run securities for liquidity support over the quarter
(https://home.treasury.gov/news/press-releases/sb0678). The market learned this at 8:30 a.m.
ET, before the open of 4 November.

Sentiment: not applicable. `gdelt` has no series for this ticker or for `TLT`.

### Ahead

The tentative schedule gives these 30-year auctions
(https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf):

| Announced | Auction | Settles | Kind |
|---|---|---|---|
| 2027-01-07 | 2027-01-13 | 2027-01-15 | reopening |
| 2027-02-03 | 2027-02-11 | 2027-02-16 | new bond, due 15 February 2057 |
| 2027-03-04 | 2027-03-11 | 2027-03-15 | reopening |

The next refunding statement is due on 3 February 2027, and it sets the size of the February
new bond (https://home.treasury.gov/news/press-releases/sb0678). The January reopening is
$22 billion. Fiscal Data's source stopped updating in October 2026, so from then on the series
depends on TreasuryDirect alone (section 3).

## 8. Ideas

- **A new bond against a reopening.** A new 30-year bond is $25 billion and a reopening $22
  billion. A new bond also becomes the on-the-run issue. If dealers need more days to sell on a
  new bond, `TLT`'s return after a new-bond auction is larger than after a reopening. Source:
  Lou, Yan and Zhang (2013), #1376. Test it from 2010, after the paper's sample end of
  30 June 2008. Refuted if `TLT`'s mean excess return over bills in the five days after a
  new-bond auction is not larger than after a reopening. data_through: 2026-12-10.
- **A change in size.** When the announced offering is larger than the last auction of the
  same kind, the supply shock is larger. Hold `TLT` short from the announcement's known time
  to the auction close only when the size rises. Source: Lou, Yan and Zhang (2013), #1376.
  Refuted if `TLT`'s return over those windows is not below
  its return over the windows before auctions of an unchanged size. Few sizes changed after 2009, so the sample is small: say
  so with the result. data_through: 2026-12-10.
- **A weak auction's result.** Pull `result.bond-30y` first. When dealers take a large share
  of an auction, they hold more of the supply. The price may recover over the next days as
  they sell it. Hold `TLT` for five days after an auction whose dealer share is in the top
  third of the last two years' auctions. Source: Fleming, Liu and Nguyen (2026), #1810.
  Test it after the paper's sample end of 31 July 2024.
  Refuted if `TLT`'s five-day excess return after those auctions is not above its return
  after the other auctions. data_through: 2026-12-10.
