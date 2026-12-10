# Follow the last week's GDPNow revision in Kalshi's GDP markets in their final week

Draw `draw-1210123039`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series already have three weekly units, and the CPI markets have five rules that read CPI news. No weekly unit trades `KALSHI-GDP`, a suggested ticker. So this unit trades it, in the last week before each advance GDP release. This thesis is committed before any code is written and before any backtest is run.

## The claim

In the last seven days before the BEA's advance estimate of a quarter's real GDP growth, a change of 0.3 points or more in the Atlanta Fed's GDPNow nowcast of that quarter over the past seven days is not yet fully in the prices of Kalshi's GDP markets. So after GDPNow rose, yes on each market of that quarter is underpriced, and after it fell, no is underpriced. Buying that side at 15c to 85c as a taker, and holding it to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The final revisions are the best information.** GDPNow sums the monthly data that the BEA itself uses. The data of the last weeks before the release, such as the advance report on goods trade and inventories, enter the BEA's estimate almost one for one, and GDPNow's error is smallest just before the release (Higgins, 2014). A revision in that week is new information about the number that the market settles on.
- **A thin market underreacts.** Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have different beliefs and each can stake only a bounded amount. Wolfers and Zitzewitz (2004) find that a prediction market follows news with a lag behind deeper markets (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin: `kalshi-gdp-nowcast` found no later taker trade for 3,020 of 3,138 orders.
- **Who loses:** the makers whose resting quotes are not updated after a revision, and the traders who hold on to the nowcast of a week earlier or to the last print.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the level of GDPNow against the threshold, over the last 90 days, and lost where the market disagreed with the nowcast. This unit reads only the change in GDPNow over a week, only in the final week, and doesn't ask how far the nowcast is from the threshold. A revision is news that the price can lag. A level is a forecast that the market can rightly doubt. `kalshi-cpi-nowcast-momentum` and `kalshi-cpi-nowcast-gap` read the Cleveland Fed's nowcast in the CPI markets, and needed a 15c move in the price first. This rule needs no move in the price.

## The sources

- **Main source:** Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. **Published:** 2015. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Higgins, P. (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7. This is the nowcast's model, as in `kalshi-gdp-nowcast`.
- Wolfers, J. and Zitzewitz, E. (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126, reviewed in `docs/literature/prediction-markets-survey.md`.
- The write-up of `kalshi-gdp-nowcast`: the markets, the fills and the nowcast's misses.

## What the dependency graph says

`registry/graphs/all.json` (built 2026-12-08) has `fred/GDPNOW` as a member, but `KALSHI-GDP` is not a member, so no edge goes into or out of it. There is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- Series: Kalshi's GDP markets (`KXGDP`, with the earlier `GDP`). The market's id names its threshold T, such as `KXGDP-25JUL30-T3.5`. Yes pays when the advance estimate of the quarter before the market's close is above T. The threshold and the quarter are read as in `kalshi-gdp-nowcast`.
- Signal: FRED's `GDPNOW`, with each ALFRED vintage known from the day after its release, as the store gives it.
- Decision: once a day at 00:00 UTC. At each decision the rule notes the latest nowcast known of each quarter. It reads each open market with a trade that closes within `days_to_close` = 7 days. Each market is bought at most once.
- Revision: n is the latest nowcast of the market's quarter known at the decision, and n0 is the latest one that the rule noted at or before `lookback` = 7 days earlier. A market with no n0 is skipped. If n − n0 ≥ `revision` = 0.3 points, the side is yes. If n0 − n ≥ 0.3, the side is no. Else buy nothing.
- Band: buy the side when its last traded price is from `low` = 15c to `high` = 85c. Out of the band, the contract has little left to gain, or the market has a strong view against the revision.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision. The rule holds positions only a week a quarter, so a smaller stake would leave the mean gross exposure under the harness's least of 1%.
- Fill: as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The values of 7 days, 0.3 points, 15c to 85c and 5% are set here, before any test. No other value will be tried.

## The result expected, and what refutes it

Expected: a mean excess return over bills above 0, from fewer positions than `kalshi-gdp-nowcast`'s 115, and a return on each dollar staked above that unit's +0.6%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The revision filter is refuted if the sides bought win no more often than their mean price with the fee.
