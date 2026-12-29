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

## The result: AF1 fails (2026-12-30)

It ran once. Of 290 funds with a first filing, 199 pass the limits and have prices before and after it. Of the others, 58 trade too little, 19 have no prices and 12 have too short a history. The 19 are funds that closed, most of them before 2015.

| | From 2010 | t | From 2018 | t | From July 2021 | From 2023 | Trades | Mean gain before costs |
|---|---|---|---|---|---|---|---|---|
| **AF1** | +0.39 | **1.6** | +0.58 | 1.7 | +1.00 | +0.52 | 173 | +3.6% (se 1.0%) |
| Twice the spreads | +0.30 | 1.3 | +0.49 | 1.5 | +0.91 | +0.38 | 173 | |
| Saba's filings only | +0.47 | 1.9 | +0.61 | 1.8 | +0.90 | +0.49 | 85 | +5.1% (se 1.5%) |
| Without Saba | +0.18 | 0.7 | +0.36 | 1.1 | +0.95 | +0.81 | 92 | +2.5% (se 1.4%) |

- **It misses one condition:** a t of 2 from 2010.
- **The best trades are oil and gas funds bought in 2021.** NDP, SMM, SRV and CEN gained 45% to 65%. The hedge has no energy fund, so a part of this is the rise of energy shares and not the activist.
- **It is almost unrelated to the pool** (+0.17 from 2018) and to the closed-end fund rule (+0.14).
- **The effect may be real but small:** 3.6% a trade over a year. It would need more filings to prove it.
