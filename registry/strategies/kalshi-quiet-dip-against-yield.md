# Buy a Kalshi Fed, CPI or payrolls side at its five-day low between releases, when the 2-year yield did not move the same way

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1218010809`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-quiet-dip-buy` as a new trial in the family of `kalshi-hourly-dip-buy`, which has four trials. This thesis was written before any code or test of this unit. Only the specs and the result sections of the four earlier trials, and the summary of `kalshi-payrolls-two-year-yield`, were read first.

## In brief

- **Claim:** A Kalshi Fed, CPI or payrolls low between releases is underpriced when the 2-year Treasury yield did not move the same way.
- **Rule:** Each hour, 30 to 7 days before close, buy a side at its five-day low if DGS2's 5-day change doesn't agree with it, at 15c to 85c, with 5% of capital.
- **Result:** Sharpe -0.91 and -0.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 11.8%; rejected.

## What failed before

- `kalshi-hourly-dip-buy` bought a side at its five-day low in a market's last 30 days. It lost 9.9% of each dollar staked. Its write-up concluded that the new low was often news, not a seller's impatience.
- `kalshi-quiet-dip-buy` left out each market's last 7 days. It lost 3.2% of each dollar staked. Its lows were still priced about right, and the fee made them a loss.
- `kalshi-dip-bounce` sold five days after a maker's fill. It was rejected.
- `kalshi-quiet-dip-maker` bid as a maker for favourites only. It was the first trial to beat bills, by +1.1% a year, but its fills at the low suffered adverse selection, and the deflated Sharpe ratio was 0.23.

All four trials buy each low without asking why the price fell. Both write-ups that study it say that the low was often news. The two earlier write-ups ask for a consensus forecast or a release calendar to separate news from order pressure. Neither is registered. This revision uses a signal that is registered: the 2-year Treasury yield.

## The claim

A side of a Kalshi Fed, CPI or payrolls threshold market that trades at its five-day low, from 30 to 7 days before the market closes, is priced below its chance of winning when the 2-year Treasury yield did not move the same way over those 5 days. Bought within the hour as a taker who pays the fee and held to settlement, it earns more than the bill rate on the bankroll.

## The mechanism

- **One direction for all three series.** Each market used here asks whether a number will be above a threshold: the CPI change, the payrolls change, or the upper bound of the federal funds target. News of more inflation, more jobs or a tighter Fed lifts each yes price, and it lifts the 2-year yield too. So a fall of yes agrees with a fall of the yield, and a fall of no agrees with a rise of the yield.
- **The bond market reads the news first.** The 2-year yield is the bond market's running forecast of the policy rate. It moves on each release and speech that bears on inflation, jobs and the Fed. `kalshi-payrolls-two-year-yield` found that Kalshi's payrolls prices lag a month's move of the 2-year yield (a paper trade). So a Kalshi low that agrees with the yield is likely news, and the price may still have more to fall. A Kalshi low against the yield, or with the yield unchanged, has no news behind it in the bond market. It is more likely a seller's order pressure in a thin book, and that is what a dip buyer is paid for.
- **Who loses:** a seller who dumps a side between releases when the bond market saw no reason to.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. It buys a binary contract at its X-day rolling minimum. It is the family's main source, and the spec keeps its dates.
- Wolfers and Zitzewitz (2004), `docs/literature/prediction-markets-survey.md`: thin prediction markets can lag news. `kalshi-payrolls-two-year-yield` rests on it.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so the edge must pay a taker's fee.

## What the dependency graph says

The Kalshi series are event contracts with no daily price series in the graph, so the graph has no edge into them. This rule uses no edge. Its signal, the 2-year yield, is a direct link of the news to the contract's question, not a fitted lead.

## The exact rule

