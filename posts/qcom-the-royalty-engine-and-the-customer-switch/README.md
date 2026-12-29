# The Royalty Engine and the Customer Switch: Thirty-Five Years of Qualcomm Under Ten Systematic Tests

Published 2026-12-29.

Qualcomm (`QCOM`) is one of the most unusual businesses in the S&P 100. Half of it is a capital-light intellectual-property tollbooth (QTL, Qualcomm Technology Licensing) collecting royalties on cellular and wireless standard-essential patents. The other half is a cyclical fabless semiconductor designer (QCT, Qualcomm CDMA Technologies) fighting through smartphone inventory cycles, memory-cost squeezes, and the slow departure of its largest modem customer, Apple, while building new franchises in automotive and data-center AI.

Over 35 years of daily history (`1991-12-13` to `2026-12-28`, 8,821 trading days), `QCOM` compounded at **19.35% a year** at **48.53% annualized volatility** (`0.55 ± 0.17` Sharpe over three-month Treasury bills). Yet that long-run triumph hides an **86.75% dot-com crash** (`2000-01-03` to `2002-08-05`) that took **4,243 days** to recover. That tension — extraordinary positive-skew growth bolted onto catastrophic path risk — makes `QCOM` a demanding stress test for systematic rules.

To study `QCOM` end to end, we wrote three new innovation-finance literature reviews ([Hirshleifer, Hsu, and Li, 2013](../../docs/literature/innovative-efficiency-stock-returns.md), [Hirshleifer, Hsu, and Li, 2018](../../docs/literature/innovative-originality-stock-returns.md), and [Kogan, Papanikolaou, Seru, and Stoffman, 2017](../../docs/literature/technological-innovation-patent-value.md)), published a full quarterly research report ([`docs/tickers/QCOM.md`](../../docs/tickers/QCOM.md)), and designed and backtested **ten systematic strategies** covering single-name trend, volatility management, short-horizon mean reversion, yield-curve and VIX macro gating, customer-supplier rotation, semiconductor peer switching, and cross-asset barbells.

The headline result is sharp and unsentimental: **four of five single-name timing rules on `QCOM` failed outright (`rejected`)**, while **all five partnered strategies earned `candidate` verdicts** — led by a 45-year customer-supplier switch with Apple (`qcom-aapl-customer-switch`, `0.581` Sharpe, `-36.88%` max drawdown, **Romano-Wolf StepM pass**, `+5.16% ± 2.55%` FF5+momentum alpha). Even so, **zero of ten strategies cleared the shared-pool exposure-matched permutation null** (`null_p` ranged from `0.469` to `0.998`), proving how hard it is for any timing rule to beat random exposure-matched buy-and-hold on a 35-year mega-cap survivor.

---

## 1. The Dual Engine and Q4 2026 Reality

Qualcomm's investment debate in late 2026 captures the exact forces that have driven the stock for three decades:

- **Q4 FY2026 earnings (`2026-11-04`, SEC Form 8-K Item 2.02 at `21:03:36Z`):** Qualcomm reported `$10.44 billion` in non-GAAP revenue (`$2.17` non-GAAP diluted EPS) and `$43.1 billion` in full-year FY2026 GAAP revenue. QCT Automotive surged to a record `$2.0 billion` quarter (~`$8 billion` annualized run rate), and management reiterated a `$5 billion` FY2027 data-center AI revenue target (`$650+ million` guided for Q1 FY2027).
- **QTL license durability:** Alongside the release, Qualcomm confirmed long-term patent license renewals with **Apple, Huawei, and Transsion**, stabilizing its high-margin licensing floor even as Apple transitions away from Qualcomm's hardware modems.
- **Market verdict on `2026-11-05`:** Despite topping guidance and locking in multi-year patent renewals, handset memory-cost headwinds and Q1 FY2027 guidance (`$10.4–$11.2 billion`) triggered a **-9.49% single-session drop** (`-5.08%` less `SPY`) on 40.21 million shares. Two weeks earlier, the session after Qualcomm's `$0.92` quarterly dividend declaration (`2026-10-22`) had slipped `-2.88%` (`-1.70%` less `SPY`).
- **Media sentiment (`scripts/ticker_news.py QCOM`):** Across 74 days of 2026Q4 in `gdelt` (through `2026-12-13`, 3,225 mentions, 4.7 per 10,000 `_all` articles), `fear` hit **2.38** words per 1,000 and `sadness` hit **8.10** — both 16-quarter highs — while `joy` fell to a 16-quarter low of **0.68**. The two busiest media days of the quarter were `2026-11-05` (191 mentions) and `2026-11-06` (169 mentions), directly around earnings.

