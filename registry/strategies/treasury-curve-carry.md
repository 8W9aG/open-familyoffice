# Monthly US Treasury duration timing on yield-curve carry

Draw `draw-1202113702`: an explore draw for a monthly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** A positive yield-curve slope pays for holding duration, so hold duration only then.
- **Rule:** At the start of each month, hold IEF and TLT in equal shares while the 10-year yield is above the 3-month bill rate, else bills.
- **Result:** Sharpe +0.24 against buy and hold's +0.16 from 2002 to 2026, with a drawdown of 34% against 39%, under decision rule version 6 (#1562); rejected.

## The claim

At the start of each month, compare the 10-year constant-maturity US Treasury yield (`fred.DGS10`) against the three-month US Treasury bill yield (`fred.DTB3`). Hold intermediate and long US Treasury ETFs (`IEF` and `TLT`) in equal 50/50 shares whenever the yield curve is positively sloped (`DGS10 > DTB3`, positive duration carry), and step into three-month Treasury bills (`DTB3`) whenever the yield curve is flat or inverted (`DGS10 <= DTB3`, negative duration carry).

The claim is that this zero-parameter economic carry gate harvests the US Treasury term premium during upward-sloping curves while avoiding negative-carry rate-hike inversions, beating unconditional 1/N buy-and-hold of `IEF` and `TLT` after costs and UK tax with lower volatility, smaller drawdowns, and minimal turnover.

## The mechanism

Under the expectations hypothesis of the term structure, a steeper yield curve should be offset by rising future yields so long and short bonds earn equal expected returns. Fama and Bliss (1987) and Campbell and Shiller (1991) famously refuted that prediction across decades of US Treasury data: when long-term yields exceed short-term rates, long-term bonds reliably earn higher subsequent excess returns—both from higher coupon carry and from roll-down along an upward-sloping curve—whereas flat or inverted yield curves forecast weak or negative excess returns on duration. Koijen, Moskowitz, Pedersen and Vrugt (2018, `docs/literature/carry.md`) generalise this mechanism as **bond carry**, reporting a 0.52 Sharpe ratio on 10-year government bond carry across 1983–2012.

