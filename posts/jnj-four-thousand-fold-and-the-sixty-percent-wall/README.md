# Four Thousand Fold and the Sixty-Percent Wall: What 65 Years of Johnson & Johnson Taught Ten Strategies

*2026-12-24 · Quantitative Deep Dive · Ticker: `JNJ`*

Most equity backtests fail because the underlying stock is too noisy, too short-lived, or too fragile. **Johnson & Johnson (`JNJ`)** presents the opposite problem — and it is a far harder puzzle for a quantitative researcher.

From `1962-01-02` through `2026-12-23`, `JNJ` has printed **16,354 consecutive daily bars** on the New York Stock Exchange without a single trading gap longer than the seven-day 9/11 closure. Over those 65 years, an unadjusted share price multiplied **1,146.79×** (`$0.2234` to `$256.17`). With dividends reinvested, total wealth multiplied **4,312.22×** (`$0.059406` to `$256.17`) — **+13.75% annualized** at **22.75% volatility**, a **0.48 ± 0.12** Sharpe ratio over three-month Treasury bills, and a **0.53 ± 0.02** Newey-West beta against `SPY`. Roughly **73.4%** of JNJ's 65-year wealth creation came from reinvested dividends alone.

When you try to build systematic trading rules around a 65-year, 4,312-fold compounding machine, the market teaches you a brutal lesson in opportunity cost. Across **ten pre-registered strategies** grounded in four new literature reviews and five existing ones, we uncovered a sharp empirical boundary we call **the sixty-percent wall**:

- **Every single strategy that stayed invested at least 59.8% of trading days cleared our Deflated Sharpe Ratio gate (`DSR ≥ 0.95`) and earned a `candidate` verdict — 6 for 6.**
- **Every single strategy that stepped into Treasury bills for more than 67% of trading days (`4.3%` to `32.9%` time in market) was `rejected` — 0 for 4.**
- **Yet not one of the ten strategies beat full-sample buy-and-hold or `1/N` on net Sharpe ratio or StepM** — proving that on a low-beta Dividend King, tactical overlays earn their keep through **drawdown compression** (cutting worst-case losses by up to 22.8 percentage points) and **post-2009 MedTech out-of-sample rotation**, not by trying to outsmart 65 years of reinvested dividends.

---

## 1. Anatomy of a 65-Year Healthcare Compounder

Following the 2023 split-off of its consumer health arm Kenvue, Johnson & Johnson is no longer the Band-Aid and Listerine conglomerate investors grew up with. It is now a focused two-pillar R&D powerhouse — **Innovative Medicine** (oncology, immunology, neuroscience, cardiovascular) and **MedTech** (surgery, orthopaedics, interventional solutions, vision) — trading with a quoted NYSE spread of **1.23 bps** (`registry/tickers/JNJ.yaml`).

### The Statistical Fingerprint (`1962-01-02` to `2026-12-23`)

| Metric | Value | Context |
| --- | ---: | --- |
| History span | `1962-01-02` – `2026-12-23` | 16,354 daily bars, 0 gaps > 7d (longest: 9/11) |
| Annualized return | **+13.75%** | `4,312.22×` Adj Close vs `1,146.79×` Close (~73.4% from dividends) |
| Annualized volatility | **22.75%** | 2026 YTD: `+26.40%` (`$202.66 → $256.17`) at `21.76%` vol |
| Sharpe ratio (vs `DTB3`) | **0.48 ± 0.12** | Beats most single-stock equity baselines over 65 years |
| Largest drawdown | **−50.67%** | `1972-11-01` to `1977-04-25` (Nifty Fifty unwind; 1,495d recovery) |
| Skew / Kurtosis | **+0.09 / 10.36** | Fat, nearly symmetric tails (Hill α lower `2.98`, upper `2.89`) |
| Lag-1 autocorrelation | **+0.038** | **4.75× Bartlett SE (`0.008`)** — positive next-day momentum |
| `SPY` correlation / beta | **+0.480 / 0.53 ± 0.02** | Fell to **`−0.015`** in 2026 (equity decoupling!) |
| `TLT` correlation | **−0.175** | Flipped positive to **`+0.165`** in 2026 |

Two structural anomalies jump out of that table before we write a single line of strategy code:

