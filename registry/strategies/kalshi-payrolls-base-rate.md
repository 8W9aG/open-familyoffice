# Buy the side of Kalshi's payrolls markets that the last year of payrolls favours

Draw `draw-1209025033`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it. The two Polymarket Bitcoin series name no strike in their ids, so a rule can't compare their prices with Bitcoin's. This unit uses the draw's last suggestion, `KALSHI-PAYROLLS`, with nonfarm payrolls themselves (FRED's `PAYEMS`) as the signal. This thesis was committed before any code was written or any test was run. Only the markets' ids, open dates and close dates were read first, never a price or a payout. The write-up of `kalshi-payrolls-claims`, which lost money on the same markets, was read too.

## In brief

- **Claim:** Kalshi's payrolls prices stray too far from the base rate that the last 12 months of payrolls give.
- **Rule:** In a market's last 30 days, buy the side whose base rate is 10c or more above its price, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.23 and +6.2% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 12.7%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-payrolls-base-rate`, one trial, from 2023-03-12 to 2026-12-09 (1,369 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_payrolls_base_rate.py`. It used the parameters above. A second run after two comments were added to the code gave the same numbers.

## The result

**Rejected.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +25.5% | +18.5% |
| Return a year | +6.2% | +4.6% |
| Volatility | 7.9% | 0.0% |
| Sharpe ratio | +0.23 | — |
| Max drawdown | −12.7% | 0.0% |

- The deflated Sharpe ratio is 0.67 against the level of 0.95, and StepM does not reject a zero alpha.
- The mean excess over bills is +0.005% a period, so the excess check passes.
- The mean gross exposure is 0.77%, under the least of 1%. It held a position on 87.5% of the days, but most positions were small.
- **After the source:** every period is after 2004, and the mean excess is above 0. With a Sharpe ratio this low, that is weak support.

**The thesis did not hold by the test set before the run,** because the verdict is `rejected`. The excess over bills has the expected sign, but it can't be told from luck. The rule ordered 259 markets and bought 243 of them. Of those, 235 settled, in 44 monthly reports. The table gives the profit after fees on the money paid:

| Side | Markets | Won | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- |
| yes | 114 | 69 | $49,525 | +$4,095 | +8.3% |
| no | 121 | 43 | $29,541 | +$2,348 | +7.9% |
| both | 235 | 112 | $79,066 | +$6,443 | +8.1% |

- **A few reports decide it.** 27 of the 44 reports made money. The mean profit of a report is $146, with a standard error of $401. The three best reports made $17,861 between them, which is more than the whole profit.
- **The base rate lagged when hiring slowed, as the thesis warned.** In the 2025 reports, the yes side lost $9,275 on $30,227. The July 2025 report alone lost $8,322, and it lost all 3 of its markets.
- **The no side is weaker than its dollars say.** It won 43 of 121 markets at a mean cost of 45c. With the same dollars in each market, it would have lost 8.5% a dollar, and the yes side would have made 28.8%. This split was made after the test, so it is no ground for a rule that buys only yes.

**The last report isn't settled in the data.** The stored Kalshi trades end on 2026-12-03, one day before the November 2026 report. So the test marks its 8 positions at their last price, $496 in all. By `PAYEMS` as first published, payrolls fell by 6,000, and the positions would pay $1,072. That would make the return +6.4% a year in place of +6.2%. The exposure would still be under 1%, so the verdict would still be `rejected`.

## What the unit had to do without

- **An order book.** Orders fill only at later trades, so the money in one report ranged from $2 to $8,668. The exposure check fails for this reason.
- **The consensus forecast.** The rule can't tell a price that moved on noise from one that moved with the economists' forecast. Issue #1405 asks for this dataset.
- **A long sample.** The markets start in 2023, and the test has 44 settled reports.

The first two are recorded under `wanted` in the spec.

## Literature

Both sources have a page in `docs/literature/`, so this unit opens no literature issue.