Liquidity is institutional-grade (`$1.80 billion` 252-day median daily dollar volume, `1.55 bps` SEC half-spread), and leadership is deeply internal: CEO Cristiano Amon (joined 1995, CEO since June 2021), CFO/COO Akash Palkhiwala (joined 2001, CFO since November 2019), and independent Board Chair Mark McLaughlin (former Palo Alto Networks CEO). Recent Form 4 filings in `sec-insiders/804328` show routine Rule 10b5-1 planned officer sales (`$3.81M` on `2026-12-17`, `$0.42M` on `2026-12-21`) and zero open-market insider purchases.

---

## 2. Statistical Anatomy: Why QCOM Breaks Naive Rules

Running `scripts/ticker_profile.py QCOM` across all 8,821 daily bars (`1991-12-13` to `2026-12-28`, zero gaps longer than seven days) reveals five structural traits that dictate what works and what fails:

| Metric | Value (`1991-12-13` to `2026-12-28`) | Implication for Strategy Design |
| --- | ---: | --- |
| Annualized return / volatility | `19.35%` / `48.53%` | Extreme compounding paired with venture-like volatility |
| Sharpe ratio (over `DTB3`) | `0.55 ± 0.17` | High standalone bar for any timing overlay |
| Max drawdown / recovery | `-86.75%` / `4,243d` | Unhedged drawdowns span more than a decade |
| Skewness / kurtosis | `+0.87` / `12.51` | Fat-tailed positive skew penalizes volatility scaling |
| Hill tail $\alpha$ (lower / upper) | `2.77 ± 0.13` / `2.39 ± 0.11` | Heavier right tail than left tail |
| Raw autocorr (lag 1 / 5 / 21) | `-0.024` / `-0.024` / `-0.005` | Mild daily mean-reversion signal (SE `0.011`) |
| Abs autocorr (lag 1 / 5 / 21) | `0.272` / `0.231` / `0.175` | Heavy volatility clustering across regimes |
| `SPY` correlation / NW beta | `0.513` / `1.32 ± 0.04` | High cyclical market beta |
| `AGG` / `GLD` correlation | `0.005` / `0.064` | Near-zero correlation to bonds and gold |

Two profile splits also stood out as tempting hypotheses to stress-test rather than trust on sight:

1. **Macro conditions (`VIXCLS`, `T10Y2Y`):** Condition 3 (high VIX, steep yield curve, `13.3%` of days) averaged `+0.244% ± 0.123%/d` at `4.213%` daily standard deviation, and Condition 1 (low VIX, steep curve, `33.0%` of days) averaged `+0.123% ± 0.046%/d`, while Condition 2 (low VIX, flat/inverted curve, `33.4%` of days) dropped to `+0.061% ± 0.046%/d`.
2. **Calendar effects:** November (`+0.337% ± 0.118%/d`, fiscal Q4 earnings) and March (`+0.281% ± 0.111%/d`) led the year, while February (`-0.062% ± 0.110%/d`) and April (`0.000% ± 0.142%/d`) stalled.

---

## 3. What the Literature Predicts

Five empirical finance papers frame `QCOM`'s economic drivers:

- **Innovative efficiency ([Hirshleifer, Hsu, and Li, 2013](../../docs/literature/innovative-efficiency-stock-returns.md)):** Patents and citations scaled by R&D capital predict positive Carhart four-factor alpha across US equities (1982–2008), driven by limited investor attention to R&D productivity. For `QCOM`, QTL turns R&D output directly into cash royalties.
- **Innovative originality ([Hirshleifer, Hsu, and Li, 2018](../../docs/literature/innovative-originality-stock-returns.md)):** Patents citing across diverse technology classes predict higher, more persistent, and less volatile future profitability alongside positive abnormal returns. Qualcomm's push from cellular into automotive and AI inference is a live originality test.
- **Market-implied patent value and creative destruction ([Kogan, Papanikolaou, Seru, and Stoffman, 2017](../../docs/literature/technological-innovation-patent-value.md)):** Across 1.9 million matched US patents (1926–2010), grant-day abnormal returns measure private innovation value better than raw patent counts and reveal rapid capital reallocation from lagging rivals toward breakthrough innovators.
- **Customer-supplier momentum ([Cohen and Frazzini, 2008](../../docs/literature/economic-links-predictable-returns.md)):** Investor inattention causes shocks at principal customers to diffuse slowly into supplier prices. Because `AAPL` is `QCOM`'s dominant handset customer and modem-insourcing rival, the `QCOM`/`AAPL` pair is a textbook economic link.
- **R&D track records ([Cohen, Diether, and Malloy, 2013](../../docs/literature/misvaluing-innovation.md)) and volatility management ([Moreira and Muir, 2017](../../docs/literature/volatility-managed-portfolios.md)):** Markets underreact to persistent R&D ability, while high volatility clustering motivates volatility-managed sizing — though positive skew can flip the sign of volatility targeting on single-stock winners.

