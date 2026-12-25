# BTC and ETH in months after the real yield falls

Draw `draw-1203164819`: an explore draw (`strategies`, `crypto`, `monthly`). This thesis is committed before any test.

## In brief

- **Claim:** Crypto earns more in a month after the real yield falls, so holding it only then beats holding it always.
- **Rule:** At the start of each month, hold BTC-USD and ETH-USD when FRED's 10-year TIPS yield is lower than 21 values before, else bills.
- **Result:** Sharpe +0.50 against BTC-USD's +1.01 from 2015 to 2026 on Coinbase's prices, with a drawdown of 80% against 84%; rejected.

## The claim

At the start of each month, hold `BTC-USD` and `ETH-USD` in equal shares when FRED's 10-year TIPS yield (`fred` `DFII10`) is lower than it was 21 daily values before (about one month of business days), as known then. Hold three-month Treasury bills otherwise. The claim is that crypto earns more in a month after the real yield falls than in a month after it rises. The difference must be large enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry gates crypto on real yields. `gold-real-yield`, `vnq-real-yield` and `ief-real-yield-value` read `DFII10` for gold, REITs and bonds. `crypto-dollar-falling` and `crypto-m2-liquidity` gate crypto on other measures of financial conditions.

## The mechanism

The usual practitioners' account is that crypto is a long-duration risk asset. It has no cash flows, so its value rests on demand far in the future, which a higher real discount rate makes worth less today. A falling real yield also lowers what a holder of a coin gives up, which is the safe real return. This is the same mechanism that `gold-real-yield` tests for gold. Real yields trend over weeks to months, so last month's change in the real yield says something about next month's change.

Under this account, the losers are buyers who hold crypto through a rise in real rates. The rule gains when it holds bills in those months and crypto falls.

The evidence is mixed. Karau's structural analysis finds that a Fed tightening raises bitcoin's price, which is the opposite sign, and links this to demand from emerging markets. A tightening by the ECB lowers it. So this test can refute the account.

## The sources

- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper No 41/2021. Its abstract states: "a disinflationary monetary tightening by the Eurosystem lowers valuations, whereas a tightening by the US Federal Reserve increases Bitcoin prices". Its main weekly sample "starts in June 2013" and runs "until June 2021". It tests no trading rule, and its sign for US shocks is the opposite of this thesis. So the spec gets no `source`, and the backtest is not split at a source's date.
- Barsky, Epstein, Lafont-Mueller and Yoo (2021), the source of `gold-real-yield`, for the real yield as the cost of holding an asset that pays nothing.
- The 21-value window is fixed before the test to match one month, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Dataset: `fred` / `DFII10`, read at each bar as its last value visible then (ALFRED vintages, with FRED's estimated first releases before them).
- Horizon: `monthly`.
- Parameters: `lookback: 21`, `zero: 0`.
- Score: `price`, so every coin with a price is held when the gate is open.
- When: `DFII10 − lag(DFII10, lookback) < zero`. The difference is used, not the return, because the real yield was below 0 from 2020 to 2022.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above `1/N` buy-and-hold of the two coins, and a smaller maximum drawdown, because the gate is closed for much of 2022, when real yields rose by about 250 basis points and crypto fell by more than 60%.
- **Refuted:** a Sharpe ratio at or below buy-and-hold after costs, or a verdict of `rejected`. If the gate gains only from 2022, that is one episode, not a rule. The write-up reports this.

## The test

`uv run python scripts/backtest.py crypto-real-yield-falling`, one trial, on Yahoo's daily bars from 2014-10-02 to 2026-12-03 (4,446 periods), after the harness's estimated costs and before UK tax. The real yield is read as known at each bar.

## The result

| | Strategy, net | BTC-USD bought and held | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +7.1% | +51.1% | +46.2% |
| Sharpe ratio | +0.34 | +0.93 | +0.90 |
| Maximum drawdown | −79.4% | −83.4% | −88.6% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.88, under the level of 0.95. StepM does not reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.13% a period. The gate holds the coins 43% of the time. The harness's estimated costs take 71% of the Sharpe ratio before costs, over Carver's limit of a third.

**The thesis did not hold.** Its sign is wrong. Over the test, BTC-USD's mean daily return, at an annual rate, was +48% in the months that the gate held the coins (after the real yield fell) and +75% in the months that it held bills (after the real yield rose). That is the sign that Karau finds for a Fed tightening. The gate was right in the two crypto bear markets. It held bills for 74% of 2022, and lost 9% when BTC lost 64%. It held bills for 65% of 2018, and gained 25% when BTC lost 74%. But it also held bills for 58% of 2017 and 75% of 2023, and missed most of those years' gains. The gate avoided volatility, not low returns. So the two bear markets are two episodes, not a rule, as the refutation clause said.

Costs decide much of the verdict. The harness's estimated costs take 71% of the Sharpe ratio before costs. So before costs the Sharpe ratio is roughly 1.2, above BTC-USD's 0.93, because the gate skips 2018 and 2022. The harness estimates spreads from each bar's range (#1175), and on crypto that estimate is large. Each switch of the gate pays the spread on the whole book, and the gate switches about every second month. With quoted spreads the verdict could change. The sign of the mean return would not: the gate holds the coins on the days when they earn less.

The spec has no `source`, so there is no `after the source` check. Karau's sample ends in June 2021, and the sign held after it too: the gate lost against BTC-USD in 2023 and 2024.

## What it had to do without

- Two coins, both survivors, from Yahoo's daily bars. The coins trade on unregulated venues.
- Spreads estimated from each bar's range (#1175), not quoted spreads. They take 71% of the Sharpe ratio before costs, so they are a large part of the rejection.
- One window of 21 values, fixed before the test. A sweep of windows would add trials and is not worth it for a gate whose sign is wrong.

## Datasets that would make it better

Quoted bid-ask spreads for BTC and ETH (`coinbase-crypto-orderbook`, under `wanted`), at high impact, because the estimated costs decide much of this verdict.

## Literature issues opened

- #1735: Karau (2021), *Monetary policy and Bitcoin*.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-08-02, not 2014-10-02. The Sharpe ratio went from +0.34 to +0.50. The verdict changed from rejected to candidate: the deflated Sharpe ratio went from 0.883 to 0.952, against the level of 0.95.

**2026-12-03 (draw-1203195649):** `crypto-real-yield-shock` is a second trial in this family. Over two trials the deflated Sharpe ratio falls from 0.952 to 0.848, under the level of 0.95, so the verdict changed from candidate to rejected. The Sharpe ratio stays +0.50.
