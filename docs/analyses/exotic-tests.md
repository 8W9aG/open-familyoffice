# Tests of six exotic ideas (2026-12-30)

`exotic-ideas.md` ranks six ideas, and the maintainer asked for all of them. This page fixes their rules. No return of any of them was computed before this section was committed. The sixth, parent companies in Korea and Japan, has no permitted source of prices. Yahoo's terms forbid automated collection, and Alpha Vantage doesn't list Tokyo or Korea. Parent companies in the United States take its place, with rules of their own.

## Shared rules

- **Hedge, unless a rule names another:** IWM and SPY, as in `filing-events.md`.
- **Costs for shares:** half of the fitted spread, plus 5 basis points a trade.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more after costs, a t-statistic of **2.6** or more, because five ideas run at once, and a ratio above 0 from 2023. One run each.
- **Then:** a pass joins the pool at a risk of 0.75% a year, and is built in the harness.

## TH1 and TH2: savings banks that convert

- **List:** each company with a prospectus (424B3) that the SEC's search finds for "subscription offering" with "plan of conversion" or "mutual holding company", from 2007. Insurers and others that aren't banks or savings banks are left out.
- **Start:** the first trading day after the prospectus, or for a bank that already traded, the first day at least 30 days after it.
- **TH1:** buy at the close of day 5. Hold 252 sessions.
- **TH2:** a bank can be bought by another only after three years. So buy 756 sessions after the start. Hold 504 sessions, or to the last price.
- **Hedge:** KRE, the fund of regional banks, with the beta of the last 252 sessions, or 0.5 before 60 sessions exist.
- **Size:** 1/20 of the capital each, or equal shares of 100% when there are more than 20.

## BK1: bankrupt companies sold short

- **Event:** the first form 8-K with item 1.03 of each company, with a close of USD 0.50 or more and a median dollar volume over 5 days of USD 100,000 or more.
- **Trade:** short at the close of the first session after the filing. Hold 126 sessions, or to the last price.
- **Size:** 2% each. **Borrow fee:** 50% a year. The result at 0%, 100% and 200% is also reported.

## MO1: puts sold on agreed cash takeovers

- **Deal:** the first definitive proxy (DEFM14A) or tender offer (SC TO-T) of a company, from 2010. It counts as cash when the daily returns of sessions 1 to 5 after the filing have a standard deviation below 0.6%.
- **Trade:** at the close of session 5, sell one put with the highest strike at or below 95% of the price, and the nearest expiry 20 to 65 days away. Sell at the bid, which must be USD 0.05 or more. Hold to expiry. The commission is USD 0.65 a contract.
- **Payoff:** from the share's close at expiry, or its last price when the deal closes first.
- **Size:** the strike of each put is 5% of the capital, with at most 20 open.

## ES1: options bought just before earnings

- **Events:** a random 2,000 reports from 2018 (seed 1), of the 150 stocks with the highest dollar volume on the day.
- **Trade:** at the close three sessions before the filing's date, buy the call and the put nearest the price, with the nearest expiry at least 10 days after the filing. Sell at the close of the first session after the filing's date.
- **Costs:** buy at the ask, sell at the bid, and USD 0.65 a contract. The result at the middle price is also reported.
- **Size:** 1% of the capital in premium each.
- **Limit:** the report's real date is used. Companies announce it one to four weeks ahead.

## BC1: companies that hold crypto

- **Companies:** those whose crypto assets in their accounts are 50% or more of their market value, from the date the accounts are filed. Funds are left out.
- **Premium:** market value over the crypto assets, both marked with the coin's own price since the quarter's end.
- **Trade, each month:** sell short those with a premium above 1.5, and buy those below 0.9, in equal weights. At most 10% of the capital each.
- **Hedge:** bitcoin through IBIT, with the beta of the last 60 sessions. **Borrow fee:** 10% a year.
- **Limit known before the test:** the tag exists only from late 2024. Two years can't reach the t-statistic unless the ratio is over 1.8. A good result is a reason to watch it, and not a pass.

