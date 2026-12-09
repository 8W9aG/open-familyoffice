# Buy the side of Kalshi's payrolls markets that the last year of payrolls favours

Draw `draw-1209025033`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it. The two Polymarket Bitcoin series name no strike in their ids, so a rule can't compare their prices with Bitcoin's. This unit uses the draw's last suggestion, `KALSHI-PAYROLLS`, with nonfarm payrolls themselves (FRED's `PAYEMS`) as the signal. This thesis was committed before any code was written or any test was run. Only the markets' ids, open dates and close dates were read first, never a price or a payout. The write-up of `kalshi-payrolls-claims`, which lost money on the same markets, was read too.

## The claim

The price of a Kalshi payrolls market strays too far from the base rate, which is how often a payrolls change like those of the last 12 months passes the market's threshold. So the side whose base rate is well above its price earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **Payrolls are hard to forecast.** Wolfers and Zitzewitz (2004) compare a market's forecasts of US data releases with the outcomes. For payrolls the correlation is 0.22, against 0.73 for retail sales and 0.91 for the ISM index.
- **So a forecast should stay near the base rate.** Kahneman (2011) gives the rule: start from the base rate, and move toward the evidence by the correlation between the evidence and the outcome. With a correlation near 0.22, the move should be small. He argues that people make it too large, because they neglect the base rate.
- **Who loses:** traders who move a threshold's price a long way on one indicator, a forecast or a story about the month.
- **Why it may fail:** the base rate lags when hiring slows or speeds up, and the price can hold that news first. The survey finds that the market's and the economists' errors are about the same, not that a simple mean beats either. Its payrolls sample is 16 releases, so the 0.22 is very uncertain.

## The sources

- **Main source:** Wolfers and Zitzewitz (2004), "Prediction Markets", NBER Working Paper 10504, May 2004 (`docs/literature/prediction-markets-survey.md`). The page gives no last day for the payrolls sample, so the spec gives only the year of publication.
- **Second source:** Kahneman (2011), *Thinking, Fast and Slow* (`docs/literature/thinking-fast-and-slow.md`).

Both were read through this repo's literature pages, because an unattended run reads no external page. Neither source tests this rule, its windows or its thresholds. They are this unit's own choices.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 30` days, and its last trade is at most `fresh: 3` days old.
- **Base rate:** take `PAYEMS` as known then, from its vintages, and its last `months: 12` monthly changes. Fit a normal distribution to them, with their mean and their sample standard deviation. The chance of yes is the chance that a draw from it is above the threshold in the market's id.
- **Side:** yes when the chance of yes is above the yes price by `gap: 0.10` or more. No when the chance of no is above the no price by 10c or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A market with no fill is tried again the next day.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. Twelve months is one year, so it is long enough for a spread and short enough to follow the cycle. The gap is several times Kalshi's largest taker fee of 1.75c a contract. The window, the price band and the stake are those of `kalshi-payrolls-claims`.

## The result expected, and what refutes it

Expected: a return above bills after fees, with gains from both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since March 2023, and the test has little power.
