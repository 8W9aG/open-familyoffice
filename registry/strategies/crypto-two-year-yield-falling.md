# BTC and ETH in quarters after the two-year Treasury yield falls

Draw `draw-1226063240`: an explore draw (`strategies`, `crypto`, `quarterly`). I wrote this thesis before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the two-year US Treasury yield (`fred` `DGS2`) fell over the last 63 daily values. Hold three-month Treasury bills otherwise. The claim is that bitcoin and ether earn higher risk-adjusted returns in quarters after near-term rate expectations fall than in quarters after they rise. The improvement must beat `1/N` buy-and-hold of the two coins after Coinbase fees, spreads and UK tax.

No unit in the registry gates crypto on `DGS2`. `crypto-dollar-falling` gates the same two coins at the quarterly horizon on the broad dollar (`DTWEXBGS`), and `crypto-breakeven-rising` gates them on 10-year breakeven inflation (`T10YIE`). `crypto-real-yield-falling` gates them monthly on the 10-year TIPS yield (`DFII10`) and failed with a `rejected` verdict, as costs took 71% of its gross Sharpe ratio.

## The mechanism

The two-year Treasury yield tracks the expected path of the Federal Reserve's policy rate over the next eight quarters. Unlike `FEDFUNDS`, it moves ahead of policy rate changes when forward guidance or macroeconomic news shifts expectations. Unlike `DFII10`, it focuses on near-term monetary policy rather than 10-year real growth and term premia.

- **Monetary easing and liquidity.** When `DGS2` falls over a quarter, markets price easier monetary policy and lower safe short-term yields. That lowers the opportunity cost of holding non-yielding speculative assets and supports risk appetite for bitcoin and ether.
- **Avoiding tightening drawdowns.** When `DGS2` rises over a quarter, policy expectations are tightening. Moving to three-month bills avoids holding high-beta coins through sustained rate-hiking cycles such as 2018 and 2022.
- **Who loses.** Buy-and-hold crypto investors absorb full bear-market drawdowns during tightening cycles. Slow institutional and retail allocators rebalance only after policy shifts are well underway, which allows a quarterly signal to capture persistent multi-quarter rate cycles.
- **Why quarterly.** Acting once a quarter keeps turnover low on Coinbase Exchange, where taker fees and range-estimated spreads heavily penalise monthly or higher-frequency switching.

The counter-hypothesis is that crypto responds only contemporaneously to rate moves. Pre-2020 emerging-market demand might also offset US tightening, as Karau reports for early bitcoin history. In either case, lagging quarterly `DGS2` changes will not predict next-quarter coin returns.

## The sources

- **Karau (2023)**, "Monetary Policy and Bitcoin", *Journal of International Money and Finance*, Vol. 137, 102880 (originally Deutsche Bundesbank Discussion Paper No 41/2021, sample June 2013 to June 2021, issue #1735). Karau studies high-frequency monetary shocks and a weekly proxy VAR. He finds that Bitcoin began responding negatively to US monetary tightening like a risk-sensitive asset starting in late 2020. Before 2020, US tightening raised Bitcoin prices via emerging-market demand. The paper tests no trading rule and reports a sign change across its sample.
- **Jensen, Mercer and Johnson (1996)**, "Business Conditions, Monetary Policy, and Expected Security Returns", *Journal of Financial Economics* 40(2), 213–237 (issue #1739). They show that risky asset returns are higher during expansive monetary-policy regimes than during restrictive regimes. Their study covers US equities and bonds, not crypto.
- **Hanson and Stein (2015)**, "Monetary Policy and Long-Term Real Rates", *Journal of Financial Economics* 115(3), 429–448 (issue #3773). They establish changes in the two-year nominal Treasury yield as the standard market-based measure of monetary policy news and forward guidance.

None of these papers tests a quarterly `DGS2` timing rule on crypto. Therefore, the spec sets no `source` and the backtest has no split at a source's date.

## What the dependency graph says

The 2020-01-01 build (`registry/graphs/suggested-edges.json`) suggests no edge that targets `BTC-USD`, `ETH-USD`, or any other coin. Section 4 of `docs/tickers/DGS2.md` notes that the 2020-01-01 build suggests eight negative daily Granger edges out of `DGS2`. They point to US utilities, defensive stocks, `AIG` and WTI crude, and none point to crypto. It also notes that the latest build (`registry/graphs/all.json`, as of 2026-12-15) has `yahoo-finance/BTC-USD`, `yahoo-finance/ETH-USD` and `fred/DGS2` among its members, with no usable edge on `DGS2`. No ticker report in `docs/tickers/` covers `BTC-USD` or `ETH-USD`. Therefore, this thesis uses no graph edge, and the spec sets no `edges`.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, priced on Coinbase Exchange (`coinbase-exchange`).
- **Dataset:** `fred` / `DGS2`, read at each bar as its last value known then (ALFRED point-in-time vintages).
- **Horizon:** `quarterly`.
- **Parameters:** `window: 63` (one quarter of business days) and `zero: 0`.
- **Score:** `price`.
- **Gate (`when`):** `difference(series(fred.DGS2), lag(series(fred.DGS2), window)) < $zero`. Using the difference rather than the percentage return handles near-zero yields cleanly (for example, `DGS2` touched 0.09% in February 2021).
- **Sizing:** `weights: equal`, `side: long`. Idle cash earns three-month Treasury bills (`DTB3`).
- **Benchmark:** `1/N` buy-and-hold of the two coins (the default).
- This test checks only one window (63 daily values) and one threshold (0).

## The result expected, and what refutes it

- **Expected:** The gate stays open in roughly 40% to 55% of quarters and closes during major tightening cycles, especially 2018 and 2022. Net Sharpe ratio beats `1/N` buy-and-hold of `BTC-USD` and `ETH-USD`, and maximum drawdown is materially smaller than buy-and-hold's. Quarterly turnover keeps transaction costs under a third of gross Sharpe ratio.
- **Refuted:** A net Sharpe ratio at or below `1/N` buy-and-hold, a verdict of `rejected`, or mean quarterly returns in held quarters no higher than in bill quarters. Because the history spans about 45 quarters, a small sample is a known limit from the start.
