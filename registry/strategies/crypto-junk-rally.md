# BTC and ETH in months after junk stocks beat quality stocks

Draw `draw-1204161413`: an explore draw (`strategies`, `crypto`, `monthly`). This thesis is committed before any test.

## The claim

At the start of each month, hold `BTC-USD` and `ETH-USD` in equal shares when the sum of the last three monthly returns of AQR's US Quality Minus Junk factor (`aqr-data-library` `qmj.USA`), as known then, is below zero. Hold three-month Treasury bills otherwise. The claim is that crypto earns more in a month after junk stocks have beaten quality stocks than in a month after a flight to quality. The difference must be large enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry reads the `aqr-data-library` dataset. `crypto-credit-calm`, `crypto-vix-calm` and `crypto-baa-calm` gate crypto on other measures of risk appetite, read from credit spreads and option prices, not from the cross-section of stock returns.

## The mechanism

Asness, Frazzini and Pedersen find that QMJ has a negative market beta and earns its highest returns when the market falls: investors sell junk and buy quality in a crisis, a "flight to quality". In the other direction, a run of months in which junk beats quality marks investors who reach for speculative, unprofitable and volatile assets. Crypto has no earnings, high volatility and a retail holder base, so it is a junk asset in the widest sense. Under this account, the same speculative demand that lifts junk stocks also lifts crypto, and it persists for some months.

The losers are buyers who hold crypto into a flight to quality. The rule gains when it holds bills in those months and crypto falls.

The signal is stale. AQR publishes each month's factor about two months after the month, and the harness reads the dataset with a back-fill delay of 70 days. So at the start of a month the rule sees QMJ up to about three months before. A regime of risk appetite that lasts less than that is not visible to the rule. This test can refute the account.

## The sources

- Asness, C. S., Frazzini, A. and Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies* 24(1), 34–112 (`docs/literature/quality-minus-junk.md`). Its sample ends in December 2016, and it was published online on 5 November 2018. It tests no crypto rule, so the spec gets no `source`, and the backtest is not split at its date. The gate is this unit's own.
- Liu, Tsyvinski and Wu (2022), "Common risk factors in cryptocurrency" (`docs/literature/crypto-risk-factors.md`), for crypto as its own asset class, with returns that the stock factors do not explain. That is the case against this thesis.
- The three-month window and the zero threshold are fixed before the test, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Dataset: `aqr-data-library` / `qmj.USA`, read at each bar as its last values visible then, through the dataset's 70-day back-fill delay.
- Horizon: `monthly`.
- Parameters: `window: 3`, `zero: 0`.
- Score: `price`, so every coin with a price is held when the gate is open.
- When: `sum(qmj.USA, window) < zero`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above `1/N` buy-and-hold of the two coins, and a smaller maximum drawdown, because quality beat junk through most of 2022, when crypto fell by more than 60%.
- **Refuted:** a Sharpe ratio at or below buy-and-hold after costs, or a verdict of `rejected`. If the gate gains only from one episode, such as 2022, that is one episode, not a rule. The write-up reports this.
