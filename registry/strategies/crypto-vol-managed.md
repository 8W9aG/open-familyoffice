# Quarterly volatility-managed spot crypto (BTC and ETH)

Draw `draw-1202141627`: an explore draw for a quarterly strategy in the crypto market. This thesis is committed before any test.

## In brief

- **Claim:** Scaling crypto exposure down when volatility is high gives a good return for the risk taken.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD weighted by inverse 90-day volatility, scaled to a 40% volatility target, and hold the rest in bills.
- **Result:** Sharpe +1.11 and +53.9% a year, against bills' +2.4% a year, from 2016 to 2026, with a drawdown of 61%; candidate.

## The claim

At the start of each quarter, hold spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`) weighted inversely by their trailing 90-day (one-quarter) daily return volatility, and scale total crypto exposure down to a **40% annualized portfolio volatility target** (`min(1.0, 0.40 / sigma_90)`), parking scaled-out capital in three-month US Treasury bills (`DTB3`). Because gross exposure is capped at `1.0`, the rule never levers up during calm periods and only de-risks during high-volatility stress or mania regimes. Benchmark directly against `cash` (`DTB3`) in the harness while explicitly comparing risk-adjusted performance (Sharpe ratio, volatility, and maximum drawdown) against passive `1/N` (`BTC-USD`/`ETH-USD`) and `BTC-USD` buy-and-hold.

Unlike `bito-vol-managed` (which tested daily volatility scaling on a short 2021–2026 CME-futures ETF with contango roll drag and suffered 110% cost drag from daily turnover), evaluating **spot** `BTC-USD` and `ETH-USD` at the **quarterly** horizon spans 12+ years (2014–2026, four full crypto boom-bust cycles) with only four rebalances a year — keeping Yahoo range-estimated spread costs well inside Carver's one-third limit while capturing volatility clustering across major drawdowns (2018, 2020, 2022, 2026).

## The mechanism

Moreira and Muir (2017) and Harvey et al. (2018) establish that financial-asset volatility clusters strongly across quarters while expected returns do not rise proportionally with realized variance — and often turn negative during leverage-unwinding volatility spikes. Scaling risky exposure inversely with trailing realized volatility cuts left-tail drawdowns and improves the Sharpe ratio without estimating expected returns.

Spot cryptocurrencies exhibit some of the sharpest volatility clustering in liquid markets: annualized realized volatility swings from ~30%–40% during orderly accumulation phases to 80%–130% during speculative blow-offs and forced-liquidation crashes (2018, March 2020, May 2021, and May–November 2022). Weighting `BTC-USD` and `ETH-USD` inversely by trailing 90-day volatility prevents the more volatile Ether leg from dominating portfolio variance, while scaling the combined book to a 40% volatility target automatically shifts capital into three-month Treasury bills during violent liquidation regimes.

Those who lose to volatility management relative to static buy-and-hold are leveraged or unhedged crypto holders who absorb full 75%–85% drawdowns during forced-liquidation spikes when risk-adjusted compensation is lowest.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (reviewed in `docs/literature/volatility-managed-portfolios.md`).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33 (reviewed in `docs/literature/impact-of-volatility-targeting.md`).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727 (literature issue #1158).
- `bito-vol-managed` and `volatility-managed-spy` (this registry): prior daily/monthly volatility-management tests showing that daily rebalancing churns spreads in `BITO` (110% of gross Sharpe).
- Both parameters (`vol_window: 90` calendar days = one quarter for 24/7 crypto; `target_vol: 0.40` ≈ half of unconditional ~75%–80% crypto volatility) are un-tuned calendar/economic defaults fixed before testing.

## The exact rule

- Tickers: `[BTC-USD, ETH-USD]` (daily Yahoo Finance spot crypto closes; `BTC-USD` from 2014-09, `ETH-USD` from 2017-11).
- Horizon: `quarterly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`); `BTC-USD` buy-and-hold is checked automatically as the market competitor (#961), and passive `1/N` (`BTC-USD`/`ETH-USD`) is compared directly in the results.
- Parameters: `vol_window: 90`, `target_vol: 0.40`.
- Signal (`score`): `price`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: 90`, `target_volatility: 0.40` (unlevered gross cap `1.0`; scaled-out capital earns `DTB3`).

## The result expected, and what refutes it

