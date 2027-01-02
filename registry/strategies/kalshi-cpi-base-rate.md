# Buy the side of Kalshi's CPI markets that the last year of CPI favours

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1213013215`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). The two Polymarket Bitcoin series name no strike in their ids, so a rule can't compare their prices with Bitcoin's. `KALSHI-GDP` is quarterly. This unit uses the draw's last suggestion, `KALSHI-CPI`, with the CPI itself (FRED's `CPIAUCSL`) as the signal. This thesis was committed before any code was written or any test was run. No price or payout of a CPI market was read first. The write-ups of `kalshi-payrolls-base-rate`, the same rule on payrolls, and `kalshi-cpi-nowcast-value`, which compares the same markets with the Cleveland Fed's nowcast, were read for their summaries only.

## In brief

- **Claim:** Kalshi's CPI prices stray too far from the base rate that the last 12 months of the CPI give.
- **Rule:** In a market's last 30 days, buy the side whose base rate is 10c or more above its price, at 15c to 85c, with 3% of the bankroll, and hold it.
- **Result:** Sharpe -0.36 and +2.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.3%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-cpi-base-rate`, one trial, from 2021-07-02 to 2026-12-13 (1,991 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_cpi_base_rate.py`, with the parameters above.

## The result

**Rejected.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +11.6% | +22.1% |
| Return a year | +2.0% | +3.7% |
| Volatility | 5.0% | 0.1% |
| Sharpe ratio | -0.35 | — |
| Max drawdown | -7.3% | 0.0% |

- The deflated Sharpe ratio is 0.21 against the level of 0.95, and StepM does not reject a zero alpha.
- The mean excess over bills is -0.004% a period, so the excess check fails.
- The mean gross exposure is 1.17%, just above the least of 1%. It held a position on 85% of the days.
- **After the source:** every period is after 2011, and the mean excess is below 0. So the rule failed in the only span that the source leaves.

**The thesis is refuted** by the test set before the run: the mean excess over bills is below 0, and the verdict is `rejected`. The rule gave 2,847 orders, and 204 of them filled at later trades. That made 204 positions, of which 202 settled, in 63 monthly releases. A scratch replay of the same run logged each fill. The table gives the profit after fees on the money paid:

| Side | Markets | Won | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- |
| yes | 104 | 37 | $34,891 | -$6,530 | -18.7% |
| no | 98 | 44 | $74,142 | -$751 | -1.0% |
| both | 202 | 81 | $109,033 | -$7,281 | -6.7% |

- **Both sides lost.** With the same dollars in each market, the yes side lost 20.7% a dollar and the no side 15.0%. So the base rate didn't find mispriced thresholds on either side.
- **The base rate lagged when inflation turned, as the thesis warned.** In the 2022 releases, the rule lost $6,998 on $20,278. In 2025, when inflation was steadier, it made $1,731 on $52,246.
- **A few releases decide it.** 27 of the 63 releases made money. The mean profit of a release is -$116, with a standard error of $200. The best release, July 2025, made $6,168, and the worst, August 2025, lost $6,581.
- **The price holds the better forecast.** `kalshi-cpi-nowcast-value` uses the same markets, window, band and stake, with the Cleveland Fed's nowcast in place of the base rate. It made +6.4% a year with a Sharpe ratio of +0.57. This rule made +2.0% a year with -0.35. So a price far from the base rate was more often near the nowcast, and the base rate's gap was not an error of the market.

**The last release isn't settled in the data.** Two positions on the November 2026 release, which cost $2,059, are marked at their last price.

## What the unit had to do without

- **An order book.** Orders fill only at later trades. The replay recorded 204 fills from 2,847 requests. The other 2,643 requests could include skipped repeats.
- **A forecast that knows of the month.** The base rate reads only past changes. A rule that starts from the base rate and moves toward the nowcast by their measured weights would test Kahneman's rule in full, not only its first step.
- **A long sample.** The markets start in 2021, and the test has 63 settled releases. One release is about one independent bet.

The first is recorded under `wanted` in the spec.

## Literature

Both sources have a page in `docs/literature/`, so this unit opens no literature issue.
