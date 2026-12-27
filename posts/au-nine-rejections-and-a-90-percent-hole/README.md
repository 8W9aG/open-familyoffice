# Nine Rejections and a 90 Percent Hole: Why Volatility Targeting Breaks on AngloGold Ashanti (AU)

Published 2026-12-27.

Most equity deep dives in this repository end with a cluster of surviving trend or barbell strategies. AngloGold Ashanti plc (`AU`) did the opposite. Across ten literature-grounded systematic strategies spanning up to 33 years of daily data through `2026-12-24`, **nine failed the test harness and zero passed `StepM`**. Only one strategy, a monthly dual-momentum barbell pairing `AU` with `SPY`, survived as a `candidate`. Even that lone survivor trailed a simple 50/50 buy-and-hold benchmark on net Sharpe ratio (`+0.429` versus `+0.451`).

That 1-for-10 rejection rate is not an accident. It is a direct empirical confirmation of three classic papers on gold, gold miners, and inflation regimes. When you apply standard equity risk controls to a 49.77%-volatility gold producer with positive return skew (`+0.64`) and a 1.73 beta to bullion, volatility targeting cuts your position right when the stock earns its living.

---

## 1. Anatomy of AngloGold Ashanti (`AU`)

AngloGold Ashanti plc is a global senior gold producer incorporated in the United Kingdom, with corporate headquarters in Denver, Colorado, and a registered office in London. In September 2023, the company redomiciled from South Africa and moved its primary ordinary-share listing to the NYSE under `AU` (CIK `1973832`, SIC `1040`). It files Form 20-F annual reports and Form 6-K current reports under IFRS as a foreign private issuer.

Its operating portfolio spans three regions:

- **Africa:** Geita (Tanzania), Obuasi and Iduapriem (Ghana), Siguiri (Guinea), and Sukari (Egypt, acquired via Centamin).
- **Australia:** Sunrise Dam and Tropicana.
- **Americas:** Cuiabá and Serra Grande (Brazil), Cerro Vanguardia (Argentina), and the Beatty Gold District development pipeline in Nevada.

For full-year 2026, management reaffirmed production guidance of 2.80 million to 3.17 million ounces at all-in sustaining costs (AISC) of \$1,780 to \$1,990 per ounce. On `2026-11-05`, the Q3 2026 Form 6-K reported \$722 million in quarterly free cash flow, approximately \$1.26 billion in net cash, a \$361 million interim dividend (\$0.71 per share), and continued backing from a \$2 billion buyback authorization approved in July 2026. On that earnings session, `AU` rose `+0.74%`, beating `SPY` by `+5.15%`.

Despite strong free cash flow and \$4.32 per share in 2026 dividends (a 5.67% trailing cash yield at the `2026-12-24` close of \$76.19), the stock endured a brutal intra-year swing. After peaking at \$128.26 on `2026-03-02`, `AU` dropped 43.5% to \$72.43 on `2026-11-20`. It finished `2026-12-24` down `-6.62%` year to date and `-18.16%` in Q4 on 2.49 million median daily shares (\$238.25 million median daily dollar volume).

CEO Alberto Calderon (appointed September 2021, formerly CEO of Orica and BHP executive), CFO Gillian Doran (appointed September 2023, formerly Rio Tinto and Alcoa), and Chair Jochen Tilk (Chair since May 2024, formerly CEO of PotashCorp and Executive Chair of Nutrien) lead the company. Our `sec-insiders` dataset for CIK `1973832` records five Form 4 aggregate rows between `2026-05-12` and `2026-12-04`, showing zero open-market purchases and 19,422 shares sold (\$1.49 million aggregate value).

---

## 2. Twenty-Eight Years in the Numbers

Running `scripts/ticker_profile.py AU` across `1998-08-05` to `2026-12-24` (7,142 daily bars, zero gaps longer than the seven-day 2001-09-11 closure) reveals an asset that violates almost every standard large-cap equity intuition:

