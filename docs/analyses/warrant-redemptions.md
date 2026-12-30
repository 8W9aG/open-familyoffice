# Selling a company short while it calls in its warrants (2026-12-31)

A warrant is a right to buy a new share at a fixed price. Many companies can redeem their warrants for a cent each once the share is well above that price. The holders then have about 30 days to use the warrants or lose almost all of their value. This page fixes the rule before any price is read around these events.

## Why it should pay

- **Who pays:** holders who must act by a known date. They sell shares to raise the cash, or to lock in the gain of the warrant.
- **It is the mechanism of two rules that pay.** `rights-offerings.md` sells funds and companies short while holders use rights to buy new shares.
- **The evidence:** Alderson and Betker (2003) find that shares fall on the day of such a call. Only a summary of the paper was read. No study was found for the days after the call, which are the days that this rule trades.

## The rule WR1

- **Events:** each form 8-K from 2004 that announces the redemption of all of a company's public warrants, or of a whole class. It must state the redemption date, from 10 to 75 days after the filing. A later filing on the same redemption isn't a new event. The redemption of a shell company's shares isn't an event. A redemption at more than USD 0.25 a warrant isn't one either, because its holders can wait for the cash. This last limit came from reading two filings, before any price was read.
- **Trade:** sell the share short at the close of the second session after the filing. Buy it back at the close of the redemption date, or of the last session before it.
- **Only shares that can be traded:** a price of USD 3 or more, and a mean dollar volume of USD 1 million a day. The mean is over the 60 sessions before the entry, or over the 20 or more that exist.
- **Size:** 10% of the capital a trade. With more than five open, they share 50% equally.
- **Hedge:** a long position in `IWM` equal to the short. Many of these shares are too new for a regression.
- **Costs:** the fitted half spread of `lock-up-expiry.md` plus 5 basis points a trade, and a borrow fee of 20% a year. The stress is 50%.

## A pass

All of these, on monthly returns after costs:

- a Sharpe ratio of +0.6 or more from 2018.
- a t-statistic of 2 or more over all years.
- a ratio above 0 from 2023, and above 0 with 2020 and 2021 left out.
- a mean trade, before costs, of more than twice that of the same trade 60 sessions earlier. The earlier trade needs prices, so new shares have none.

A rule that passes is tested again with each share's own borrow fee, where a history exists.

## Limits known before the test

- **Most events are from 2020 and 2021,** after the boom in shell companies. Such shares fell for other reasons too. The earlier trade and the two conditions on years are there for this.
- **A call follows a rise,** because the share must be well above the exercise price. A fall afterwards can be a plain reversal.
- **The borrow fee can be far above 20%,** because holders of warrants sell the same shares short.
