# Buy no on the Fed threshold in doubt after a stock sell-off

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1217102521`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The two Polymarket Bitcoin series name no strike in their ids, so the research report's "touch price" idea can't run yet. The three ideas in section 8 of the `KALSHI-FED` report are tested already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit trades `KALSHI-FED`, and reads a signal that no Kalshi Fed strategy reads yet: the S&P 500's own fall, from SPY's daily closes. This thesis was committed before any code was written or any test was run. No price or payout of a Fed market was read for it. The summaries of `kalshi-fed-bill-lead` and `kalshi-fed-doubt-bill-lead` were read.

## In brief

- **Claim:** After the S&P 500 falls 5% in 14 days, the dovish side of each coming Fed meeting's threshold in doubt wins more often than its Kalshi price says.
- **Rule:** After SPY's 14-day log fall reaches 5%, buy no on each meeting's threshold nearest 50c, at 15c to 85c, within 60 days of the decision, with 5% of the bankroll.
- **Result:** Sharpe -0.13 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.6%; rejected.

## The claim

After the S&P 500 falls by 5% or more in 14 days, the "no" side of each coming Fed meeting's threshold in doubt earns more than bills after Kalshi's fee. Each Kalshi Fed market asks whether the upper bound of the federal funds rate is above a threshold after a meeting. So "no" is the dovish side: a lower rate than the threshold.

## The mechanism

- **The Fed put.** The Fed has eased, or held back from tightening, after large falls in stocks. A large fall lowers wealth and tightens financial conditions, and the FOMC's minutes name the stock market as a reason. Traders of fed funds futures know this, and they reprice quickly.
- **A thin market can lag.** A Kalshi Fed market can trade only a few times a day, and its traders are retail. `docs/literature/informed-trading-prediction-markets.md` and `docs/literature/prediction-market-calibration.md` describe prices that adjust slowly where few traders correct them. A sell-off is a clear, public event, but it is about stocks, not the Fed. So a Kalshi trader who watches the data releases may not move a Fed price for it.
- **Who loses:** Kalshi traders who keep a hawkish quote, or buy yes, through a sell-off.
- **Why it may fail:** a sell-off can come from inflation news, as in 2022, when the Fed kept hiking through each fall. Then the dovish side loses. `kalshi-fed-bill-lead` found no lag of Kalshi's Fed prices behind the bill yield, and Diercks, Katz and Wright (2026), as that unit cites, find Kalshi's Fed prices at least as good as fed funds futures.

## The sources

- **Cieslak and Vissing-Jorgensen, "The Economics of the Fed Put"**, as background for the mechanism. This run reads no external pages, so the thesis gives no sample end and no publication date for it, and the spec sets no `source`. A literature issue is opened for it.
- **Page and Clemen (2013)** (`docs/literature/prediction-market-calibration.md`): far from expiry, few traders correct a price.
- **`docs/tickers/KALSHI-FED.md`**, sections 4 and 5, for how the markets behave. The rule is not one of its ideas.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one. SPY is read as a signal, not through the graph.

## The exact rule

At 00:00 UTC each day:

- **The signal:** SPY's last daily close known at the decision, from `yahoo-finance`, and its last close at or before 14 days (`lookback: 14`) before that close's date. When the log change is at or below −`move: 0.05`, the side is no. Else buy nothing. A rise buys nothing: the Fed put is one-sided.
- **The meetings:** the open `KALSHI-FED` markets with a threshold in their id that close within `days_to_close: 60` days. A meeting is the markets that close on one UTC day.
- **The threshold in doubt:** for each meeting, the market whose last trade is nearest 50c in whole cents, as in `kalshi-fed-doubt-bill-lead`. The market id breaks a tie.
- **Price:** buy no when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The band and the stake are those of `kalshi-fed-doubt-bill-lead`. The 60 days cover the next meeting and, often, the one after it, which the Fed's answer to a fall would reach first.

## The result expected, and what refutes it

Expected: few positions, in the sell-offs of 2022, March 2023, August 2024 and April 2025, with a return on each dollar staked above 0 after fees, and a mean return a year above bills.

Refuted if the return on each dollar staked after fees is at or below 0, or the strategy earns at or below bills. Fewer than 20 settled positions can't confirm it, whatever their return.

## The test

`uv run python scripts/backtest.py kalshi-fed-stock-selloff` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and the earlier `FED` series), from 4 July 2021 to 17 December 2026, with SPY's closes from `yahoo-finance` read as known at each decision. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_stock_selloff.py`, and its tests are in `tests/test_kalshi_fed_stock_selloff.py`. It is one trial, the first of a new family.

## The result

**Rejected.** The bankroll earned +3.6% a year against bills' +3.7% a year: a total of +21.0% against bills' +22.2%. Its Sharpe ratio was -0.13 and its drawdown 1.6% (`backtests/kalshi-fed-stock-selloff.json`). The deflated Sharpe ratio is 0.38 against the level of 0.95, over 1 trial, and StepM doesn't reject.

The thesis is refuted on both of its tests. Of 84 orders, 10 filled, in 8 meetings. The replay gave a day's unfilled order again on the next day. $5,405 was staked, with $168 of fees, and the positions lost $915 net: −17% on each dollar staked. 3 of the 10 positions won. Fewer than 20 positions could not have confirmed the claim in any case.

| Meeting | Threshold in doubt | No price at the orders | Settled | Net |
|---|---|---|---|---|
| March 2022 | above 0.50% | 75c to 85c | no | +$3 |
| June 2022 | above 1.50% | 20c to 83c | yes | −$927 |
| July 2022 | above 2.00% and above 2.25% | 19c to 63c | yes | −$293 |
| September 2022 | above 3.00% | 32c to 53c | yes | −$123 |
| November 2022 | above 3.50% and above 3.75% | 24c to 54c | yes | −$128 |
| February 2023 | above 4.75% | 49c to 65c | no | +$51 |
| September 2024 | above 5.00% | 50c to 53c | no | +$1,765 |
| May 2025 | above 4.25% | 18c to 40c | yes | −$1,263 |

The risk that the thesis named is what happened. Most sell-offs in the sample came in 2022, from inflation news, and the Fed hiked through each of them. The dovish side lost at each of those meetings, though its price was often below 35c. The one clear win is the 50-basis-point cut of September 2024, after the fall of early August 2024. In April 2025 stocks fell on the tariffs, but the Fed held in May, and the rule lost its largest stake. So the side was right where the fall came from growth fears, and wrong where it came from inflation. A fall alone doesn't say which, and the Kalshi price was not slow on average.

On 17 December 2026 the rule gave one order, for no on "above 4.25%" at the January 2027 meeting, at 35c. It is not filled in the record.

## What it had to do without

- **The cause of the fall.** The rule can't tell a fall on inflation news from a fall on growth fears. A filter on the 2-year yield's move in the same days might tell them apart, but it would be a new trial in this family.
- **No order book.** An order fills only at later taker trades on its side. The replay recorded 10 fills from 84 requests. The other 74 requests could include skipped repeats.
- **Fed funds futures.** Their probability for each meeting would show whether Kalshi's price lagged the futures after a fall, which is the mechanism. The bill yield and SPY test it only through the outcome.
- **Few sell-offs.** A fall of 5% in 14 days came in about 8 meetings' windows in five years, so the test has little power.

## Literature

Cieslak and Vissing-Jorgensen, "The Economics of the Fed Put", has no page in `docs/literature/`, so #3367 asks for a review. Page and Clemen (2013) is covered by `docs/literature/prediction-market-calibration.md`, and Diercks, Katz and Wright (2026) by #1321.
