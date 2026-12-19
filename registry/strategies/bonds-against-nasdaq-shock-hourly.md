## The claim

In the hour after a large hourly move in E-mini Nasdaq-100 futures (`NQ`), 30-year Treasury bond futures (`ZB`) move the other way. After a large fall in stocks, money goes to the long bond (a flight to quality). After a large rise, it leaves the long bond. The rule holds `ZB` for one hour against the direction of the `NQ` shock.

## The mechanism

A large hourly fall in the Nasdaq-100 is news about risk. Investors who sell stocks and buy Treasuries do not all act in the same hour. Some act through slower channels: risk-parity and volatility-target funds rebalance on a schedule, and dealers hedge with a lag. The futures of the long bond then keep moving after the stock shock, against its sign. The traders who lose to the rule are those who sell `ZB` late into a stock fall, or buy it late into a stock rally.

This is a cross-asset lead-lag, as in Lo and MacKinlay (1990, [Contrarian profits and overreaction](../../docs/literature/contrarian-profits-overreaction.md)): one asset's return predicts another's at the next lag. That paper found it among US stock portfolios, with large stocks leading small stocks, and it warns that stale prices can make such a lead. Both `NQ` and `ZB` trade nearly all day on CME Globex, so stale prices explain less here.

The sign is not sure. Campbell, Sunderam and Viceira (2017, [Inflation bets or deflation hedges?](../../docs/literature/campbell-sunderam-viceira-bonds.md)) show that the covariance of Treasury and stock returns changes sign over decades. It was negative in the 2000s (bonds as deflation hedges) and positive in the early 1980s (bonds as inflation bets). The repo's note on that paper records a positive spell from 2022 to 2025. The sample of this test, from about 2024 to 2026, may fall in a spell when bonds and stocks fell together. Then the rule's sign is wrong, and the test will show it.

## The sources

- Lo and MacKinlay (1990), "When are contrarian profits due to stock market overreaction?", *Review of Financial Studies* 3(2). Its sample ends with 1987 (weekly returns, 1962 to 1987). It was published in 1990. The spec gives `sample_end: 1987-12-31` and `published: 1990`, as `gold-follows-euro-shock-hourly` does. The whole test is after the source.
- Campbell, Sunderam and Viceira (2017), for the risk to the sign. Sample end 2014-12-31, published 2017-09-05. The rule does not come from it.

## What the dependency graph says

`docs/tickers/ZB.md` (data_through 2026-12-11), section 4: the latest build has no usable edge for `ZB`. The daily correlation of `ZB` with `SPY` is −0.264, with a beta of −0.14, and `ZB` did best in the turbulent market conditions 3 and 4. Those numbers read the full history, so they carry hindsight, and the rule does not rest on them. The thesis uses no graph edge. The draw's suggested edges (`6E`, `MGC`, `HE`) do not touch `NQ` or `ZB`.

## The rule

- Hourly bars from Yahoo, about 730 days (#1360).
- Each hour, compute `NQ`'s return over the last bar over the standard deviation of its last 120 one-bar returns (about five sessions).
- When that ratio is above 2, hold `ZB` short for the next bar. When it is below −2, hold `ZB` long for the next bar. Otherwise hold bills.
- `NQ` is read, not traded.
- The window of 120 bars and the threshold of 2 are those of `haven-fx-after-es-shock-hourly` and `gold-follows-euro-shock-hourly`. They are not tuned.
- The benchmark is cash (DTB3). The costs are the harness's range-estimated futures spreads.

## The result expected, and what refutes it

Expected: the rule's mean return in the hours it holds `ZB` is above zero after costs, and its net Sharpe ratio is above that of bills.

Refuted if the net return is not above bills', if the in-market excess over random timing is not significant, or if the rule fails the deflated Sharpe ratio. A negative result with the opposite sign would agree with a positive stock–bond covariance in the sample (Campbell, Sunderam and Viceira).
