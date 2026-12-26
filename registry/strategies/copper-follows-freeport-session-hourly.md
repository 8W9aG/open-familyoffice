# Copper futures on the side of a large session of Freeport-McMoRan

Draw `draw-1223032617`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** After a large session in Freeport-McMoRan's shares, copper futures keep moving in the same direction for up to one session.
- **Rule:** Hold HG on the side of an FCX session move beyond two standard deviations, until the move is undone or 23 bars pass, else bills.
- **Result:** −5.9% a year against bills' +4.2% from 2024 to 2026, Sharpe −0.94, with a drawdown of 18.6%; rejected.

## The claim

After a session in which Freeport-McMoRan (`FCX`) moves by more than two standard deviations, COMEX copper futures (`HG`) keep moving in the same direction for up to one session. A long or short position in `HG` on that side earns more than bills after costs.

## The mechanism

Freeport is one of the largest listed copper miners, so its share price is mostly a claim on future copper prices. US stock investors trade it in the New York session, when stock-market news about growth, China and mine supply is priced. Copper itself is priced in London, Shanghai and New York. Part of the news in a large move of the miner may reach copper only when the Asian and European sessions open. This is a lead-lag of the kind that Lo and MacKinlay find in US stocks, where one asset's return predicts another's. Cohen and Frazzini find the same delay between firms with an economic link. The ones who lose are the copper traders who quote a price that does not yet hold what the miner's shareholders know.

The case against:

- **The daily edge may come from the clock.** Freeport's daily close is at 16:00 New York time. If the daily copper close is set earlier in the day, news in between falls on day 0 for the miner and on day 1 for copper. That makes a daily edge at a lag of one day with no lead to trade. Hourly bars remove this: the rule reads the miner and copper on the same clock, and fills after the miner's bar has closed. So a failure here, beside the daily edge, supports this explanation.
- **Freeport also moves for its own reasons,** such as an accident at a mine. A fall in its output raises copper and lowers the stock, which is the wrong sign for this rule.
- **The sibling tests failed.** `slv-follows-eem-shock-band-hourly` read a large session in emerging-market stocks to hold silver, and was rejected. So were `gold-follows-euro-shock-hourly` and `platinum-follows-gold-shock-hourly`.

## The sources

- **Main source:** the dependency graph's build as of 2020-01-01 (`all-2020-01-01`), published on 2020-01-01. All of the test's bars come after it.
- Andrew W. Lo and A. Craig MacKinlay (1990), `docs/literature/contrarian-profits-overreaction.md`, for lead-lag between assets.
- Lauren Cohen and Andrea Frazzini (2008), `docs/literature/economic-links-predictable-returns.md`, for slow news between economically linked firms.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The build as of 2020-01-01 suggests three edges into `HG=F`: from `FCX`, `LRCX` and `INTU`. Each is a daily Granger edge at a lag of one day with a positive sign. The edge from `FCX` has q = 7.9e-07. The rule rests on it, because it is the only one of the three with an economic link to copper. The choice of `FCX` was made on that link and not on any later result. No ticker report exists for `HG` or `FCX` in `docs/tickers/`.

## The exact rule

- **Traded:** `HG`, Yahoo's continuous front-month copper future, hourly. **Read, not traded:** `FCX`, hourly.
- **The miner's session move:** `FCX`'s return over the last 23 of copper's hourly bars, over the standard deviation of its one-bar returns in the last 460 of those bars. Copper has about 23 bars a session, so the windows are about one session and 20 sessions. Out of the stock session, `FCX` keeps its last close.
- **Entry:** above 9.59, hold `HG` long. Below −9.59, hold it short. This is two standard deviations of a session, 2 × √23.
- **Exit:** when the ratio is back at or past 0, or 23 bars after the last bar beyond the line. The 23 bars are the edge's lag of one day.
- **Parameters:** `session: 23`, `window: 460`, `open: 9.59`, `close: 0`, `hold: 23`. No other value is tried.
- **Benchmark:** cash (three-month bills, `DTB3`), because the book holds copper long and short and is mostly out of the market.
- **Costs:** the harness's per-contract futures costs and its range estimate of `HG`'s spread.

