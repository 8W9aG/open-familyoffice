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
