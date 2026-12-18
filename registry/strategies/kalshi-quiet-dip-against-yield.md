# Buy a Kalshi Fed, CPI or payrolls side at its five-day low between releases, when the 2-year yield did not move the same way

Draw `draw-1218010809`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-quiet-dip-buy` as a new trial in the family of `kalshi-hourly-dip-buy`, which has four trials. This thesis was written before any code or test of this unit. Only the specs and the result sections of the four earlier trials, and the summary of `kalshi-payrolls-two-year-yield`, were read first.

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
