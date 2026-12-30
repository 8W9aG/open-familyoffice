# Shares of companies in agreed cash takeovers

**Status:** the rule was written on 2026-12-30, before any return of it was computed. The search had already read the results of two near relatives: puts sold on the same deals (`exotic-tests.md`, MO1, 133 trades), and funds of this kind (`fund-risk-premiums.md`, a Sharpe ratio of +0.20).

## Idea

After a cash offer, the shares trade a little below the offer. Holders sell to be free of the risk that the deal fails, and the buyer of their shares earns the gap. The funds hold large deals, where many of them compete. This rule holds each deal in the list, small ones included.

## Rule MA1

- **Deals:** the 1,119 filings of MO1. That is the first definitive proxy (DEFM14A) or tender offer (SC TO-T) of a company from 2010, where the daily returns of sessions 1 to 5 after the filing have a standard deviation below 0.6%.
- **Entry:** buy the share at the close of session 6. MO1's filter needs session 5's close, so the trade comes a session later.
- **Size:** 4% of the capital, with at most 25 deals open. A deal that comes when 25 are open is dropped.
- **Exit:** the last price of the share, when the deal closes, with no cost. After 252 sessions, sell at the close.
- **Hedge:** none.
- **Costs:** half of the fitted spread, plus 5 basis points a trade. The return is above Treasury bills.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run.
- **Also reported, and not part of the pass:** results for deals below and above USD 5 million of trading a day, and the months with failed deals.

## Result of MA1: not a test of the idea

The rule made 952 trades. The Sharpe ratio is -0.79 from 2018 (t -2.4), -1.30 from 2023, and +0.24 from 2010 to 2017. It fails, but the list is the reason:

- **Blank-cheque companies pass the filter.** Their shares stay near USD 10 until the merger, and then many lose most of their value. Grove, Redbox and Offerpad are among the 12 worst trades.
- **Buyers pass it too.** Intel, Keurig Dr Pepper and Curtiss-Wright are in the list, and they weren't for sale.

A price that hardly moves doesn't show a cash offer. The filing's text does.

## Rule MA2: the offer's price comes from the filing

This is a second try at one idea, and it counts as one. It was fixed after MA1's result, and before any filing's text was read.

- **Deals:** the first DEFM14A or SC 14D9 of each company in 365 days, from 2008. Only the company that is for sale files an SC 14D9.
- **Cash price:** the amount that the text names most often as "$X in cash" or "$X per share, in cash", from 0.5 to 1.5 times the last close.
- **Left out:** a text that names a "trust account" three times or more, which is a blank-cheque company. Also a text that pays in shares as well as cash.
- **Gap:** the offer is 1% to 25% above the close of the first session after the filing.
- **Entry:** the close of the next session, which is session 2.
- **All else as MA1:** 4% of the capital, 25 deals at most, the exit, the costs, and the pass.