1. **Positive lag-1 autocorrelation (`+0.038`, 4.75 SE):** Unlike most liquid US mega-caps that exhibit negative daily lag-1 autocorrelation (short-term bounce), `JNJ`'s daily returns exhibit statistically significant **positive** persistence at lag 1 (`+0.038`), before vanishing at lag 5 (`+0.005`) and lag 21 (`−0.004`). That immediately warns against naive dip-buying rules — and as we will see in `jnj-recall-shock-reversion`, the market enforces that warning mercilessly.
2. **2026 equity decoupling:** Across 8,533 overlapping sessions since 1993, `JNJ` moved with `SPY` (`+0.480`) and against `VIXCLS` (`−0.373`) and `TLT` (`−0.175`). In 2026, `JNJ` rallied **+26.40%** while its daily correlation to `SPY` collapsed to **`−0.015`** and its `VIXCLS` correlation fell to **`−0.038`**, even as pharma peers stayed tightly locked together (`ABBV` `+0.552`, `MRK` `+0.525`, `AMGN` `+0.516`, `LLY` `+0.492`, `BMY` `+0.485`, `PG` `+0.448`, `KO` `+0.429`).

### The Left Tail Is Written in Recalls and Courtrooms

Look at `JNJ`'s worst sessions across 65 years and you can read the entire history of pharmaceutical product liability:

- **`1987-10-19` (`−18.35%`):** Black Monday — systemic crash.
- **`2002-07-19` (`−15.85%`):** FDA criminal investigation into JNJ's Puerto Rico plant manufacturing Eprex/Procrit.
- **`2018-12-14` (`−10.04%`):** Reuters investigative report alleging JNJ knew for decades about trace asbestos in Baby Powder.
- **`2000-03-24` (`−9.69%`):** Market withdrawal of heartburn drug Propulsid.
- **`1982-09-29` to `1982-10-05` (`−17.2%` cumulative over 5 days):** The Chicago Tylenol cyanide poisonings (`−2.12%`, `−6.50%`, `+1.74%`, `−5.98%`, `−5.45%` from `$2.9453` to `$2.4375`, followed by a `+7.05%` rebound on October 6).
- **`2026-10-13` (`−5.73%`, `−5.72%` vs `SPY`):** Q3 2026 earnings beat on operational sales (`$25.4B`, `+5.9%` YoY) and adjusted EPS (`$2.59`) with raised full-year guidance (`$101.2B` sales, `$11.10` adjusted EPS), yet GAAP EPS collapsed 95.8% to `$0.09` after booking a **`$5.5B` pre-tax special charge** for its non-bankruptcy ovarian talc settlement (conditioned on 95% claimant participation).

Meanwhile, Q4 2026 also illustrated how R&D binary events and leadership transitions play out in real time:

- **`2026-12-10` (`−3.52%`, `−0.59%` vs `SPY`):** FDA approved `TALVEY` with `DARZALEX FASPRO` and `TECVAYLI` monotherapy for second-line multiple myeloma, drowned out by a `−2.93%` `SPY` selloff.
- **`2026-12-14` (`+0.41%`, `+1.52%` vs `SPY`):** On one of JNJ's busiest `gdelt` news days of Q4 (`94` mentions), JNJ simultaneously announced CFO **Joseph Wolk's** promotion to Vice Chairman of the Executive Committee (effective `2027-01-04`), the retirements of MedTech chair Tim Schmid and CTO/Risk Officer Kathryn Wengel, and a **Phase 3 `LIBREXIA` Stroke trial miss** for milvexian — and the stock *outperformed* `SPY` by `+1.52%`.

---

## 2. What the Academic Literature Predicts

To anchor our strategy suite in economic mechanisms rather than curve-fitting, we reviewed **four new foundational papers** alongside five existing reviews in `docs/literature/`:

1. **Product Recalls & Brand-Capital Destruction — Jarrell & Peltzman (1985, *JPE*):** Equity losses around drug and auto recalls vastly exceed direct recall and replacement costs because investors penalize impaired brand-name capital and future demand (`docs/literature/product-recall-wealth-impact.md`). Subsequent Tylenol studies (Dowdell, Govindaraj & Jain, 1992) estimated roughly 29% value destruction (~`$2.3B` in 1982 dollars). This raises a sharp testable question: when `JNJ` drops hard on a safety or litigation headline, does it bounce or keep bleeding?
2. **The Medical Innovation Premium — Koijen, Philipson & Uhlig (2016, *Econometrica*):** Healthcare equities earn a **4% to 6% annual risk-adjusted premium** compensating investors for **government-induced profit risk** — FDA approval risk, price controls, and political intervention (`docs/literature/financial-health-economics.md`). If that premium is shared across big pharma, rotating across `{JNJ, LLY, MRK, ABBV, PFE}` or gating on biotech risk appetite (`XBI`) tests whether timing policy regimes beats static ownership.
3. **Misvaluing Innovation — Cohen, Diether & Malloy (2013, *RFS*):** Firms' ability to convert R&D dollars into patents and commercial sales is highly persistent, yet stock markets underreact to past R&D track records, generating roughly **11% annual abnormal returns** in long-short portfolios (`docs/literature/misvaluing-innovation.md`). After spinning off Kenvue, both JNJ's Innovative Medicine and MedTech units compete on R&D efficiency against peers like `LLY`, `ABBV`, `ISRG`, and `TMO`.
4. **Expensed R&D & Beaten-Down Valuation — Chan, Lakonishok & Sougiannis (2001, *JF*):** Because US GAAP expenses R&D immediately, intangible pipeline capital stays off the balance sheet; excess returns concentrate in growth R&D leaders and beaten-down firms with high R&D relative to market value (`docs/literature/rd-stock-valuation.md`).
5. **Existing Repo Foundations:** Frazzini & Pedersen (2014, *Betting Against Beta*), Asness, Frazzini & Pedersen (2019, *Quality Minus Junk*), Baker & Wurgler (2012, *Bond-Like Stocks*), Cusatis, Miles & Woolridge (1993, *Restructuring through Spinoffs*), and Daley, Mehrotra & Sivakumar (1997, *Corporate Focus Spinoffs*).

---

## 3. Ten Pre-Registered Strategies: The Full Empirical Scoreboard

Every strategy was pre-registered in `registry/strategies/jnj-*.yaml` with fixed parameters, transaction costs, UK tax treatment, three-month Treasury bills (`DTB3`) on idle cash, and out-of-sample splits anchored to each motivating paper's `sample_end` date — then run through the full `scripts/backtest.py` harness (look-ahead oracle, Deflated Sharpe Ratio, StepM, exposure-null bootstrap, and benchmark comparison).

| Strategy | Horizon | Span (Days) | In Mkt | Net CAGR | Net Vol | Net Sharpe | Max DD | Benchmark Sharpe (DD) | DSR | OOS Sharpe (Split) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `jnj-dividend-king-rotation` | Monthly | 1962–2026 (16,141) | **92.4%** | **+10.38%** | 14.50% | **+0.434** | **−32.21%** | +0.596 (−55.05%) | **1.000** | +0.838 (2016) | **candidate** |
| `jnj-medtech-peer-rotation` | Monthly | 1962–2026 (16,141) | **88.9%** | **+11.51%** | 17.76% | **+0.424** | −46.72% | +0.566 (−61.31%) | **1.000** | **+0.741** (2009) | **candidate** |
| `jnj-spy-low-beta-switch` | Monthly | 1962–2026 (16,141) | **80.7%** | +8.77% | 14.04% | **+0.346** | −38.98% | +0.497 (−50.97%) | **0.997** | +0.718 (2012) | **candidate** |
| `jnj-vix-defensive-vol-target` | Weekly | 1990–2026 (9,308) | **59.8%** | +5.72% | 11.34% | **+0.306** | **−29.64%** | +0.528 (−36.85%) | **0.968** | +0.433 (2015) | **candidate** |
| `jnj-pharma-peer-rotation` | Monthly | 1962–2026 (16,141) | **89.0%** | +8.81% | 17.27% | **+0.303** | −66.44% | +0.526 (−52.95%) | **0.992** | +0.837 (2012) | **candidate** |
| `jnj-equity-bond-risk-parity` | Monthly | 1962–2026 (16,141) | **75.7%** | +7.50% | 10.89% | **+0.292** | **−31.12%** | +0.448 (−50.97%) | **0.990** | +0.556 (2010) | **candidate** |
| `jnj-dollar-defensive-regime` | Weekly | 2006–2026 (5,209) | 32.9% | +3.05% | 7.66% | +0.207 | **−17.79%** | +0.575 (−34.58%) | 0.827 | +0.565 (2010) | rejected |
| `jnj-biotech-dispersion-regime` | Weekly | 2006–2026 (5,122) | 27.9% | +2.55% | 7.38% | +0.154 | −29.76% | +0.554 (−34.58%) | 0.756 | +0.317 (2012) | rejected |
| `jnj-rate-curve-bond-proxy` | Weekly | 1962–2026 (16,223) | 30.8% | +4.49% | 8.36% | +0.029 | −33.85% | +0.474 (−50.97%) | 0.593 | +0.467 (2010) | rejected |
| `jnj-recall-shock-reversion` | Daily | 1962–2026 (16,152) | **4.3%** | +2.84% | 4.00% | **−0.424** | −23.13% | +0.484 (−50.97%) | **0.000** | +0.873 (1981) | rejected |

