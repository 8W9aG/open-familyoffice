# Buy no on the Fed threshold in doubt after a stock sell-off that the 2-year yield joins

Draw `draw-1220161939`: a revise draw for a daily strategy in the prediction markets market, on `kalshi-fed-stock-selloff`. This is a new trial in that unit's family (`family: kalshi-fed-stock-selloff`). This thesis was committed before any code was written or any test was run. Only the spec and the write-up of `kalshi-fed-stock-selloff` were read. No 2-year yield and no price of a Fed market was read for it.

## In brief

- **Claim:** After a stock sell-off that the 2-year yield joins, Kalshi underprices the dovish side of the coming Fed decisions.
- **Rule:** After a 5% fall in SPY and a 0.15-point fall in DGS2 over 14 days, buy no on each near meeting's threshold nearest 50c, with 5% of the bankroll.
- **Result:** Sharpe +0.29 and +4.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.6%; rejected.

## The claim

After the S&P 500 falls by 5% or more in 14 days, and the 2-year Treasury yield falls by 0.15 points or more in the same 14 days, the "no" side of each coming Fed meeting's threshold in doubt earns more than bills after Kalshi's fee. "No" is the dovish side: a rate at or below the threshold.

## What failed, and what this changes

`kalshi-fed-stock-selloff` bought no after every fall of 5% in 14 days. It lost −17% on each dollar staked over 10 positions. Its write-up found the cause: most falls in its sample came from inflation news in 2022, and the Fed hiked through each of them. Its one large win was September 2024, after the fall of early August 2024 on growth fears. The write-up named the fix that it could not test: "a filter on the 2-year yield's move in the same days might tell them apart".

The 2-year yield moves with the expected path of the policy rate over two years. When stocks fall on inflation news, the market expects more hikes, so the 2-year yield rises or stays. When stocks fall on growth fears, the market expects cuts, so the 2-year yield falls. This revision buys only in the second case.

**Hindsight.** The filter comes from that write-up, which read the outcomes of the 2022 and 2024 meetings. So it is like a split found after a test. It counts as the second trial of the family, and the family's deflated Sharpe ratio counts both.

## The mechanism

- **The Fed put, where it applies.** The Fed eases, or holds back from hikes, after a fall in stocks that comes with weaker growth. The 2-year yield's fall shows that bond traders expect it.
- **A thin market can lag.** A Kalshi Fed market can trade only a few times a day, and its traders are retail (`docs/literature/prediction-market-calibration.md`, `docs/literature/informed-trading-prediction-markets.md`). If Kalshi's price for a coming meeting moves less than the 2-year yield says, the dovish side is cheap.
- **Who loses:** Kalshi traders who keep a hawkish quote, or buy yes, while bond traders price cuts.
- **Why it may fail:** the 2-year yield and the Kalshi price read the same news. `kalshi-fed-bill-lead` and `kalshi-fed-doubt-bill-lead` found no lag of Kalshi's Fed prices behind the 3-month bill yield. If Kalshi prices the cut as quickly as the bond market, the filter chooses the right side but at a fair price, and the fee makes the return negative. A 2-year yield also falls in a flight to safety, when the Fed does not cut.

## The sources

- **`kalshi-fed-stock-selloff`'s write-up**, for the filter. It is a unit of this repo, not a paper, so the spec sets no `source`.
- **Cieslak and Vissing-Jorgensen, "The Economics of the Fed Put"**, as background, as in the first trial. This run reads no external pages, so the thesis gives no sample end and no publication date. #3367 asks for its review.
- **Page and Clemen (2013)** (`docs/literature/prediction-market-calibration.md`): far from expiry, few traders correct a price.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one. SPY and DGS2 are read as signals, not through the graph.

## The exact rule

At 00:00 UTC each day:

