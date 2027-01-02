# Does trouble spread through an auditor's partner?

**Answer: a little, but too rarely to trade. The idea was dropped on 2027-01-02 before any return was read.**

Since 2017, audit firms must name the partner in charge of each audit of a US-listed company. The idea was to sell short a partner's other clients when one client withdraws its accounts.

## Data

The audit regulator's file of all Form AP filings (`FirmFilings.zip`, read on 2027-01-02). It has 64,362 reports on 6,780 companies that have prices. An event is an 8-K with item 4.02, which says that past accounts can't be relied on.

Blank-cheque companies are left out, and so are events from April 2021 to March 2022. In that period, hundreds of them corrected the same warrant rule at once. Without this cut, the link looks 13 times as strong as it is.

## Result

The table gives the share of other clients that withdraw their own accounts in the next year.

| Other clients | Pairs | Share | Share without BF Borgers |
|---|---|---|---|
| Same partner | 915 | 7.3% | 3.5% (25 cases) |
| Same firm, other partner | 121,444 | 1.8% | 1.8% |
| Any audited company | 2,544,789 | 1.5% | 1.5% |

BF Borgers is one small firm. Without it, the partner's other clients have about twice the normal risk. That rests on 25 cases, some of which share an event. The extra risk is 1.7 points. If such a company falls by 20%, which is an assumption, the gain is about 0.3% for each trade before costs. Borrowing a small share for a year costs more than that.
