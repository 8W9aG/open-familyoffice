# Batches of ideas through the five gates

The skill `search-for-strategies` holds the steps and the bars. Each table here is one batch of ten.

## Batch 1, 2 January 2027: people who are forced to trade

`N` is the number of trades a year in shares of USD 5 or more that trade USD 2 million a day. `Needed` is the net gain for each trade that gives a yearly ratio of 0.5, with a spread of 10% for a month. "No estimate" means that we found no study.

| # | Who must trade | Why | N | Needed | Expected | Stopped at |
|---|---|---|---|---|---|---|
| 1 | Funds that buy a company's new convertible notes sell its shares short | It hedges the notes | about 80, in 38 weeks | 0.8% | 1.4% (a) | Gate 3 |
| 2 | Merger traders sell the buyer's shares short in a share-for-share deal | It locks in the gap | about 50 (b) | 0.7% | 1.25% (c) | Gate 3 |
| 3 | Brokers must buy shares that were sold and not delivered | SEC Rule 203(b)(3) | not counted | – | studies disagree | Entry |
| 4 | Funds and brokers that can't keep a share under USD 5 | House rules and loan rules | 66 | 0.6% | no estimate | Gate 2 |
| 5 | Holders of last year's losers sell for tax in December | The tax year ends | 1 date | 5% | under 5% | Gate 1 |
| 6 | Index funds trade on the day when the Russell indexes change | The index changes | 1 date | 5% | under 5% | Gate 1 |
| 7 | Holders of mandatory convertibles hedge in the weeks that set their price | The contract | about 20 (d) | 1.1% | no estimate | Gate 1 |
| 8 | A bank buys back the shares that it borrowed for a company's fast buyback | The contract | – | – | – | Entry |
| 9 | Companies sell part of their staff's new shares to pay tax | Tax law | 4 dates | 2.5% | under 0.5% (d) | Gate 1 |
| 10 | A buyout firm sells its last block of shares | Its fund must close | – | – | – | Entry |

- **(a)** Convertible notes sold from 2000 to 2008 cost the issuer's shares 4.59%, against 1.69% before 2000. The authors link the difference to short sales by funds (Duca, Dutordoir, Veld and Verwijmeren). We take half of the difference. We know it from a web search, and didn't read the full text.
- **(b)** A count of 425 filings gives about 90 a year, and it holds both the buyer and the target.
- **(c)** The buyer's shares came back by 2.5% in the next month, from 1994 to 2000 (Mitchell, Pulvino and Stafford, 2004). We take half. A later paper finds no such pressure in newer years (Blau, Fuller and Wade, 2015). Both are from a web search.
- **(d)** This figure is our guess, not a count.

**Idea 4, gate 2.** If USD 5 forces sales, volume must rise more there than at other round prices. In the ten days after the first close under USD 5, log volume rises by 0.334. It rises by 0.341 under USD 6, and by 0.346 under USD 7. So nothing special happens at USD 5.

**Ideas 8 and 10** have no public sign on the day. A fast buyback's end is known only from the next quarterly report. A last block is known only after the firm's later filings.

**Idea 3** has no free history that we may read. Nasdaq's site blocks scripts after a few files, and 71 of 5,735 days came through. We don't work around a block. Our script didn't notice the block, and sent about 5,660 requests too many. The SEC publishes the same failures about two weeks later, which is after the forced purchase.

## Idea 1: the rule, written before any return was read

**Events.** An 8-K that reports items 1.01, 2.03 and 3.02 together, and whose text names convertible or exchangeable notes that institutions buy under Rule 144A. An event is 90 days or more after the company's last one. The share closes at USD 5 or more the day before, and trades USD 2 million a day or more.

**Trade.** Buy at the close of the first trading day after the filing day. Hold for 21 trading days. Sell the same value of `IWM` short. If the share stops trading, use its last price.

**Costs.** 0.10% for each trade in the share, 0.02% for each trade in `IWM`, and 0.5% a year to borrow `IWM`.

