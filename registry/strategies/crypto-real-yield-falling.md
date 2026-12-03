# BTC and ETH in months after the real yield falls

Draw `draw-1203164819`: an explore draw (`strategies`, `crypto`, `monthly`). This thesis is committed before any test.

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