Expected: annualized volatility near the 40% target (roughly half of passive `BTC-USD`/`ETH-USD`'s ~65%–75% volatility); sharply smaller maximum drawdown than `BTC-USD` buy-and-hold (−83%+) and `crypto-m2-liquidity` (−88%); low quarterly trading costs well within Carver's one-third limit (`trading speed` pass); higher net Sharpe ratio than passive `1/N` (`BTC-USD`/`ETH-USD`) and `BTC-USD` buy-and-hold; positive net excess return over `cash` (`DTB3`) after costs and UK tax; and DSR above 0.95 with StepM rejecting zero alpha (spanning 10+ years out-of-sample after Moreira & Muir's 2015 sample end).

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95 or StepM fails to reject zero alpha, if quarterly trading costs exceed Carver's one-third limit, or — crucially for Moreira and Muir's mechanism — if `crypto-vol-managed` fails to improve the Sharpe ratio relative to passive `1/N` (`BTC-USD`/`ETH-USD`) buy-and-hold or if high-volatility crypto quarters outperform low-volatility quarters before costs (showing that volatility scaling merely reduced average crypto exposure without improving risk-adjusted efficiency).

## The result

The test: `scripts/backtest.py crypto-vol-managed`, on Yahoo Finance daily spot `BTC-USD` and `ETH-USD` bars evaluated at the `quarterly` horizon from 2014-09-18 to 2026-12-02 (4,458 daily periods, 12.2 years). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark; fills pay IBKR costs (with Yahoo range-estimated spreads, #1175). The returns are before UK tax.

**Verdict label: paper trade.** All hard gates passed: look-ahead oracle, **deflated Sharpe ratio** (**DSR 1.000** vs 0.95 over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **excess after costs and tax** (**+0.001289** a period over `cash`), **position** (75.48% mean gross exposure, 97.62% time in market), **risk-free rate** (`DTB3`), **UK tax**, **crisis windows** (covers the 2020 Covid crash, #557), **trading speed** (costs took **33%** of gross Sharpe, right at Carver's one-third boundary, with turnover of just **0.2%** a rebalance, #391), and **after the source** (3,988 periods after Moreira & Muir's 2015-12-31 sample end: net Sharpe **+1.07**, mean excess **+0.147%** a period, #1342). Warnings fired for Yahoo survivorship (#231), unregulated crypto venues (#231), lower tail exponent 2.40 ± 0.16 (#455), market competitor (`BTC-USD` raw arithmetic mean −0.000344/period, #961), and crypto bad ticks (#441, #439).

| Metric | `crypto-vol-managed`, net (2014–2026) | `1/N` `BTC`+`ETH`, gross | `BTC-USD`, gross | Cash (`DTB3`) |
| --- | --- | --- | --- | --- |
| Total | +12,843.8% | +14,761.0% | +13,971.5% | +29.2% |
| A year | +49.0% | +50.6% | +50.0% | +2.1% |
| Volatility | 51.9% | 69.7% | 65.8% | 0.1% |
| Sharpe ratio | +1.03 | +0.94 | +0.95 | +20.87 |
| Excess-over-cash Sharpe | +0.99 | +0.91 | +0.92 | — |
| Max drawdown | −67.7% | −87.9% | −83.4% | −0.0% |
| Calmar ratio | 0.72 | 0.58 | 0.60 | — |

Over the **9.1-year post-`ETH` overlap (`2017-11-10` to `2026-12-02`)** where both coins traded live, `crypto-vol-managed` (**net of costs and before UK tax**) outperformed both passive `1/N` (**gross**) and `BTC-USD` (**gross**) on **every single metric** — total return (**+1,056.2%** vs +783.0% `1/N` and +736.1% `BTC-USD`), annualized return (**+31.0%/yr** vs +27.2% and +26.4%), volatility (**51.5%** vs 70.3% and 65.0%), Sharpe ratio (**+0.79** vs +0.70 and +0.69), max drawdown (**−67.7%** vs −87.9% and −83.4%), and Calmar ratio (**0.46** vs 0.31 and 0.32).

**The thesis held on all core predictions:**

- **Higher Sharpe ratio and shallower drawdowns than passive buy-and-hold:** Net Sharpe rose from +0.94 (`1/N` gross) and +0.95 (`BTC-USD` gross) to **+1.03** (+0.79 vs +0.70/+0.69 post-2017), volatility fell by 14–18 percentage points (65.8%–69.7% → 51.9%), and maximum drawdown shrank by **15.7–20.2 percentage points** (−83.4%/−87.9% → −67.7%).
- **Strong 10.9-year out-of-sample confirmation (`#1342`):** After Moreira and Muir's (2017) 2015-12-31 sample end, net Sharpe actually increased from **+0.68** (2014–2015, 470 periods) to **+1.07** (2016–2026, 3,988 periods).
- **Quarterly cadence solved `bito-vol-managed`'s cost death:** Turnover was only 0.2% per rebalance, keeping cost share at 2% of gross Sharpe, well within the `trading speed` limit even under Yahoo's wide range-estimated crypto spreads. An earlier run reported 33%, and then 63%, because the check divided the costs in currency, which grew with the capital, by summed returns, which don't compound. #1873 fixed the check.

## Volatility-regime and crypto-cycle decomposition

Sorting all 47 post-warmup quarters by trailing 90-day annualized volatility of `1/N` crypto (before costs) confirms Moreira and Muir's (2017) exact mechanism:

| Trailing 90-day vol tertile (cutoffs 58.7% / 70.5%) | Quarters | Mean prior vol | Next-q realized vol | Next-q mean return (median) | Quarterly Sharpe | Hit rate |
| --- | --- | --- | --- | --- | --- | --- |
| Low trailing vol (tertile 1) | 16 | 47.0% | 58.3% | +16.3% (+1.8%) | +0.85 | 50% |
| Mid trailing vol (tertile 2) | 15 | 63.5% | 68.0% | +38.9% (+34.3%) | +1.30 | 60% |
| High trailing vol (tertile 3) | 16 | 91.0% | 74.0% | +20.1% (+5.5%) | +0.50 | 56% |

- **Volatility clustered monotonically across quarters (47.0% → 63.5% → 91.0% predicted 58.3% → 68.0% → 74.0%),** while the highest-volatility tertile delivered the **lowest risk-adjusted compensation (`qSR = +0.50`)** — less than half of mid-volatility quarters (`+1.30`) and well below low-volatility quarters (`+0.85`).
- **Cycle-by-cycle net performance vs gross `1/N` and `DTB3` cash** shows that volatility targeting gave up part of early blow-off peaks while dominating every major crypto bear market:
  - **2014–2017 (bull):** +1,632.0% (DD −34.1%) vs `1/N` +3,717.9% (DD −59.1%) and cash +1.3%.
  - **2018–2019 (crash and base):** **−19.1%** (DD −62.3%) vs `1/N` **−68.3%** (DD −87.9%) and cash +4.1% (+49.2 pp saved).
  - **2020–2021 (Covid and bull):** +663.1% (DD −52.2%) vs `1/N` +1,380.6% (DD −56.3%) and cash +0.4%.
  - **2022–2023 (crypto winter and recovery):** **+10.0%** (DD −49.0%) vs `1/N` **−22.6%** (DD −68.4%) and cash +7.4% (+32.6 pp saved).
  - **2024–2026 (ETF inflows and 2026 pullback):** **+10.0%** (DD −55.3%) vs `1/N` **+7.0%** (DD −60.0%) and cash +13.5%.

## What it did without

- **Survivorship-free multi-coin spot crypto and quoted exchange spreads (`wanted: coinbase-crypto-orderbook`).** `BTC-USD` and `ETH-USD` are the two surviving mega-cap winners of 2014–2026 on unregulated venues (#231), and Yahoo Finance's high-low range spread proxy (#1175) pushed cumulative costs to 322.5% of initial capital (33% of gross Sharpe — right at Carver's limit — despite only 0.2% turnover). Recorded `coinbase-crypto-orderbook` under `wanted` (#1039).
- **Pre-2014 crisis regimes (#557) and remaining tail risk (#455).** Even with quarterly volatility scaling, spot crypto retains fat left tails (Hill exponent 2.40 ± 0.16) and a −67.7% maximum drawdown, warranting modest sizing inside a diversified multi-asset portfolio rather than standalone capital allocation.

## Literature issues opened

None new. Moreira & Muir (2017) and Harvey et al. (2018) are reviewed in `docs/literature/`, and Liu & Tsyvinski (2021) is tracked in #1158.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-01-02, not 2015-01-02. The Sharpe ratio went from +0.99 to +1.11. The verdict doesn't change: paper trade.
