# Buy the side of Kalshi's CPI markets that the last year of CPI favours

Draw `draw-1213013215`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/polymarket_prices.py`). The two Polymarket Bitcoin series name no strike in their ids, so a rule can't compare their prices with Bitcoin's. `KALSHI-GDP` is quarterly. This unit uses the draw's last suggestion, `KALSHI-CPI`, with the CPI itself (FRED's `CPIAUCSL`) as the signal. This thesis was committed before any code was written or any test was run. No price or payout of a CPI market was read first. The write-ups of `kalshi-payrolls-base-rate`, the same rule on payrolls, and `kalshi-cpi-nowcast-value`, which compares the same markets with the Cleveland Fed's nowcast, were read for their summaries only.

## The claim

The price of a Kalshi CPI market strays too far from the base rate, which is how often a monthly CPI change like those of the last 12 months passes the market's threshold. So the side whose base rate is well above its price earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **A forecast should start from the base rate.** Kahneman (2011) gives the rule: start from the base rate, and move toward the evidence by the correlation between the evidence and the outcome. He argues that people move too far, because they neglect the base rate.
- **Monthly CPI is hard to forecast past its trend.** A month's change is noisy: since 2020 its standard deviation is 0.32 points (`docs/tickers/CPIAUCSL.md`, section 4), against thresholds 0.1 points apart. So a strong view on one month needs strong evidence.
- **Who loses:** traders who move a threshold's price a long way on one story about the month, such as a gasoline move or a used-car index.
- **Why it may fail:** the CPI markets have a better guide than the base rate. The Cleveland Fed's nowcast is free, and the price can follow it. Where the nowcast and the base rate differ, the nowcast is likely nearer. Then this rule buys the side that the nowcast already priced out. The base rate also lags when inflation turns, as in 2021 and 2022. The payrolls version of this rule was rejected (Sharpe +0.23).

## The sources

- **Main source:** Kahneman (2011), *Thinking, Fast and Slow* (`docs/literature/thinking-fast-and-slow.md`). It is a book on judgement, not a test on data, so it has no sample end. The spec gives only the year of publication.
- **Second source:** Wolfers and Zitzewitz (2004), "Prediction Markets", NBER Working Paper 10504 (`docs/literature/prediction-markets-survey.md`), on how well markets forecast US data releases.

Both were read through this repo's literature pages, because an unattended run reads no external page. Neither source tests this rule, its window or its thresholds. They are this unit's own choices.

## What the dependency graph says

`docs/tickers/CPIAUCSL.md` (section 4) says that the latest build has no usable edge for CPI. `KALSHI-CPI` has no ticker report. So the rule uses no edge, and the thesis neither agrees nor disagrees with one. The report finds that the monthly change in points has an autocorrelation of 0.585 at lag 1, part of it from the level's growth. A base rate of recent changes uses that persistence.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-CPI` market:

- **Window:** the market closes within `days_to_close: 30` days, and its last trade is at most `fresh: 1` day old.
- **Base rate:** take `CPIAUCSL` as known then, and its last `months: 12` monthly changes in percent. A change is read only between two values one month apart, so a missing month, such as October 2025, gives no change. Fit a normal distribution to the changes, with their mean and their sample standard deviation.
- **Chance:** the published change has one decimal, so yes pays when the change before rounding is 0.05 points or more above the threshold in the market's id. The chance of yes is the chance that a draw from the distribution is above the threshold by 0.05 points or more, as in `kalshi_cpi_nowcast_gap.chance`.
- **Side:** yes when the chance of yes is above the yes price by `gap: 0.10` or more. No when the chance of no is above the no price by 10c or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.03` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A market with no fill is tried again the next day. An order is cancelled at the next CPI release (#2852).
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. Twelve months is the window of the payrolls version. The gap is several times Kalshi's largest taker fee of 1.75c a contract. The window, the freshness, the price band and the stake are those of `kalshi-cpi-nowcast-value`, so the two rules differ only in their forecast.

## The result expected, and what refutes it

Expected: a return above bills after fees, with gains from both sides and from many releases, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one release share one outcome, so the sample is about one independent bet for each month since 2021, and the test has little power. A result worse than `kalshi-cpi-nowcast-value` would say that the price already holds the better forecast.