---

## 4. Complete Ten-Strategy Backtest Scorecard

All ten strategies were run sequentially through `scripts/backtest.py` with realistic costs (`1.55 bps` half-spread on `QCOM`), three-month Treasury bills on idle cash, Fama-French five-factor plus momentum regressions, Deflated Sharpe Ratio (DSR), Romano-Wolf StepM multiple-testing control, exposure-matched permutation nulls (`null_p`), and post-publication out-of-sample splits.

| Strategy | Verdict | Span (Days) | Net Ret | Net Vol | Net Sharpe | BM Sharpe | Max DD (BM DD) | FF5+Mom Alpha | DSR | StepM | `null_p` | OOS Sharpe |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| `qcom-aapl-customer-switch` | **candidate** | `1981–2026` (11,400) | `14.15%` | `19.39%` | **0.581** | `0.630` | `-36.88%` (`-77.49%`) | `+5.16% ± 2.55%` | `1.000` | **Pass** | `0.510` | `0.766` |
| `qcom-smh-semi-duel` | **candidate** | `1992–2026` (8,618) | `12.18%` | `20.16%` | **0.567** | `0.616` | `-44.38%` (`-88.51%`) | `+4.46% ± 2.92%` | `1.000` | Fail | `0.738` | `0.752` |
| `qcom-gld-innovation-gold-barbell` | **candidate** | `1992–2026` (8,618) | `8.95%` | `14.84%` | **0.488** | `0.612` | `-29.87%` (`-86.75%`) | `+4.40% ± 2.37%` | `0.998` | Fail | `0.914` | `0.397` |
| `qcom-tlt-gld-all-weather-sleeve` | **candidate** | `1992–2026` (8,682) | `7.04%` | `12.14%` | **0.410** | `0.541` | `-41.84%` (`-86.17%`) | `+3.42% ± 1.99%` | `0.992` | Fail | `0.970` | `0.261` |
| `qcom-fabless-patent-leaders` | **candidate** | `1972–2026` (13,628) | `11.12%` | `20.15%` | **0.398** | `0.564` | `-61.40%` (`-81.16%`) | `+4.09% ± 2.40%` | `0.998` | Fail | `0.939` | `0.998` |
| `qcom-dual-horizon-trend` | **candidate** | `1992–2026` (8,619) | `7.36%` | `30.70%` | `0.295` | `0.570` | `-84.18%` (`-86.75%`) | `+5.73% ± 5.08%` | `0.958` | Fail | `0.725` | `0.312` |
| `qcom-vol-managed-trend` | rejected | `1992–2026` (8,616) | `6.48%` | `21.40%` | `0.280` | `0.573` | `-57.54%` (`-86.75%`) | `+1.78% ± 3.55%` | `0.949` | Fail | `0.956` | `0.440` |
| `qcom-vix-stress-rebound` | rejected | `1992–2026` (8,798) | `4.64%` | `12.84%` | `0.243` | `0.539` | `-28.48%` (`-86.75%`) | `+0.12% ± 1.80%` | `0.925` | Fail | `0.469` | `0.642` |
| `qcom-steep-curve-trend` | rejected | `1992–2026` (8,689) | `1.77%` | `18.17%` | `0.047` | `0.568` | `-67.75%` (`-86.75%`) | `-2.22% ± 2.95%` | `0.608` | Fail | `0.997` | `-0.217` |
| `qcom-short-term-reversal` | rejected | `1992–2026` (8,619) | `-5.34%` | `21.43%` | `-0.291` | `0.570` | `-92.78%` (`-86.75%`) | `-8.61% ± 3.21%` | `0.044` | Fail | `0.998` | `-0.163` |

