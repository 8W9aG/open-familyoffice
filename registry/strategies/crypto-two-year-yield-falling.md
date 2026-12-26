# BTC and ETH in quarters after the two-year Treasury yield falls

Draw `draw-1226063240`: an explore draw (`strategies`, `crypto`, `quarterly`). I wrote this thesis before any test.

## In brief

- **Claim:** Bitcoin and ether earn higher risk-adjusted returns in quarters after the two-year Treasury yield falls, beating buy-and-hold after costs.
- **Rule:** At each quarter start, hold BTC-USD and ETH-USD equally when FRED's two-year Treasury yield fell over 63 daily values, else bills.
- **Result:** Sharpe +1.08 against +1.14 for BTC-USD and ETH-USD reset quarterly from 2015 to 2026, with a drawdown of 64.5% against 88.0%; candidate.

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

## The result

The test ran `scripts/backtest.py crypto-two-year-yield-falling` on Coinbase Exchange daily bars and FRED's `DGS2` as known at each bar, from 2015-10-02 to 2026-12-25 (4,103 periods, 45 calendar quarters). `ETH-USD` lists in 2016, so `BTC-USD` trades alone before then. Idle cash earns three-month Treasury bills (`DTB3`), and fills pay Coinbase fees and estimated spreads. Returns are before UK tax.

| Metric | Strategy, net | Both coins, reset quarterly | 1/N, reset daily |
| --- | --- | --- | --- |
| A year | +43.0% | +72.7% | +59.6% |
| Volatility | 44.7% | 74.3% | |
| Sharpe ratio | +1.08 | +1.14 | +1.04 |
| Sortino ratio | +1.59 | +1.69 | |
| Max drawdown | −64.5% | −88.0% | −88.7% |

**Verdict label: candidate, with mixed evidence against the thesis.** The deflated Sharpe ratio passes (1.000 against 0.95 over 1 trial), and StepM rejects zero alpha at the 10% family-wise error rate. Quarterly switching keeps trading costs low. Costs take only 4% of gross Sharpe ratio, well below Carver's one-third cap and `crypto-real-yield-falling`'s 71%. Maximum drawdown drops by 23.5 percentage points, from 88.0% to 64.5%, though it still exceeds the harness's 50% cap.

However, the primary refutation triggered against the quarterly-reset benchmark. Net Sharpe (+1.08) beat daily-reset 1/N (+1.04) but trailed quarterly-reset buy-and-hold (+1.14). After costs and UK tax, monthly Sharpe over bills trailed the benchmark by 0.0318 (one-sided p = 0.6522 over 135 months), with mean excess of −0.001016 per period.

**Timing test and exposure.** The rule held the coins in 40.1% of periods (1,645 days, 18 of 45 quarters). Against random spells of the same total length, the gate sits at the 72.3rd percentile (p = 0.278), which does not clear the 5% pool threshold. In-market return averaged +0.298% per day over bills (in-market PSR 1.000).

**Quarterly split and the pre-2020 regime shift.** Compounding the benchmark's daily returns by calendar quarter reveals a sharp split around 2020 that mirrors Karau (2023):

| Period and state | Quarters | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| Full sample, held (`DGS2` fell) | 18 | +33.7% | +32.7% | 12 |
| Full sample, bills (`DGS2` rose) | 27 | +27.5% | −3.3% | 13 |
| 2015Q4–2019Q4, held | 6 | +20.4% | +3.7% | 3 |
| 2015Q4–2019Q4, bills | 11 | +67.3% | +10.3% | 7 |
| 2020Q1–2026Q4, held | 12 | +40.3% | +37.2% | 9 |
| 2020Q1–2026Q4, bills | 16 | +0.1% | −10.2% | 6 |

- **Pre-2020 drag.** The gate sat in bills through all four quarters of 2017 (+263%, +284%, +38%, +181%) while the Federal Reserve raised rates. It then avoided all four quarters of the 2018 bear market (−49%, +4%, −23%, −44%).
- **Post-2020 alignment.** From 2020 onward, held quarters averaged +40.3% (median +37.2%, 9 of 12 up) against +0.1% (median −10.2%, 6 of 16 up) in bill quarters. The gate held crypto through 2020Q2–2021Q1 (+56%, +39%, +136%, +132%), 2024Q1 (+64%), 2024Q4 (+38%), and 2025Q2–2025Q3 (+32%, +37%). It stayed in bills through all four quarters of 2022 (−6%, −62%, +10%, −13%), plus 2025Q1 (−29%), 2026Q2 (−20%), and 2026Q4 (−41%).

This split is descriptive, not a tested rule. Fitting a start date after seeing the backtest would add hindsight, so only future quarters can tell whether the post-2020 monetary-policy link persists.

## What it had to do without

- **Sample length.** Forty-five quarterly decisions leave wide uncertainty around the timing p-value (0.278) and the small Sharpe gap against buy-and-hold (−0.0318 monthly).
- **No fixed-income crypto proxy.** When the gate closes, capital sits in three-month bills (`DTB3`) rather than short-duration Treasuries, because the registry holds no two-year Treasury ETF.

This spec lists no dataset in `wanted`. Trading costs take only 4% of gross Sharpe ratio, so historical Coinbase orderbook spreads would not change the verdict.

## Literature issues

Open issues already cover all three cited sources. Issue #1735 covers Karau (2021, *Journal of International Money and Finance* 2023), #1739 covers Jensen, Mercer and Johnson (1996), and #3773 covers Hanson and Stein (2015). This write-up opens no new literature issue.