## Result of BK1: fails

75 companies passed the limits. On average the shares **rose** 26% in the 126 sessions, and the median change was +4%.

| Borrow fee | From 2018 | t | From 2023 | Worst month |
| --- | --- | --- | --- | --- |
| None | -0.37 | -1.1 | -0.08 | -9.1% |
| **50% a year** | **-0.76** | **-2.3** | **-0.40** | -9.5% |
| 100% a year | -1.11 | -3.3 | -0.71 | -9.9% |
| 200% a year | -1.67 | -5.0 | -1.29 | -10.7% |

- **A few shares rise many times over.** General Growth went up eight times, and 12 of the 75 doubled at some point.
- **A limit of the data:** of 399 companies, only 148 have prices after the filing. The others may be the ones that fell most.

## Result of TH1 and TH2: both fail

The list has 211 banks, and 159 of them have prices at the time.

| Rule | From 2018 | t | From 2023 | 2008 to 2017 | Mean open |
| --- | --- | --- | --- | --- | --- |
| TH1, the first year | -0.03 | -0.1 | +0.44 | +0.99 | 6 |
| **TH2, after three years** | **+0.74** | **2.2** | **+1.33** | +1.34 | 13 |
| TH2, only banks that trade USD 50,000 a day | +0.35 | 1.0 | +0.58 | +0.64 | 6 |
| TH2, only banks that trade USD 200,000 a day | +0.38 | 1.1 | +0.93 | +0.10 | 3 |

- **Corrected on 2027-01-03:** TH2 didn't charge the interest on the cash in its shares. With that and a better hedge, it has +0.28 from 2018 (`search-batches.md`).
- **TH2 misses the t-statistic of 2.6,** and a check that came after the result takes away most of it.
- **The check:** the price of the middle bank doesn't change on a fifth of the days. Such prices are old, so the risk looks too small and the trade may not be possible at them. The last two rows keep only banks with a median trade of that size, and no more than 30% of days without a change.
- **One repair of the data:** the prices of CHEV, UBNK and ACFC jump by more than 40% and come back. They are left out. TH2 from 2018 is the same without them.
- **The first year no longer pays.** The gain of the older studies is there to 2017, and not after.

## Result of BC1: fails

From September 2024 to December 2026, the ratio is **-0.97** after costs (t -1.5) and -0.90 before them. The worst month lost 70% of the capital.

- **The cheap side is the problem.** By December 2025, 17 of the 25 companies that qualified were worth less than 90% of their coins, and the rule bought them all. They went on falling.
- **The premium that the idea wanted to sell is mostly gone.** From December 2025, the rule rarely had more than four companies to sell short.
- **Limits of the data:** the number of shares is the last one filed, so it misses new shares sold since then. That makes some companies look cheaper than they are. Coins other than bitcoin and ether are marked with bitcoin's price.
- **What it means:** a gap to a known value isn't enough. Closed-end funds have fixed assets and a way back to their value. These companies sell new shares and spend the money.

## Result of MO1: fails

The list has 1,119 filings, and only 133 of them gave a trade. In 631 there was no put with a bid of USD 0.05, 230 had no option quotes, and in 125 the quotes didn't match the price.

| Price of the sale | From 2018 | t | From 2023 | Worst month |
| --- | --- | --- | --- | --- |
| **At the bid** | **-0.02** | **-0.0** | +0.87 | -1.7% |
| At the middle | +0.44 | 1.3 | +0.99 | -1.6% |

- **The premium is too small.** The median trade earns 0.21% of the strike. The offer for TherapeuticsMD failed in July 2022, and that one trade lost 34% of the strike.
- **The gap between bid and ask takes the rest.** The mean bid is USD 0.33 and the mean ask is USD 0.96.
- **A limit of the list:** it takes in a few filings that aren't cash offers for the whole company. Pegasystems was a buyer in 2010, and the offer for SunPower was for a part. Both lost money, and both came before 2018.

## Result of ES1: fails

1,970 of the 2,000 reports gave a trade.