---

## 5. Why Single-Name Timing Broke on QCOM (4 of 5 Rejected)

Every single-ticker timing rule ran headlong into `QCOM`'s positive skewness (`+0.87`) and heavy right tail (upper Hill $\alpha = 2.39$):

1. **The positive-skew tax on volatility targeting (`qcom-vol-managed-trend`, rejected, `0.280` Sharpe):** Volatility scaling cut `QCOM`'s volatility from `47.84%` to `21.40%` and trimmed max drawdown from `-86.75%` to `-57.54%`. Yet `QCOM`'s biggest gains happen during explosive high-volatility surges (1999 wireless mania, 2020–2021 5G ramp, 2023–2024 edge-AI rebound). Scaling position size down whenever 21-day volatility spiked gutted annualized return from `19.64%` to `6.48%` (`null_p = 0.956`).
2. **The autocorrelation trap (`qcom-short-term-reversal`, rejected, `-0.291` Sharpe):** `QCOM`'s profile shows statistically significant negative daily autocorrelation at lags 1 and 5 (`-0.024`, SE `0.011`). Turning that observation into a rule — buying 5-day `-3%` dips inside a 200-day uptrend — was catastrophic: `-5.34%/yr`, `-92.78%` max drawdown, `-8.61% ± 3.21%` FF5+momentum alpha, `9.19%/day` turnover, and `DSR = 0.044`. Sharp five-day drops in a patent-and-handset stock are usually earnings misses, customer-loss headlines, or antitrust shocks that keep falling rather than mean-reverting.
3. **The yield-curve inversion lockout (`qcom-steep-curve-trend`, rejected, `0.047` Sharpe):** Conditioning 126-day trend on `T10Y2Y > 0` looked promising in the full-sample profile table, but collapsed out of sample (`-0.217` post-2015 Sharpe versus `0.577` buy-and-hold). The prolonged 2022–2024 US yield-curve inversion parked the strategy in Treasury bills during `QCOM`'s entire 2023–2024 AI recovery.
4. **The sparse-regime dilemma (`qcom-vix-stress-rebound`, rejected, `0.243` Sharpe):** Buying `QCOM` during Condition 3 (`VIXCLS > 25` and `T10Y2Y > 0`) actually worked out of sample (`0.642` post-2015 Sharpe versus `0.577` buy-and-hold) and posted the tightest drawdown in the entire study (`-28.48%`). Yet spending only `15.7%` of days in the market with `2.62%/day` turnover left full-sample Sharpe at `0.243` (`DSR = 0.925`), too thin to justify a standalone sleeve.
5. **The hollow candidate (`qcom-dual-horizon-trend`, candidate, `0.295` Sharpe):** Removing volatility scaling let `qcom-dual-horizon-trend` barely clear DSR (`0.958`) with `+5.73% ± 5.08%` alpha, but daily binary switching around zero generated `4.29%/day` turnover and still suffered an `-84.18%` drawdown — almost identical to buy-and-hold's `-86.75%`.

---

## 6. Why Partnering QCOM Changed Everything (5 of 5 Candidates)

The moment `QCOM` was paired with an economic partner — its largest customer, its sector ETF, its patent-intensive peers, or uncorrelated macro hedges — turnover dropped to ~`1%/day`, drawdowns fell by half to two-thirds, and all five strategies cleared DSR (`0.992` to `1.000`):

