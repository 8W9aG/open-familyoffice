# Copper futures on the side of a large session of Freeport-McMoRan

Draw `draw-1223032617`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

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
