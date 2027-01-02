# Follow a day's large taker trades in Kalshi's Fed, CPI and payrolls markets

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203162624`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay reads only Kalshi (`open_familyoffice/betting/event_replay.py`, #1490, #1496). So this unit uses Kalshi's Fed, CPI and payrolls series. The existing Kalshi units read a price's level, its change, or the sum of a week's taker flow (`kalshi-taker-flow-fade`). This unit reads the size of each taker trade, and follows only the large ones.

## In brief

- **Claim:** In Kalshi's Fed, CPI and payrolls markets, the side that large takers bought in the last day wins more often than its price says.
- **Rule:** In a market's last 30 days, buy the side with more of the last day's $1,000-or-larger taker trades, at a price from 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe −1.05 and −3.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 28.9%; rejected.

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

## The test

`scripts/backtest.py kalshi-large-taker-follow` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from 2 July 2021 to 3 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_large_taker_follow.py`, with its tests in `tests/test_kalshi_large_taker_follow.py`. The breakdown below comes from the same replay, with each fill recorded and no bill rate on idle cash. The orders and fills are the same, and the stakes differ a little. It is not a second trial.

## The result

**Rejected.** The bankroll lost 3.0% a year, against bills' +3.7% a year. Its Sharpe ratio was −0.91 and its drawdown 26.4% (`backtests/kalshi-large-taker-follow.json`). The deflated Sharpe ratio is 0.009 against the level of 0.95, over 1 trial. StepM doesn't reject, and the mean excess over bills is below 0. Of 1,149 orders, 271 filled at later taker trades. Fees were 5.3% of the starting capital. The source is a theory paper from 1987, so the whole run is after it, and the `after the source` check reports a Sharpe ratio of −0.39 there.

The thesis did not hold. 265 positions settled, and 6 are still open. Their side won 60.8% of the time at a mean cost of 63.7c a contract with the fee, and they lost 13.6% on each dollar staked. Each series and side lost, except the eight no positions in the Fed markets:

| Series and side bought | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI, no | 46 | 57.5c | 69.6% | −2.6% |
| CPI, yes | 50 | 60.7c | 58.0% | −12.2% |
| Payrolls, no | 64 | 68.6c | 51.6% | −25.8% |
| Payrolls, yes | 79 | 66.4c | 60.8% | −19.5% |
| Fed, no | 8 | 78.7c | 87.5% | +25.7% |
| Fed, yes | 18 | 60.4c | 66.7% | −11.1% |
| All, no | 118 | 64.4c | 61.0% | −10.0% |
| All, yes | 147 | 63.3c | 60.5% | −15.7% |

The side that large takers bought did win more often than a coin, but not more often than the price that the follower paid. The rule reads a side's price from 15c to 85c at the decision, and the mean cost of a fill was 63.7c. So by the next taker trade on the same side, the price had already moved up, and the follower paid for the information that the large trade carried. This agrees with `kalshi-taker-flow-fade`, where the side against a week's taker flow earned a little before fees: on Kalshi, takers' demand, large or small, is in the price by the time a follower can trade.

## What the unit did without

- **No order book.** Kalshi has no historical order book (`registry/datasets/kalshi.yaml`). So the replay fills only at later taker trades on the same side. The replay recorded 271 fills from 1,149 requests. The other 878 requests could include skipped repeats. A fill at the quoted ask might have come sooner and at a better price.
- **No trader identity.** Kalshi's API names no account. So a large trade can't be told from many small orders that one taker sent at once, nor a hedger from an informed trader. One large print could also be a sweep of several makers' offers.
- **A short sample.** Five years of three series, with 265 settled positions.

## The literature issues opened

- Easley and O'Hara (1987), "Price, trade size, and information in securities markets": #1732.
- Rothschild and Sethi (2016) already has #539. Bürgi, Deng and Whelan (2025) is reviewed in `docs/literature/kalshi-makers-takers.md`.
