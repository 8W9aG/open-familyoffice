# Euro, gold and Nasdaq futures by the sign of their last month, checked each hour

Draw `draw-1220042040`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Euro, gold and Nasdaq futures keep moving in the direction of their last month's return.
- **Rule:** Each hour, hold 6E, MGC and NQ long or short by the sign of their return over the last 480 bars, weighted by inverse volatility.
- **Result:** Sharpe −0.37 against buy and hold's +1.08 from 2024 to 2026, with a drawdown of 13% against 15%; rejected.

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

## The test

`uv run python scripts/backtest.py futures-one-month-trend-hourly`, one trial, on 13,604 hourly bars from 2024-08-12 to 2026-12-18. The numbers come from `backtests/futures-one-month-trend-hourly.json`.

| | The rule, net | Buy and hold (equal shares) | 1/N, rebalanced |
| --- | ---: | ---: | ---: |
| Return a year | +0.3% | +18.4% | +12.4% |
| Volatility | 9.1% | 12.7% | |
| Sharpe ratio over bills | −0.37 | +1.08 | +0.67 |
| Maximum drawdown | 13.5% | 15.2% | 17.3% |

- **Verdict: rejected.** The deflated Sharpe ratio is 0.29, against the level of 0.95. StepM does not reject a zero alpha. The excess over the benchmark after costs is below zero. The look-ahead oracle was caught, and the drawdown is under the cap.
- **Costs:** costs summed to 15.2% of capital over the 2.4 years, against a net gain of 0.8%. So the rule earned about 16% before costs, about 6.6% a year. That is still below the benchmark. The book traded about 4% of its gross each hour, about 92% a day, although the buffer kept a weight that moved by less than 25%. Most of the trading comes when a one-month return is near zero and changes sign.
- **Exposure:** the book was in the market in every bar, at a mean gross of 98%. Its beta to the benchmark is −0.04. So it did not hold the long side of the three futures' rise, which is what the critique says a trend book earns most from.
- **Factors:** the Carhart alpha on the record's 557 daily periods is −0.025, with a standard error of 0.058, so it is not told from zero.
- **After the source:** the whole backtest is after the paper's sample end of 2009. After it, the rule's Sharpe ratio is +0.08 against the benchmark's +1.41, with a mean excess below zero. The edge did not hold after the source's date.

**Did the thesis hold?** No. The net Sharpe ratio is far below buy and hold's, and the rule fails the deflated Sharpe ratio. Even before costs it earned less than the three futures held long. In this span the three futures held long rose 18% a year, and a one-month sign spent part of the time short in rising markets. This agrees with Huang, Li, Wang and Zhou: a rule that held the assets' long side earned more than the trend signal. It is one trial in two years of three markets, so it says little about the paper's monthly rule over decades.

## What the unit did without

- **About two years of bars.** Yahoo keeps about 730 days of hourly bars of futures (#1360). The first 480 bars are the signal's window, so the trading span is shorter still. With three markets and two years, a real edge of the paper's size, a Sharpe ratio near 1 for a diversified book of 58 markets, can't be told from noise.
- **A continuous series with roll gaps.** Yahoo splices front-month contracts at an unstated day, with no adjustment (#464). A month's return across a roll holds the gap between contracts, which can flip the sign.
- **Estimated spreads.** The futures' spreads are estimated from hourly ranges (#1175), not quoted.
- **Three markets.** The paper's Sharpe ratio comes from 58 contracts with low correlations. Three give few independent bets.

## Datasets that would help

Databento's CME data (`databento-cme`, paid) would give hourly bars and quoted spreads of single contracts from 2010, with a stated roll. That is recorded under `wanted` in the spec.

## Literature issues

None opened. The rule rests on Moskowitz, Ooi and Pedersen (`docs/literature/time-series-momentum.md`), and the critique on Huang, Li, Wang and Zhou (`docs/literature/time-series-momentum-is-it-there.md`). Both have pages. No web search was made, because this is an unattended run.