The rule of `kalshi-quiet-dip-buy`, with one more condition and a larger stake:

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series. Only a market whose id ends in a threshold (`-T<number>`), so that yes means "above the threshold". Other markets are skipped.
- Decision: once an hour, on the hour (UTC), for each open market that closes from `min_days` = 7 to `days_to_close` = 30 days after the decision. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour, at price p.
- Low: m is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to strictly before `fresh` before it. With no such trade, the market is skipped. If p ≤ m, the side is at its five-day low.
- Yield check: Δ is the last value of FRED's `DGS2` known at the decision, less the last value at or before `lookback` = 5 days before that value's date, in percentage points. A yes low is bought only when Δ ≥ 0: the yield did not fall. A no low is bought only when Δ ≤ 0: the yield did not rise. With Δ unknown, nothing is bought. The level 0 is not fitted: it is the line between the news that agrees with the low and the news that doesn't.
- Price band: p from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 5% of the bankroll per market, up from 2%. The yield check removes about half the orders, and the parent's mean exposure, 0.75%, was under the harness's least of 1%. The stake scales the bankroll's return, not the return on each dollar staked.
- Fill: as a taker, at later trades in which a taker bought the same side, within one hour, with Kalshi's taker fee.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the lows bought against the yield win more often than their price says, enough to pay the fee. The return on each dollar staked is above the parent's −3.2% and above 0, and the bankroll earns more than bills. The lows that the check leaves out lose more than the ones it buys.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. With a fifth trial in a family of weak results, a rejection by the deflated Sharpe ratio is the likely outcome even with a small positive edge. If the lows that the check buys and the lows that it leaves out earn about the same on each dollar, the 2-year yield does not separate news from order pressure here.

## The test

`scripts/backtest.py kalshi-quiet-dip-against-yield` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed, CPI and payrolls threshold markets, with their earlier series, from July 2021 to 18 December 2026, deciding each hour. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,996 periods). The 2-year yield is FRED's `DGS2`, read as known at each decision. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_quiet_dip_against_yield.py`, with its tests in `tests/test_kalshi_quiet_dip_against_yield.py`. The family now has five trials, and the four earlier records were rerun to count them. Each earlier verdict stays rejected.

## The result

**Rejected.** The bankroll lost 0.2% a year (−1.3% in total), against bills' +3.7% a year (+22.2% in total). Its Sharpe ratio was −0.90, its drawdown 11.8% (`backtests/kalshi-quiet-dip-against-yield.json`). The deflated Sharpe ratio is 0.002 against the level of 0.95 over 5 trials, StepM doesn't reject, and the mean excess over bills is below 0. Of 3,616 orders, 237 filled at later taker trades within the hour. Fees were 1.67% of the starting capital. It is the worst trial of the family.

After the source's sample end, 1 January 2026, the `after the source` check reads 351 days: a mean excess over bills of −0.006% a day, against −0.011% a day before it. The thesis fails on both sides of the date.

**The thesis did not hold. The yield check picked the wrong lows.** To see what it left out, the same replay was run with the check turned round: it bought only the lows that agreed with the yield. In the table, a win is a position that paid anything, the cost is the mean price of a contract with the fee, and the return is the bets' net result on the dollars staked, before the bill rate on idle cash. These figures come from a rerun of the replay that matches the record's orders, fills and fees.

| Lows | Settled | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| Against the yield (bought) | 234 | 49.9c | 49.1% | −35.2% |
| With the yield (left out) | 248 | 58.2c | 53.6% | +8.4% |

The lows that the yield check bought lost on each series: CPI −15.7% a dollar (118 positions), payrolls −38.8% (98), and Fed −70.0% (18). The lows that it left out earned on CPI (+38.1%, 127) and payrolls (+15.9%, 97), and lost on the Fed (−23.6%, 24). The dollar-weighted returns move far from the win rates, because a few large fills carry much of the money. So the size of each figure is noisy, but the sign of the gap is the same on CPI and payrolls.

This is the opposite of the mechanism. A Kalshi low that goes against the bond market was not a seller's impatience. It was more often the market reading news on the release that the 2-year yield does not carry, and the low kept falling. A Kalshi low that agreed with the yield did not keep falling as `kalshi-payrolls-two-year-yield` would suggest; it reversed. That split was found after the test, in about 250 positions each way, so it is a hypothesis for a new trial, not a result.

## What it had to do without

- Trades alone, not the order book. A low is read from the last trade, and 93% of orders found no later taker trade on their side within the hour.
- A news signal that bears on each release. The 2-year yield moves on all three series' news together, and on much else. The consensus forecast and the release calendar that the earlier trials asked for are still not registered.
- No exit before settlement, as in the parent.
- A short sample with no crisis, and few Fed positions.

## Literature

- Dujava (2026) is reviewed in `docs/literature/polymarket-mean-reversion.md`, Wolfers and Zitzewitz (2004) in `docs/literature/prediction-markets-survey.md`, and Bürgi, Deng and Whelan (2025) in `docs/literature/kalshi-makers-takers.md`. No new source was read, so no new issue was opened.
