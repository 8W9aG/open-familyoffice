# Weekly Bollinger breakout across agricultural and Treasury futures

Draw `draw-1202093839`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

## In brief

- **Claim:** A one-standard-deviation breakout filters out sideways whipsaws and captures lasting trends, so it beats three-month Treasury bills after costs and tax.
- **Rule:** Each week, hold long each of five futures whose 63-day z-score is above 1.0, weighted by inverse volatility with a cap of 25%, else bills.
- **Result:** Sharpe -0.33 and -1.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 48%; rejected.

## The claim

At the start of each week, evaluate the standardized 63-day price breakout `zscore(price, 63)` across the five drawn regulated CME/CBOT futures: 10-year US Treasury notes (`ZN`), soybeans (`ZS`), Chicago SRW wheat (`ZW`), live cattle (`LE`), and corn (`ZC`). Hold long every contract whose front-month close stands more than one trailing-quarter standard deviation above its 63-day simple moving average (`zscore(price, 63) > 1.0`), weighted inversely by trailing 63-day daily volatility and capped at 25% of capital per contract so unallocated slots earn three-month Treasury bills (`DTB3`).

The claim is that requiring a full one-standard-deviation breakout filters out range-bound sideways whipsaws and captures sustained medium-term supply, weather, and interest-rate trends at a lower turnover than daily moving-average crossovers, beating three-month Treasury bills after costs and tax on a risk-adjusted basis.

## The mechanism

Commodity and sovereign bond futures often consolidate inside fundamental supply-and-demand ranges before repricing persistently when a structural shock hits—a drought, a USDA crop-inventory surprise, a cattle-herd cycle shift, or a Federal Reserve rate cycle. Behavioural underreaction, gradual commercial-hedger repricing, and slow institutional rebalancing cause prices to drift after breaking out of their recent trading envelope (Szakmary, Shen & Sharma 2010; Hurst, Ooi & Pedersen 2017; Carver 2023).

A volatility-normalized channel breakout (`(P_t − mean_63(P)) / std_63(P) > 1.0`) differs from the two futures mechanisms already tested in this repository:

- Unlike 252-day monthly time-series momentum (`time-series-momentum-futures-long`) and daily 50/200 moving-average crossovers (`futures-dual-ma-trend`), it operates on a medium 63-day (one-quarter) horizon and requires a statistically meaningful one-standard-deviation break above the trailing range rather than any sign flip around a slow moving average.
- Unlike five-day weekly reversal (`metals-weekly-reversal`), it bets with medium-horizon trend persistence rather than against short-horizon liquidity shocks.
- Inverse-volatility weighting prevents the 20%–35%-volatility agricultural contracts from swamping the ~5%–6%-volatility 10-year Treasury note (`ZN`), while the 25% per-contract cap leaves idle cash in three-month Treasury bills whenever fewer than four contracts are breaking out.

There is a well-documented counter-hypothesis in the literature: Marshall, Cahan and Cahan (2008) argue across more than 7,000 technical and channel-breakout rules on 15 commodity futures that quantitative market-timing rules do not reliably outperform buy-and-hold once data-snooping controls and costs are applied, whereas Szakmary, Shen and Sharma (2010) find positive commodity trend returns on dual moving-average and channel-breakout rules across 28 markets. In addition, two implementation hazards are known before testing: (1) a stateless weekly threshold (`z > 1.0`) can churn in and out when a contract oscillates around `+1.0`, paying Yahoo's range-estimated futures spreads on every exit and re-entry; and (2) Yahoo's continuous front-month agricultural series are unadjusted across seasonal contract rolls (#464), so roll jumps can trigger false breakouts or distort forward returns.

## The sources

- Marshall, B. R., Cahan, R. H. and Cahan, J. M. (2008). Can commodity futures be profitably traded with quantitative market timing strategies? *Journal of Banking & Finance* 32(9), 1810–1819. <https://doi.org/10.1016/j.jbankfin.2007.12.011>. Only its citation, journal details, and summary findings were read here; a literature issue will be opened for a full review.
- Szakmary, A. C., Shen, Q. and Sharma, S. C. (2010). Trend-following trading strategies in commodity futures: A re-examination. *Journal of Banking & Finance* 34(2), 409–426. <https://doi.org/10.1016/j.jbankfin.2009.08.004>. Already queued for full review in literature issue #1268.
- Carver, R. (2023). *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames* (`docs/literature/advanced-futures-trading-strategies.md`, already reviewed), which tests breakout rules (Strategy 16), volatility-scaled sizing, and the trading speed limit (costs at most one-third of gross Sharpe).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing (`docs/literature/century-of-trend-following.md`, already reviewed), which documents medium- and long-horizon trend premia across bonds and agricultural commodities.
- Gorton, G. and Rouwenhorst, K. G. (2006). Facts and fantasies about commodity futures (`docs/literature/commodity-futures-facts.md`, already reviewed), which documents low correlation between commodity futures and fixed income.
- The 63-day (one-quarter) breakout and volatility window, 1.0-standard-deviation upper-band threshold, and 25% per-contract cap are standard, un-tuned choices fixed before testing.

## The exact rule

- Tickers: `ZN` (10-year US Treasury note, CBOT), `ZS` (soybeans, CBOT), `ZW` (Chicago SRW wheat, CBOT), `LE` (live cattle, CME), and `ZC` (corn, CBOT), all regulated CME Group continuous front-month series from Yahoo Finance.
- Horizon: `weekly` (rebalanced at the start of each week).
- Parameters: `lookback: 63`, `entry: 1.0`, `vol_window: 63`, `cap: 0.25`.
- Signal (`score`): `zscore(price, lookback)` (standard deviations of the current front-month close above or below its trailing 63-day simple moving average).
- Condition (`when`): `zscore(price, lookback) > $entry` (hold only contracts strictly above their upper one-standard-deviation 63-day Bollinger band).
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: cap`. Unallocated capital earns FRED's three-month US Treasury bill rate (`DTB3`).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`), matching the repo's other partially-invested futures trend rules (`futures-dual-ma-trend`, `time-series-momentum-futures-long`, `commodity-momentum-long-broad`); 1/N buy-and-hold of the five contracts will also be reported for context.

