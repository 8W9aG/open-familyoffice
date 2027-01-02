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

## Result of RO2: it passes its bar, but P19 is 1.96 and not 2.0

**1. The unseen offers.** 39 offers of funds are new, and 29 have a trade with enough history.

| Fee of 10%, after costs | Trades | Mean trade | t | Trades that gain |
| --- | --- | --- | --- | --- |
| All unseen offers | 29 | +3.3% | 2.1 | 52% |
| Cornerstone's funds | 19 | +3.6% | 1.6 | 58% |
| Other funds | 10 | +2.7% | 1.5 | 40% |
| **Unseen offers from 2018** | **14** | **-2.1%** | **-1.2** | **14%** |

The mean is above 0, so the check passes as it was written. But the unseen offers from 2018 lost money, and the two Cornerstone funds of April 2022 lost 13% and 16%. This is a real warning. Many of these trades share the same dates, so they are fewer than they look.

**2. Not a fund that only falls.** Before costs, the trade gains 3.2% (t = 8.8, 143 trades). The same trade 60, 120 and 250 sessions earlier gains -0.1%, -0.4% and +0.3%.

**3. Not one day.** The gain is spread over the offer, at about 0.2% a session.

**4 and 5. With real costs.** The one-way cost has a median of 15 bp. A live trader would have traded the offers of both lists, so the lower rows are the ones to use.

| Monthly, after costs | Whole sample | t | From 2018 | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- |
| First list, fee of 10% | +0.70 | 3.4 | +1.30 | +1.15 | +1.20 |
| **All offers, fee of 10%** | **+0.87** | **3.8** | **+0.92** | **+0.67** | **+1.14** |
| All offers, fee of 5% | +1.00 | 4.4 | +1.12 | +0.88 | +1.36 |
| All offers, fee of 20% | +0.59 | 2.6 | +0.48 | +0.25 | +0.68 |

**6. The portfolio.** The monthly correlation with P18 is +0.03.

| Monthly, after costs, past-only sizes | From 2018 | From July 2021 | From 2023 |
| --- | --- | --- | --- |
| P18 | +1.79 | +1.69 | +1.74 |
| P19, first list only, fee of 10% | +2.10 | +1.90 | +2.02 |
| **P19, all offers, fee of 10%** | **+1.96** | **+1.75** | **+1.95** |
| P19, all offers, fee of 5% | +2.02 | +1.81 | +2.01 |
| P19, all offers, fee of 20% | +1.83 | +1.62 | +1.84 |
| P19, all offers, fee of 10%, costs doubled | +1.90 | +1.68 | +1.89 |

- **The goal isn't met.** The figure of 2.10 left out offers that a trader would have made. The figure to beat is now +1.96, and the time to proof is 1.6 years.
- **The gap is small.** 4.00 less 3.84 is 0.16, so one more independent source with a ratio of about 0.4 would close it, if it gets its best size.
- **The borrow fee decides it.** One offer was checked, NMZ in November 2026. Shares were available on each day, at 5% to 17% a year until the day before the expiry, and 25% on the last day. A history of the broker's fees since 2015 is sold for USD 29 a month (iborrowdesk.com). Without it, the fee of 10% is a guess.
- **Not in the harness.** All figures here are from this search's own model.

# RO3: the same short in ordinary companies, fixed before its test (2026-12-29)

If the fall comes from holders who sell to pay for new shares, it must also show in companies that aren't funds. No price of these companies was read around their offers.

- **Offers:** each final prospectus (424B forms) since 2008 for a rights offering by a US-listed company that isn't a fund or a business development company, with stated terms, a record date and an expiry date within 90 days.
- **Trade:** as RO2. Sell short at the close of the second session after the later of the filing date and the record date, and buy back at the close of the expiry date.
- **Only shares that could be borrowed:** a price of USD 3 or more, and a mean dollar volume of USD 1 million a day over the 60 sessions before the entry.
- **Hedge:** SPY, HYG, LQD and MUB, as RO2. **Size:** 10% of the capital a trade, because single companies move more, with at most five at a time.
- **Costs:** 25 bp for each stock trade, 2 bp for each ETF trade, and a borrow fee of 20% a year. The stress is 50%.
- **Check:** the same trade 60 and 120 sessions earlier must gain less than half as much.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023. This is the third trial of the family.

## First result of RO3: it passes, and a check for missed offers follows

307 offers with a symbol were found, including companies that have left the market. 45 pass the limits on price and volume and have a trade. 30 offers have no prices.

| Monthly, after costs | From 2008 | t | From 2018 | From July 2021 | From 2023 | Mean trade | Trades that gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **RO3, fee of 20%** | **+0.65** | **2.8** | **+0.71** | **+0.51** | **+0.36** | +5.9% | 71% |
| Fee of 50% | +0.49 | 2.1 | +0.56 | +0.40 | +0.24 | +4.3% | 62% |

Before costs, the mean trade is +8.0% (t = 5.0). The same trade 60 and 120 sessions earlier is -0.3% and -0.5%.

P20 is P19 with RO3 at the same 0.75% risk and past-only sizes: +2.09 from 2018, +1.85 from July 2021 and +2.01 from 2023.

**This isn't the final figure.** The first list of fund offers missed some, and the figure fell when they were added. So the search for companies is run again with four other wordings: "non-transferable subscription rights", "transferable subscription rights", "basic subscription right", and "rights offering" with "subscription agent". Each new offer that fits RO3 is added, with the same limits and costs, whatever it does to the result. The figure with all offers is the one that counts. This was fixed before the second search.

## Final result of RO3 and P20 (2026-12-29)

**The check for missed offers.** The four other wordings gave 405 new filings, and two new offers with terms and a symbol. The first search had also reached its limit of 300 results for form 424B5 from 2017. Those years were searched again in slices of two months: 1,212 new filings, and no new offer. Neither of the two new offers passes the limits on price and volume, so RO3 keeps its 45 trades and its result.

| P20, monthly, after costs, past-only sizes | From 2018 | From July 2021 | From 2023 | Without 2020 |
| --- | --- | --- | --- | --- |
| **As fixed: fees of 10% (funds) and 20% (companies)** | **+2.09** | **+1.85** | **+2.01** | **+2.01** |
| Fee of 50% for companies | +2.05 | +1.82 | +1.99 | +1.96 |
| Both fees doubled | +1.94 | +1.71 | +1.88 | +1.84 |
| Both fees doubled, and spreads doubled | +1.87 | +1.63 | +1.82 | +1.76 |
| P19 | +1.96 | +1.75 | +1.95 | +1.87 |
| P18 | +1.79 | +1.69 | +1.74 | +1.68 |

P20 earns 6.4% a year over bills, with a volatility of 3.1% and a largest loss of 3.3%. Its time to proof is 1.4 years.

**P20 reaches the target of 2.0 in this search's own model.** These points stand against it:

- **It isn't confirmed by the harness.** An earlier portfolio had +2.02 in this model, and +1.76 with the harness's record of one member.
- **The range is wide.** A bootstrap with blocks of six months gives +1.52 to +2.83 (5% to 95%), and 37% of the draws are under 2.0.
- **Many sources were tried.** This search tested dozens of rules and kept the ones that passed. The past figures of such a portfolio are better than its future ones will be.
- **From July 2021 it is +1.85.**
- **The borrow fees are assumed.** With both doubled, the result is under 2.0. Whether the shares could be borrowed isn't known.
- **RO2 was chosen after its first result was seen,** and its unseen offers from 2018 lost money. RO3 was fixed before its test.
- **28 companies have no prices,** and about 35 offers have no symbol. Most of these companies have left the market.
