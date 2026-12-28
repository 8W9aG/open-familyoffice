# Copper Wires, European Transformers, and Gold Bars: Seventeen Years of GRID Under Stress

Published 2026-12-28.

## 1. Why a 2009 Clean-Energy ETF Became an AI Power Trade

Most thematic ETFs launch near the top of a hype cycle and spend the next five years giving back attention-driven inflows. First Trust's NASDAQ Clean Edge Smart Grid Infrastructure Index Fund (`GRID`, Nasdaq, ISIN `US33737A1088`) did the opposite. Launched on `2009-11-16` in the aftermath of the global financial crisis, `GRID` spent a decade as a quiet, thinly traded niche vehicle before turning into a \$9.75 billion liquid proxy for global electrification, transmission upgrades, and artificial-intelligence data-center power demand.

As of `2026-12-24`, `GRID` holds `121` global equities (`60,600,002` shares outstanding, `0.56%` total expense ratio, `0.13%` / `13 bps` 30-day median bid-ask spread, and `\$90.93M` in 252-day median daily dollar volume). Crucially, it is not a sleepy regulated-utility bond proxy. Under the Nasdaq Clean Edge Smart Grid Infrastructure Index (`QGRD`) methodology, Pure Play grid names receive an `80%` aggregate target weight and Diversified names receive `20%` under modified market-capitalization weighting, rebalanced quarterly and reconstituted semi-annually. That construction puts roughly `60%–65%` of the fund in **Industrials**, only `17%–23%` in **Utilities**, and `12.5%–14%` in **Information Technology**. Its top ten holdings account for roughly `55%–57%` of fund weight and span both sides of the Atlantic: Quanta Services (`PWR`, `~8.7%`), Schneider Electric (`~7.9%`), Johnson Controls (`~7.9%`), Eaton (`~7.9%`), ABB (`~7.8%`), E.ON (`~3.8%`), National Grid (`~3.8%`), Prysmian (`~3.8%`), Hubbell (`~2.7%`), and nVent Electric (`~2.6%`).

That hybrid anatomy—U.S. transmission contractors plus European switchgear and cable manufacturers—makes `GRID` an unusual laboratory for systematic trading. We onboarded `GRID` into the repository (`registry/tickers/GRID.yaml`), verified its UK HMRC offshore reporting-fund status (approved under reference `F0113-0006`, effective `2016-10-01`, in `open_familyoffice/offshore_funds/__init__.py`), reviewed three foundational papers alongside five existing reviews, compiled its quarterly research report ([docs/tickers/GRID.md](../../docs/tickers/GRID.md)), and backtested ten systematic strategies covering single-ticker timing, macro gating, peer duels, and defensive barbells.

---

## 2. What the Academic Literature Predicts Before Touching the Tape

Five strands of empirical finance literature frame what should—and should not—work when trading `GRID`:

1. **Infrastructure behaves like cyclical industrial equity, not fixed income.** Andonov, Kräussl, and Rauh (2021, *Review of Financial Studies*, [institutional-infrastructure-investing.md](../../docs/literature/institutional-infrastructure-investing.md)) analyze global institutional infrastructure investments from 2008 to 2019 (closed private fund AUM grew from \$59B to \$486B) and show that infrastructure cash flows mirror cyclical private equity buyouts rather than stable inflation-linked bonds. Public institutional investors underperformed private peers, with ESG and regulatory mandates explaining `25%–40%` of higher public allocations and roughly `30%` of the performance gap. For `GRID`, this warns against treating grid stocks as automatic defensive hedges: drawdowns require external safe havens or trend discipline.
2. **Clean-energy stocks track technology far more than crude oil.** Sadorsky (2012, *Energy Economics*, [clean-energy-tech-oil-spillovers.md](../../docs/literature/clean-energy-tech-oil-spillovers.md)) fits multivariate GARCH models across clean-energy stocks, technology stocks, and crude oil futures and shows that dynamic conditional correlation (DCC) fits best—and that clean-energy equities co-move far more closely with technology stocks than with oil (optimal average oil hedge ratio only `\$0.20` per `\$1` long). Because `GRID` sits at the intersection of industrial capex and technology power demand, pairing it against `SMH`, `QQQ`, and `VGT` tests whether rotating between physical and digital infrastructure improves risk-adjusted returns.
3. **Green outperformance comes from demand surprises, not permanent green alpha.** Pástor, Stambaugh, and Taylor (2022, [dissecting-green-returns.md](../../docs/literature/dissecting-green-returns.md)) show that green equities outperform when climate concerns and policy demand surprise upward, even when equilibrium expected returns favor brown stocks. Hsu, Li, and Tsou (2023, *Journal of Finance*, [pollution-premium.md](../../docs/literature/pollution-premium.md)) confirm the flip side: high-emission firms earn a `+4.42%/yr` raw return spread over low-emission peers within industries as compensation for environmental policy regime-shift risk. Static buy-and-hold exposure to a clean-labeled theme therefore carries two-way policy risk.
4. **Thematic ETFs face attention cycles and flow whipsaws.** Ben-David, Franzoni, Kim, and Moussawi (2023, [etf-competition-for-attention.md](../../docs/literature/etf-competition-for-attention.md)) document that specialized ETFs attract return-chasing flows and frequently lag broad benchmarks after attention peaks. `GRID`'s recent `-18.54%` drawdown from its `2026-05-11` all-time high (`\$199.80` close) to `\$161.47` on `2026-12-24` (`-8.65%` in Q4 2026) illustrates how quickly crowded AI-power positioning can unwind.
5. **Core physical infrastructure drives productivity cycles.** Aschauer (1989, [public-infrastructure-productivity.md](../../docs/literature/public-infrastructure-productivity.md)) establishes the macro channel linking grid and core public infrastructure spending to industrial output, explaining why `GRID` surges during multi-year fiscal and utility capex waves (`2019–2021`, `2023–2025`).

---

## 3. Anatomy of `GRID`'s 17.1-Year Tape (`2009-11-17` to `2026-12-24`)

Over `4,302` daily bars (`4,301` returns, zero gaps longer than five calendar days—the longest being `2012-10-26` to `2012-10-31` during Hurricane Sandy), `GRID` compounded at **`+11.50%/yr`** with **`23.49%`** annualized volatility and a Sharpe ratio of **`0.52 ± 0.24`** over `DTB3`.

| Metric | Value | Structural implication |
| --- | ---: | --- |
| Live history span | `2009-11-17`..`2026-12-24` | `17.1` years (`4,302` bars) |
| Annualized return / volatility | `+11.50%` / `23.49%` | Equity-like compounding, industrial-level vol |
| Sharpe ratio (over `DTB3`) | `0.52 ± 0.24` | High bar for single-ticker timing rules |
| Max drawdown / recovery | `-40.56%` / `140d` | `2020-02-20`..`2020-03-18`; violent V-shaped rebound |
| Skew / kurtosis | `-0.24` / `10.00` | Mild left skew, heavy leptokurtic tails |
| Hill tail exponent (lower / upper) | `2.91 ± 0.20` / `2.91 ± 0.20` | Symmetric fat tails ($\alpha < 3$) |
| Lag-1 / Lag-5 raw autocorr | `-0.039` / `-0.017` | Statistically significant lag-1 mean reversion (SE `0.015`) |
| Lag-1 / Lag-5 abs autocorr | `0.161` / `0.182` | Persistent volatility clustering |
| `SPY` correlation / NW beta | `0.774` / `1.06 ± 0.02` | Lower U.S. equity corr than domestic tech ETFs |
| `GLD` / `AGG` / `BTC-USD` corr | `0.145` / `0.062` / `0.242` | Genuine diversification vs. gold and bonds |

Three behavioral traits jump out of the numbers block:

- **Sharp macro regime cliff (`VIXCLS`, `T10Y2Y`).** Across calm volatility regimes (Conditions 1 and 2, `93.9%` of trading days), `GRID` averages `+0.088%/d` and `+0.075%/d` at `1.24%–1.35%` daily standard deviation. In stressed volatility regimes (Conditions 3 and 4, `6.1%` of days), average daily returns collapse to **`-1.118%/d`** (Condition 3, `n = 34`, std `3.27%`) and **`-0.262%/d`** (Condition 4, `n = 229`, std `3.15%`).
- **Global industrial booms and busts, but rapid V-shaped recoveries.** `GRID` suffered two deep European/industrial bear years (`-20.84%` in `2011` during the Eurozone sovereign crisis; `-22.69%` in `2018` during the U.S.–China trade slump), yet it rebounded `+42.78%` in `2019`, `+48.84%` in `2020` (erasing its `-40.56%` COVID crash in just `140` calendar days), `+27.65%` in `2021`, held `-13.89%` in `2022` (less than half `QQQ`'s drop), and surged `+21.57%` (`2023`), `+15.18%` (`2024`), and `+29.65%` (`2025`) before moderating to `+6.43%` in `2026`.
- **Two liquidity eras inside one ticker.** Today `GRID` trades `\$90.93M/day` (`525,250` shares/day) at a `13 bps` spread. Between `2010` and `2019`, however, it was a small, thinly traded fund. Our backtest engine enforces a realistic daily volume cap (`#4191`), which clipped `GRID` fills on `177` to `570` trading days across the ten tests—an essential real-world friction that naive backtests ignore.

---

## 4. Ten Systematic Strategies Tested on `GRID`

We designed ten strategies grounded directly in the literature and `GRID`'s profile: four single-ticker timing/regime rules (volatility-managed trend, calm-VIX trend, steep yield-curve trend, and weekly 63-day momentum) and six monthly dual-momentum pairings (`GLD`, `PWR`, `SMH`, `QQQ`, `VGT`, and `TLT`) using a 126-day relative-strength ranking, a 200-day absolute-trend cash gate, and 63-day volatility targeting (`15%` for equity duels, `12%` for defensive barbells).

Every strategy was evaluated end-to-end through `scripts/backtest.py` with full transaction costs (`13 bps` spread on `GRID`), realistic volume caps, Fama–French 5-factor + Momentum regressions, Deflated Sharpe Ratio (DSR, threshold `0.95`), StepM family-wise alpha testing (`10%` FWER), and shared-pool null testing.

### Full-Sample Backtest Scoreboard (Ranked by Net Sharpe)

| Strategy | Verdict | Sample | Net Ret | Vol | Net Sharpe | BM Sharpe | Max DD | BM DD | DSR | Cost Drag | FF5+Mom Alpha ($R^2$) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `grid-gld-infrastructure-gold-barbell` | **candidate** | `2005–2026` | `+7.99%` | `12.16%` | **`+0.573`** | `+0.653` | `-27.76%` | `-29.41%` | `0.996` | `9%` | `+4.74% ± 2.44%` (`12.2%`) |
| `grid-pwr-etf-vs-leader-duel` | **candidate** | `1998–2026` | `+7.99%` | `14.27%` | **`+0.465`** | `+0.430` | `-46.89%` | `-97.07%` | `0.993` | `9%` | `+2.51% ± 2.40%` (`23.6%`) |
| `grid-smh-power-vs-silicon-duel` | **candidate** | `2001–2026` | `+6.54%` | `13.56%` | **`+0.431`** | `+0.406` | `-28.51%` | `-72.98%` | `0.986` | `9%` | `+1.59% ± 2.05%` (`37.4%`) |
| `grid-yield-curve-steep-trend` | rejected | `2010–2026` | `+5.48%` | `12.71%` | `+0.373` | `+0.551` | `-30.55%` | `-40.56%` | `0.933` | `9%` | `-0.96% ± 2.51%` (`34.4%`) |
| `grid-vol-managed-long-trend` | rejected | `2010–2026` | `+5.41%` | `13.62%` | `+0.350` | `+0.551` | `-30.55%` | `-40.56%` | `0.921` | `9%` | `-1.59% ± 2.55%` (`38.8%`) |
| `grid-vgt-electrification-vs-tech-duel` | rejected | `2004–2026` | `+5.56%` | `14.73%` | `+0.330` | `+0.569` | `-30.52%` | `-54.65%` | `0.939` | `16%` | `-1.01% ± 2.13%` (`53.1%`) |
| `grid-qqq-grid-vs-nasdaq-duel` | **candidate** | `2000–2026` | `+5.49%` | `14.10%` | **`+0.327`** | `+0.289` | `-32.23%` | `-82.96%` | `0.955` | `14%` | `-0.52% ± 1.82%` (`51.9%`) |
| `grid-vix-calm-regime-trend` | rejected | `2010–2026` | `+4.50%` | `12.37%` | `+0.292` | `+0.551` | `-27.57%` | `-40.56%` | `0.881` | `12%` | `-0.60% ± 2.61%` (`24.9%`) |
| `grid-tlt-capex-duration-barbell` | rejected | `2003–2026` | `+4.06%` | `11.01%` | `+0.265` | `+0.410` | `-28.43%` | `-31.11%` | `0.901` | `9%` | `+1.37% ± 2.19%` (`8.2%`) |
| `grid-short-term-momentum-weekly` | rejected | `2010–2026` | `+3.20%` | `12.28%` | `+0.202` | `+0.543` | `-28.01%` | `-40.56%` | `0.796` | `29%` | `-2.55% ± 2.41%` (`30.6%`) |

*Note: Multi-asset backtests begin when the earlier ticker starts trading and add `GRID` on its `2009-11-17` launch (`#1422`). None of the ten strategies passed StepM on alpha at 10% FWER or qualified for the shared pool (`null p = 0.584–1.000`).*

### `GRID` Live-Era Slice (`2009-11-17` to `2026-12-24`, `17.1` Years)

Isolating the period when `GRID` itself is live removes pre-2009 single-asset behavior from the multi-asset pairings and shows how each strategy actually compounded alongside `GRID`:

| Strategy | Live Net CAGR | Live Vol | Live Max DD | Live BM CAGR | Avg Exposure | Volume-Capped Days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `grid-smh-power-vs-silicon-duel` | **`+8.69%`** | `15.24%` | `-28.51%` | `+20.07%` | `0.45` | `224` |
| `grid-qqq-grid-vs-nasdaq-duel` | `+7.04%` | `15.72%` | `-32.23%` | `+15.56%` | `0.61` | `227` |
| `grid-gld-infrastructure-gold-barbell` | `+6.54%` | `12.08%` | `-27.76%` | `+9.74%` | `0.59` | `570` |
| `grid-pwr-etf-vs-leader-duel` | `+6.54%` | `15.15%` | `-39.10%` | `+18.96%` | `0.37` | `442` |
| `grid-vgt-electrification-vs-tech-duel` | `+6.49%` | `15.69%` | `-30.52%` | `+15.92%` | `0.68` | `177` |
| `grid-tlt-capex-duration-barbell` | `+5.52%` | `11.88%` | `-28.43%` | `+8.12%` | `0.59` | `278` |
| `grid-yield-curve-steep-trend` | `+5.49%` | `12.72%` | `-30.55%` | `+11.80%` | `0.49` | `286` |
| `grid-vol-managed-long-trend` | `+5.42%` | `13.63%` | `-30.55%` | `+11.80%` | `0.58` | `263` |
| `grid-vix-calm-regime-trend` | `+4.51%` | `12.38%` | `-27.57%` | `+11.80%` | `0.54` | `259` |
| `grid-short-term-momentum-weekly` | `+3.20%` | `12.28%` | `-28.01%` | `+11.70%` | `0.52` | `488` |

---

## 5. Deep Dive Into What Worked—and Why Single-Ticker Timing Failed (`0/4`)

### A. Why Every Single-Ticker `GRID` Rule Failed

On paper, `GRID` looks like a textbook candidate for volatility-managed trend following: `23.49%` volatility, `0.161–0.182` absolute-return autocorrelation, a `-40.56%` drawdown, and a dramatic `-1.118%/d` stressed-VIX cliff. Yet all four standalone rules (`grid-yield-curve-steep-trend`, `grid-vol-managed-long-trend`, `grid-vix-calm-regime-trend`, and `grid-short-term-momentum-weekly`) were **rejected**, trailing buy-and-hold `GRID` by `0.18` to `0.34` Sharpe points and giving up more than half of `GRID`'s compound return (`+3.20%` to `+5.48%/yr` versus `+11.78%/yr`).

Three concrete mechanisms drove that failure:

1. **V-shaped industrial rebounds punish slow exits.** When `GRID` crashed `-40.56%` in February–March 2020, it took only `140` calendar days to reclaim its peak and finished `2020` up `+48.84%`. Monthly 200-day trend (`grid-vol-managed-long-trend`) and `VIXCLS < 25` gating (`grid-vix-calm-regime-trend`) cut peak drawdown to `-30.55%` and `-27.57%`, respectively, but they exited after the initial drop and sat in T-bills while volatility remained elevated during the strongest rebound months.
2. **Faster weekly momentum walks straight into mean reversion and spreads.** Shortening the signal to 63 days on a weekly clock (`grid-short-term-momentum-weekly`) produced the worst result in the entire suite: `+3.20%/yr`, Sharpe `+0.202`, DSR `0.796`, FF5+Mom alpha `-2.55% ± 2.41%`, and **`29%` of gross Sharpe lost to trading costs**. `GRID`'s negative lag-1 daily autocorrelation (`-0.039`, `2.6` standard errors below zero) combined with `13 bps` spreads turns fast trend rules into whipsaw machines.
3. **Early-life volume caps starved exposure.** Between `2010` and `2019`, `GRID` traded far fewer shares than its current `525,250`-share median. The simulator's volume cap clipped `GRID` fills on `259` to `488` days in the single-ticker runs, dragging average exposure down to `0.49–0.58`. Anyone deploying a systematic timing rule on a thematic ETF must distinguish between today's `\$9.75B` liquidity and the thin market that generated its earlier price tape.

### B. Why Gold Beat Treasuries as `GRID`'s Defensive Partner

The sharpest cross-asset contrast in the suite is between the two defensive barbells motivated by Andonov, Kräussl, and Rauh (2021):

- **`grid-gld-infrastructure-gold-barbell` (Candidate, #1 Sharpe `+0.573`):** `+7.99%/yr` net at `12.16%` volatility, `-27.76%` drawdown, DSR `0.996`, `9%` cost drag, and **`+4.74% ± 2.44%` FF5+Mom alpha** at just **`12.2%` $R^2$** (`0.18` market beta, `0.17` momentum loading).
- **`grid-tlt-capex-duration-barbell` (Rejected, #9 Sharpe `+0.265`):** `+4.06%/yr` net at `11.01%` volatility, `-28.43%` drawdown, DSR `0.901`, and only `+1.37% ± 2.19%` alpha (`8.2%` $R^2$).

Both barbells carry nearly identical volatility (`11%–12%`), drawdown (`~28%`), exposure (`0.59`), and cost drag (`9%`), yet the gold barbell doubled the Treasury barbell's net Sharpe (`+0.573` vs. `+0.265`). The economic reason is straightforward: `GRID` is a physical-capex and electrification basket whose macro nemesis is **stagflation and monetary tightening** (`2018`, `2022`, late `2026`). During rate-hiking shocks, long-duration Treasuries (`TLT`) fall *alongside* equities, leaving the `TLT` barbell stuck in T-bills or bruised bonds. Gold (`GLD`, `0.145` correlation to `GRID`) thrived in both the `2008–2011` crisis and the `2022–2026` inflation/fiscal-deficit regime, giving the dual-momentum switch a genuine real-asset refuge.

### C. Power vs. Silicon (`SMH`, `QQQ`, `VGT`) and the ETF-vs.-Leader Duel (`PWR`)

Testing Sadorsky's (2012) clean-energy-and-technology linkage across three tech benchmarks produced an instructive split:

- **`grid-smh-power-vs-silicon-duel` (Candidate, Sharpe `+0.431`, live `+8.69%/yr`):** Pairing `GRID` with `SMH` beat `1/N` on Sharpe (`+0.431` vs. `+0.406`), slashed max drawdown from `-72.98%` to `-28.51%`, kept cost drag to `9%`, and delivered the **highest live-era compound return (`+8.69%/yr`)** of all ten strategies. Alternating between AI silicon (`SMH`) and AI power infrastructure (`GRID`) captured leadership rotations cleanly.
- **`grid-qqq-grid-vs-nasdaq-duel` (Candidate, Sharpe `+0.327`, live `+7.04%/yr`):** Barely cleared DSR (`0.955`) while beating `1/N` Sharpe (`+0.327` vs. `+0.289`) and cutting `1/N`'s `-82.96%` dot-com drawdown to `-32.23%`, though FF5+Mom alpha was slightly negative (`-0.52% ± 1.82%`, `51.9%` $R^2$).
- **`grid-vgt-electrification-vs-tech-duel` (Rejected, Sharpe `+0.330`, DSR `0.939`):** Because `VGT` launched in `2004` (after the 2000–2002 tech crash), its `1/N` benchmark enjoyed a `+0.569` Sharpe (`+15.92%/yr` live). Switching between `GRID` and `VGT` incurred `16%` cost drag and negative alpha (`-1.01% ± 2.13%`, `53.1%` $R^2$).
- **`grid-pwr-etf-vs-leader-duel` (Candidate, #2 Sharpe `+0.465`):** Pitting `GRID` against its largest pure-play holding (`PWR`, Quanta Services) beat `1/N` Sharpe (`+0.465` vs. `+0.430`), cut `1/N`'s catastrophic `-97.07%` 2000–2002 crash to `-46.89%`, and posted `+2.51% ± 2.40%` FF5+Mom alpha at `9%` cost drag.

### D. The Honest Statistical Caveat: Zero StepM Passes, Zero Shared-Pool Qualifiers

Even the four `candidate` strategies come with a sobering statistical check. **None of the ten strategies passed StepM on alpha at 10% family-wise error**, and **none qualified for the shared pool** (in-market null `p`-values ranged from `0.584` for `grid-gld-infrastructure-gold-barbell` to `1.000` for `grid-vgt-electrification-vs-tech-duel`). Furthermore, every multi-asset strategy trailed its static `1/N` benchmark on raw compound return during the 2009–2026 bull market because volatility targeting (`12%–15%`) and cash gates held average exposure to `0.37–0.68`. Their value lies in **drawdown compression and factor diversification**—especially `grid-gld-infrastructure-gold-barbell`'s `0.18` market beta and `grid-smh-power-vs-silicon-duel`'s `-28.51%` vs. `-72.98%` crash cap—not in beating a levered bull-market benchmark on raw CAGR.

---

## 6. Practical Takeaways for Using `GRID`

1. **Treat `GRID` as global industrial capex, not a defensive utility.** Its `60%–65%` Industrials weight, European switchgear/cable exposure, `23.49%` volatility, and `-40.56%` COVID drawdown confirm Andonov, Kräussl, and Rauh (2021). Size it as cyclical equity.
2. **Do not trade standalone `GRID` trend or VIX timers.** All four single-ticker rules (`0/4`) were rejected. Fast weekly rules lose `29%` of gross Sharpe to spreads and mean reversion; slow monthly rules miss `GRID`'s violent V-shaped recoveries.
3. **Pair `GRID` with gold (`GLD`) or silicon (`SMH`), not long Treasuries (`TLT`).** Among the ten strategies tested, `grid-gld-infrastructure-gold-barbell` (`+0.573` Sharpe, `+4.74%` FF5+Mom alpha, `0.18` market beta) and `grid-smh-power-vs-silicon-duel` (`+0.431` Sharpe, `+8.69%/yr` live, `-28.51%` max drawdown) provide the cleanest risk-adjusted roles for `GRID` inside a broader portfolio.
4. **Watch the `2027` calendar.** `GRID` enters `2027` down `18.54%` from its `2026-05-11` high, with First Trust's contractual `0.70%` fee cap expiring `2027-01-31` and the next semi-annual `QGRD` reconstitution taking effect `2027-03-22`.
