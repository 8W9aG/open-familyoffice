# Batches of ideas through the five gates

The skill `search-for-strategies` holds the steps and the bars. Each table here is one batch of ten.

## Batch 1, 2 January 2027: people who are forced to trade

`N` is the number of trades a year in shares of USD 5 or more that trade USD 2 million a day. `Needed` is the net gain for each trade that gives a yearly ratio of 0.5, with a spread of 10% for a month. "No estimate" means that we found no study.

| # | Who must trade | Why | N | Needed | Expected | Stopped at |
|---|---|---|---|---|---|---|
| 1 | Funds that buy a company's new convertible notes sell its shares short | It hedges the notes | about 80, in 38 weeks | 0.8% | 1.4% (a) | Gate 3 |
| 2 | Merger traders sell the buyer's shares short in a share-for-share deal | It locks in the gap | about 50 (b) | 0.7% | 1.25% (c) | Gate 3 |
| 3 | Brokers must buy shares that were sold and not delivered | SEC Rule 203(b)(3) | not counted | – | studies disagree | Open |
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