- **The stock signal:** SPY's last daily close known at the decision, from `yahoo-finance`, and its last close at or before 14 days (`lookback: 14`) before that close's date. The log change must be at or below −`move: 0.05`.
- **The yield signal:** the 2-year Treasury yield at constant maturity (FRED's `DGS2`), as known at the decision from ALFRED's vintages. Its last value less its last value at or before 14 days before that value's date must be at or below −`yield_move: 0.15` percentage points.
- When both hold, the side is no. Else buy nothing.
- **The meetings:** the open `KALSHI-FED` markets with a threshold in their id that close within `days_to_close: 60` days. A meeting is the markets that close on one UTC day.
- **The threshold in doubt:** for each meeting, the market whose last trade is nearest 50c in whole cents, as in `kalshi-fed-doubt-bill-lead`. The market id breaks a tie.
- **Price:** buy no when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

All parameters but `yield_move` are those of `kalshi-fed-stock-selloff`. `yield_move: 0.15` is the `move` of `kalshi-fed-doubt-bill-lead`, so no new value is chosen. No parameter is searched.

## The result expected, and what refutes it

Expected: fewer positions than the first trial's 10, with the 2022 meetings mostly gone and September 2024 kept, and a return on each dollar staked above 0 after fees, and a mean return a year above bills.

Refuted if the return on each dollar staked after fees is at or below 0, or the strategy earns at or below bills. Fewer than 20 settled positions can't confirm it, whatever their return.

## The test

`uv run python scripts/backtest.py kalshi-fed-growth-selloff` ran the rule once through the contract replay (`open_familyoffice/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and the earlier `FED` series), from 4 July 2021 to 20 December 2026. SPY's closes from `yahoo-finance` and DGS2 from `fred` were read as known at each decision. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_growth_selloff.py`, which reuses the step of `kalshi-fed-stock-selloff` behind the yield's gate. Its tests are in `tests/test_kalshi_fed_growth_selloff.py`. It is the second trial of the family, and `--family` reran `kalshi-fed-stock-selloff`, whose verdict stays rejected.

## The result

**Rejected.** The bankroll earned +4.1% a year against bills' +3.7% a year: a total of +24.5% against bills' +22.2%. Its Sharpe ratio was +0.29 and its drawdown 1.6% (`backtests/kalshi-fed-growth-selloff.json`). The deflated Sharpe ratio is 0.63 against the level of 0.95, over 2 trials, and StepM doesn't reject.

The gate did what the thesis said. It cut the orders from 84 to 12, and every meeting of 2022 that the first trial lost on is gone. 3 orders filled, in 3 meetings. $5,509 was staked, with $183 of fees, and the positions gained $1,999 net: +36% on each dollar staked. 2 of the 3 positions won.

| Meeting | Threshold in doubt | First order | No price at the orders | Settled | Net |
|---|---|---|---|---|---|
| February 2023 | above 4.75% | 21 December 2022 | 50c | no | +$1,496 |
| September 2024 | above 5.00% | 7 August 2024 | 50c to 53c | no | +$1,765 |
| May 2025 | above 4.25% | 12 March 2025 | 18c to 38c | yes | −$1,263 |

So the return on each dollar staked is above 0, and the mean return is above bills. The two tests of refutation don't refute it. But 3 positions are far below the 20 that the thesis needs to confirm it, and the harness's tests of luck reject it. The one loss is the same as in the first trial: in March and April 2025 stocks and the 2-year yield fell together, on the tariffs, but the Fed held in May. So a falling 2-year yield does not always mean a near cut. The filter is also hindsight, from the first trial's write-up, so its gain over the first trial is weak evidence.

On 17 and 18 December 2026 the rule gave orders for no on "above 4.25%" at the January 2027 meeting, at 35c. They are not filled in the record.

## What it had to do without

- **Fed funds futures.** The rule reads the 2-year yield as a sign that bond traders expect cuts. The futures' probability for each meeting would say how many, and whether Kalshi's price lags it, which is the mechanism.
- **No order book.** An order fills only at later taker trades on its side, so 9 of the 12 orders found no fill.
- **Few sell-offs.** Only 3 meetings had a fall of both SPY and the 2-year yield, and a filled trade, in five years. The test has almost no power, and a third trial in this family would not have more.

## Literature

No new source. Cieslak and Vissing-Jorgensen, "The Economics of the Fed Put", is asked for in #3367. Page and Clemen (2013) is covered by `docs/literature/prediction-market-calibration.md`.