## The result expected, and what refutes it

- **Expected:** a positive mean return in the hours held, before costs, and a small positive Sharpe ratio after them. About 29 months of bars give a few dozen positions, so a verdict above `rejected` is unlikely even if the claim is true.
- **Refuted:** a net Sharpe ratio at or below 0, or a verdict that fails the deflated Sharpe ratio. A mean return before costs at or below 0 in the hours held refutes the lead itself, and not only its size after costs.

## The result

The test: `scripts/backtest.py copper-follows-freeport-session-hourly`, on Yahoo's hourly bars of `HG=F` and `FCX` from 2024-08-08 to 2026-12-23 (13,542 hourly periods). Idle cash earns the three-month bill rate (`DTB3`).

| | The strategy, net | Bills (the benchmark) |
| --- | --- | --- |
| A year | −8.2% | +4.2% |
| Total | −18.4% | +10.2% |
| Sharpe ratio | −1.09 | — |
| Largest drawdown | 23.2% | 0% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.047 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The rule was in the market in 1,393 hours, 10.3% of the time. The mean net excess of a held hour was −1.78 basis points. Against random hours at the same exposure, the rule's result is at the 1st percentile (p = 0.99). Costs took 8.3% of capital over the test.

**The lead was not there before costs either.** The harness's trading-speed check says that the return before costs isn't positive. I split the held hours by side outside the harness, on the same cached bars and the record's own returns. The gross figures are copper's price moves in the position's direction.

| Side | Positions | Gross mean, a position | t-statistic |
| --- | --- | --- | --- |
| Long | 35 | −63 bp | −2.6 |
| Short | 24 | +8 bp | +0.1 |
| Both | 59 | −34 bp | −1.1 |

Copper fell after Freeport's large up sessions. The long side's t-statistic is the larger of two looked at after the test, so it is not evidence for a reversal rule.

**The daily edge comes from the clock.** The thesis named this as the case against it. Three checks outside the harness support it:

- **Copper's daily close is taken at 13:00 New York time.** From 2024, Yahoo's daily returns of `HG=F` have a correlation of 0.995 with returns from 13:00 to 13:00 in the hourly bars. The correlation is 0.76 with returns from 16:00 to 16:00, the time of Freeport's close.
- **The daily edge is still there on those closes.** The correlation of Freeport's daily return with copper's return on the next day is +0.063 from 2000 to 2019 (t = 4.4) and +0.100 from 2020 to 2026 (t = 4.2).
- **It goes away on one clock.** On the 609 days with hourly bars, Freeport's daily return has a correlation of +0.097 (t = 2.4) with copper's next return from 13:00 to 13:00. It has a correlation of −0.020 (t = −0.5) with copper's next return from 16:00 to 16:00.

So Freeport's return holds three hours of news that copper's daily close of the same day leaves out. Copper's next daily return then takes it in. The price had already moved by the time that Freeport's close was known, so nobody could trade the edge.

**The thesis did not hold.** Both of its refutations hold: the net Sharpe ratio is below 0, and the mean return before costs in the hours held is below 0.

- **After the source.** The graph's build is from 2020-01-01, so all 13,542 periods are after it. The harness gives a Sharpe ratio of −0.72 after it, as its check reports it. There is no span before it to compare.

**What this says about other edges.** The graph's edges from `LRCX` and `INTU` to `HG=F` have the same form: a US stock's 16:00 close, copper's 13:00 close, a lag of one day and a positive sign. The same clock can make them. I did not test them. Any daily edge between series that close at different hours needs this check before a strategy rests on it.

## What it had to do without

- **Short history.** Yahoo keeps about 730 days of hourly bars (#1360), so the test has 59 positions. That is enough to find no lead of the size of the daily edge, but not to measure a small one.
- **A quoted spread.** The harness estimates `HG`'s spread from the bars' range. A quoted spread would change the costs, but not the loss before costs.

## Literature issues

None opened for papers. Issue #3882 asks for a check of the graph's daily edges between series that close at different hours. `docs/literature/contrarian-profits-overreaction.md` and `docs/literature/economic-links-predictable-returns.md` cover both papers. No web search was made.
