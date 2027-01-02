## In brief

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

- **Claim:** Kalshi's GDP markets underweight the Atlanta Fed's public GDPNow nowcast, so the side that the nowcast favours is underpriced.
- **Rule:** Within 90 days of each GDP market's close, buy the side that GDPNow favours by 1 point or more at 10c to 85c, with 3% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe +0.02 and +3.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.4%; rejected.

## The claim

Kalshi's GDP markets give too little weight to the Atlanta Fed's GDPNow nowcast. When the nowcast of a quarter is far from one of the quarter's thresholds, the side that the nowcast favours wins more often than its price says, by more than bills and Kalshi's taker fee. So buy that side of each such market once, as a taker, and hold it to settlement. The bankroll's mean excess return over bills is above 0.

## Why this unit

The draw is an exploration of prediction markets at a quarterly horizon. Kalshi's GDP markets are the quarterly series that the replay can fill. Three units have bought their favourites by price alone, and each was rejected: `kalshi-gdp-favourites` (Sharpe −0.05), its maker version (−0.20) and `kalshi-gdp-far-favourites` (−0.55). Near the close the favourites were priced about right. Far from it they lost 3.8% on each dollar staked. So the price by itself holds no edge. `kalshi-gdp-favourites` and `kalshi-far-momentum` both list GDPNow under `wanted`, as an independent probability of each threshold. This unit tests it.

## The mechanism

GDPNow is a model of the BEA's advance estimate. It sums the monthly data of the quarter, such as retail sales, trade and inventories, as each release comes out, and it is published free, several times a month. A Kalshi GDP market asks whether the advance estimate is above one threshold. A trader who reads the nowcast has an estimate of the print that most traders of a small market may not have, or may not use. Traders who bet on a round number, on last quarter's print, or on a view of the economy that the monthly data already contradict, are on the other side. If the market moves to the nowcast slowly, a buyer of the nowcast's side pays less than the chance that it wins.

What can refute it: the market may already price the nowcast, which is public and well known. Then the nowcast's side is priced about right, and the fee makes the trade lose.

## The sources

