# Buy no on the Fed threshold in doubt after a stock sell-off

Draw `draw-1217102521`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The two Polymarket Bitcoin series name no strike in their ids, so the research report's "touch price" idea can't run yet. The three ideas in section 8 of the `KALSHI-FED` report are tested already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit trades `KALSHI-FED`, and reads a signal that no Kalshi Fed strategy reads yet: the S&P 500's own fall, from SPY's daily closes. This thesis was committed before any code was written or any test was run. No price or payout of a Fed market was read for it. The summaries of `kalshi-fed-bill-lead` and `kalshi-fed-doubt-bill-lead` were read.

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