| Profile metric (`AU`, `1998-08-05` to `2026-12-24`) | Measured value |
| --- | ---: |
| Annualized return | +6.67% |
| Annualized volatility | 49.77% |
| Sharpe ratio (over `DTB3`) | 0.33 ± 0.19 |
| Maximum drawdown | -90.13% (`2006-01-31` to `2015-08-05`) |
| Drawdown recovery time | 3,600 trading days (over 14 years) |
| Daily skewness / kurtosis | +0.64 / 11.84 |
| Hill tail exponent (lower / upper) | 3.02 ± 0.16 / 3.09 ± 0.16 |
| Raw autocorrelation (lag 1 / 5 / 21) | -0.018 / -0.024 / -0.020 |
| Absolute autocorrelation (lag 1 / 5 / 21) | 0.150 / 0.173 / 0.136 |
| Correlation / beta to `GLD` (5,559d) | 0.629 / 1.73 ± 0.06 |
| Correlation / beta to `SPY` (7,141d) | 0.195 / 0.50 ± 0.07 |
| Correlation / beta to `AGG` (5,847d) | 0.184 / 1.78 ± 0.22 |

Four statistical properties govern everything that happened in our backtests:

1. **A fourteen-year hole.** Buy-and-hold investors who entered near `2006-01-31` lost 90.13% by `2015-08-05` and waited 3,600 trading days for a full total-return recovery.
2. **Positive daily skew (`+0.64`).** Most large-cap equities display negative skew because crashes arrive faster than rallies. `AU` does the opposite. Explosive gold-bull spikes generate right-tail gains that carry the 28-year compound return.
3. **Inverted VIX macro behavior.** Under the repo's four `(VIXCLS, T10Y2Y)` macro conditions, `AU` actually averaged `-0.024%` per day (SE `0.054%`, std `2.881%`) in calm Condition 1 (40.3% of days). In elevated-volatility Condition 2 (39.6% of days), it averaged `+0.162%` per day (SE `0.060%`, std `3.176%`).
4. **Genuine equity diversification with gold leverage.** A `0.195` correlation to `SPY` makes `AU` one of the lowest-correlation NYSE stocks in the registry, while its `1.73 ± 0.06` beta to `GLD` confirms heavy operating leverage to bullion.

---

## 3. What the Literature Predicts

Before writing a single strategy YAML, we reviewed three foundational papers in `docs/literature/`:

- **Operating leverage to bullion ([gold-mining-stock-price-exposure.md](../../docs/literature/gold-mining-stock-price-exposure.md)).** Tufano (1998, *The Journal of Finance*) studied 48 North American gold miners from 1990 to 1994 and found a mean gold beta of 2.21 (median 2.09). Fixed mining costs amplify gold rallies into net margins, while hedging and diversification reduce gold beta. `AU`'s realized 1.73 beta to `GLD` matches this mechanism.
- **Inverted volatility asymmetry ([asymmetric-volatility-gold.md](../../docs/literature/asymmetric-volatility-gold.md), closing `#3343`).** Baur (2012, *The Journal of Alternative Investments*) estimated GJR-GARCH models on gold from 1979 to 2011 and found a negative asymmetry parameter. Positive gold shocks raise volatility more than negative shocks of equal size. That inverted asymmetry warns that inverse-volatility targeting will shrink exposure during upside rallies.
- **Inflation regimes and hindsight peaks ([best-strategies-inflationary-times.md](../../docs/literature/best-strategies-inflationary-times.md), closing `#2704`).** Neville, Draaisma, Funnell, Harvey, and Van Hemert (2021, *The Journal of Portfolio Management*) analyzed 1926 to 2020 across the U.S., UK, and Japan. During the eight U.S. inflationary regimes (CPI at or above 5%), broad commodities averaged roughly `+14%` real per year and gold delivered strong real gains, while U.S. equities (`-7%`) and long Treasuries (`-8%`) lost real value. However, identifying CPI peaks uses hindsight, which breaks naive macro-gated exits in live trading.

---

## 4. Ten Systematic Strategies Tested on `AU`

We built ten `au-*` strategies covering six cross-asset dual-momentum barbells (`SPY`, `GLD`, `QQQ`, `FCX`, `TLT`, `SLV`), three single-name trend and macro-regime filters (volatility-managed trend, `VIXCLS > 15` stress haven, and `DFII10 < 1.5%` real-yield gate), and one pre-registered short-term dip-buying falsification test. Every strategy ran through `scripts/backtest.py` with realistic costs, `DTB3` cash yield, Deflated Sharpe Ratio (DSR), `StepM`, Fama-French 5-factor plus momentum (`FF5 + Mom`), and out-of-sample splits.

