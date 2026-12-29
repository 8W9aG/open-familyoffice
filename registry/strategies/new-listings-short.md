# New stocks sold short in their second hundred days

## In brief

- **Claim:** the price of a new stock falls from about day 100 to day 200 after its listing.
- **Rule:** it sells such a stock short at day 100 and buys it back at day 200, with a long hedge in IWM and QQQ.
- **Result:** 4.9% a year against bills' 2.6% from 1992 to 2026, with a drawdown of 33.4%, and no positions before October 2009; candidate.

## The claim

The price of a newly listed stock falls against small and growth stocks from about day 100 to day 200 after its listing.

## The mechanism

The buyers of a new stock pay for a hope. The first two or three reports come in the months after the listing, and many of them disappoint. The holders from before the listing also sell in this time. A trader who thinks that the price is too high must borrow the share, and a new share has few lenders. So the price can stay too high for months. The buyers of the first months pay the trader who is short.

The end of the lock-up, near day 180, is not the cause. The study sold on a control date near day 120, and that date gained as much.

## The sources

- The rule comes from the study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) (`docs/analyses/lock-up-expiry.md`, LU3), and not from a paper. So the spec names no source, and no date splits the record.
- The listings come from Alpha Vantage's list of active and delisted symbols.
- The dependency graph is not used. It has no series of new stocks.

## The rule

- **Units:** the 832 companies in the basket [`new-listings`](../baskets/new-listings.yaml). Each had options near day 100.
- **Limits, at the session before the entry:** a price of USD 5 or more as it traded, a mean of USD 2 million a day over 20 sessions, and a volatility of 25% a year or more over 60 sessions. The fee to borrow is 20% a year or less.
- **Entry:** sell short at the close of the first session on or after day 100 from the listing.
- **Exit:** buy back at the close of the first weekday on or after day 200.
- **Size:** 5% of the capital for each short, with at most 20 open. The gross exposure is at most 2.
- **Hedge:** a long position in IWM and QQQ. One regression on overlapping weekly returns since the listing gives its size, and no weight is below 0.
- **The fee to borrow:** each stock's own, from put-call parity in its options ([`alpha-vantage-listing-fees`](../datasets/alpha-vantage-listing-fees.yaml)), and at least 0.5% a year.
- **Two changes from the study:** a position trades only when it is more than a tenth of its target away from it, where the study let it drift. The study also had no limit on the gross exposure.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +0.9 since 2018, and about +0.65 since 2010. The study's own model gives +0.94 and +0.68. The harness gave less than the study for the rights offerings, so a lower number is likely here too.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **It is the third trial of its idea.** The first sold for 11 sessions around the end of the lock-up, and failed. The second held from day 100 to day 200 at one mean fee for every stock, and failed. The days 100 to 200 were chosen after the first trial.

- **A repair before the first result.** The first run named four futures in place of stocks with the same symbols: CC, KC, LE and ZS. It was stopped, and its result was not read. The stocks now have the ids `CC.STOCK`, `KC.STOCK`, `LE.STOCK` and `ZS.STOCK`.
- **A repair after the first result.** The first run was rejected. Its monthly Sharpe ratio was +0.21 from 2010 and +0.37 from 2018, with a drawdown of 39.3%. The new stocks had no quoted spread in the registry, so the harness charged a mean of 80 bp for each trade. The registry now has a fitted spread for each (`scripts/listing_spreads.py`), as #2302 did for the S&P 100. The rule did not change. The result below is from the run with those spreads.

## The result

The verdict is **candidate**. The deflated Sharpe ratio passes. The return over the bills on the whole record is not proved, because the rule holds nothing before October 2009.

| Monthly, over the bills | From 2010 | t | From 2018 | t | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| This run, with fitted spreads | +0.47 | 2.0 | +0.67 | 2.0 | +0.36 | +0.26 |
| The first run, with the estimate from daily ranges | +0.21 | | +0.37 | | +0.08 | +0.01 |

- **The thesis is at its limit.** The t from 2010 is 1.96, just under two standard errors. The study expected +0.94 from 2018.
- **The costs decided the first verdict.** A cost of 80 bp a trade came from a method that suits stocks with no known spread. The fitted spreads have a median of 19 bp, so one trade costs about half of that.

## What weakens it

- **Most of the gain came in 2021,** after a wave of new listings. The ratio from 2023 is +0.26.
- **The fee is an estimate.** It comes from options on one day. One stock's fee can be far wrong, and it can rise during the trade.
- **The stocks with no options are left out.** Half of the study's candidates had no fee.
- **The spreads are fitted, and to one year.** They are too low in a crisis.
- **Tax:** the record is before tax, because the tax rules here don't cover short positions.
