# Euro, gold and Nasdaq futures by the sign of their last month, checked each hour

Draw `draw-1220042040`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## The claim

Each of Euro FX futures (`6E`), COMEX micro gold futures (`MGC`) and E-mini Nasdaq-100 futures (`NQ`) keeps moving in the direction of its return over the last month. A book that holds each one long when its return over the last month is above zero and short when it is below, sized by the inverse of its volatility and checked every hour, earns more than the three held long in equal shares, after costs.

## The mechanism

Moskowitz, Ooi and Pedersen give two causes for time-series momentum. Prices first under-react to news, because investors update slowly and hedgers trade to a schedule. Then they over-react for a time, as trend followers and others pile in. The ones who lose to the trend follower are the hedgers who pay to lay off risk at any price, and the slow investors who sell into a rise. In their sample, a contract's return over the past 1 to 12 months predicts its next month's return, in currencies, metals and equity indices alike.

The rule in the paper is checked once a month. A trend that turns in the middle of a month is held the wrong way until the month ends. Checked every hour, the rule changes side as soon as the one-month return changes sign. That is the only change that the hourly horizon makes. It should cut the loss after a turn, and it costs more trades near a sign change.

The case against: Huang, Li, Wang and Zhou (`docs/literature/time-series-momentum-is-it-there.md`) find that, asset by asset, a past return rarely predicts the next one, and that most of the profit comes from long positions in assets with a high mean. In the registry, `commodity-momentum-tsmom` and `futures-dual-ma-trend`, two daily trend rules on futures, were rejected. Three markets give few independent bets. A one-month sign also crosses zero often in a market with no trend, and each crossing pays the spread twice.

## The sources

- **Main source:** Tobias J. Moskowitz, Yao Hua Ooi and Lasse Heje Pedersen, "Time series momentum", *Journal of Financial Economics* 104(2), 2012 (`docs/literature/time-series-momentum.md`). Its sample runs from 1965 to 2009, so its sample end is 2009. The literature page gives the year only, not a day. It was published in 2012. Its main rule holds the sign of the past 12 months for one month. Its Figure 1 and Table 2 show other lookbacks and holds, and it reports persistence from 1 to 12 months. Each position is scaled to a volatility target.
- **The critique:** Huang, Li, Wang and Zhou (2020), `docs/literature/time-series-momentum-is-it-there.md`.
- The transfer to hourly checks is this thesis's own. The whole backtest is after the source's sample end.
- Related units: `commodity-momentum-tsmom` (seven commodity futures, 252 days, long only, quarterly, rejected), `futures-dual-ma-trend` (rejected) and `bond-etf-tsmom-12m`.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

No ticker report exists for `6E` or `MGC` in `docs/tickers/`. The report on `NQ` says that the latest build has no usable edge into it. The draw's suggested edges, from the build as of 2020-01-01, are `EURUSD=X` → `6E=F` (lag 1, sign +1, daily) and `DGS5` and `DGS3` → `MGC=F` (lag 3, sign −1, daily). The rule reads each future's own past and no other series, so it uses none of the edges, and sets no `edges`. The `NQ` report's daily autocorrelation is −0.056 at lag 1 and −0.022 at lag 21, which is weak evidence against a one-month trend in `NQ`.

## The exact rule

- **Traded:** `6E`, `MGC` and `NQ`, Yahoo's continuous front-month futures, hourly. Each trades nearly 23 hours a day on CME Globex.
- **Signal:** each future's return over the last 480 hourly bars, about 21 sessions of 23 bars, or one month.
- **Side:** long when the return is above zero, short when it is below (`side: sign`).
- **Weights:** the inverse of each future's volatility of one-bar returns over the same 480 bars, as the paper scales each position by its volatility. The book's gross is 1, so no leverage is added.
- **Buffer:** a held weight stays when its target differs from it by at most 25% of its size, so the hourly drift of the volatility weights does not trade each hour. A change of side always trades.
- **Parameters:** `lookback: 480`, `vol_window: 480`, `buffer: 0.25`. One month is the short end of the paper's 1 to 12 months of persistence, and leaves most of Yahoo's two years to trade. No other value is tried.
- **Benchmark:** the three futures held long in equal shares (1/N), the long-only book that the critique says earns most of the profit.
- **Costs:** the harness's per-contract futures costs and its range estimate of each future's spread.

## The result expected, and what refutes it

Expected: a small edge, a Sharpe ratio a little above 1/N's, with a smaller drawdown, because the rule leaves a market that turns. The thesis is refuted if the net Sharpe ratio is not above 1/N's over the backtest, or if the rule fails the deflated Sharpe ratio. About 730 days of hourly bars give about two years: a real edge of the paper's size could not be told from noise in that span, so a candidate verdict is not expected.