| Strategy | Verdict | Span (bars) | Net ret | Vol | Net Sharpe | Bench Sharpe | Net DD | Bench DD | DSR | FF5+Mom alpha |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `au-spy-gold-equity-barbell` | **candidate** | 1993–2026 (8,322) | +7.40% | 14.03% | **+0.429** | +0.451 (1/N) | -31.97% | -60.45% | **0.993** | -0.37% ± 1.87% |
| `au-gld-miner-bullion-duel` | rejected | 1999–2026 (6,935) | +4.98% | 12.86% | +0.286 | +0.393 (1/N) | -44.84% | -72.49% | 0.933 | +2.73% ± 2.40% |
| `au-qqq-gold-tech-barbell` | rejected | 1999–2026 (6,935) | +4.73% | 15.00% | +0.263 | +0.424 (1/N) | -34.37% | -61.50% | 0.917 | -0.80% ± 2.24% |
| `au-vix-stress-haven-trend` | rejected | 1999–2026 (7,013) | +3.81% | 9.30% | +0.226 | +0.339 (B&H) | **-26.75%** | -90.22% | 0.884 | +1.48% ± 1.77% |
| `au-fcx-gold-copper-metals-duel` | rejected | 1996–2026 (7,712) | +4.14% | 12.77% | +0.198 | +0.301 (1/N) | -37.30% | -87.92% | 0.864 | +0.21% ± 2.13% |
| `au-vol-managed-long-trend` | rejected | 1999–2026 (7,013) | +2.85% | 10.87% | +0.123 | +0.339 (B&H) | -29.62% | -90.22% | 0.741 | +0.55% ± 2.06% |
| `au-tlt-gold-duration-barbell` | rejected | 1999–2026 (6,935) | +2.74% | 12.67% | +0.116 | +0.313 (1/N) | -41.47% | -62.25% | 0.729 | +1.55% ± 2.30% |
| `au-slv-gold-miner-silver-duel` | rejected | 1999–2026 (6,935) | +1.49% | 12.84% | +0.020 | +0.355 (1/N) | -58.04% | -80.91% | 0.541 | -1.27% ± 2.46% |
| `au-real-yield-regime-trend` | rejected | 2003–2026 (6,031) | +0.48% | 7.48% | -0.138 | +0.304 (B&H) | -28.77% | -90.22% | 0.250 | -1.33% ± 1.55% |
| `au-short-term-pullback-trend` | rejected | 1999–2026 (6,940) | -4.70% | 7.66% | **-0.853** | +0.344 (B&H) | -78.98% | -90.22% | 0.000 | -7.12% ± 1.42% |

Zero strategies passed `StepM`. Every single strategy trailed its buy-and-hold or 1/N benchmark on full-sample net Sharpe ratio. Yet every single trend or rotation rule cut maximum drawdown dramatically, in several cases by more than 50 percentage points.

---

## 5. Five Structural Lessons From the Backtests

### A. Volatility targeting proved Baur (2012) the hard way

Compare `au-vol-managed-long-trend` against buy-and-hold `AU` over `1999-02-09` to `2026-12-24`. Holding `AU` whenever trailing 126-day return was positive and scaling to a 15% annualized volatility target slashed maximum drawdown from `-90.22%` to `-29.62%`. That 60.6 percentage point drawdown reduction looks impressive in isolation.

Yet net annualized return collapsed from `+6.56%` to `+2.85%`, and net Sharpe fell from `+0.339` to `+0.123` (DSR `0.741`, rejected). Why did a standard volatility target fail so badly? Because `AU` has 49.77% baseline volatility and positive skew (`+0.64`). When gold enters a parabolic bull leg, volatility expands alongside rising prices, exactly as Baur (2012) documented. A 15% volatility cap forces the portfolio down to roughly 20%–30% notional exposure right in the middle of the rally that pays for years of sideways chop.

### B. The VIX stress-haven filter beat unfiltered trend, yet still missed DSR

The repo's ticker profile flagged an unusual pattern: `AU` lost money in calm Condition 1 (`-0.024%/day`) and made money in stressed Condition 2 (`+0.162%/day`). We tested that directly in `au-vix-stress-haven-trend` by requiring `VIXCLS > 15` alongside the same 126-day trend gate and 15% vol target.