Unlike `bond-risk-premia` (which fits a rolling five-year Cochrane–Piazzesi four-yield regression to `TLT`), this rule uses **zero estimated coefficients and zero free parameters**: the economic threshold is literally `DGS10 - DTB3 > 0`. Because the 10Y–3M spread crosses zero only a handful of times per decade, turnover and transaction costs should remain negligible (well within Carver's one-third speed limit).

There is a clear economic counter-hypothesis: yield-curve inversions (`2006–2007`, `2019`) frequently precede recessions in which the Federal Reserve cuts rates aggressively, triggering flight-to-safety rallies in `IEF` and `TLT` before the curve un-inverts. Conversely, during an inflationary tightening cycle (`2022–2024`), stepping into ~5% `DTB3` bills while the curve is deeply inverted shields capital from heavy duration losses. Testing 2002–2026 directly pits the negative-carry protection mechanism against missed recession-rally risk.

## The sources

- Campbell, J. Y. and Shiller, R. J. (1991). Yield spreads and interest rate movements: A bird's eye view. *The Review of Economic Studies* 58(3), 495–514. <https://doi.org/10.2307/2298008>. Only its citation and headline finding (yield spreads positively predict excess bond returns, contradicting the expectations hypothesis) were read here; a literature issue will be opened for a full review.
- Fama, E. F. and Bliss, R. R. (1987). The information in long-maturity forward rates. *American Economic Review* 77(4), 680–692. <https://www.jstor.org/stable/1811559>. Only its citation and headline finding (forward-spot spreads forecast excess Treasury bond returns) were read here; a literature issue will be opened for a full review.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry (`docs/literature/carry.md`, already reviewed), defining bond carry as the yield spread over the short rate plus roll-down.
- Cochrane, J. H. and Piazzesi, M. (2005). Bond risk premia (`docs/literature/bond-risk-premia.md`, already reviewed), providing context on yield-curve return predictability.
- Zero fitted parameters: the economic break-even carry threshold `DGS10 > DTB3` is fixed before testing.

## The exact rule

- Tickers: `IEF` (iShares 7–10 Year Treasury Bond ETF, Nasdaq, regulated) and `TLT` (iShares 20+ Year Treasury Bond ETF, Nasdaq, regulated, quoted spread 1 bp since 2001-04-09), Yahoo Finance daily bars from 2002-07-30.
- Datasets: `fred.DGS10` (10-year Treasury constant-maturity yield) and `fred.DTB3` (3-month Treasury bill secondary-market rate), both point-in-time via FRED/ALFRED.
- Horizon: `monthly` (rebalanced at the start of each month).
- Signal (`score`): `price`.
- Condition (`when`): `series(fred.DGS10) > series(fred.DTB3)` (hold duration only while 10-year Treasury yields strictly exceed 3-month Treasury bills).
- Sizing: `weights: equal`, `side: long` (50% `IEF` and 50% `TLT` when the curve is positively sloped; 100% three-month Treasury bills `DTB3` when flat or inverted).
- Benchmark: the default, 1/N buy-and-hold of `IEF` and `TLT`.

## The result expected, and what refutes it

Expected: ultra-low turnover and transaction costs (well under Carver's one-third limit), lower volatility and smaller maximum drawdown than unconditional 1/N buy-and-hold of `IEF` and `TLT`, and positive gross excess return during positive-slope months (`DGS10 > DTB3`) relative to inverted months (`DGS10 <= DTB3`). Whether net excess over 1/N buy-and-hold clears zero and DSR ≥ 0.95 depends on whether avoiding the 2022–2024 inversion losses outweighs any missed pre-recession rallies in 2006–2007 and 2019 (plus UK CGT on exit).

Refuted as a tradable strategy if mean excess return over 1/N buy-and-hold of `IEF` and `TLT` after costs and UK tax is at or below zero, if `DSR` fails 0.95, or if costs exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical bond-carry signal if `IEF`/`TLT` gross excess returns over `DTB3` during positively sloped months (`DGS10 > DTB3`) fail to exceed those during inverted months (`DGS10 <= DTB3`).

## The result

The test: `scripts/backtest.py treasury-curve-carry`, on Yahoo Finance daily bars for `IEF` and `TLT` and point-in-time FRED/ALFRED `DGS10` and `DTB3` from 2002-07-31 to 2026-12-01 (6,124 periods, 24.3 years). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-stock commissions plus half the spread (1 bp quoted on `TLT`, range-estimated on `IEF`), and the benchmark is 1/N buy-and-hold of `IEF` and `TLT`. The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not paper trade.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/treasury-curve-carry.json`) has a DSR of 0.884, against 0.984 before. The failed gating checks are: deflated Sharpe ratio. The text below is from the run before the change.

**Verdict label: paper trade.** Every gating check—and nearly every diagnostic warning—passed: look-ahead oracle, deflated Sharpe ratio (**DSR 0.984** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **excess after costs and tax** (**+0.000020 a period** over 1/N `IEF`/`TLT`), position (86.30% mean gross exposure / time in market), risk-free rate (`DTB3`), **UK tax**, regulated venues (`Nasdaq`), crisis windows (#557), **trading speed** (costs took only **2%** of gross Sharpe, 2.1% of starting capital over 24.3 years), **market competitor `AGG`** (**+0.000056 a period**), benchmark tickers, and data quality on both `IEF` and `TLT`. Non-gating warnings: survivorship (#231), tail exponent (3.43 ± 0.20), and 25 bad ticks >4σ.

| Metric | Strategy, net of costs, before UK tax | 1/N buy and hold (`IEF`/`TLT`) | Market competitor (`AGG`, 2003–2026 gross TR) |
| --- | --- | --- | --- |
| Total | +139.4% | +101.7% | +96.1% |
| A year | +3.7% | +2.9% | +3.0% |
| Volatility | 9.3% | 10.6% | 5.2% |
| Sharpe ratio | +0.43 | +0.33 | +0.59 |
| Max drawdown | −34.4% | −39.1% | −18.4% |

- **Costs and turnover:** Because the yield curve inverted only 7 times over 24.3 years, turnover was just 0.2% per rebalance and cumulative costs totaled only **2.1% of starting capital** (2% of gross Sharpe).

### Gross signal, inversion-spell, and subperiod decomposition

Separating the 292 monthly decisions by curve slope (`DGS10 > DTB3` vs `DGS10 <= DTB3`) confirms the bond-carry mechanism while honestly exposing its main trade-off—missing pre-recession flight-to-safety rallies in exchange for avoiding prolonged inflationary rate-hike inversions:

| Regime (`2002–2026`, gross total return) | Months (%) | 50/50 `IEF`+`TLT` mean (compounded) | `DTB3` bills mean (compounded) | Bond excess over bills (`t`) |
| --- | --- | --- | --- | --- |
| Positive slope (`DGS10 > DTB3`, held) | 248 (84.9%) | +0.33%/mo (+103.8%) | +0.10%/mo (+29.5%) | +0.22%/mo (+1.25) |
| Inverted/flat (`DGS10 <= DTB3`, bills) | 44 (15.1%) | +0.36%/mo (+14.4%) | +0.36%/mo (+17.0%) | +0.00%/mo (+0.00) |

- **All seven contiguous inverted-curve spells (gross total return):**

| Spell | Months | `DTB3` bills | 50/50 `IEF`+`TLT` (`IEF` / `TLT`) | Net gain from stepping into bills |
| --- | --- | --- | --- | --- |
| `2006-09` to `2007-05` | 9 | +3.59% | +1.99% (+2.48% / +1.48%) | +1.60% |
| `2007-08` | 1 | +0.38% | +2.03% (+2.26% / +1.79%) | −1.65% |
| `2019-06` to `2019-10` | 5 | +0.82% | +6.21% (+4.20% / +8.16%) | −5.38% |
| `2020-02` to `2020-03` | 2 | +0.14% | +10.26% (+6.79% / +13.43%) | −10.12% |
| `2022-12` to `2024-12` | 25 | +10.63% | −3.15% (+1.45% / −7.98%) | +13.78% |
| `2025-05` | 1 | +0.35% | −2.23% (−1.24% / −3.21%) | +2.57% |
| `2025-07` | 1 | +0.36% | −0.86% (−0.59% / −1.14%) | +1.23% |

- **Honest concentration caveat:** Four of the seven inversions benefited from stepping into bills, while three missed sharp flight-to-safety duration rallies—most notably `2019-06` to `2019-10` (−5.38%) and the `2020-02` to `2020-03` Covid crash (−10.12%, when `TLT` surged +13.43%). The single biggest win was the 25-month `2022-12` to `2024-12` inflationary inversion (+13.78% saved), where 5% bills decisively beat falling long Treasuries.
- **Net subperiods vs 1/N `IEF`+`TLT`:** The strategy beat buy-and-hold in all three eras:
  - **2002–2009 (7.4 yrs):** +47.6% (+5.39%/yr, Sharpe +0.59, max DD −19.0%) vs 1/N +45.4% (+5.17%/yr, Sharpe +0.56, max DD −19.5%).
  - **2010–2019 (10.0 yrs):** +72.8% (+5.63%/yr, Sharpe +0.62, max DD −14.8%) vs 1/N +70.9% (+5.51%/yr, Sharpe +0.59, max DD −15.2%).
  - **2020–2026 (6.9 yrs):** −6.2% (−0.92%/yr, Sharpe −0.07, max DD −34.4%) vs 1/N −18.8% (−2.97%/yr, Sharpe −0.19, max DD −39.1%).

### What it did without, and what follows

- **Pre-2002 Treasury curve history (`wanted: fed-gsw-treasury-curve`):** `IEF` and `TLT` start in July 2002, yielding only 7 inversion spells (44 inverted months) dominated by the 2022–2024 tightening cycle. Recorded `fed-gsw-treasury-curve` (Gurkaynak–Sack–Wright daily zero-coupon Treasury curves back to 1961) under `wanted` in `registry/strategies/treasury-curve-carry.yaml` (#1039) so future tests can cover the 1970s stagflation and 1980–1982 Volcker inversions.
- **Quoted spread for `IEF`:** `IEF` still lacks a quoted spread entry in `registry/tickers/IEF.yaml`, though with only 7 round trips over 24 years total cost drag was just 2.1% of capital.
- **Literature issues opened:** #1332 (Campbell & Shiller 1991) and #1333 (Fama & Bliss 1987). Koijen, Moskowitz, Pedersen & Vrugt (2018) and Cochrane & Piazzesi (2005) are already reviewed in `docs/literature/`.
- **Next hypothesis (not tested here):** Because the 2022–2024 duration drawdown began in early 2022 *before* the 10Y–3M curve inverted in late 2022, a future revision in `family: treasury-curve-carry` could test combining positive yield-curve carry (`DGS10 > DTB3`) with a 12-month total-return trend filter (`return(price(dividends: reinvested), 252) > 0`), or testing `IEF` alone (lower max drawdown than `TLT`).