---

## 4. Five Lessons from the Data

### Lesson 1: The Sixty-Percent Wall

Sort the ten strategies by **Time in Market** and the separation between `candidate` and `rejected` is **100% clean — zero overlap**:

- **≥ 59.8% invested:** `jnj-dividend-king-rotation` (92.4%, DSR 1.000), `jnj-pharma-peer-rotation` (89.0%, DSR 0.992), `jnj-medtech-peer-rotation` (88.9%, DSR 1.000), `jnj-spy-low-beta-switch` (80.7%, DSR 0.997), `jnj-equity-bond-risk-parity` (75.7%, DSR 0.990), and `jnj-vix-defensive-vol-target` (59.8%, DSR 0.968). **6 for 6 `candidate`.**
- **≤ 32.9% invested:** `jnj-dollar-defensive-regime` (32.9%, DSR 0.827), `jnj-rate-curve-bond-proxy` (30.8%, DSR 0.593), `jnj-biotech-dispersion-regime` (27.9%, DSR 0.756), and `jnj-recall-shock-reversion` (4.3%, DSR 0.000). **0 for 4 `candidate`.**

Why is the boundary so unforgiving? Because `JNJ`'s dividend compounding runs continuously, and its equity risk premium over `DTB3` is positive across nearly all calm market states (`+0.082%/day` in Condition 1, `+0.053%/day` in Condition 2). Every macro filter that sits in cash two-thirds of the time — whether waiting for falling 10-year yields (`DGS10`), a weaker dollar (`DTWEXBGS`), or biotech underperformance (`XBI`) — surrenders too much compounding to survive deflation against Treasury bills, even when it cuts volatility in half.

### Lesson 2: Drawdown Compression Is Real — Alpha Over `1/N` Is Not

Every single one of the six `candidate` strategies failed the exposure-null bootstrap (`p = 0.956` to `1.000`) and StepM against its static `1/N` or buy-and-hold benchmark. Honest quantitative research demands saying that out loud: **none of these ten rules generated statistically significant timing alpha over simply buying and holding `JNJ` or its peer basket.**

What the monthly rotations *did* deliver — with remarkably few trades (25 to 50 trades over 65 years) — is **structural drawdown compression**:

- **`jnj-dividend-king-rotation`** (`{JNJ, KO, PG, WMT}`) cut maximum drawdown from **−55.05% to −32.21%** (**22.8 percentage points saved**) across 16,141 days with only 25 trades, while earning **+10.38%/yr** (`Sharpe +0.434`, `DSR 1.000`, post-2016 OOS Sharpe **+0.838**).
- **`jnj-equity-bond-risk-parity`** (`{JNJ, TLT}`) cut maximum drawdown from **−50.97% to −31.12%** (**19.9 percentage points saved**) at just **10.89% volatility**, and actually beat `1/N` pre-2010 (`+0.729` vs `+0.668`) before the 2022–2026 rate shock and `JNJ`/`TLT` correlation flip (`+0.165` in 2026) weighed on post-2010 OOS (`+0.556` vs `+0.743`).
- **`jnj-dollar-defensive-regime`**, though `rejected` on DSR (`0.827`), posted the tightest worst-case drawdown in the entire suite (**−17.79%** vs `−34.58%` buy-and-hold).

### Lesson 3: MedTech Rotation Outperformed Out-of-Sample; Concentrated Pharma Backfired on Tail Risk

Compare the two R&D peer rotations side by side — they use the **exact same rule** (monthly top-2 by 126-day return above 200-day trend at 18% target vol):

- **`jnj-medtech-peer-rotation`** (`{JNJ, ABT, MDT, ISRG, TMO}`): **+11.51%/yr**, `Sharpe +0.424`, Max DD **−46.72%** (vs `1/N` `−61.31%`), and **the only strategy in the suite to beat its `1/N` benchmark out-of-sample post-2009 (`+0.741` vs `+0.723`)**. MedTech innovation cycles (surgical robotics, transcatheter valves, diagnostics) trend smoothly enough for monthly momentum to ride them cleanly.
- **`jnj-pharma-peer-rotation`** (`{JNJ, LLY, MRK, ABBV, PFE}`): **+8.81%/yr**, `Sharpe +0.303`, and a **−66.44%** maximum drawdown — **13.5 percentage points worse than `1/N`'s `−52.95%`!** Concentrating into two binary pharma stocks amplified patent-cliff and clinical-trial whipsaws during the pre-2012 decades, even though post-2012 OOS Sharpe surged to **+0.837** as GLP-1 and oncology leadership (`LLY`, `ABBV`) persisted.

