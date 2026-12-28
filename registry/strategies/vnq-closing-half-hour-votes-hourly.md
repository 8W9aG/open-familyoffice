# REITs held while their closing half-hours lean up, hourly

Draw `draw-1228043706`: a revise draw for an hourly strategy in the real estate market. It revises `equity-etf-closing-half-hour-periodicity`, and it is trial 2 in that family. This thesis was written before any test.

## What failed in `equity-etf-closing-half-hour-periodicity`

`equity-etf-closing-half-hour-periodicity` held six equity ETFs, `VNQ` among them, from 15:30 to 16:00 each day. It went long or short by the sign of each fund's compounded closing half-hour return over the last 20 days. It was `rejected`. Three things failed:

- **It paid a round trip a day for each fund.** The pool earned 0.52 bp a day before costs, less than one quoted spread.
- **It had almost no signal in the bar that it traded.** `VNQ` earned 0.63 bp a day before costs, with t = 0.80.
- **It counted seven bars to a day.** After an early close, its score read the wrong bar for 20 days.

No cheaper entry can save a move of 0.5 bp. So this revision keeps what the rule reads, the closing half-hours of earlier days, and changes what it trades. It holds `VNQ` for weeks, not for a half-hour. It finds each closing bar from the clock, so an early close doesn't put it out of step.

## The claim

When more of the last 40 closing half-hours of `VNQ` rose than fell, there is steady buying into the close, and it lasts for weeks. So holding `VNQ` in such times, and bills at other times, has a higher Sharpe ratio after costs than `VNQ` held always.

## The mechanism

- **Who trades at the close.** Index funds and funds that rebalance to the closing price put their orders there. When money comes into real estate funds for weeks, their buying at the close lasts for weeks too.
- **Why it could pay.** The source finds that a stock's return in a half-hour repeats in the same half-hour for up to 40 trading days. It proposes fund flows as a cause, but it does not prove it. If the flow goes on, it also moves the price from one day to the next. A holder of `VNQ` gains from that, and the late buyers in the flow pay for it.
- **Why votes, not returns.** One closing half-hour in a crash can outweigh a month of ordinary ones. A count of rises less falls reads how steady the buying is.
- **Why a band.** A count near zero crosses it often, and each crossing costs a spread. Trading cost is what failed before.
- **Why it may fail.** The source's effect is in the same half-hour only, and between those times it finds that returns reverse. Brown, Davies and Ringgenberg (2021) find that funds with large inflows do worse later. The count may also be only a weak copy of a price trend.

## The sources

- **Main source:** Heston, Korajczyk and Sadka (2010), "Intraday patterns in the cross-section of stock returns", `docs/literature/intraday-periodicity.md`. Its sample is January 2001 to December 2005, and it was published in 2010. It studies single stocks against each other. It does not test a fund, and it does not test a holding of weeks. That step is this thesis's own.
- **Against it:** Brown, Davies and Ringgenberg (2021), `docs/literature/etf-arbitrage-non-fundamental-demand.md`.

**What was known before the test.** The idea carries hindsight from these facts:

- The first write-up gives the mean of `VNQ`'s closing half-hour as +1.97 bp a day from 2004 to 2026. So the count should be above zero more often than below it.
- `docs/tickers/VNQ.md` (`data_through: 2026-12-24`) gives the fund's full history, with a 73% drawdown in 2007 to 2009. This thesis takes no idea from that report's section 8.
- `crypto-new-york-open-votes-hourly` counts votes for one hour of the day in bitcoin and ether, with the same band. The band's lines, 5 and 0, are copied from it.
- `vnq-bill-yield-hourly` and `vnq-late-selloff-rebound-hourly` time `VNQ` on hourly bars. Both are `rejected`.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). The rule reads only `VNQ`'s own price, and uses no edge.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of its registered source, Alpha Vantage.
- **Closing bar:** a bar whose next bar starts before 10:00 New York time (`open_end: 10`). That is the last bar of each session, 15:30 to 16:00 on a full day. On an early close it is that day's last bar.
- **Votes:** over the last 280 bars (`month: 280`, 40 sessions of 7 bars), the number of closing bars that rose less the number that fell.
- **Hold:** `VNQ` with the whole book once the votes are above 5 (`open: 5`), until they are at or below 0 (`close: 0`). The band also closes when the votes were last above 5 more than 280 bars ago (`hold: 280`).
- **Otherwise:** three-month Treasury bills.
- **Fill:** a vote at the 16:00 close is read at 09:30 the next session, and the order fills at 10:30.
- **Benchmark:** `VNQ` bought and held, because the rule is long only.
- No other window, line or fund was tried.

## The result expected, and what refutes it

Expected: `VNQ` held for 40% to 70% of the hours, in fewer than 8 spells a year. Costs below a fifth of the Sharpe ratio before costs. A smaller drawdown than `VNQ`, because steady selling at the close should mark 2008.

Refuted if the Sharpe ratio after costs is at or below that of `VNQ`, or if random holdings with the same exposure do as well more than 10% of the time (the harness's exposure null).
