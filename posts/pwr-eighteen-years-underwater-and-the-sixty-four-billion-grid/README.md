# Eighteen Years Underwater and the Sixty-Four-Billion-Dollar Grid: Twenty-Nine Years of Quanta Services Across Ten Strategies

Quanta Services, Inc. (`PWR`) sits at the physical choke point of North American electrification: the utility transmission lines, 765 kV corridors, high-voltage substations, and behind-the-meter power interconnects that turn AI data-center power demand into working electrons. From its February 1998 NYSE debut through `2026-12-23`, `PWR` compounded **90.42x** (+16.89% per year) and exited Q3 2026 with a record **$63.7 billion backlog** and a **+57.65% YTD** rally. Yet that headline trajectory conceals one of the most punishing busts in S&P 500 history: between June 2000 and October 2002, `PWR` collapsed **97.07%**—including a **-68.05% single-day crash** on `2002-07-02`—and spent **6,583 calendar days** (more than eighteen years) underwater before reclaiming its dot-com peak. To test whether systematic rules can harness Quanta's grid-modernization compounding without enduring an eighteen-year drawdown, we added four academic literature reviews, authored a full ticker research report (`docs/tickers/PWR.md`), and ran ten pre-registered strategies across 7,261 daily bars of `PWR` and up to 64 years of utility and industrial peer data. The results split cleanly down the middle—**five `candidate`, five `rejected`**—with a razor-sharp 60% time-in-market dividing line: every multi-asset ecosystem rotation plus our VIX stress gate passed DSR (`0.982–0.999`), `pwr-spy-infrastructure-switch` beat `1/N` post-2000 out-of-sample (`+0.575` vs `+0.553`), and every single-stock macro, copper, or dip-buying filter failed.

## 1. The Self-Perform Grid Builder and Its Governance

Headquartered in Houston and included in the S&P 500, Quanta Services is a Fortune 200 specialty engineering and construction contractor that builds and maintains electric power grids, renewable generation interconnects, and underground utility infrastructure across North America. Its moat is not patents or software—it is a self-perform union and specialty craft-labor force assembled over nearly three decades through dozens of private electrical-contractor acquisitions.

Governance has separated the Chair and CEO roles since 2013:

- **Earl C. "Duke" Austin, Jr. (President and CEO, appointed March 2016):** Entered Quanta through its acquisition of North Houston Pole Line LP, ran the Electric Power and Oil & Gas divisions, served as COO from 2013, and steered the company's strategic pivot from legacy telecom/pipeline work into high-voltage grid modernization and data-center power.
- **Jayshree Desai (CFO):** Promoted from Chief Corporate Development Officer after architecting Quanta's private M&A pipeline, following executive roles as CFO of EDP Renewables North America, COO of Clean Line Energy Partners, and President of ConnectGen.
- **Doyle N. Beneby (Independent Chairman, appointed May 2024):** Former CEO of Midland Cogeneration Venture (2018–2022), New General Power International (2015–2016), and CPS Energy (2010–2015), giving the board direct utility-customer perspective.

For taxable U.S. investors (`open_familyoffice/costs/tax.py`), `PWR` is a domestic equity generating capital gains and qualified dividends—though because Quanta only initiated its dividend in 2019, **nearly 98% of its 28.9-year total return came from price appreciation** (`Close` rose **88.65x** from `$7.50` to `$664.85`, versus `Adj Close` **90.42x**).

## 2. Twenty-Nine Years in the Tape: Extreme Left Tails and the 2026 Identity Shift

Over `1998-02-12` to `2026-12-23` (7,261 daily bars, zero gaps over 7 days), `PWR` exhibits one of the most extreme return distributions in the industrial sector:

- **Return and volatility:** Annualized return of **+16.89%** at **49.77% annualized volatility** and a **0.53 ± 0.19** Sharpe ratio over `DTB3`, carrying a **1.25 ± 0.04** beta to `SPY` (`r = 0.486`) and `-0.043` correlation to `AGG`.
- **Extreme negative skew and kurtosis:** Daily skew sits at **-1.17** and kurtosis at **43.76** (normal = 3), driven by violent guidance and telecom-bust air-pockets: **-68.05%** on `2002-07-02`, **-30.76%** on `2003-08-06`, **-28.50%** on `2015-10-16`, and **-26.57%** on `2001-06-15`. Lower Hill tail exponent is `2.53 ± 0.13` versus upper `2.36 ± 0.12`.
- **Positive lag-1 autocorrelation and volatility clustering:** Raw lag-1 autocorrelation is statistically positive at **+0.026** (Bartlett SE `0.012`), paired with persistent absolute-return clustering (lag 1 `0.214`, lag 5 `0.173`, lag 21 `0.164`). That positive serial correlation turns out to be lethal for dip buyers.
- **Calendar and macro regimes:** Thursdays averaged **+0.289%/day** (`SE 0.083%`, >3.4 standard errors above zero); October (`+0.223%/day`) and May (`+0.217%/day`) led while July (`-0.219%/day`) bore the brunt of `2002-07-02`. Crucially, across `VIXCLS`/`T10Y2Y` regimes, calm steep markets (Condition 1, 40.1% of days) averaged **+0.143%/day** at `2.484%` daily volatility, whereas stressed steep markets (Condition 4, 13.3%) flipped **negative at -0.061%/day** with `4.908%` daily volatility.