**Measure.** Each month, take the mean daily return of the open trades, with equal weights. A month with no trade counts as zero. The t-statistic is from those months.

**Gate 3** uses events to November 2017, and passes as the skill says: a t-statistic of 2.5 after costs, and a gain before costs of twice the cost. The cost is 0.28% a trade, so the gain must be 0.56% or more. **Gate 4** uses events from 2018, once, and only if gate 3 passes.

### Result: idea 1 fails gate 3

The run was on 2027-01-02, once. It has 265 trades to November 2017, which is 27 a year. That is a third of the count at gate 1, because the count used all years and included notes that aren't convertible.

| Measure | Result | Bar |
|---|---|---|
| Mean gain before costs | −0.28% | +0.56% |
| t-statistic after costs | −1.69 | +2.5 |
| Yearly ratio after costs | −0.54 | – |
| Trades that gained | 50.9% | – |

The shares don't come back in the month after the sale. The years from 2018 were not read.

## Idea 2: the rule, written before any return was read

**Events.** The first 425 filing that names the company in 365 days. The company filed it, and the filing's subject is another company. So it is the buyer. The text gives a number of shares for each target share, or an exchange ratio. Blank-cheque companies are out. The share closes at USD 5 or more the day before, and trades USD 2 million a day or more.

**Trade, costs, measure and bars** are those of idea 1: buy at the close of the first trading day after the filing, hold 21 trading days, and sell `IWM` short. Gate 3 uses events to November 2017.

### Result: idea 2 fails gate 3

The run was on 2027-01-02, once. It has 192 trades to November 2017, which is 17 a year. Gate 1 expected about 50, because we didn't know how many filings come from a buyer who pays in shares.

| Measure | Result | Bar |
|---|---|---|
| Mean gain before costs | +0.61% | +0.56% |
| t-statistic after costs | +0.36 | +2.5 |
| Yearly ratio after costs | +0.11 | – |
| Trades that gained | 47.9% | – |

The mean gain is above its bar, but the middle trade lost 0.30%. The gain in 2009 was 4.9%, the largest of any year. This agrees with the later paper, which finds no pressure from short sales in newer years. The years from 2018 were not read.

**Lesson for gate 1.** Both counts were about three times too high. From now on, read a sample of the filings before the count goes into the table.


## Batch 2, 2 January 2027: taxes, deals and risks that people pay to lose

Most known payments for risk are in the registry already, such as the overnight gain, sold options and days of a central bank's decision. So this batch looks for rare events with large trades. `Needed` uses a spread of 10% for a month, or 14% for new listings.

| # | Who must trade, or pays | Why | N | Needed | Stopped at |
|---|---|---|---|---|---|
| 1 | Foreign and taxed holders sell before a large cash payout | Tax on the payout | about 40 | 0.8% | Gate 3 |
| 2 | Early buyers of a new listing that rose sell after one year | A lower US tax rate starts | about 28 | 1.3% | Gate 3 |
| 3 | Holders of a target get the buyer's shares and sell them | They didn't choose the share | about 10 | 1.6% | Gate 3 |
| 4 | Holders sell insurers after a hurricane | Fear of the loss | 2 (guess) | 3.5% | Gate 1 |
| 5 | Holders leave before a report, in the cheapest shares | They don't want the risk | many | – | Entry: a near copy of rule Q2 in `liquid-stock-news.md`, whose years from 2018 were read |
| 6 | A fund that fails must sell its holdings | Its lenders ask for cash | 1 (guess) | 5% | Gate 1 |
| 7 | A state sells the shares that it got in a rescue | Policy | 1 (guess) | 5% | Gate 1 |
| 8 | Holders sell before a drug's trial result | They don't want the risk | – | – | Entry: the registry of trials refused our request |
| 9 | Lenders sell shares that an executive pledged | The loan contract | under 5 (guess) | 2.2% | Gate 1 |
| 10 | Staff plans must sell their own company's shares | A court or a law asks for it | under 5 (guess) | 2.2% | Gate 1 |

