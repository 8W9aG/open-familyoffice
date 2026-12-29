# Selling short after a reverse split (2026-12-30)

A company whose price has fallen too low joins several shares into one, so that the exchange doesn't remove it. This page tests whether such shares go on falling. The rule is fixed here before any return is read. Only the number of events was counted.

## Why it should pay

- **The split is a sign of weakness.** The company does it because it has no better way to lift the price. Many then sell new shares, which need a price above USD 1.
- **Slow buyers.** A holder who sees a higher price can miss that nothing else changed.
- **Who pays:** the holders who keep the shares, as in the new-listing rule. A share that is dear to borrow keeps the price too high.
- **It is known.** Kim, Klein and Rosenfeld (2008) report low returns for years after reverse splits. They also find that few of these shares can be sold short. So the fee decides this test.
- **It should not follow the new listings.** Those paid most in 2021. Reverse splits are most frequent from 2022 to 2026: 251 of the 386 events.

## The rule RS1

- **The event:** the raw price rises against the adjusted price by a factor of 1.9 or more in one session.
- **Limits, at the fifth session after the split:** a price of USD 5 or more, USD 2 million a day over 20 sessions, and a volatility of 25% a year or more over 60 sessions. These are LU3's (`lock-up-expiry.md`).
- **Entry:** at the close of the sixth session. The five sessions give the exchange time to list options on the new shares.
- **Exit:** at the close of the first session 100 days later, as in LU3.
- **Size:** 5% of the capital, times 60% over the stock's volatility when that is over 60%. At most 20 are open. LU3 has no such cut, but these stocks move far more, and one short can lose many times its size.
- **The fee:** from the options of the session before the entry, as in LU3. A stock with a fee over 20%, or with none, is left out. Its fee is charged, and at least 0.5% a year.
- **The hedge:** IWM and QQQ, sized by LU3's regression on the past 100 sessions.
- **Costs:** LU3's fitted spreads, and 5 basis points a trade.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more. A t of 2 or more on all months from 2010. A return above 0 from 2023.
- **Also reported:** twice the fees, twice the spreads, LU3's equal size, the stocks left out, and the correlation with LU3.

## Limits known before the test

- **The options of a split stock are odd for some weeks.** Old contracts deliver a changed number of shares. The strikes near the new price are mostly new contracts, but some fees can be wrong.
- **The fee can rise,** and the lender can call the shares back.
