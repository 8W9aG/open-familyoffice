# BTC and ETH in months after junk stocks beat quality stocks

Draw `draw-1204161413`: an explore draw (`strategies`, `crypto`, `monthly`). This thesis is committed before any test.

## In brief

- **Claim:** Crypto earns more in a month after junk stocks have beaten quality stocks, so holding it only then beats holding it always.
- **Rule:** At the start of each month, hold BTC-USD and ETH-USD when AQR's US QMJ factor summed over its last three known months is below zero, else bills.
- **Result:** Sharpe +0.76 against BTC-USD's +0.99 from 2015 to 2026, with a drawdown of 59% against 84%; candidate.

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

## The test

`uv run python scripts/backtest.py crypto-junk-rally`, one trial, on Coinbase Exchange's daily bars from 2015-08-02 to 2026-12-03 (4,142 periods), after the harness's estimated costs and before UK tax. QMJ is read through the dataset's 70-day back-fill delay. The `aqr-data-library` series `qmj.USA` was not on the Modal Volume. This run pulled it, and it was uploaded to `observations/aqr-data-library/qmj.USA.jsonl` on 2026-12-04 at 16:16 UTC. The ticker `QMJ-USA` registers it as a signal that is not tradable.

## The result

| | Strategy, net | BTC-USD bought and held | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +31.6% | +58.5% | +56.5% |
| Sharpe ratio | +0.76 | +0.99 | +0.98 |
| Maximum drawdown | −58.6% | −83.8% | −88.7% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.995 over one trial, above the level of 0.95. StepM does not reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.093% a period, so the excess check fails. The gate holds the coins 43% of the time. The harness's estimated costs take 13% of the Sharpe ratio before costs, within Carver's limit of a third. The beta to the benchmark is 0.39.

**The thesis did not hold.** It expected a Sharpe ratio above buy-and-hold, and the Sharpe ratio is 0.22 below 1/N. The drawdown is smaller, as expected. The sign of the gate is right, but the gate is weak. On month-end closes from Coinbase, the equal mix of the two coins earned a mean of +9.3% a month in the 59 months that the gate was open, and +5.6% a month in the 78 months that it was shut. The difference has a t-statistic of about 0.8. So the data do not tell the gate from a coin toss that holds the coins 43% of the time.

The gate was right in the two crypto bear markets. It was open in only 3 months of 2018 and 2 months of 2022, and the strategy gained 3% in 2022 when the benchmark lost 64%. But it was also shut for 9 months of 2016 and 10 months of 2019, and missed most of those years' gains. In 2025 it was open for 9 months and lost 33%, more than the benchmark's loss of 6%. Two bear markets are two episodes, not a rule, as the refutation clause said.

The spec has no `source`, so there is no `after the source` check. Asness, Frazzini and Pedersen's sample ends in December 2016, so nearly all of this test is after it.

## What it had to do without

- Two coins, both survivors.
- QMJ as AQR publishes it today. AQR rebuilds the whole history at each update, and this is the store's first pull of `qmj.USA`. So each month before 2026-12-04 has its revised value, not the value that was known then. The 70-day delay covers publication, not revision.
- A signal that is about three months old when the rule reads it. A rule cannot read QMJ sooner from this dataset.
- One window of three months and one threshold of zero, fixed before the test, with no sweep.

## Datasets that would make it better

Earlier releases of AQR's QMJ file (`aqr-qmj-vintages`, under `wanted`), at medium impact, so the gate reads each month's QMJ as it was published, not as it was revised.

## Literature issues opened

None. Both sources have pages: `docs/literature/quality-minus-junk.md` and `docs/literature/crypto-risk-factors.md`.