**Gate 2.** Ideas 1 and 2 rest on tax law: a tax of up to 30% at source on US payouts to foreigners, and the lower US rate on gains after one year. For idea 3, Mitchell, Pulvino and Stafford (2004) measured pressure around the close of share deals. We know that from a web search.

**The rules, written before any return was read.** All use the liquidity, hedge, measure and bars of batch 1, and hold 21 trading days.

- **Idea 1.** The cash payout is from 5% to 25% of the price. A step that matches a share split is left out. Buy at the close of the day when the share first trades without the payout.
- **Idea 2.** The share gained 30% or more from its first close to ten days before its first year ends. Sell it short at the first close after the year. The borrow fee is 3% a year, which is an assumption.
- **Idea 3.** The buyer is from batch 1, idea 2. Buy it at the first close after the target's last trading day.

### Result: the three ideas fail gate 3

Each ran once, on 2027-01-02, to November 2017. The first try of idea 1 stopped on a fault in the code before it read a return. The rule didn't change.

| Idea | Trades | Gain before costs | t after costs | Yearly ratio | Trades that gained |
|---|---|---|---|---|---|
| 1. Buy after a large cash payout | 586 | −0.72% | −2.13 | −0.51 | 43.5% |
| 2. Sell new listings short after one year | 463 | −0.83% | −1.53 | −0.37 | 46.7% |
| 3. Buy the buyer after a share deal closes | 54 | +1.42% | +0.84 | +0.32 | 53.7% |

The bar is a gain of 0.56% and a t-statistic of 2.5. Idea 3 has the gain, but 54 trades can't prove it. Ideas 1 and 2 lose. The opposite trade of idea 1 would be a new idea that this test suggested, so these years can't prove it. The years from 2018 were not read.

## What two batches say

| Stopped at | Batch 1 | Batch 2 |
|---|---|---|
| Entry | 3 | 2 |
| Gate 1 | 4 | 5 |
| Gate 2 | 1 | 0 |
| Gate 3 | 2 | 3 |

Five forced trades reached a test, and their mean gain before costs is about zero (+0.04% a trade). So a forced trade in a liquid share isn't enough: others already stand ready for it. The members of the portfolio that earn have one more thing in common. Large funds can't take the other side. Bookmakers limit the winners, new and small shares are hard to borrow, and the disaster-bond and rights-offer markets are small.

**Direction for batch 3:** start from what stops large funds, and then look for the payer.

## Batch 3, 3 January 2027: markets that large funds can't enter

### Idea 1: bets on the day's close of the S&P 500 at Kalshi

| Field | Answer |
|---|---|
| What stops large funds | Each market takes only some thousands of contracts of USD 1 |
| Payer | People who bet on a range for the close. Buyers of cheap contracts at Kalshi lose the most (`docs/literature/kalshi-makers-takers.md`) |
| Sign | The bid and the ask of each minute, which Kalshi gives for free from April 2022 |
| Gap | The registry has 101 Kalshi strategies, and none on a share index |

**Gate 1.** There are about 250 days a year. One contract has a spread of about 35 cents. A ratio of 0.5 needs 1.1 cents a day after fees, and the rule trades only when its model sees 3 cents or more. The fee is at most 1.75 cents a contract.

**Gate 2.** The study above measures the payer: takers lose 31.5% on average after fees, over all Kalshi markets that it read.

**The rule, written before any result was read.**

- **Time.** Decide at 12:30 in New York. Trade at the quote of the minute that ends at 12:32. Leave out days that close early.
- **Index now.** The last close of the index, times the change in `SPY` from its last close to 12:30.
- **Fair chance.** Take `SPY`'s return from 12:30 to the close on each earlier day from 2005. Divide each by the VIX close of the day before it, and multiply by the latest VIX close. The fair chance of a range is the share of those returns that end in it, after a normal blur of a tenth of their spread. Only earlier days count.
- **Trade.** Buy "yes" if the fair chance is above the ask by 3 cents and the fee. Buy "no" if it is below the bid by 3 cents and the fee. Each trade is one contract, held to the close.
- **Limits.** The fair chance is from 2% to 98%. Both quotes exist, and they are 5 cents apart or less.
- **Fee.** 0.07 × price × (1 − price) a contract. That is the general rate, and this market may have been cheaper.
- **Measure.** Add up each day's gain. The t-statistic is from monthly sums.

