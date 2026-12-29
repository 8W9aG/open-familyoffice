# Buying a closed-end fund after an activist's filing (2026-12-30)

An investor who buys over 5% of a fund and wants to change it must file a form 13D. A few firms do this to closed-end funds that trade below their net asset value. They push the fund to buy back shares near that value, to change its manager, or to close. This page tests buying the fund after the filing. The rule is fixed before any price is read for it. Only the filings were counted.

## Why it should pay

- **Who pays:** the holders who sold at the discount, and the manager, who loses fees.
- **Why others don't take it all:** the funds are small, the outcome takes months, and most holders of these funds are private.
- **It needs no short in a fund,** so no fund has to be borrowed. The parent idea, `closed-end-fund-discounts-within-type`, loses most of its return to costs and fees. This rule trades each fund twice.

## The rule AF1

- **The event:** the first form 13D (not an amendment) on a listed US closed-end fund, from 2010 on, by Saba, Bulldog, Karpus, City of London, Western Investment, Ancora, RiverNorth, Relative Value Partners, Special Opportunities, Sit, Lazard, Wolverine or Almitas. The firm must be a filer, and not only a name in the text. These firms were chosen because they are known for this, with their results since then in view.
- **Entry:** at the close of the second session after the filing. **Exit:** 250 sessions later, or at the last price of a fund that ends.
- **Limits:** a price of USD 2 or more, and USD 250,000 a day.
- **Size:** 5% of the capital each, at most 20 open. A position drifts.
- **Hedge:** short positions in SPY, MUB, HYG, LQD and EEM. A regression on overlapping weekly changes over the past 252 sessions sizes them, and no size is below 0. The hedge costs 0.5% a year to borrow.
- **Costs:** the fitted spread of `lock-up-expiry.md`, 5 basis points a trade, and 1 basis point for a hedge.
- **Pass, all needed:** a monthly Sharpe ratio of +0.5 or more from 2018, a t of 2 or more from 2010, and a return above 0 from 2023.
- **Also reported:** the mean gain of a trade in its first and second half, twice the spreads, and the correlation with the pool and with the closed-end fund rule.

## Limits known before the test

- **The filings come in groups.** Saba files on many funds at once, so the trades are not independent. The t uses months, not trades.
- **The discount narrows for all funds in some years,** such as 2021. The hedge doesn't remove that.
- **The holding time of 250 sessions is a guess,** taken as one year for a campaign.
