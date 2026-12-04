# Crypto after a 50-day range breakout

Draw `draw-1203140352`: an explore draw for a daily strategy in the crypto market. The draw suggested `BTC-USD`, `ETH-USD` and `BITO` on `yahoo-finance`. The registry tests moving-average trends, time-series momentum and the Faber filter on these coins, but no unit tests a trading range breakout, which buys a new high and not a level above an average. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin and ether earn more a unit of risk in the ten days after a close above their 50-day high than when held all the time.
- **Rule:** Hold BTC-USD and ETH-USD long while each coin's highest close of the last 60 days came in the last 10, else bills.
- **Result:** Sharpe +0.76 against the 1/N book's +0.90 from 2014 to 2026, with a drawdown of 61% against 89%; candidate.

## The claim

Bitcoin and ether earn more in the ten days after their close breaks above its highest close of the previous fifty days than on other days. So hold each coin long only while its highest close of the last 60 daily bars came in the last 10 bars, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins all the time.

## The mechanism

A new high in a market with no cash flows to anchor its value is news that attention and flows then follow. Retail buyers and trend-following funds buy after a coin makes the news at a new high, and short sellers cover. Underreaction to the first move and the feedback of later buyers continue the move for some days (the momentum account of Hong and Stein, 1999). The traders who lose to the rule are those who sell into the breakout because the price looks high against its recent range, and the late buyers who pay the continuation.

There is a reason to expect little. A breakout rule is a close cousin of the moving-average rules that `crypto-trend-ma` and `crypto-faber-10m` already test. A breakout is also often followed by a reversal, and the rule pays the spread at each entry and exit.

## The sources

- Brock, W., Lakonishok, J. and LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. *Journal of Finance* 47(5). <https://doi.org/10.1111/j.1540-6261.1992.tb04681.x>. This is the main source: it defines the trading range breakout rule. Semantic Scholar dates it 1992-12-01. Its abstract and full text weren't read here (the publisher elides the abstract), so this thesis takes from it only the form of the rule (buy at a close above the high of the previous `n` days, and hold for a fixed span). The windows of 50 bars and 10 bars are this thesis's own choice, not taken from its text. The spec gives only the publication date. Its sample is equities long before crypto, so the whole crypto sample is out of sample.
- Gerritsen, D. F., Bouri, E., Ramezanifar, E. and Roubaud, D. (2020). The profitability of technical trading rules in the Bitcoin market. *Finance Research Letters* 34. It tests breakout and moving-average rules on bitcoin. Its pages refused a fetch (HTTP 403 and 404), so nothing from it was read, and it gives no date to the spec.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, daily bars from Yahoo Finance, which include weekends.
- The high: the grammar has `min` but no `max`, so the highest close over `n` bars is minus the minimum of minus the close, as `commodity-etf-52-week-high` writes it.
- Condition (`when`): `min(difference($zero, price), hold) <= min(difference($zero, price), channel)`, with `hold: 10` and `channel: 60`. It holds when the highest close of the last 60 bars is one of the last 10 bars. Such a close was above every close of the 50 bars before it, so the rule holds for up to 10 bars after a close above the 50-bar high. This is close to, but not the same as, the stateful rule: a breakout that stays below a higher close from 51 to 59 bars before it doesn't count.
- Sizing: equal weights over the coins that pass, long only. Bills (DTB3) otherwise.
- Parameters: `hold: 10`, `channel: 60`, `zero: 0`. One trial, not tuned.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above the 1/N book's, with a smaller drawdown, since the rule is out of the market through long falls. It should be in the market on about a quarter to a third of days.
- **Refuted:** a Sharpe ratio at or below the 1/N book's after costs, or a deflated Sharpe ratio far below the level.

## The test

`uv run python scripts/backtest.py crypto-range-breakout`, on Yahoo Finance daily bars for `BTC-USD` and `ETH-USD` (from its listing), from 2014-11-17 to 2026-12-03 (4,400 days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175). UK tax applies. The benchmark is 1/N of the two coins held long, and BTC-USD held alone is the competitor. One trial.

## The result

**Candidate**, but the thesis didn't hold. The record is `backtests/crypto-range-breakout.json`.

| | Strategy, net | 1/N | BTC-USD held |
|---|---|---|---|
| Return a year | +29.6% | +46.7% | +51.7% |
| Sharpe ratio | +0.76 | +0.90 | +0.93 |
| Max drawdown | −61.3% | −88.6% | −83.4% |

- The rule was in the market on 35.4% of days, at the top of the expected range. Its beta to the benchmark is 0.38.
- Its deflated Sharpe ratio is 0.996 over 1 trial, against the level 0.95, so the harness labels it a candidate: its Sharpe ratio is far from zero. But StepM doesn't reject a zero alpha, and its mean excess over the benchmark after costs and tax is −0.087% a day.
- The thesis is refuted by its own test: the Sharpe ratio is below the 1/N book's. The rule cut the drawdown from 89% to 61%, but it gave up more return than risk.
- Costs take 93% of its Sharpe ratio before costs, over Carver's limit of a third. The range-based spread estimate (#1175) charges each entry and exit, and the rule enters and leaves about every two weeks.
- **After the source:** the whole sample is after Brock, Lakonishok and LeBaron (1992), so the check reads all 4,400 days. The Sharpe ratio is +0.81 against the benchmark's +0.97, with a mean excess of −0.075% a day. The edge didn't hold after the source.

## What it had to do without

- The rule is a stateless form of the breakout. A breakout that stays below a higher close from 51 to 59 days before it doesn't count.
- The windows weren't read from a source, since the main source's text wasn't read. They are this thesis's own choice.
- Spreads are estimated from each bar's range, not quoted. Both coins are survivors and trade on unregulated venues.

## Literature

- Brock, Lakonishok and LeBaron (1992) is already open as #1269.
- Gerritsen, Bouri, Ramezanifar and Roubaud (2020): #1696.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-09-19, not 2014-11-17. The Sharpe ratio went from +0.76 to +0.98. The verdict doesn't change: candidate.