The filter worked relative to unfiltered trend. Net Sharpe nearly doubled from `+0.123` to `+0.226`, annualized return rose from `+2.85%` to `+3.81%`, and maximum drawdown tightened to `-26.75%`, the best drawdown control of all ten strategies. Even more striking, in the post-2011 out-of-sample window (`3,767` days after Baur's sample end), `au-vix-stress-haven-trend` posted a Sharpe of `+0.477` versus `+0.356` for buy-and-hold `AU`, while spending only 36.5% of days in the market. Still, full-sample DSR landed at `0.884` against the `0.95` bar, earning a clean rejection.

### C. Why `AU` plus `SPY` was the lone survivor

`au-spy-gold-equity-barbell` was the only strategy to clear DSR (`0.993`) and earn `candidate` status. Over 8,322 sessions (`1993-12-02` to `2026-12-24`), it returned `+7.40%` per year at 14.03% volatility (`+0.429` Sharpe) with a `-31.97%` maximum drawdown, nearly halving the `-60.45%` drawdown of 1/N `AU`/`SPY`.

Its secret was not `AU` alpha (FF5+Mom alpha was `-0.37% ± 1.87%`). It was low correlation (`0.195`). When `AU` entered its 2006–2015 collapse, the 126-day score rotated cleanly into `SPY`. Before 2021, the strategy beat 1/N (`+0.619` versus `+0.493` Sharpe). After 2020, however, 1/N surged (`+0.850` versus `+0.635`) as both equities and gold rallied concurrently and the 15% vol target damped exposure.

### D. The real-yield regime break of 2024–2026

For two decades, buying gold when 10-year TIPS real yields (`DFII10`) sat low was textbook macro wisdom. `au-real-yield-regime-trend` (`DFII10 < 1.5%` and 126-day trend positive) tested that rule over 6,031 sessions (`2003-01-07` to `2026-12-24`). It returned just `+0.48%` per year (`-0.138` Sharpe, DSR `0.250`, rejected).

The out-of-sample split tells the whole story. After `2020-12-31`, buy-and-hold `AU` delivered a `+0.687` Sharpe ratio while `au-real-yield-regime-trend` limped along at `+0.131`. Central-bank gold accumulation and fiscal deficits drove gold and `AU` sharply higher in 2024–2026 even while `DFII10` held above 1.5%–2.0%. A static real-yield ceiling kept the strategy sitting in T-bills through the exact structural rally it was meant to catch.

### E. Dip-buying a 50%-volatility miner is pure poison

`au-short-term-pullback-trend` served as our pre-registered falsification test, exploiting `AU`'s negative lag-1 (`-0.018`) and lag-5 (`-0.024`) autocorrelation by buying five-day dips inside 200-day uptrends. It lost `-4.70%` per year (`-0.853` Sharpe, `-78.98%` maximum drawdown, DSR `0.000`, FF5+Mom alpha `-7.12% ± 1.42%`). When a leveraged gold producer drops sharply over five days, it often signals a regime break in bullion or mine-specific trouble rather than benign mean reversion.

---

## 6. Bottom Line for Portfolio Construction

The ten tests leave an unusually clear verdict on AngloGold Ashanti (`AU`):

1. **Treat `AU` as a low-correlation portfolio sleeve, not a standalone timing vehicle.** Every standalone timing rule on `AU` failed DSR and trailed buy-and-hold Sharpe. Its real value lies in its `0.195` correlation to `SPY`, which powered the lone surviving `candidate` (`au-spy-gold-equity-barbell`) and cut 1/N drawdown nearly in half.
2. **Respect inverted volatility asymmetry.** Applying tight equity-style volatility targets (15%) to a 50%-volatility, positively skewed gold miner protects against `-90%` crashes but forfeits the parabolic upside tail. Future gold-miner research should test uncapped or trend-only sizing, or pair `AU` inside a broader multi-asset commodity basket rather than scaling `AU` down when gold wakes up.
3. **Never hard-code a static real-yield ceiling.** The 2024–2026 decoupling between gold and `DFII10` proved that macro thresholds calibrated to 2003–2021 can lock a strategy out of a secular commodity bull market.
