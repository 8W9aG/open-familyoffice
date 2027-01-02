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

## First result: it misses its bar, on a list that isn't complete (2026-12-31)

The search found 110 calls, and 99 pass the limits on price and volume. Prices of nine shares that left the market, or changed their symbol, come from hourly bars. Two companies have no prices.

| Monthly, after costs | All years | t | Before 2018 | From 2018 | t | From July 2021 | From 2023 | Without 2020 and 2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **WR1, fee of 20%** | **+0.29** | **1.4** | -0.37 | **+0.54** | 1.6 | +0.83 | +0.39 | +0.36 |
| Fee of 50% | +0.11 | 0.5 | -0.48 | +0.28 | 0.8 | +0.59 | +0.16 | +0.25 |

- **The mean trade is +5.5% before costs,** with a standard error of 1.8%. The same trade 60 sessions earlier is -11.5%.
- **Two conditions fail:** +0.6 from 2018, and a t of 2 over all years.
- **One year decides much of it.** 2022 gave 28.7 of the 39.3 points from 2018.
- **The list has two faults, and neither depends on a price.** Two calls paid more than USD 0.25 a warrant and stayed in by mistake. About 5,400 filings that the search found, mostly exhibits with contracts, weren't read yet.

**What comes next, fixed now:** each filing left is read, and four more wordings are searched. Each new call that fits WR1 is added, and the two calls are taken out, whatever that does to the result. The rule, the costs and the bar don't change. The figure with the whole list is the one that counts.

## Final result: WR1 fails (2026-12-31)

About 10,700 filings were read. The list has 111 calls, and 98 pass the limits. Four calls were added: Cassava, Corbus, Skillz and Ohio Legacy. Three came out. RGA and Payoneer paid more than USD 0.25 a warrant. Stone Energy's date was a term in a contract and not a call.

| Monthly, after costs | All years | t | Before 2018 | From 2018 | t | From July 2021 | From 2023 | Without 2020 and 2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **WR1, fee of 20%** | **+0.31** | **1.5** | -0.45 | **+0.60** | 1.8 | +0.92 | +0.40 | +0.35 |
| Fee of 50% | +0.14 | 0.7 | -0.51 | +0.34 | 1.0 | +0.68 | +0.17 | +0.24 |
| Double spread | +0.29 | 1.4 | -0.47 | +0.56 | 1.7 | +0.89 | +0.37 | +0.33 |

- **Two conditions fail.** The t over all years is 1.5, and the rule needs 2. The ratio from 2018 is 0.599 before rounding, just under the bar of 0.6. The other conditions hold.
- **The mean trade is +5.7% before costs** (standard error 1.9%). The same trade 60 sessions earlier is -11.6%. So the shares rise before the call and fall during it.
- **The trades overlap.** 44 of the 98 are from 2021, so the t of the mean trade counts too many independent trades. The monthly t is the fair one.
- **2022 gives 67% of the gain from 2018.** Without that year, the ratio from 2018 is +0.26.
- **It isn't added to the portfolio.** Its correlation with the pool is +0.05, so it is the best lead of this group. New calls in the coming years can prove or refute it.
