# Why did the investor buy? Buying companies that an investor wants sold (2026-12-31)

The maintainer asked us to find the reasons behind the decisions of hedge funds, and not only to copy their positions. An investor who holds over 5% of a US company and wants to influence it must file a form 13D. Item 4 of the form must state the purpose. This page fixes a rule on that purpose before any price is read for it. The rule runs once.

## What is known, from search summaries and not from the papers

- **Brav, Jiang, Partnoy and Thomas (2008),** on 2001 to 2006: the gain around the filing is about 7%. It is nearly 11% when the fund asks for a sale of the company, and near zero when it asks for better governance.
- **Greenwood and Schor (2009),** on 1993 to 2006: the later gains are high for the companies that are bought. For the others, they can't be told from zero.
- **Our own test** of all first forms 13D together had a t-statistic of 1.1 to 2017 (`filing-events.md`).

So the reason that pays seems to be a sale of the company. All our prices are from 2007 on, after the years of both papers.

## The count, made before the rule

The SEC lists 41,362 first forms 13D from 2003 to 2026. A random sample of 400 from before 2018 gave 385 with a readable Item 4. Five of them, 1.3%, firmly ask for a sale. That suggests about 500 first forms, with a wide error. Later amendments add more. The patterns below were written from this sample.

## The rule AS1

- **Filings:** forms 13D and their amendments, from 2007.
- **The request:** a sentence of Item 4 that asks for a sale, a merger, a liquidation or a review of strategic alternatives of the company. A sentence with "may", "might", "could", "from time to time" or "reserves the right" doesn't count, because it is standard text.
- **Left out:** a filing that names a merger agreement, a tender offer, a voting agreement or a share exchange, because a deal exists already. Closed-end funds and blank-check companies, because other rules cover them.
- **One trade for each company and investor:** the first filing with a request.
- **Trade:** buy at the close of the first session after the filing date. Hold for 252 sessions, or until the share stops trading.
- **Limits:** a price of USD 2 or more, and a mean traded value of USD 500,000 a day over 60 sessions.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Hedge:** a short of `IWM` equal to the long, with 0.5% a year for the borrow.
- **Costs:** the half spread that our US panel estimates for each share, with the commission, and 2 basis points for the hedge.
- **Comparison:** first forms 13D that ask for a seat on the board and not for a sale, with the same trade.

## Changes after the texts were read, and before any price

The search found 8,184 filings. The first patterns gave 1,033 trades, but only about 22 of 50 random matches were real requests. The others were news from the company, legal terms or general advice. So the patterns now also ask for these:

- **The investor must ask.** The sentence needs a word such as "urge", "call on", "recommend", "believe" or "should" before the sale.
- **The company's own news doesn't count,** such as a sentence with "announced" or "press release". A sentence that opposes a sale doesn't count.
- **The same text for the same company counts once,** when members of one group file it more than once.
- **A sentence on a proposal that "was defeated" doesn't count.** One investor repeats it in its forms on many other companies.
- **The comparison uses the same care.** The investor must nominate directors or ask for a seat, and the sentence can't describe a contract.

In a second sample of 50, about 37 were real requests, and eight of the others were the repeated text on the defeated proposal.

## A pass

- a monthly Sharpe ratio of +0.6 or more from 2018, after costs.
- a t-statistic of 2 or more over all years. This is one idea from published work, and not one of a list of 40.
- a ratio above 0 before 2018, and above 0 from 2023.
- a mean trade before costs of more than twice the comparison's.

## Limits known before the test

- **Fixed patterns read the text,** and no language model does, because a model can know how a famous case ended. A pattern makes mistakes, so 50 random matches are read by eye before any price, with the names hidden.
- **The trades overlap for a year,** so the number of independent events is smaller than the number of trades.

## Result: AS1 fails

The final patterns gave 313 requests at 287 companies, and 92 cases for the comparison. In a third sample of 50, about 43 were real requests.

| | Asked for a sale (AS1) | Asked for a board seat |
| --- | --- | --- |
| Trades | 119 | 45 |
| Sharpe ratio, all years | −0.20 (t −0.9) | +0.42 (t +1.9) |
| Before 2018 | −0.19 | −0.05 |
| From 2018 | −0.21 | +1.01 |
| From 2023 | −0.08 | +0.77 |
| Mean trade before costs | −3.0% (standard error 3.9%) | +18.7% (standard error 11.3%) |
| Middle trade before costs | −6.7% | +6.4% |

- **The loss comes before costs,** so lower costs can't save it.
- **The likely reason is time.** The papers measure the gain around the filing. This rule buys after the first close, when that gain is in the price. We checked this after the result. The 119 shares beat `IWM` by 5.0% in the 20 sessions up to our purchase, with a standard error of 1.6%. Then a company that finds no buyer falls.
- **The comparison isn't a new strategy.** Its good years are hindsight, a few trades make its mean, and it earns nothing before 2018.

**Faults fixed after the first run.** The price files of three bought companies went on after their last trade, with false prices. A trade now ends at the first five sessions without volume. The file for the old Gannett was that of its buyer, so that trade is out. The verdict was the same in each run.

**Limit.** Prices are missing for 99 of the 313 cases, and 90 of these are from before 2018. Some of those companies were bought, so the result before 2018 can be too low. From 2018, 9 of 89 are missing, and the rule loses there too.
