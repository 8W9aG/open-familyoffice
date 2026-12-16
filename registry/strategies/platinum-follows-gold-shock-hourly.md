# Platinum follows gold: trade platinum's lag in the hour after a gold shock

Draw `draw-1216221723`: strategies, explore, futures, hourly. The draw suggested `PL`, `MGC`, `6E`, `HE` and `KC`, which no hourly strategy trades, or few do. No hourly strategy trades `PL`. This unit trades NYMEX platinum futures (`PL`) and reads COMEX gold futures (`GC`).

## The claim

In the hour after an hourly bar in which gold futures move by more than two standard deviations, platinum futures move in gold's direction by the part of gold's move that platinum did not yet follow. So a position in `PL` for one hour, in the sign of gold's move, after a bar in which platinum moved less than gold, earns more than bills after costs.

## The mechanism

Gold and platinum take much of the same news: the dollar, real rates and the demand for precious metals. The `PL` report (`docs/tickers/PL.md`, section 4, `data_through: 2026-12-15`) gives a daily correlation of 0.489 with GLD and a beta of 0.83. Gold futures are among the deepest markets in commodities. Platinum futures are thin: the same report finds many hourly bars that are flat on tens of contracts. News reaches the deep market first. The thin market takes it in later, when its few traders act. This is the lead-lag that Lo and MacKinlay find in US stocks, where the returns of large stocks lead those of small stocks. The ones who lose are the platinum traders who quote a stale price after gold moved, and the liquidity providers who are picked off.

The case against: both futures trade on CME Globex nearly 23 hours a day, and arbitrageurs watch both. A lead-lag between them may last seconds or minutes, not an hour. A thin market's stale close also makes a catch-up that is not tradable: the harness fills at the bar's close, and a close on tens of contracts may not be a price at which the next trade could be made.

## The sources

- **Main source:** Andrew W. Lo and A. Craig MacKinlay, "When are contrarian profits due to stock market overreaction?", *Review of Financial Studies* 3(2), 1990 (`docs/literature/contrarian-profits-overreaction.md`). Its data are CRSP's weekly returns to 1987-12-31, its sample end. It was published in 1990. It finds that large stocks' returns lead small stocks' returns, and that about half of a weekly contrarian strategy's profit comes from such cross-effects.
- The paper is about weekly stock returns, not hourly futures. The transfer to gold and platinum, and to an hour, is this thesis's own. The whole backtest is after the source's sample end.
- The literature page itself warns that stale prices in thin markets create the same lead-lag (nonsynchronous trading). That is the risk named in the mechanism.
- `crypto-btc-leads-laggards-weekly` took the same lead-lag to coins, weekly, and was rejected.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The `PL` report says that the latest build has no usable edge for `PL`. The draw's suggested edges, from the build as of 2020-01-01, include none from `GC` or `MGC` to `PL`. The graph tests daily and monthly series, not hourly ones. So the thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Traded:** `PL`, Yahoo's continuous front-month platinum future, hourly. **Read, not traded:** `GC`, hourly.
- **Gold shock:** gold's return over the last hourly bar, over the standard deviation of its last 230 one-bar returns (about ten sessions of 23 bars). A value above 2 is an up-shock, below −2 a down-shock.
- **Lag:** gold's return over the last bar less platinum's return over the same bar.
- **Entry:** after an up-shock with a lag above 0, hold `PL` long for the next bar. After a down-shock with a lag below 0, hold `PL` short for the next bar. Otherwise hold bills.
- **Parameters:** `one: 1`, `window: 230`, `high: 2`, `low: -2`, `zero: 0`. No other value is tried.
- **Benchmark:** cash (three-month bills, `DTB3`), because the book is out of the market in most hours and holds `PL` long and short.
- **Costs:** the harness's per-contract futures costs and its range estimate of `PL`'s spread.

## The result expected, and what refutes it

- **Expected:** a mean return in the hours held in gold's direction, and a Sharpe ratio above bills' after costs.
- **Refuted:** a net Sharpe ratio at or below 0 over bills, or a verdict that fails the deflated Sharpe ratio. A gross edge that the spread removes refutes it after costs too. With about two years of hourly bars, a small edge cannot be told apart from zero, so a weak positive result is not support.