**Split.** The data starts in 2022, so gate 3 uses days to 30 June 2024, and gate 4 uses the later days, once. Gate 3 needs a t-statistic of 2.5. The bid and the ask are in the price, so the rule "twice the cost" becomes: the gain before fees is at least twice the fee.

### Result: idea 1 of batch 3 fails gate 3

The run was on 2027-01-03, once, on 543 days to June 2024. There were 1,467 quotes inside the limits, and 484 trades on 299 days. A minute without a quote in Kalshi's file gives no trade.

| Measure | Result | Bar |
|---|---|---|
| Gain before fees, a contract | 1.89 cents | 2.64 cents (twice the fee) |
| Gain after fees, a contract | 0.57 cents | above 0 |
| t-statistic | +0.32 | +2.5 |
| Yearly ratio | +0.21 | – |

Kalshi's middle price was a better forecast than our model. Its mean squared error was 0.1590, against 0.1607 for the model. Cheap ranges weren't too dear here: those at 5 cents or less cost 3.4 cents on average, and 5.1% of them won. So the loss of takers in the study doesn't show in this market. The days from July 2024 were not read.

### Idea 2: companies that wind up and pay out their cash

**Stopped at gate 1.** Large funds often can't keep a share that will soon stop trading. But we have too few cases. Two exact phrases in the SEC's text search, in 8-K filings and proxy papers, name 559 companies from 2001. Only 72 have prices here. Of these, 20 stopped trading within 900 days and traded USD 100,000 a day, the first in 2014. Some of the 20 aren't real cases, such as `CIT` and `EFC`. That is about one a year, and the skill asks for 100 events.

Part of the cash is also paid after the last trading day, and our prices don't show it.


### Idea 3: one share of each company that rounds up after a reverse split

**Stopped at entry.** Some companies turn a part of a share into a whole share when they join their shares. A holder of one share then gains the new price, which has a median of about USD 4. All 395 events of 2025 would pay USD 2,047 at most. But Interactive Brokers says that it doesn't support such rounding for its customers. The brokers' trade association also asks the exchanges to end it.

### A check of the fees: the broker's other plan

Interactive Brokers also has a Tiered plan: USD 0.0035 a share and at least USD 0.35 an order, plus the fees of the exchange. We add USD 0.0032 a share for those fees. The method is that of `portfolio-at-true-size.md`.

| Portfolio | Fixed plan, from 2018 | Tiered plan, from 2018 | Tiered, from 2023 |
|---|---|---|---|
| 15 members | 0.70 | 1.11 | 0.64 |
| 14 members, no closed-end fund rule | 1.32 | 1.35 | 1.30 |
| 13 members, also no futures | 1.34 | 1.37 | 1.31 |

The closed-end fund rule still loses money on the cheaper plan: −0.86 to 2017 and −0.26 from 2018.

### Idea 4: savings banks after three years, at the size of a small account

| Field | Answer |
|---|---|
| What stops large funds | The middle bank trades so little that only an order of some thousand dollars fits |
| Payer | Owners who sell before a takeover becomes possible |
| Reason | A rule stops most takeovers for three years after a bank converts |
| Sign | The date of the prospectus, from the SEC's search |
| Gap | `exotic-tests.md` has the rule as TH2: +1.34 to 2017 and +0.74 from 2018. It was left because the banks hardly trade |

**This isn't a blind test.** The result of TH2 is known for all years. The events, dates and holding time don't change. The test only repairs its costs and its hedge, and asks if a small account can hold it.

**The repairs, written before the run.**

