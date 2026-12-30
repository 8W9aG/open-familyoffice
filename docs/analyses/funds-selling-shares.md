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

## Result: fails

475 filings of about 110 funds. In 258 of them the fund was less than 2% above its NAV. 173 trades are left, or about three open at a time.

| Years | Sharpe ratio after costs | t | With a 5% fee | With no fee | Mean trade before costs |
| --- | --- | --- | --- | --- | --- |
| **From 2018** | **-0.66** | **-2.0** | -0.18 | +0.28 | +1.1% (116) |
| From 2023 | -0.41 | | +0.03 | +0.44 | |
| 2005 to 2017 | -0.78 | -2.8 | -0.55 | -0.31 | -1.3% (57) |

- **The sale of shares adds nothing.** From 2018, funds with the same premium and no such filing gain 1.4% a trade for the short seller. Those that sell shares gain 1.1%.
- **The premium does shrink,** by 1.9 points in 63 sessions. But the fund's payouts and its holdings give most of that back, and the fee takes the rest.
- **Sold a few each day, new shares don't move the price.** A rights offering does, because it is large and has a date.
- **Two choices made before the test:** an offer in a full prospectus counts like one in a supplement, and a fund needs 120 sessions of returns before its trade.
- **The opposite trade wasn't tested.**