- Higgins (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7. It describes the model. A web-fetch subagent could not read the paper or the GDPNow page (both failed on 2026-12-04, and the page also failed on 2026-12-03, #1769). So this write-up states nothing from it except what the model does, and gives no sample end. The spec gives `published: 2014`, the year in the paper's number. Kalshi's GDP markets start in 2021, so the whole test is after the source.
- The nowcast's history is FRED's series `GDPNOW`. ALFRED keeps each of its vintages, 828 from 17 May 2016 to 1 December 2026. So the rule reads the nowcast as it was known on each day (`Store.as_of`), from the day after each update.

## The exact rule

- Series: Kalshi's `KXGDP`, with its earlier `GDP-` markets (`KALSHI-GDP`). Each market asks whether the advance estimate of one quarter's real GDP growth, at an annual rate, is above one threshold. The threshold is in the market's id: `KXGDP-25JUL30-T3.5` is 3.5%, and `GDP-23OCT26-TN0.6` is −0.6%.
- Signal: `GDPNOW`, the latest nowcast known at the decision of the quarter that the market resolves on. That quarter is the one before the quarter in which the market closes, because the advance estimate comes out about a month after its quarter ends. A market with no nowcast of its quarter yet is skipped.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 90 days. Each market is bought at most once.
- Side: if the nowcast is at least `margin` = 1.0 percentage point above the threshold, the side is yes. If it is at least 1.0 point below it, the side is no. Else buy nothing.
- Price: the side's last traded price before the decision. Buy only if it is from `low` = 0.10 to `high` = 0.85. Above 85c the gain is too small to pay the fee and the risk, and below 10c the market disagrees so strongly that it may know of news that the nowcast doesn't have yet.
- Stake: `stake` = 3% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

These parameters are set here, before the test, and are not searched. The margin of one point is a round number. It wasn't taken from the model's measured error, because this unit couldn't read the Atlanta Fed's figures.

## The result expected, and what refutes it

Expected: the nowcast's side wins more often than its mean price, by more than the fee, so the bankroll earns a small excess over bills, with a mean gross exposure above 1%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

`scripts/backtest.py kalshi-gdp-nowcast` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's GDP markets, from 2 July 2021 to 4 December 2026. The markets are the stored `KALSHI-GDP` series that the earlier GDP units read. The nowcast is FRED's `GDPNOW` with all its vintages, which the run pulled (849 lines) and which is now on the Modal Volume. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_gdp_nowcast.py`, with its tests in `tests/test_kalshi_gdp_nowcast.py`. The replay could not give a contract strategy a series other than its contracts, so #1978 added that first: the spec's `datasets` are given to `step` as known at each decision.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded. It is not a second trial.

## The result

**Rejected.** The bankroll earned +3.8% a year, against bills' +3.7% a year, with a Sharpe ratio of +0.02 and a drawdown of 7.4% (`backtests/kalshi-gdp-nowcast.json`). The deflated Sharpe ratio is 0.52, against the level of 0.95, over 1 trial, and StepM doesn't reject. The mean excess over bills was +0.000% a day. The mean gross exposure was 0.98%, just under the harness's least of 1%. Fees were 0.76% of the starting capital.

The rule gave 3,138 orders, and 118 of them filled at later taker trades. A market that got no fill on one day was ordered again the next, so the orders count each market's days, not its markets. The fills were in 23 quarters' events. 115 positions settled, and the nowcast's side won 87 of them, 76%, at a mean price of 69c. So by count, the nowcast's side won more often than its price said. The mean position returned +24% on its cost, after the fee.

By the dollar, it returned almost nothing: the positions cost $35,801 and gained $207, +0.6%. The cheap positions won and the dear ones lost. From 50c to 70c, 30 positions gained $3,794 on $12,951. From 70c to 86c, 44 positions lost $3,308 on $17,871. A dear position takes a larger stake, so a few losses there cancel many small wins.

One quarter cancelled the rest. The fourth quarter of 2025 came out on 20 February 2026, late because of the government shutdown. GDPNow put it at 2.97% on 25 December, 5.37% on 23 January and 4.24% on 30 January. The advance estimate was from 1.25% to 1.5%. The rule bought yes on six of that event's thresholds, from 1.5% to 4%, and lost $7,081, all that it staked there. Without that event the rule gained about $7,300. But a nowcast can miss by three points, and a rule that holds to the print must carry that risk. One quarter in 23 is not a rare event that the test can leave out.

**The thesis did not hold.** The nowcast's side won more often than its price said, but the gain was in the cheap contracts, where the rule staked little. The dear contracts, where the market already agreed with the nowcast, were priced about right or too high. So the market does not ignore the nowcast. Where it disagrees, it may be right more often than a one-point margin allows, as in the fourth quarter of 2025.

**After the source.** Higgins (2014) gives no sample end that this unit could read, so the split is at its publication, taken as 31 December 2014. Kalshi's GDP markets start in 2021, so all 1,982 days are after it. The harness's check gives a Sharpe ratio of +1.47 against bills' +40.63, with a mean excess of +0.000% a day.

## What it did without

- **The order book.** As in every Kalshi unit, an order fills only at later taker trades, so 118 of 3,138 orders filled. The exposure stayed under 1%.
- **The model's own error.** The margin of one point is a round number. The Atlanta Fed publishes the nowcast's errors against the advance estimate, but its page and paper could not be read (#1769). A margin that grows with the days to the release would be the better rule, but it would be a new trial.
- **A second nowcast.** GDPNow was the only model. The New York Fed's Staff Nowcast is another one, built on a different method.

## Literature

The thesis cites Higgins (2014), which #1769 already covers. No new literature issue was opened.
