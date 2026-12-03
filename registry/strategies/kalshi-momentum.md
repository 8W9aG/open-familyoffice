# Follow a week's large price move in Kalshi's Fed, CPI and payrolls markets

Draw `draw-1203120245`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units buy favourites by their price level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`). This unit reads the change in a price instead, so it tests a different claim on the same contracts.

## The claim

When a Kalshi Fed, CPI or payrolls market's yes price moves far in one week, the price has not moved far enough. So buy the side that the move favours, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the equilibrium price underreacts to news when each trader can invest only a bounded amount of money. The traders who disagree with the news stay in the market, and the marginal trader's prior moves against the news. So prices move part of the way at first and keep moving the same way later: momentum before any reversal. Kalshi caps each position and most of its traders are retail with small bankrolls, which fits the model's bound. The losers are the traders who keep betting against news, for example a no buyer who holds on to a prior that the next CPI print will be low after a hot nowcast.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. Its result: "the competitive equilibrium price underreacts to information when there is a bound to the amount of money" that traders can invest, and "underreaction results in initial momentum and then reversal in the long run".
- Moskowitz (2021), via the NBER conference paper on sports betting: momentum in betting contracts, much smaller than in equities. Not used for a date.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED` (the Fed's target rate after each FOMC meeting), `KXCPI` (US CPI, month on month) and `KXPAYROLLS` (US nonfarm payrolls), with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped, so a stale price is not read as a move.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing. The cap keeps the rule off the favourites, which the other units test, and keeps a gain of at least 15c a contract.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that a large move favours wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would point the other way: to overreaction, or to the reversal that the model also predicts.
