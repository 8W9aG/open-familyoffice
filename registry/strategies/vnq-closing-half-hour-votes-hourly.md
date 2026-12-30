# REITs held while their closing half-hours lean up, hourly

Draw `draw-1228043706`: a revise draw for an hourly strategy in the real estate market. It revises `equity-etf-closing-half-hour-periodicity`, and it is trial 2 in that family. This thesis was written before any test.

## In brief

- **Claim:** When most of the last 40 closing half-hours of REITs rose, steady buying is under way, and it lasts for weeks.
- **Rule:** Hold VNQ from when its closing half-hours show over 5 more rises than falls in 40 sessions until the count is level, else bills.
- **Result:** Sharpe −0.05 against VNQ's +0.30 from 2004 to 2026, with a drawdown of 74% against 75%; rejected.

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

## The result

The test: `scripts/backtest.py vnq-closing-half-hour-votes-hourly --family`, on 38,711 hourly bars of `VNQ` from 2004-12-10 to 2026-12-24. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Four checks failed:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over 2 trials.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.135 below that of `VNQ` (one-sided p = 0.996).
- The largest drawdown is 74.0%, over the cap of 50%.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | −26.6% | +285.9% |
| A year | −1.4% | +6.3% |
| Volatility | 19.1% | 24.5% |
| Sharpe ratio | −0.07 | +0.30 |
| Max drawdown | −74.0% | −74.8% |

- **Time in REITs:** 45.4% of the hours, in 55 spells, or about 2.5 a year. Both are inside what the thesis expected.
- **Costs:** they summed to 10.9% of capital over 22 years. The daily round trip, the first failure of the old rule, is gone. But so little was left before costs that they still took 57% of that Sharpe ratio, not the fifth expected.
- **Chance:** random holdings with the same exposure did as well or better 97.9% of the time.
- **Factors:** the alpha against the five factors and momentum is −7.3% a year, with a standard error of 3.5%.

## What the held hours earned

I computed this section after the test, with a separate script on the same hourly bars. It rebuilt the rule from the text above, and it found the same 55 spells. The returns are price changes of `VNQ`, in basis points an hour, without dividends or costs.

| Hours | Held | Not held |
| --- | ---: | ---: |
| All | −0.22 | 0.76 |
| To 2010 | −0.04 | 0.87 |
| From 2011 | −0.32 | 0.73 |
| Without 2008, 2009 and 2020 | 0.01 | 0.65 |
| Closing bars only | 2.35 | 1.66 |
| All other bars | −0.66 | 0.61 |

`VNQ` did worse in the held hours in every period, and the crises are not the reason. The last two rows show where the loss came from. In the closing bars, the held times earned a little more, as the source would expect. In all other bars, they earned less. So the buying at the close, if it is that, did not carry over to the rest of the day.

The gap of −0.99 bp an hour has the wrong sign for the thesis. I moved the pattern of held hours to 4,000 random start points, and 3% of them gave a gap as low. That invites the opposite rule, which holds `VNQ` when the closing half-hours lean down. But this test suggested that rule, so the same data can't confirm it. It would be trial 3 of the family.

The count did not keep the book out of crashes. The rule held `VNQ` from 2008-08-29 to 2008-10-30 and lost 39%. It lost 18% from 2008-05-28 to 2008-07-15, and 18% from 2020-01-24 to 2020-06-01. The count reads 40 sessions, so it stays up for weeks after a fall begins.

## Did the thesis hold?

**No.** Both refutations that the thesis stated came true. The Sharpe ratio after costs is below that of `VNQ`, and random holdings with the same exposure did as well far more than 10% of the time.

The revision mended the cost, and that showed that cost was not the only fault. The source finds a pattern inside one half-hour, with reversals between. The step from that half-hour to a holding of weeks was this thesis's own, and it failed. The result fits the reason that the thesis gave for why it may fail.

**After the source.** The split is at the source's sample end, 2005-12-31. Before it, 1,854 bars had a Sharpe ratio of +1.40 against +0.80 for `VNQ`. After it, the Sharpe ratio is −0.01 against +0.36. So the edge did not hold after the source's date, and the span before it is only a year.

**For the family.** Two trials now read the closing half-hour's own history, one traded inside that half-hour and one held for weeks. Neither passes.

## What it did without

- **The flow itself.** The rule infers fund flows from closing prices. `VNQ`'s daily shares outstanding would measure them, and the spec lists them under `wanted`.
- **The spread of VNQ.** The harness estimates it from hourly ranges, which is probably too high. A smaller cost can't change the verdict, because the held hours earned less than the others before any cost.
- **The closing auction.** The last bar's close is the last trade, not always the official close.

## Literature issues

None opened. Both sources have their pages in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.37% | -1.01% |
| Sharpe ratio, net | -0.073 | -0.054 |
| Maximum drawdown | -74.0% | -73.6% |
| Costs, of capital | 10.9% | 4.2% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