## The result expected, and what refutes it

Expected: a positive gross breakout spread (weekly forward returns while `zscore(price, 63) > 1.0` exceeding both cash and non-breakout weeks), with lower drawdown and volatility than 1/N buy-and-hold across the five contracts. Because agricultural futures experience sharp harvest reversals and Yahoo's continuous front-month bars carry unadjusted roll jumps (#464) plus range-estimated bid-ask spreads, net performance after costs and UK tax is genuinely uncertain: weekly threshold chatter around `z = 1.0` could erode gross gains into a rejected verdict, as Marshall, Cahan and Cahan (2008) warn.

Refuted as a tradable strategy if mean excess return over cash (`DTB3`) after costs and UK tax is at or below zero, if the deflated Sharpe ratio fails 0.95, or if transaction costs exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical signal if contracts above their upper one-standard-deviation 63-day band underperform cash or non-breakout periods even before costs.

## The result

The test: `scripts/backtest.py futures-weekly-breakout`, on Yahoo Finance continuous front-month bars for `ZN`, `ZS`, `ZW`, `LE`, and `ZC` from 2000-07-18 to 2026-12-01 (6,642 periods, 26.4 years), rebalancing weekly. Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), and UK tax applies.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.327 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over the cash benchmark (`DTB3`) after costs and UK tax is −0.000103 a period.

| Metric | Strategy, net | Strategy, gross (no costs/tax) | Cash benchmark (`DTB3`) | 1/N buy and hold (2001–2026) |
| --- | --- | --- | --- | --- |
| Total | −23.4% | +62.6% | +65.3% | +121.9% |
| A year | −1.0% | +1.9% | +1.9% | +3.1% |
| Volatility | 8.0% | 7.9% | 0.2% | 17.0% |
| Sharpe ratio | −0.09 | +0.27 | +12.10 | +0.27 |
| Max drawdown | −48.1% | −28.6% | −0.0% | −46.4% |