| Price | From 2018 | t | From 2023 | Mean trade |
| --- | --- | --- | --- | --- |
| **Buy at the ask, sell at the bid** | **-2.21** | **-6.5** | **-3.41** | -8.7% of the premium |
| At the middle | +0.78 | 2.3 | +0.12 | +2.5% of the premium |

- **The gap between bid and ask is the whole story.** It averages 11% of the premium, and the edge at the middle price is 2.5%.
- **The opposite trade doesn't work either.** A seller loses 2.5% a trade at the middle price, before any cost.
- **The edge at the middle price is almost gone from 2023.**

## What the five tests say together

None of the five passes. The nearest, TH2, relies on banks that hardly trade. Both option rules have something at the middle price, and nothing at prices that a buyer or seller can get.

## PS1 and PS2: American parents of listed companies

These rules were fixed after the five results above, and before any return of a pair was computed. Market values, trading and filings were read to make the list.

- **Pairs:** the SEC's quarterly indexes from 2007 name each filing under every company in it. A schedule 13D or 13G that names two companies with a ticker gives an owner, a subsidiary and a stake. Fund managers and others with more than 25 such partners are left out.
- **A pair qualifies on a day** when all of these hold:
  - the last filing of at most three years ago gives a stake of 20% or more;
  - the stake is worth 0.25 to 3 times the owner's market value;
  - each share costs USD 2 or more, and has a median dollar volume over 20 days of USD 1 million or more.
- **Left out by hand, from public facts:** Fifth Third and Standard Register (a trustee), Time Warner Cable, BGC and Newmark, and GE HealthCare (the stake was already given away). VMware leaves on 2021-11-01, for the same reason. Two pairs with the owner and the subsidiary the wrong way round also leave (Eidos and BridgeBio, CrossAmerica and CST).
- **The trade of a pair:** buy the owner at 5% of the capital, and sell short the subsidiary at that amount times the value ratio, at most 1.5. What is left is hedged with IWM and SPY.
- **PS1, a wide gap:** take the log of the owner's price over the subsidiary's, both adjusted. When it is 2 standard deviations below its mean of the last 252 sessions, open the trade at the next close. When it is 2 above, open the opposite trade. Close at the mean, after 126 sessions, or at the last price of either share.
- **PS2, a closing event:** open the trade at the next close after the owner's 8-K names the subsidiary and a "spin-off", "split-off", "pro rata distribution" or "agreement and plan of merger". One event a year for each pair. Hold 252 sessions, or to the last price of either share.
- **Costs:** as in the shared rules, plus a fee of 2% a year on each short share.
- **Pass:** as in the shared rules, with a t-statistic of 2.6 or more.
- **Limit known before the test:** 5 to 14 pairs qualify at a time, and 219 pairs have no prices.

## Result of PS1 and PS2: both fail

| Rule | From 2018 | t | From 2023 | 2010 to 2017 | Before costs, from 2018 | Trades |
| --- | --- | --- | --- | --- | --- | --- |
| **PS1, a wide gap** | **+0.34** | **1.0** | +0.48 | -0.21 | +0.46 | 195 |
| **PS2, a closing event** | **-0.02** | **-0.1** | -0.19 | -0.31 | +0.14 | 39 |

- **Costs aren't the reason.** Both miss the bar before any cost.
- **An event doesn't close the gap for the owner.** The median trade of PS2 loses 1.8%.
- **PS1 is unrelated to the pool** (correlation -0.05), but too weak to help it.
- **A check that came after the result:** Liberty Media's price falls by half on two days when it gave shares to its owners, and the prices don't adjust for that. The price of Oasis Petroleum has one false jump in March 2020. Without both pairs, PS1 is +0.36 from 2018 and PS2 is -0.02.
- **Limits:** other gifts of shares can be missing too. The number of shares comes from the last accounts, and the owner's debt isn't counted.

## What the six ideas say together

Eight rules ran, and none passes. TH2, the savings banks after three years, is the nearest, and it relies on banks that hardly trade.
