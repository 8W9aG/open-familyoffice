## In brief

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

- **Claim:** Takers in Bitcoin price markets buy yes too often, so the no side of a mid-priced strike in Polymarket's monthly Bitcoin hit-price markets is too cheap.
- **Rule:** Each day, buy no on each strike whose yes price is 30c to 70c with 2% of the bankroll, as a taker, and hold it to resolution.
- **Result:** Sharpe -0.23 and -2.3% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 19.3%; rejected.

## The claim

Takers in Bitcoin price markets buy yes more often than yes settles. So the yes price of a mid-priced strike in Polymarket's monthly Bitcoin hit-price markets is too high, and its no side is too cheap. Buying no at a yes price from 30c to 70c, as a taker, and holding it to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Bartlett and O'Hara (2026) find that "traders systematically overbet YES in markets that predominantly settle NO". In their broad-based group, takers buy yes on 53.2% of trades (56.3% by volume), but only 38.4% of the markets settle yes (39.1% by volume). Crypto price markets are 303,336 of that group's 462,651 markets and 2.56 billion of its 4.04 billion contracts (their Table A.2). So the broad-based result is mostly a crypto result. A market that asks "does Bitcoin reach $X this month?" sells a cheap, salient bet on a move that crypto traders hope for. The takers who buy that yes at mid prices are the losers. The makers who sell it to them earn the "YES-optimism tax". A taker who buys no should earn a share of it too, if the price doesn't already show it.

Polymarket is a different venue from Kalshi, with a crypto-native, mostly retail public, and no interest on the money that a no position ties up for a month. Both may make the yes optimism larger there.

The contrary evidence, known before this test:

- The same paper finds broad-based takers "close to calibrated". A gap between the yes-buying rate and the yes-settlement rate isn't by itself a mispricing: a strike whose yes price is 30c should settle yes 30% of the time.
- `kalshi-macro-yes-optimism-fade` applied this rule to Kalshi's macro markets. It earned 9.8% on each dollar staked, but the average position lost 8.1%, and it was rejected.
- `polymarket-btc-monthly-favourites` found that in these same markets the favourites on downside strikes lost 5.9% a dollar, and those on upside strikes made 1.0%. That rule bought the extreme prices, not the mid prices that this rule buys.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its sample "spans the exchange's full operating history from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026 (published). The version read is dated 2 July 2026, at `https://conference.nber.org/conf_papers/f243677.pdf`. Literature issue #1782 covers it.

## The exact rule

- **Markets:** each market of Polymarket's monthly Bitcoin hit-price series (`POLYMARKET-BTC-MONTHLY`, series `bitcoin-hit-price-monthly`). Each market asks whether Bitcoin touches one strike, up or down, before the month ends.
- **When:** each day at 00:00 UTC, for each open market that closes within 31 days (`days_to_close: 31`), so for the whole of each monthly market's life.
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), buy no. Outside that band, buy nothing.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought no, and pays Polymarket's taker fee. It buys a market at most once, and holds it to resolution.
- **Benchmark:** cash.
- **Code:** none of its own. The module `open_familyoffice/strategies/polymarket/trading/polymarket_btc_monthly_yes_optimism_fade.py` uses the `step` of `kalshi_macro_yes_optimism_fade`, with this spec's parameters.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. That would say that a mid-priced strike's yes price already shows the takers' optimism, as the source's calibration finding says, or that the edge is smaller than a taker's fee and spread.

## The test

`scripts/backtest.py polymarket-btc-monthly-yes-optimism-fade` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`), with the parameters in the thesis, on Polymarket's `bitcoin-hit-price-monthly` series, from 3 October 2024 to 4 December 2026. The data are the stored pull that `polymarket-btc-monthly-favourites` read, from the Volume's `observations/polymarket/`. No parameter was tried twice. The breakdown below comes from the same replay, with each settled position recorded and no bill rate on idle cash. The orders are the same, and the fills and stakes differ a little (218 fills against 224). It is not a second trial.

## The result

**Rejected.** The bankroll lost 2.0% a year, against bills' +4.1% a year. Its Sharpe ratio was -0.22 and its drawdown 19.9% (`backtests/polymarket-btc-monthly-yes-optimism-fade.json`). The mean excess over bills is below zero after costs. The deflated Sharpe ratio is 0.371 against the level of 0.95, over 1 trial, and StepM doesn't reject a zero alpha. Of 1,290 orders, 224 filled at later taker trades, and fees were 1.80% of the starting capital. The mean gross exposure was 11.5%. The `after the source` check reports a Sharpe ratio of +0.68 over the 268 days after the source's sample end of 11 March 2026, against -0.40 over the 525 days before it.

The thesis did not hold. 215 positions settled. Their no side won 50.7% of the time, at a mean cost of 51.7c a contract with the fee. So the no side won about as often as its price said, and the fee and the spread were the loss: -4.1% on each dollar staked, and -3.5% for the average position. No few positions drove it: the 10 largest hold 5.4% of the money staked.

| Markets | Positions | Mean cost with fee | No won | Return on each dollar | Mean return a position |
| --- | --- | --- | --- | --- | --- |
| Closed by 11 March 2026 | 100 | 52.9c | 49.0% | -9.8% | -9.3% |
| Closed after it | 115 | 50.6c | 52.2% | +0.6% | +1.5% |

After the source's sample end, the no side earned about its cost and fee, and not more. That is too small to pay for the money it ties up, and it rests on 115 positions over nine months. Mid-priced strikes in these markets look calibrated, as the source finds broad-based takers "close to calibrated". The YES optimism that the source measures in flow didn't show up as a mispriced no side here.

## What the unit did without

- **An order book.** The replay fills only at later trades in which a taker bought no. The replay recorded 224 fills from 1,290 requests. The other 1,066 requests could include skipped repeats. A taker who paid the ask at the decision would have filled more often, at a price that the trades don't show.
- **The strike's direction.** The stored markets keep no question text, so the breakdown can't split the upside strikes from the downside ones, where `polymarket-btc-monthly-favourites` found a difference.
- **A short sample.** The series starts in October 2024, so the test spans 26 months of one Bitcoin cycle.

## Literature

- Bartlett and O'Hara (2026): #1782, already open.
