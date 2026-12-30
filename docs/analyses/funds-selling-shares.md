# Closed-end funds that sell new shares at a premium

**Status:** the rule was written on 2026-12-30, before any return after such a filing was computed. The prices, NAVs and payouts are those that `closed-end-fund-discounts.md` pulled. Only the filings are new.

## Idea

A closed-end fund that trades above its NAV can sell new shares into the market, a few each day. The new supply pushes against the premium, and the fund's manager gains from it. So the premium should shrink. Rights offerings (`rights-offerings.md`) work in this way, but at a larger size.

## Rule IS1

- **Event:** a prospectus supplement (forms 497, 424B2, 424B3 or 424B5) of a closed-end fund that says it sells common shares "at the market", through a sales or distribution agreement. The source is the SEC's full-text search.
- **Entry:** sell the fund short at the close of the second session after the filing, if its price was 2% or more above its NAV on the session before. Hold 63 sessions, or to the last price. A filing while the trade is open changes nothing.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open.
- **Hedge:** buy the one of eight ETFs with the highest correlation over the last 252 sessions, as in `fund-payout-cuts.md`. The size is the fund's beta to it, from 0 to 1.5.
- **Costs:** 15 basis points a fund trade, 2 for each ETF trade, and 10% a year to borrow the fund. 5% and 20% are reported.
- **Check:** the same trade in funds with the same premium, but with no such filing in the last 365 days. It must gain less than half as much a trade. If it doesn't, the premium earns the money, and not the sale of shares.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a t-statistic of 2 or more. A ratio above 0 from 2023, and above 0 before 2018. The check above. One run.
- **Also reported:** its correlation with the fund rule in the portfolio (C5), which already sells dear funds short, and with RO2.
