# Closed-end funds that cut their payout

**Status:** the rule was written on 2026-12-30, before any return after a cut was computed. The prices, NAVs and payouts are those that `closed-end-fund-discounts.md` pulled. Nothing new was downloaded.

## Idea

Private holders buy closed-end funds for their payout. When a fund cuts it, some sell in a hurry, although the value of the fund's holdings hasn't changed. A buyer after the cut earns the way back.

## Rule DC1

- **Cut:** a payout, on its ex-date, of 90% or less of the payout before it. The three payouts before it are equal to within 2%, so that a special payout isn't taken for a cut.
- **Entry:** buy the fund at the close of the second session after the ex-date. Hold 63 sessions, or to the last price.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open.
- **Hedge:** sell short the one of eight ETFs (stocks, municipal bonds, junk bonds, corporate bonds, emerging markets, energy, property, preferred shares) with the highest correlation over the last 252 sessions. The size is the fund's beta to it, from 0 to 1.5.
- **Costs:** 15 basis points a fund trade, 2 for each ETF trade, and 0.5% a year to borrow the ETF.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run. Its gain over the fund rule in the portfolio (C5) is reported, because both buy cheap funds.
- **Limit known before the test:** a fund announces a cut some weeks before the ex-date, so the rule comes late.
