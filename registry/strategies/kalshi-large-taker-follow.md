# Follow a day's large taker trades in Kalshi's Fed, CPI and payrolls markets

Draw `draw-1203162624`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay reads only Kalshi (`open_familyoffice/event_replay.py`, #1490, #1496). So this unit uses Kalshi's Fed, CPI and payrolls series. The existing Kalshi units read a price's level, its change, or the sum of a week's taker flow (`kalshi-taker-flow-fade`). This unit reads the size of each taker trade, and follows only the large ones.

## The claim

A large taker trade in a Kalshi Fed, CPI or payrolls market carries information. So the side that large takers bought in the last day wins more often than its price says. Buying that side as a taker, and holding it to settlement, earns more than the bill rate after Kalshi's fees.

## The mechanism

Easley and O'Hara (1987) show that informed traders prefer large trades, because they want to trade as much as they can at a price before it moves. Uninformed traders trade in small amounts. So a large trade is more likely to be informed, and the price after it does not yet show all of its information. On Kalshi, a taker who buys $1,000 or more of one side in one trade pays for immediacy on a size ten times the mean trade (Bürgi, Deng and Whelan, 2025: a mean trade of $100 and a median of $35). The losers are the makers who sold to the large taker and the later small traders who sell to the follower.

The contrary evidence: Rothschild and Sethi (2016) find that one large trader in Intrade's 2012 presidential market bought one side at a loss, which looks like manipulation, not information. `kalshi-taker-flow-fade` found that fading a week of one-sided taker flow earned +8.5% a dollar staked, but was rejected. That result is known before this test, and it points against this unit: the aggregate flow was on the wrong side. This unit differs because it reads only the trades of $1,000 or more over one day, not all of a week's flow.

## The sources

- Easley, D. and O'Hara, M. (1987), "Price, trade size, and information in securities markets", *Journal of Financial Economics* 19(1), 69–90. A theory paper with no sample, so the spec gives only its year of publication, and no sample end.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. It gives the mean and median trade size from which the threshold is set.
- Rothschild, D. M. and Sethi, R. (2016), "Trading Strategies and Market Microstructure: Evidence from a Prediction Market", *Journal of Prediction Markets* 10(1), 1–29 (#539). The contrary evidence.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Large trades:** each trade of the last day (`lookback: 1`) whose notional, the contracts times the price of the side the taker bought, is $1,000 or more (`large: 1000`).
- **Signal:** add the notional of the large trades in which the taker bought yes, L_yes, and in which the taker bought no, L_no. When L_yes > L_no, buy yes. When L_no > L_yes, buy no. When they are equal, which includes no large trade, buy nothing.
- **Price band:** only when the last traded price of the side bought is from 15c to 85c (`low: 0.15`, `high: 0.85`), so that the unit doesn't buy long shots or favourites by their price, which the other units test.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought the same side, within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. A side that wins less often than its cost would say that large takers on Kalshi are not better informed than the price, or that the price already shows their information by the next day.