The most dramatic empirical discovery in `2026` (`+57.65%` YTD through `2026-12-23`, `$422.06` to `$664.85`, at `53.50%` volatility) is that **the market completely re-rated `PWR`'s peer group**:

| Peer / Benchmark | Overlap Days | Full-Sample Corr | 2026 Corr | Shift |
| --- | ---: | ---: | ---: | ---: |
| `GEV` (GE Vernova) | 688 | +0.671 | **+0.723** | +0.052 |
| `CAT` (Caterpillar) | 7,260 | +0.386 | **+0.702** | **+0.316** |
| `QQQ` (Nasdaq 100) | 6,991 | +0.437 | +0.596 | +0.159 |
| `SPY` (S&P 500) | 7,260 | +0.486 | +0.538 | +0.052 |
| `FCX` (Freeport-McMoRan) | 7,260 | +0.330 | +0.460 | +0.130 |
| `NVDA` (Nvidia) | 7,023 | +0.321 | +0.443 | +0.122 |
| `GE` (GE Aerospace) | 7,260 | +0.360 | +0.402 | +0.042 |
| `NEE` (NextEra Energy) | 7,260 | +0.209 | +0.133 | -0.076 |
| `SO` (Southern Company) | 7,260 | +0.130 | +0.028 | -0.102 |
| `TLT` (20+ Yr Treasuries) | 6,140 | -0.209 | -0.105 | +0.104 |
| `DUK` (Duke Energy) | 7,260 | +0.169 | **-0.141** | **-0.310** |

In 2026, `PWR` decoupled completely from its own regulated utility customers (`DUK` flipped from `+0.169` to **`-0.141`**, `SO` fell to `+0.028`, `NEE` slipped to `+0.133`) and locked onto the AI power-equipment complex (`GEV` `+0.723`, `CAT` surging from `+0.386` to `+0.702`, `QQQ` `+0.596`, `FCX` `+0.460`, `NVDA` `+0.443`).

## 3. Q4 2026 in Real Time: The Beat-and-Raise Quarter

Fourth-quarter corporate milestones confirmed why investors re-rated `PWR` into an AI-infrastructure growth engine:

- **2026-10-29 (Q3 2026 earnings):** Quanta posted record quarterly revenue of **$12.01 billion (+57% YoY)**, GAAP net income of **$694.9 million**, adjusted diluted EPS of **$6.06 (+82% YoY)**, adjusted EBITDA of **$1.4 billion** (12.1% margin), and **$1.2 billion** in quarterly free cash flow. Total backlog surged roughly $10 billion sequentially to a record **$63.7 billion** ($41.8 billion in RPO), prompting management to raise full-year 2026 guidance to **$41.3–41.6 billion** in revenue, **$17.90–18.30** in adjusted EPS, and **$2.5–3.0 billion** in free cash flow. `PWR` rallied **+4.66%** (**+5.04%** vs `SPY`) on the session.
- **2026-11-17 (18% dividend hike):** The Board raised the quarterly cash dividend 18% to **$0.13 per share** (ex-date `2027-01-04`, payable `2027-01-13`), lifting shares **+2.16%** (**+3.17%** vs `SPY`).
- **Ahead:** Q4 and full-year 2026 earnings are expected around **2027-02-18**, where investors will scrutinize 2027 EPS guidance and unsigned 765 kV transmission programs in Texas, Ohio, and MISO.

## 4. Four Pillars of Academic Evidence

We grounded our ten strategies in four new literature reviews alongside existing supply-chain and capital-investment studies:

1. **Order backlog as a leading earnings indicator (`docs/literature/order-backlog-earnings.md`):** Rajgopal, Shevlin, and Venkatachalam (2003, *Review of Accounting Studies*) show over `1981–1999` that order backlog predicts future earnings persistence while equity markets misprice its trajectory—directly framing Quanta's $63.7 billion backlog surge.
2. **Regulated utility rate-base expansion (`docs/literature/averch-johnson-regulation.md`):** Averch and Johnson (1962, *American Economic Review*) prove that when regulators set allowed return on equity above a utility's cost of capital, utilities systematically expand physical capital stock (transmission and substation rate base), creating durable demand for `PWR`.
3. **Serial private-target acquisitions (`docs/literature/serial-acquirers-returns.md`):** Fuller, Netter, and Stegemoller (2002, *Journal of Finance*) show over `1990–2000` that frequent acquirers earn **+2.08%** abnormal announcement returns when buying private firms versus **-1.00%** when buying public targets—explaining why Quanta's private craft-labor roll-up compounded without typical M&A value destruction.
4. **Core physical infrastructure productivity (`docs/literature/public-infrastructure-productivity.md`):** Aschauer (1989, *Journal of Monetary Economics*) estimates an aggregate private output elasticity near **0.39** for core physical infrastructure over `1949–1985`, anchoring the macro thesis that grid bottlenecks directly constrain private AI and industrial output.

## 5. Ten Pre-Registered Strategies Head to Head

All ten strategies were locked in `registry/strategies/pwr-*.yaml` before running `scripts/backtest.py` with transaction costs, `DTB3` cash yields, volatility targeting, publication-date out-of-sample splits, and Deflated Sharpe Ratio (DSR) hurdles.

| Strategy | Verdict | Span (Days) | TiM | Trades | Ann. Ret | Vol | Sharpe | Sortino | Max DD | DSR | Bench Sharpe | OOS Sharpe (vs Bench) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `pwr-spy-infrastructure-switch` | `candidate` | 1993–2026 (8,321) | 84.0% | 20 | +9.98% | 17.87% | **+0.495** | +0.716 | -47.30% | 0.998 | +0.575 | **+0.575 (vs +0.553)** |
| `pwr-utility-capex-rotation` | `candidate` | 1974–2026 (13,356) | 87.7% | 25 | +10.42% | 16.50% | +0.414 | +0.601 | -43.37% | 0.999 | +0.488 | +0.681 (vs +0.711) |
| `pwr-vix-infrastructure-vol-target` | `candidate` | 1998–2026 (7,059) | 61.0% | 72 | +8.52% | 19.99% | +0.397 | +0.588 | -48.94% | 0.982 | +0.494 | +0.479 (vs +1.103) |
| `pwr-ai-power-stack-rotation` | `candidate` | 1962–2026 (16,141) | 85.9% | 28 | +11.02% | 20.93% | +0.380 | +0.551 | -54.32% | 0.999 | +0.560 | +0.689 (vs +0.822) |
| `pwr-industrial-grid-rotation` | `candidate` | 1962–2026 (16,141) | 89.3% | 23 | +11.09% | 21.37% | +0.375 | +0.538 | -61.75% | 0.999 | +0.445 | +0.614 (vs +0.623) |
| `pwr-hyperscaler-grid-lead` | `rejected` | 1999–2026 (6,959) | 47.6% | 81 | +5.16% | 17.73% | +0.263 | +0.382 | -55.18% | 0.917 | +0.474 | +0.448 (vs +0.523) |
| `pwr-copper-electrification-regime` | `rejected` | 1998–2026 (7,132) | 41.4% | 89 | +5.02% | 15.79% | +0.255 | +0.379 | **-39.91%** | 0.913 | +0.509 | +0.389 (vs +0.551) |
| `pwr-yield-curve-capex-regime` | `rejected` | 1998–2026 (7,132) | 52.9% | 64 | +3.91% | 19.07% | +0.187 | +0.266 | -68.78% | 0.841 | +0.509 | +0.299 (vs +0.551) |
| `pwr-rate-regime-grid-filter` | `rejected` | 1998–2026 (7,132) | 28.5% | 89 | +3.06% | 13.90% | +0.138 | +0.200 | -58.28% | 0.768 | +0.509 | +0.294 (vs +0.551) |
| `pwr-shock-dip-reversion` | `rejected` | 1998–2026 (7,059) | 5.0% | 163 | **-0.39%** | 6.44% | **-0.370** | -0.499 | -47.23% | 0.025 | +0.494 | -0.000 (vs +0.523) |

### The Sixty-Percent Wall Returns

Just as we observed in Johnson & Johnson, time in market drew a **100% clean dividing line** across all ten `PWR` strategies:

- **Every strategy invested >= 61.0% passed DSR (`0.982–0.999`, `5 candidate`).**
- **Every strategy invested <= 52.9% failed DSR (`0.025–0.917`, `5 rejected`).**

Sitting in three-month Treasury bills half the time forfeits too much of `PWR`'s secular compounding during grid expansions to survive multiple-testing deflation.