### Lesson 4: Never Catch a Falling `JNJ` Knife

`jnj-recall-shock-reversion` — buying `JNJ` daily after a 5-day drop worse than `−4%` inside a 200-day uptrend — was the worst strategy in the entire study: **+2.84%/yr, Sharpe −0.424, DSR 0.000** across 285 trades (`4.3%` in market).

Why? Two reinforcing facts straight from `docs/tickers/JNJ.md`:

1. `JNJ`'s daily lag-1 autocorrelation is **significantly positive (`+0.038`, 4.75 SE)** — big down days tend to follow through, not snap back the next morning.
2. When `JNJ` drops more than 4% in five days despite an intact 200-day uptrend, it is rarely meaningless microstructure noise — it is a Tylenol crisis, an FDA plant probe, a Reuters talc report, or a `$5.5B` Q3 litigation charge. As Jarrell & Peltzman (1985) predicted, brand-capital and mass-tort shocks take quarters or years to resolve, not five days.

### Lesson 5: Rate and Biotech Filters Miss the Real Macro Driver

Both `jnj-rate-curve-bond-proxy` (`DGS10` falling, Sharpe `+0.029`, DSR `0.593`) and `jnj-biotech-dispersion-regime` (`JNJ > XBI`, Sharpe `+0.154`, DSR `0.756`) failed because their conditioning variables are too weak or too noisy on a single stock. `JNJ`'s full-sample daily correlation with `DGS10` changes is just `−0.077`, and speculative `XBI` rallies repeatedly forced `jnj-biotech-dispersion-regime` into cash during steady `JNJ` uptrends. By contrast, `jnj-vix-defensive-vol-target` (`VIXCLS < 25` + 200-day trend) stayed invested 59.8% of days and became the **sole single-stock `JNJ` strategy to pass DSR (`0.968`, Sharpe `+0.306`, Max DD `−29.64%`)**.

---

## 5. Bottom Line for Portfolio Construction

If you want to use `JNJ` inside a systematic family-office portfolio, the 65-year evidence is unambiguous:

1. **Treat `JNJ` as a core defensive compounder, not a high-turnover trading vehicle.** Any rule that keeps you out of `JNJ` more than 40% of the time fights 65 years of dividend gravity and loses on net Sharpe.
2. **Use multi-asset monthly rotation for drawdown discipline, not alpha illusions.** `jnj-dividend-king-rotation` (`−32.2%` DD, DSR `1.000`) and `jnj-medtech-peer-rotation` (`+11.51%/yr`, post-2009 OOS `+0.741` vs `+0.723`, DSR `1.000`) are the cleanest candidates in this suite — low turnover, high participation, and meaningful downside protection.
3. **Respect the litigation left tail.** `JNJ`'s worst days are product-safety and mass-tort shocks with positive short-term follow-through. Volatility targeting (`jnj-vix-defensive-vol-target`) and peer diversification handle those shocks far better than dip-buying ever will.
4. **Watch the next data frontier:** Adding structured FDA clinical-trial/PDUFA calendars, Class I MedTech recall logs, patent-cliff schedules, and USPTO citation feeds would let future tests evaluate the Cohen, Diether & Malloy (2013) and Jarrell & Peltzman (1985) mechanisms directly rather than through price proxies alone.

---

### Artifacts & References

- **Ticker Report:** [`docs/tickers/JNJ.md`](../../docs/tickers/JNJ.md)
- **New Literature Reviews:** [`product-recall-wealth-impact.md`](../../docs/literature/product-recall-wealth-impact.md), [`financial-health-economics.md`](../../docs/literature/financial-health-economics.md), [`misvaluing-innovation.md`](../../docs/literature/misvaluing-innovation.md), [`rd-stock-valuation.md`](../../docs/literature/rd-stock-valuation.md)
- **Candidate Strategies (6):** `jnj-dividend-king-rotation`, `jnj-medtech-peer-rotation`, `jnj-spy-low-beta-switch`, `jnj-vix-defensive-vol-target`, `jnj-pharma-peer-rotation`, `jnj-equity-bond-risk-parity`
- **Rejected Strategies (4):** `jnj-dollar-defensive-regime`, `jnj-biotech-dispersion-regime`, `jnj-rate-curve-bond-proxy`, `jnj-recall-shock-reversion`