- **Bills.** TH2 didn't charge the interest that the cash would have earned. Now each dollar in a bank pays the bill rate, and the short sale of `KRE` earns none.
- **Hedge.** An old price makes a bank look calm, so its beta is too low. The beta is now from weekly returns over the 104 weeks before the purchase, with the same week and the week before of `KRE`, added together. It is 0.7 with under 52 weeks, and it is between 0 and 1.5.
- **Size.** The account is USD 100,000. The rule has USD 30,000 of it, and each bank has USD 1,500. At most 20 are open, and a bank that comes when 20 are open is left out.
- **Orders.** An order takes at most 10% of the shares that trade on the day, at the close. It goes on for up to 60 sessions. The same limit holds for the sale.
- **Costs.** Half of the spread is the fitted one, and at least 0.75%. Each order pays USD 1 or 1%. `KRE` costs 0.02% a trade and a borrow fee of 1% a year.
- **Data.** `CHEV`, `UBNK` and `ACFC` stay out, as before.

**Bars.** The ratio of monthly returns is corrected for three months of autocorrelation, since old prices make the risk look small. It must be 0.5 or more from 2010 to 2017 with a t-statistic of 2.5, and 0.5 or more from 2018. Then the portfolio of 13 members must rise.

### Result: idea 4 of batch 3 fails gate 4

The run was on 2027-01-03, once. It has 142 banks with prices and room for 132 of them. The prices end on 2026-12-03 with those of `KRE`.

| Measure | 2010 to 2017 | From 2018 | From 2023 |
|---|---|---|---|
| Ratio of monthly returns | +1.18 | +0.30 | +0.81 |
| **Ratio, corrected for old prices** | **+0.96** | **+0.28** | +0.74 |
| t-statistic | 2.7 | 0.8 | 1.5 |
| Gain a year on the rule's money | 6.2% | 2.2% | 5.0% |
| Ratio with no bills charged, corrected | +0.97 | +0.51 | +1.15 |

- **It passes gate 3 and fails gate 4.** Less than a third of the ratio is left from 2018, and the bar was 0.5.
- **Thin trading wasn't the problem.** The mean order of USD 1,500 was 99.5% filled. A spread twice as wide changes the ratio by 0.05.
- **The interest was.** TH2 held shares and didn't pay for the cash. That is 1.9% a year from 2018, close to half of its gain.
- **The hedge is still small.** The mean beta is 0.26. With a beta of 1 for each bank, the ratio is −0.24 from 2018. So part of the gain is pay for the risk of banks in general.
- **Other tests of this study can have the same fault.** A test by hand that holds shares and doesn't charge the bills shows too high a ratio. Those rules failed already, so no decision changes.

### Ideas 5 to 10

| Idea | Stopped at | Why |
|---|---|---|
| 5. Foreign companies that end their US listing | Gate 1 | The search names 233 companies. Only 3 stop trading here within 270 days of a filing |
| 6. Exchange offers in which a holder of 99 shares or fewer is served in full | Gate 1 | At most 20 filings in each year checked, and a deal has several. O2 in `who-pays-us.md` covers the same right for cash offers |
| 7. Companies that move from the over-the-counter market to an exchange | Gate 1 | At most 15 filings in each year checked. We also have no prices from before the move |
| 8. Warrants left from SPAC mergers against listed options | Entry | We have no prices of warrants |
| 9. Rights that trade on an exchange | Entry | We have no prices of rights |
| 10. US savings bonds, which each person can buy for USD 10,000 a year | Entry | Only US residents and citizens can buy them, and the harness can't hold them |

### Count of batch 3

| Stopped at | Ideas |
|---|---|
| Entry | 4 |
| Gate 1 | 4 |
| Gate 2 | 0 |
| Gate 3 | 1 |
| Gate 4 | 1 |
| Passed | 0 |

**What three batches say.** Thirty ideas gave seven tests and no pass. Events that are closed to large funds are also rare: most give under ten trades a year. Each trade moves by 10% or more, so a few trades can't show a good ratio.

**Change of direction.** The members that keep their ratio at the true size hold one fund for months, and pay almost no fees. So the next batch looks for other sources of return that one fund can hold. It doesn't look for events.