- **Costs and trading speed:** Costs consumed **71.6%** of starting capital (**134%** of the Sharpe ratio before costs, four times Carver's one-third speed limit). Turnover was 4.2% per rebalance across 1,363 evaluation weeks, with mean gross exposure of 34.3% and time in market of 77.9%.
- **Checks passed:** look-ahead oracle, position (34.32% mean gross exposure), risk-free rate (`DTB3`), UK tax, regulated venues (all five contracts trade on CME/CBOT).
- **Checks failed:** deflated Sharpe ratio (0.327 vs 0.95), StepM, excess after costs and tax (−0.000103/period), trading speed (134% of gross Sharpe), futures roll (#464, unadjusted continuous series), survivorship (#231), tail exponent (2.15 ± 0.12, >2 SE below 4), data quality (165 bad ticks >4σ across the five series, plus 8 flat-close runs in `LE`).

### Signal and regime decomposition (before costs)

Both the **empirical signal** and the **implementation mechanics** refuted the thesis:

- **No gross edge over Treasury bills.** Even with zero spreads, zero commissions, and zero tax, the weekly breakout portfolio returned +62.6% (+1.86%/yr, excess Sharpe over `DTB3` of just +0.04, max drawdown −28.6%)—slightly *below* simply holding three-month Treasury bills (+65.3%, +1.92%/yr) and far behind naive 1/N buy-and-hold of the five contracts (+121.9%, +3.14%/yr, vol 17.0%, Sharpe +0.27).
- **Upper-band breakouts underperformed lower-band dips.** Pooling all 6,761 contract-weeks across the five futures by trailing 63-day price z-score reveals mean reversion, not breakout continuation:

| Trailing `zscore(price, 63)` regime | Contract-weeks | Mean 1-week forward return | Annualised | t-statistic |
| --- | --- | --- | --- | --- |
| `z < −1.0` | 1,654 | +19.09 bps/wk | +9.93%/yr | +2.28 |
| `−1.0 <= z <= 0.0` | 1,481 | +6.83 bps/wk | +3.55%/yr | +0.84 |
| `0.0 < z <= 1.0` | 1,556 | +8.25 bps/wk | +4.29%/yr | +1.04 |
| `z > 1.0` (held by rule) | 2,070 | +8.59 bps/wk | +4.47%/yr | +1.11 |

Buying contracts more than one standard deviation *above* their 63-day mean earned less than half the forward weekly return of contracts more than one standard deviation *below* their 63-day mean (+8.59 vs +19.09 bps/wk). Three of the five contracts had negative breakout spreads (`z > 1.0` minus `z <= 1.0`):

| Contract | Weeks held (%) | Entries (avg hold) | Fwd ret `z > 1` (t) | Fwd ret `z <= 1` | Breakout spread | Gross slot excess over bills | `>4σ` days held (PnL) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ZN` | 375 (27.5%) | 99 (3.8 wks) | +2.04 bps/wk (+0.44) | −0.18 bps/wk | +2.21 bps/wk | −1.3% | 4 (−0.3%) |
| `ZS` | 426 (31.3%) | 112 (3.8 wks) | +12.36 bps/wk (+0.76) | +12.44 bps/wk | −0.08 bps/wk | +6.3% | 5 (−2.0%) |
| `ZW` | 344 (25.2%) | 97 (3.5 wks) | +9.80 bps/wk (+0.32) | +17.69 bps/wk | −7.89 bps/wk | −7.6% | 1 (+4.7%) |
| `LE` | 495 (36.3%) | 123 (4.0 wks) | +4.09 bps/wk (+0.42) | +15.59 bps/wk | −11.50 bps/wk | +2.3% | 15 (−11.6%) |
| `ZC` | 430 (31.5%) | 112 (3.8 wks) | +14.78 bps/wk (+0.75) | +13.02 bps/wk | +1.77 bps/wk | +8.4% | 7 (−7.9%) |

- **Weekly threshold chatter drove crippling cost drag.** Exactly as warned before testing, a stateless `z > 1.0` gate produced 543 separate contract entries over 1,363 weeks, with average holding spells of only 3.5 to 4.0 weeks per contract. Paying Yahoo's range-estimated futures spreads on every entry and exit around `z = 1.0` erased 86 percentage points of cumulative return (+62.6% gross to −23.4% net).
- **Unadjusted seasonal roll cliffs penalised long breakouts (#464).** Tight old-crop supplies push agricultural front-month prices into `z > 1.0` breakouts right ahead of new-crop contract rolls, exposing the long-only breakout book to sharp negative roll gaps. On 2013-07-15 alone, Yahoo's unadjusted `ZC=F` jump of −23.56% hit the portfolio for −5.89% in a single day at its 25% cap; across the sample, `>4σ` days while held cost −11.6% in `LE` and −7.9% in `ZC`.
- **Subperiod consistency:** Net excess Sharpe over `DTB3` was negative in every regime:
  - **2000–2008 (8.5 yrs):** +14.0% (+1.56%/yr, Sharpe +0.23, excess Sharpe −0.11, max DD −27.6%) vs cash +27.3% (+2.90%/yr).
  - **2009–2019 (11.0 yrs):** −42.5% (−4.91%/yr, Sharpe −0.62, excess Sharpe −0.69, max DD −46.9%) vs cash +6.1% (+0.54%/yr).
  - **2020–2026 (6.9 yrs):** +16.8% (+2.27%/yr, Sharpe +0.32, excess Sharpe −0.05, max DD −21.4%) vs cash +22.4% (+2.97%/yr).

### What it did without, and what follows

- **Back-adjusted roll-free futures (#464) and quoted futures spreads:** Yahoo's unadjusted front-month series conflate true trend returns with seasonal crop-year roll jumps and range-estimated spreads. Even so, the pooled `z < −1.0` vs `z > 1.0` gap (+19.09 vs +8.59 bps/wk) and the lack of gross excess return over bills (+1.86%/yr vs +1.92%/yr) show that a stateless 63-day upper Bollinger breakout on agricultural and Treasury futures fails before costs as well as after them, consistent with Marshall, Cahan and Cahan (2008).
- **Literature follow-up:** Opened issue #1295 for a full review of Marshall, Cahan and Cahan (2008). Szakmary, Shen and Sharma (2010) is already queued in #1268.
- **Next hypothesis (not tested here):** Rather than chasing `z > 1.0` breakouts in mean-reverting agricultural contracts, any future revision should test either (a) buffered/slower trend signals on roll-adjusted futures once #464 lands, or (b) medium-horizon agricultural mean reversion (`z < −1.0`) with explicit cost buffering.
