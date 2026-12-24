# High-yield bonds while financial commercial paper is expanding

Draw `draw-1221115905`: an explore draw for a weekly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** Expanding US financial commercial paper signals healthy dealer funding and predicts higher risk-adjusted returns on high-yield corporate bonds.
- **Rule:** Each week, hold `VWEHX` while FRED's `FINCP` is above its level 52 weeks earlier, and three-month Treasury bills otherwise.
- **Result:** Sharpe -0.11 against `VWEHX`'s +0.42 from 2002 to 2026, with a drawdown of 25% against 31%; rejected.

## The claim

US wholesale funding growth forecasts risk-adjusted returns on high-yield corporate bonds. When US financial commercial paper outstanding (`FINCP`) is above its level 52 weeks earlier, hold `VWEHX` (Vanguard High-Yield Corporate Fund, Investor Shares). When it is at or below that level, hold three-month Treasury bills instead. Rebalance weekly. Over the full sample, the rule should earn a higher net Sharpe ratio and a smaller maximum drawdown than `VWEHX` bought and held, and positive mean excess return after 2014-12-31.

No strategy in the registry reads `FINCP` to time corporate bonds. `fx-dollar-funding` uses `FINCP` quarterly against foreign currencies, and its sample starts in 2004. Pairing `FINCP` with `VWEHX` tests intermediary funding liquidity directly in high-yield credit back to 2002, matching the series' weekly release cadence.

## The mechanism

High-yield corporate bonds trade mostly over the counter through broker-dealers and banks. Those intermediaries finance their bond inventories with short-term wholesale debt, including financial commercial paper. When wholesale funding expands, dealers have balance-sheet capacity to absorb corporate bond supply and keep credit markets liquid.

When financial commercial paper contracts year over year, intermediaries are shedding short-term liabilities and tightening funding liquidity. Dealers widen bid-ask spreads, cut corporate credit inventory, and avoid absorbing forced sales. High-yield credit losses cluster during those contractions, such as 2001 to 2002 and 2007 to 2009. Stepping into Treasury bills while wholesale funding shrinks should avoid the worst credit drawdowns.

Those who lose are leveraged credit funds that must sell high-yield bonds into thinning dealer balance sheets during funding contractions, and buy-and-hold credit investors who bear full drawdowns while intermediary funding shrinks.

## The sources