- **#1 and Lone Romano-Wolf StepM Winner — `qcom-aapl-customer-switch` (`0.581` Sharpe, `-36.88%` DD, StepM Pass):** Across 45 years (`1981-10-02` to `2026-12-28`, 11,400 days), switching monthly into the stronger of `QCOM` or `AAPL` by 126-day return (gated by 200-day trend, `20%` target volatility) compounded at **14.15% a year** at **19.39% volatility** (`0.855` Sortino), cutting 1/N buy-and-hold's drawdown in half (`-36.88%` versus `-77.49%`). It delivered **+5.16% ± 2.55% FF5+momentum alpha** (`0.497` market beta, `R² = 23.9%`), `0.91%/day` turnover, and a **0.766 post-2004 out-of-sample Sharpe** across 5,531 days. Economically, this works because value shifts back and forth along the `QCOM`–`AAPL` handset supply chain: when Apple squeezes modem suppliers or insources silicon, `AAPL` absorbs the margin; when cellular generational upgrades (3G, 4G, 5G) give Qualcomm pricing power, `QCOM` leads.
- **#2 — `qcom-smh-semi-duel` (`0.567` Sharpe, `-44.38%` DD, `DSR = 1.000`):** Rotating monthly between `QCOM` and `SMH` operationalizes Kogan et al. (2017)'s creative destruction. Over 34 years (`1992–2026`), it compounded at **12.18% a year** at **20.16% volatility**, halving 1/N drawdown (`-44.38%` versus `-88.51%`) with `+4.46% ± 2.92%` FF5+momentum alpha and **0.752 post-2010 out-of-sample Sharpe** (matching 1/N's `0.765` at half the volatility). Whenever AI accelerators (`NVDA`, `AVGO`) outpace mobile silicon, `SMH` takes over automatically.
- **#3 — `qcom-gld-innovation-gold-barbell` (`0.488` Sharpe, `-29.87%` DD, `0.224` beta):** Pairing `QCOM` with near-zero-correlation `GLD` (`0.064`) slashed `QCOM`'s `-86.75%` drawdown by nearly two-thirds to **-29.87%** at `14.84%` volatility (`+4.40% ± 2.37%` alpha, `0.96%/day` turnover). Post-2008 OOS Sharpe eased to `0.397` versus `0.662` for 1/N as choppy gold-versus-chip transitions lagged static holding.
- **#4 — `qcom-tlt-gld-all-weather-sleeve` (`0.410` Sharpe, `12.14%` vol, `0.133` beta):** Adding `TLT` compressed market beta to `0.133` (`R² = 8.6%`) and volatility to `12.14%` with `+3.42% ± 1.99%` alpha, but `TLT`'s 2022–2023 rate-shock bear market dragged post-2008 OOS Sharpe down to `0.261` (versus `0.644` for 1/N) and widened max drawdown to `-41.84%` — worse than the simpler `QCOM`+`GLD` barbell.
- **#5 — `qcom-fabless-patent-leaders` (`0.398` full-sample Sharpe, `0.998` post-2008 OOS Sharpe):** Across 54 years (`1972–2026`, 13,628 days), rotating weekly into the top two of `[QCOM, AVGO, NVDA, AMD, TXN, INTC]` earned `11.12%/yr` at `20.15%` vol (`+4.09% ± 2.40%` alpha), weighed down by pre-2008 dot-com whipsaws (`-61.40%` DD). Post-2008 (`n = 4,524` days), once `NVDA` and `AVGO` joined the basket, out-of-sample Sharpe surged to **0.998** — the highest modern-era OOS Sharpe in the entire study.

---

## 7. The Shared-Pool Verdict: What Zero of Ten Really Means

Not one of our ten strategies qualified for the shared portfolio pool (`null_p` ranged from `0.469` on `qcom-vix-stress-rebound` to `0.510` on `qcom-aapl-customer-switch` to `0.998` on `qcom-short-term-reversal`). That is not a flaw in the test — it is the single most valuable lesson of the deep dive:

1. **Survivor buy-and-hold is a ferocious null:** `QCOM` (`19.35%/yr`), `AAPL` (`23.30%/yr` 1/N with `QCOM`), and `SMH` (`21.34%/yr` 1/N) are 35-to-45-year mega-cap survivors. Exposure-matched random timing on a positive-skew compounding rocket is extraordinarily hard to beat on raw risk-adjusted return.
2. **Drawdown compression, not magic timing alpha, is what worked:** `qcom-aapl-customer-switch` and `qcom-smh-semi-duel` did not beat buy-and-hold on raw Sharpe (`0.581` vs `0.630`; `0.567` vs `0.616`), but they **cut maximum drawdowns in half** (`-36.88%` vs `-77.49%`; `-44.38%` vs `-88.51%`), cut volatility in half, kept turnover under `1.2%/day`, and still generated `+4.5%` to `+5.2%` annualized FF5+momentum alpha.
3. **What is still missing in our data:** Our store holds prices, `sec-edgar`, `sec-xbrl`, `sec-insiders`, `sec-13f`, and `gdelt`, but lacks point-in-time USPTO patent-citation matrices (Hirshleifer et al., 2013/2018), grant-day patent values (Kogan et al., 2017), and foundry wafer utilization. Until fundamental innovation feeds are ingested, `QCOM` belongs inside **partnered relative-strength or customer-link structures** — never inside a standalone single-name timing rule.