### The Out-of-Sample Standout: `pwr-spy-infrastructure-switch`

Switching monthly between `PWR` and `SPY` by 126-day return when 200-day trend is positive (`pwr-spy-infrastructure-switch`) delivered the highest full-sample Sharpe in the suite (**+0.495**, Sortino `+0.716`, `+9.98%/yr` at `17.87%` volatility, DSR `0.998`) across just **20 trades** (`84.0%` TiM). Most notably, over the 6,533 post-2000 out-of-sample days after Fuller, Netter, and Stegemoller's sample ended, it **beat `1/N` on Sharpe (`+0.575` vs `+0.553`)** while shaving **35.4 percentage points** off `1/N`'s `-82.73%` drawdown (`-47.30%`).

### Ecosystem Rotations and the Lone Single-Stock Survivor

All three multi-asset ecosystem rotations cleared `DSR = 0.999` with low turnover (23–28 trades):

- **`pwr-utility-capex-rotation` (`1974–2026`, DSR `0.999`):** Rotating monthly across `{PWR, NEE, DUK, SO}` delivered `+10.42%/yr` at a remarkably tame `16.50%` volatility (`Sharpe +0.414`, Max DD **`-43.37%`** vs `-54.82%` for `1/N`).
- **`pwr-ai-power-stack-rotation` (`1962–2026`, DSR `0.999`):** Rotating across `{PWR, GEV, CAT, NVDA, NEE}` shaved **26.4 percentage points** off `1/N`'s `-80.71%` drawdown (`-54.32%`) at `+11.02%/yr`.
- **`pwr-industrial-grid-rotation` (`1962–2026`, DSR `0.999`):** Rotating across `{PWR, CAT, GE, HON, DE}` nearly matched `1/N` post-1999 OOS (`+0.614` vs `+0.623`) at `+11.09%/yr`.
- **`pwr-vix-infrastructure-vol-target` (`1998–2026`, DSR `0.982`):** The **only single-stock `PWR` strategy to pass**. Because `PWR`'s Condition 4 stressed-market return is negative (`-0.061%/day` at `4.91%` daily volatility), exiting when `VIXCLS >= 25` or 200-day trend turns negative shaved **48.1 percentage points** off `PWR`'s `-97.07%` collapse (`-48.94%`) and beat buy-and-hold pre-2015 (`+0.513` vs `+0.342`).

### Why All Five Other Single-Stock Filters Failed

Every rejected rule failed for a clear structural reason:

1. **Regime mismatch (`pwr-hyperscaler-grid-lead`, DSR `0.917`):** `NVDA` only became an AI data-center power proxy after 2022; for the preceding two decades, gaming-GPU swings triggered 81 false exits (`47.6%` TiM).
2. **Commodity noise (`pwr-copper-electrification-regime`, DSR `0.913`):** Conditioning on `FCX` achieved the tightest drawdown in the entire suite (**-39.91%**, 57.2 points below `-97.07%`), yet sitting in bills during China copper slumps (`41.4%` TiM) starved Sharpe (`+0.255`) below the DSR floor.
3. **Secular capex ignores inverted curves and rising yields (`pwr-yield-curve-capex-regime`, DSR `0.841`; `pwr-rate-regime-grid-filter`, DSR `0.768`):** Waiting for `T10Y2Y > 0` missed the entire 2022–2024 inverted-curve grid bull market, while waiting for falling `DGS10` (`28.5%` TiM) missed inflationary infrastructure booms.
4. **Positive autocorrelation destroys dip buying (`pwr-shock-dip-reversion`, DSR `0.025`):** Buying `-6%` 5-day selloffs across 163 trades lost nominal money (**-0.39%/yr, Sharpe `-0.370`**). With positive lag-1 autocorrelation (`+0.026`) and `-1.17` negative skew, sharp drops in `PWR` are rarely noise—they are guidance resets that keep falling.

## 6. Limitations and Next Steps

Two guardrails keep these backtests honest:

- **Survivorship bias:** Selecting `PWR` in 2026 selects the dominant survivor of the 2000–2002 telecom-fiber wipeout, overstating the ex-ante expected return of a 1998 engineering-contractor allocator.
- **Exposure-null reality check:** Exposure-null `p`-values across all ten strategies sit between `0.708` and `1.000`, proving that these rules work as **drawdown-compression and rotation wrappers** rather than standalone market-timing alpha.

Future work should ingest structured quarterly RPO/backlog tables, state utility capital-budget filings, and Quanta's completed Form 4 insider backfill to test whether fundamental backlog acceleration adds timing skill beyond price trend.
