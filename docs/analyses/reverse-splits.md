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

## The result of RS1: it fails (2026-12-30)

It ran once. Of 386 events, 122 have a fee, and 111 of those are 20% a year or less.

| | From 2010 | 2010 to 2017 | From 2018 | From 2023 |
|---|---|---|---|---|
| **RS1** | -0.15 (t -0.6) | +0.66 | **-0.48** | **-0.70** |
| Twice the fees | -0.22 | +0.61 | -0.56 | -0.79 |
| Twice the spreads | -0.17 | +0.64 | -0.50 | -0.72 |
| LU3's equal size | -0.22 | +0.64 | -0.43 | -0.54 |

The stocks left out tell more than the stocks traded.

| Group | Events | Mean gain of the short, before costs and fees |
|---|---|---|
| Fee of 20% or less | 111 | -3.8% (se 8.3%) |
| No fee, almost all with no options | 264 | **+41.0%** (se 3.3%) |
| Fee over 20% | 11 | +31.2% (se 10.3%) |

- **The shares that can be sold short cheaply don't fall.** A few of them multiply: AGL and NKTR each cost more than five times the size of the short.
- **The shares with no options fall by 41% in 100 days.** Their fee isn't known here. This is what Kim, Klein and Rosenfeld found: the fall is there where the short is hard.
- **A daily record of the broker's fees would decide it.** At a fee of 100% a year, 100 days cost about 27%, so some gain could be left. Such a record is the `stock-borrow-fees` dataset that `new-listings-short` lists as wanted.
- **The gain above can't be earned as it stands.** It assumes a share that can be borrowed, at no fee.

## Would a paid record of fees save this? Probably not (2026-12-30)

RS1 was run again with one assumed fee for each stock that shows none. It is a sensitivity check and not a trial. The estimate adds the rule to the pool of fourteen, which has 1.75.

| Assumed fee a year | RS1 from 2018 | The pool from 2018, estimate |
| --- | --- | --- |
| 20% | +0.89 | 1.99 |
| 50% | +0.67 | 1.89 |
| 100% | +0.28 | 1.73 |
| 150% | -0.11 | 1.57 |

So the rule helps only when the fee is under about 90%. The broker's public list of 29 December 2026 has 24 of the 25 such stocks that split since July. **Their median fee is 98%, a quarter pay 391% or more, and several have only 1,000 to 3,000 shares to lend.** Some have a fee under 50%, but the shares that were cheap to borrow didn't fall in RS1. These are fees of one day, and the past can differ.

The same check on LU3's new listings with no fee gives no gain either. At an assumed fee of 3%, the pool's estimate is 1.90 with them and 2.03 without them. **So a paid record of fees isn't worth its price for this search.**