- Adrian, Etula and Shin (2015), "Risk Appetite and Exchange Rates", Federal Reserve Bank of New York Staff Report 361 (revised December 2015, #2245). The paper introduces US financial commercial paper outstanding (`FINCP`) as a direct weekly indicator of financial intermediary funding liquidity and finds no structural break in commercial paper after 2007. **Sample end: 2014-12-31. Published: 2015.** The backtest splits at `2014-12-31`, leaving 2015 to 2026 out of sample.
- Adrian, Etula and Muir (2014), "Financial Intermediaries and the Cross-Section of Asset Returns", *Journal of Finance* 69(6), pp. 2557–2596 (#1897). The paper shows that broker-dealer balance-sheet funding conditions price risky assets, including corporate bonds, over 1968Q1 to 2009Q4.
- He, Kelly and Manela (2017), "Intermediary Asset Pricing: New Evidence from Many Asset Classes", *Journal of Financial Economics* 126(1), pp. 1–35 (literature issue to be opened). The paper tests intermediary balance-sheet shocks across asset classes, including US government and corporate bonds over 1975Q1 to 2011Q4.

## What the dependency graph says

`VWEHX` has no quarterly ticker report in `docs/tickers/` yet. In `registry/graphs/suggested-edges.json` (the `all-2020-01-01` build), the suggested incoming edges to `yahoo-finance/VWEHX` are `yahoo-finance/SPY` (lag 2, sign +1, daily), `yahoo-finance/IVV` (lag 2, sign +1, daily), and `fred/CPIAUCSL` (lag 3, sign -1, monthly). The graph lists no edge from `fred/FINCP` to `yahoo-finance/VWEHX`. This thesis uses none of the dependency graph's edges and tests an independent intermediary-funding hypothesis.

## The exact rule

- **Ticker:** `VWEHX` (Vanguard High-Yield Corporate Fund, Investor Shares), scored on total-return price (`price(dividends: reinvested)`).
- **Horizon:** `weekly`, on daily bars.
- **Signal:** FRED's `FINCP` (US financial commercial paper outstanding, weekly, seasonally adjusted), read as known at each bar. Hold `VWEHX` when `difference(series(fred.FINCP), lag(series(fred.FINCP), lookback)) > $zero`, with `lookback = 52` weekly observations (one year) and `zero = 0`. Otherwise hold three-month Treasury bills.
- **Sizing:** `weights: equal`, `side: long` (either 100% `VWEHX` or 100% bills).
- **Benchmark:** `VWEHX` bought and held.
- **Source split:** `sample_end: 2014-12-31`, `published: 2015`.

A 52-week difference removes annual seasonality and adapts within one year after a permanent level shift in commercial paper volume, such as the structural decline after 2008. No other lookback window or smoothing rule will be tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `VWEHX` bought and held over 2002 to 2026 (roughly 0.5 to 0.8), with a materially smaller maximum drawdown because the gate should sit in bills during the 2008 to 2009 commercial paper contraction and parts of 2002. Because `FINCP` moves slowly, the rule will spend long stretches in or out of the market and may miss sharp V-shaped recoveries such as mid-2009 and mid-2020.

Refuted if the net Sharpe ratio is not above `VWEHX` bought and held, if the maximum drawdown is not smaller than `VWEHX`'s, if the deflated Sharpe ratio or excess-return check fails, or if mean excess return over `VWEHX` after `2014-12-31` is not above zero.

## The result

The harness says **rejected**. It ran from `2002-01-08` to `2026-12-18` (6,278 daily periods), after costs and before UK tax, with a mean gross exposure of 51.4% (3,229 in-market periods). This was the only run of the rule, with no other lookback or series tried.

| | Strategy, net | `VWEHX` buy and hold |
| --- | --- | --- |
| Total return | +35.4% | +213.9% |
| Return a year | +1.2% | +4.7% |
| Volatility | 3.3% | 4.8% |
| Sharpe ratio | -0.11 | +0.42 |
| Sortino ratio | -0.14 | +0.59 |
| Max drawdown | -25.1% | -31.4% |

- **Refutation:** The thesis failed on three of its four conditions. Maximum drawdown was smaller (-25.1% against -31.4%), but net Sharpe ratio was -0.11 against +0.42, the deflated Sharpe ratio and excess checks failed, and after-source excess return was negative.
- **Deflated Sharpe ratio:** 0.294 over 1 trial against the 0.95 level: failed.
- **StepM:** Does not reject zero alpha at a 10% family-wise error rate: failed.
- **Excess after costs and tax:** Monthly Sharpe ratio over bills beat `VWEHX` by -0.1692 (`p = 0.9983` one-sided over 300 months), with mean excess -0.000125 per period: failed.
- **Maximum drawdown and position:** Passed (25.1% drawdown against the 50% cap, 51.4% mean gross exposure).
- **Look-ahead oracle:** Caught: passed.
- **Pool candidate:** Failed (`null p = 0.998`, in-market return -0.002% per period, in-market PSR 0.366).
- **After the source (`2014-12-31`):** Over 3,009 post-sample periods (2015 to 2026), the strategy earned a Sharpe ratio of +0.44 against `VWEHX`'s +0.55, with mean excess -0.005% per period. Before `2014-12-31` (3,269 periods), its Sharpe ratio was +0.08 against `VWEHX`'s +0.77, with mean excess -0.021% per period.

The timing sign was inverted. At the same 51.4% exposure, the strategy sat at the 0.2nd percentile of random timing (`p = 0.998`). High-yield credit earned its strong returns while `FINCP` was still contracting (during early credit recoveries when spreads were wide), and lost money when `FINCP` was expanding late in the cycle. That pattern matches a countercyclical intermediary risk premium, where expected credit returns are highest when wholesale funding is scarce, not flush.

## Limits and wanted datasets

- **Pre-2010 `FINCP` vintages:** ALFRED's first vintage of `FINCP` is in January 2010, so earlier values reflect revised series rather than first releases.
- **Aggregate funding proxy:** `FINCP` covers all financial commercial paper, not corporate-bond dealer inventories specifically.
- **Wanted datasets** (recorded in `vwehx-commercial-paper-funding.yaml`): pre-2010 first-published `FINCP` vintages from the Federal Reserve Board, and weekly New York Fed primary-dealer corporate bond inventory and repo statistics.

## Literature issues

- Opened #3793 for He, Kelly and Manela (2017), "Intermediary Asset Pricing: New Evidence from Many Asset Classes".
- Adrian, Etula and Shin (2015) is already tracked in #2245, and Adrian, Etula and Muir (2014) is already tracked in #1897.
