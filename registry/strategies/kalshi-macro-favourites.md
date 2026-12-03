# Buy the favourite side of Kalshi's monthly CPI and payrolls markets

Draw `draw-1203105520`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The harness had no replay for event contracts when it was drawn, so a Kalshi contract replay (part of #1496) was built in its own PR first. The strategy decides once a day, but each contract it buys is one month's CPI or payrolls release, so its trades come once a month.

## The claim

On Kalshi, contracts priced near certainty win slightly more often than their price says, and cheap contracts win much less often: the favourite–longshot bias. So buy the favourite side of each monthly CPI and nonfarm payrolls market in its last week, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Buyers of long shots overpay for a small chance of a large payout, and the makers who sell those long shots are on the favourite side. Bürgi, Deng and Whelan explain the pattern by makers who want a return on their stake and by buyers who are too optimistic about long shots. The losers are the buyers of the cheap side. Macro releases are public, scheduled and covered by consensus forecasts, so a price near 90c a week before the release is usually right. The rule bets that it is right a little more often than the price says, by more than the fee.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees. Takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.
- `docs/literature/prediction-market-calibration.md`: prediction markets show the same pattern far from resolution.

The source finds that the favourite side earns little and that takers lose. This rule takes the favourite side as a taker, so the source predicts a small edge that fees may cancel.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month, with its earlier `CPI-` markets) and `KXPAYROLLS` (US nonfarm payrolls, with its earlier `PAYROLLS-` and `PROLLS-` markets). Each market is one threshold for one month's release, such as "CPI rises more than 0.3% in March".
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 7 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, buy yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.15, buy no. Else buy nothing. Above 97c the gain is under 3c, and the fee and one loss take years of gains.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a return on the money staked a little above 0 after fees, a few percent a year on the bankroll above bills, with rare large losses when a favourite fails.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.
