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
