# One Hundred Ten Robots, Nineteen Basis Points Wide: Stress-Testing ROBT Through the AI Boom

Published 2026-12-28.

Buying an artificial intelligence and robotics ETF in early 2018 sounded like the easiest thematic trade of the decade. Over the next eight and a half years, generative AI reshaped corporate capital spending, data-center silicon became the world's most valuable equity trade, and mega-cap technology compounded at historic rates. Yet the First Trust Nasdaq Artificial Intelligence and Robotics ETF (`ROBT`) returned just `7.23%` a year at `25.76%` annualized volatility, a Sharpe ratio of `0.29 ± 0.34` over three-month Treasury bills, while enduring a `-44.47%` drawdown that took `1,326` calendar days to recover.

Over the exact same `2018-03-05` to `2026-12-24` window, `SPY` compounded at `13.17%`, `QQQ` compounded at `17.12%`, and `SMH` compounded at `27.26%`. `ROBT` carried a `1.18 ± 0.03` beta to `SPY` and a `0.877` daily correlation to `QQQ`, yet delivered less than half of `QQQ`'s return and barely a quarter of `SMH`'s. That gap is not random noise. It is the predictable consequence of three structural forces: tiered modified equal-weighting, a `0.65%` expense ratio, and a `19 bps` median bid-ask spread.

To test whether systematic rules can extract usable risk-adjusted returns from `ROBT`, we onboarded the ticker into the open-familyoffice store (`2,216` daily bars through `2026-12-24`), reviewed three foundational finance papers alongside existing thematic-ETF literature, compiled a quarterly research report (`docs/tickers/ROBT.md`), and backtested ten distinct systematic strategies. Four strategies earned `candidate` status, two cleared StepM on alpha, six failed outright, and zero qualified for the shared pool. Every single-ticker timing rule on `ROBT` lost to buy-and-hold after costs.

## 1. Index Architecture, Tax Status, and the 19-Basis-Point Friction

`ROBT` launched on `2018-02-21` (CUSIP `33738R720`, ISIN `US33738R7200`) under First Trust Advisors L.P. and tracks the Nasdaq CTA Artificial Intelligence & Robotics Index (`NQROBO`). Rather than weighting companies by market capitalization, the Consumer Technology Association assigns global stocks into three tiers: Engagers (`60%` target weight), Enablers (`25%`), and Enhancers (`15%`). Constituents are equal-weighted inside each tier, reconstituted semi-annually, and rebalanced quarterly after the third Friday of March, June, September, and December.

As of `2026-12-24`, `ROBT` holds `\$698.54M` in net assets across `110` equity positions, concentrated in technology (`~54%`) and industrials (`~23%`), with smaller weights in healthcare and consumer cyclicals. Equal-weighting inside tiers dilutes mega-cap AI infrastructure leaders down to the same ~`1%–2%` slot as smaller robotics and software firms. That design explains why `ROBT` shares a `0.856` daily correlation with the Russell 2000 (`IWM`) alongside its `0.877` correlation with `QQQ`.

The microstructure friction matters just as much as the weighting scheme:

- **Expense ratio:** `0.65%` a year, roughly seven to twenty times the fee of broad U.S. index ETFs.
- **Trading liquidity:** 252-day median daily volume is `49,550` shares, or `\$2.64M` per session.
- **Bid-ask spread:** First Trust reports a `0.19%` (`19 bps`) 30-day median bid-ask spread, nearly ten times wider than liquid core ETFs (`1–2 bps`).
- **Tax and UK reporting-fund status:** `ROBT` is a U.S.-domiciled RIC ETF paying semi-annual distributions in June and December. HMRC's approved offshore reporting-fund list includes `US33738R7200` with effect from `2020-10-01` (the start of its fiscal year ending `09/30`), so UK disposals of post-October 2020 holdings qualify for capital gains tax rather than offshore income gains (`open_familyoffice/offshore_funds/__init__.py`).

## 2. What the Academic Literature Predicts

Four peer-reviewed studies predict `ROBT`'s exact empirical struggles before a single backtest runs:

1. **Thematic launch timing (`docs/literature/etf-competition-for-attention.md`):** Ben-David, Franzoni, Kim, and Moussawi (2023, *RFS*) show that specialized ETFs launch after underlying themes become popular and overvalued, underperforming broad benchmarks by roughly `30%` risk-adjusted over their first five years. `ROBT` launched in February 2018 during the first wave of machine-learning hype and spent `2021–2025` underwater from its February 2021 peak.
2. **Superstar-firm concentration (`docs/literature/ai-investment-firm-growth.md`):** Babina, Fedyk, He, and Hodson (2024, *JFE*) analyze `535 million` employee resumes and `180 million` job postings and find that a one-standard-deviation rise in firm AI investment lifts sales by `19.5%`, employment by `18.1%`, and valuation by `22.3%`. Crucially, those product-innovation gains concentrate disproportionately in ex-ante large superstar firms. Equal-weighting `110` mid- and small-cap stocks inside `ROBT` systematically sells winners every quarter to fund laggards.
3. **Automation substitution and cyclicality (`docs/literature/labor-technology-substitution.md`):** Zhang (2019, *JF*) shows that firms with high routine-task labor hold an automation replacement option that hedges downturns and lowers expected stock returns by `3.1%` a year (`11.02%` vs. `14.11%`). Meanwhile, the vendors selling automation hardware and software depend heavily on corporate capital-spending cycles.
4. **Displacement risk in growth baskets (`docs/literature/displacement-risk-asset-returns.md`):** Gârleanu, Kogan, and Panageas (2012, *JFE*) demonstrate that innovation-heavy growth equities hedge technological displacement risk and therefore carry lower equilibrium expected returns than value incumbents. Pástor and Veronesi (2009, `docs/literature/technological-revolutions-stock-prices.md`) add that beta and volatility peak as technological adoption moves from niche novelty to systematic macro risk.

## 3. Anatomy of the Tape (2018–2026) and Q4 2026 Whiplash

`ROBT`'s `2,216`-bar Yahoo Finance tape (`2018-03-05` to `2026-12-24`) reveals a volatile, fat-tailed, negatively skewed series:

- **Distribution:** Daily skew `-0.31`, kurtosis `9.28` (normal = `3`), Hill tail exponent `3.01 ± 0.29` lower and `3.29 ± 0.31` upper.
- **Autocorrelation:** Statistically significant daily mean reversion at lag 1 (`-0.050` vs. Bartlett SE `0.021`), paired with strong volatility clustering (`0.214` absolute lag-1 autocorrelation and `0.212` at lag 5).
- **Calendar swings:** Annual returns bounced from `-14.43%` (2018) to `+34.28%` (2019), `+46.18%` (2020), `+9.91%` (2021), `-34.94%` (2022), `+27.77%` (2023), `-0.41%` (2024 — dead flat during the peak mega-cap AI surge), `+15.16%` (2025), and `+5.08%` (2026 YTD).
- **Volatility-regime cliff:** Across `VIXCLS` and `T10Y2Y` regimes, `ROBT` averages `+0.119%/day` (`1.29%` daily std) in Condition 1 and `+0.062%/day` (`1.48%` std) in Condition 2 (`96.4%` of days combined). In stressed Conditions 3 and 4 (`3.5%` of days), returns collapse to `-0.896%/day` (`3.58%` std) and `-0.735%/day` (`4.58%` std).
- **Peer correlations:** Full-sample daily correlation is `0.877` with `QQQ`, `0.874` with `SPY` (`beta 1.18 ± 0.03`), `0.856` with `IWM`, `0.817` with `SMH`, `0.327` with `BTC-USD`, `0.195` with `GLD`, `0.188` with `AGG`, and `-0.054` with `TLT`.

Q4 2026 illustrated `ROBT`'s whipsaw dynamics in miniature. After touching an all-time closing high of `\$61.06` on `2026-10-05` (`+1.45%`, `+0.77%` vs. `SPY`), `ROBT` dropped `8.00%` over the quarter to close `2026-12-24` at `\$54.47` (`-10.75%` below its peak). Following the FOMC's `2026-10-28` hold at `3.75%–4.00%`, `ROBT` fell `-4.17%` on `2026-10-30` and plunged `-5.93%` (`-1.52%` vs. `SPY`) on `2026-11-05` during the post-midterm AI and semiconductor selloff. Mid-November brought extreme two-way volatility around Nvidia's Q3 FY27 earnings and governance turmoil: `-5.64%` on `2026-11-20` followed immediately by `+6.14%` on `2026-11-23`. After the FOMC's unanimous `2026-12-09` rate hike to `4.00%–4.25%` (`+0.60%`), `ROBT` went ex-dividend on `2026-12-11` (`+0.79%`) and rose `+1.65%` on `2026-12-21` as the quarterly `NQROBO` rebalance took effect.

## 4. Ten Systematic Strategies Tested

We tested ten pre-registered rule specs (`registry/strategies/robt-*.yaml`) sequentially through `scripts/backtest.py` with `ROBT`'s `19 bps` spread, UK tax modeling (incorporating HMRC reporting-fund status from `2020-10-01`), three-month Treasury bill cash yield (`DTB3`), and full multiple-testing checks. Four strategies traded `ROBT` alone (`2018–2026`), and six paired `ROBT` in monthly dual-momentum switches against `SMH`, `VGT`, `QQQ`, `GLD`, `IWM`, and `TLT`.

| Strategy | Horizon | Span | Net/yr | Vol | Net SR | Max DD | BM SR | DSR | FF5+Mom Alpha | Cost Drag | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `robt-smh-silicon-vs-robotics-duel` | Monthly | 2001–2026 | +7.67% | 13.51% | +0.514 | -28.51% | +0.427 | 0.995 | +2.55% ± 2.04% | 6% | **candidate** |
| `robt-vgt-broad-tech-duel` | Monthly | 2004–2026 | +8.17% | 14.58% | +0.512 | -26.75% | +0.575 | 0.992 | +1.29% ± 2.01% | 8% | **candidate** |
| `robt-qqq-superstar-vs-thematic-duel` | Monthly | 2000–2026 | +7.52% | 13.98% | +0.479 | -24.29% | +0.308 | 0.994 | +1.60% ± 1.75% | 7% | **candidate** |
| `robt-gld-displacement-hedge-barbell` | Monthly | 2005–2026 | +5.85% | 11.16% | +0.410 | -38.57% | +0.478 | 0.970 | +3.98% ± 2.31% | 7% | **candidate** |
| `robt-iwm-small-cap-automation-duel` | Monthly | 2001–2026 | +4.25% | 13.14% | +0.248 | -25.76% | +0.410 | 0.896 | -1.04% ± 1.83% | 5% | rejected |
| `robt-yield-curve-steep-trend` | Monthly | 2019–2026 | +4.22% | 11.68% | +0.168 | -20.42% | +0.409 | 0.682 | -0.72% ± 3.69% | 10% | rejected |
| `robt-vol-managed-long-trend` | Monthly | 2019–2026 | +2.59% | 13.35% | +0.045 | -24.25% | +0.409 | 0.551 | -2.94% ± 4.02% | 15% | rejected |
| `robt-tlt-duration-barbell` | Monthly | 2003–2026 | +0.90% | 9.90% | -0.041 | -30.24% | +0.244 | 0.420 | +0.56% ± 1.92% | 14% | rejected |
| `robt-short-term-momentum-weekly` | Weekly | 2018–2026 | -1.13% | 10.74% | -0.303 | -41.60% | +0.302 | 0.188 | -5.05% ± 3.43% | 124% | rejected |
| `robt-vix-calm-regime-trend` | Weekly | 2018–2026 | -8.08% | 10.93% | -0.965 | -52.51% | +0.284 | 0.003 | -11.91% ± 3.54% | >100% | rejected |

## 5. Why Every Single-Ticker ROBT Strategy Failed

All four standalone `ROBT` rules (`0/4`) were rejected, and the failure modes split cleanly between weekly spread destruction and monthly trend whipsaw.

### Weekly Rebalancing Plus a 19-Basis-Point Spread Is Fatal

`robt-vix-calm-regime-trend` looked irresistible on the static profile table because `ROBT` lost `-0.74%` to `-0.90%/day` in stressed VIX regimes. In live simulation (`2018-09-05` to `2026-12-24`), gating weekly on `VIXCLS < 22` and 126-day trend produced a catastrophic `-8.08%/yr` net return, a `-0.965` Sharpe ratio, a `-52.51%` drawdown (worse than buy-and-hold's `-44.49%`), and `-11.91% ± 3.54%` FF5+momentum alpha. Even before costs, returns were negative. High-beta thematic ETFs stage their sharpest vertical rallies right after volatility spikes while `VIXCLS` still sits above `22`, so a calm-VIX gate sells the trough and buys back after the rebound.

`robt-short-term-momentum-weekly` confirmed the same friction from another angle. Trading a 21-day trend rule every week against `ROBT`'s negative daily lag-1 autocorrelation (`-0.050`) and `19 bps` spread yielded `-1.13%/yr` net, Sharpe `-0.303`, and `-41.60%` drawdown. Trading costs consumed `124%` of gross Sharpe, nearly four times Carver's one-third limit.

### Monthly Filters Cut Drawdowns But Starved Returns

Slowing down to monthly rebalancing cut cost drag to `10%–15%` and halved drawdowns, yet still failed to beat buy-and-hold:

- `robt-yield-curve-steep-trend` achieved the tightest maximum drawdown in the entire ten-strategy suite (`-20.42%` vs. `-44.49%` buy-and-hold), but requiring `T10Y2Y > 0` kept it in T-bills through the inverted-curve `2023` AI rebound, capping net return at `+4.22%/yr` (Sharpe `+0.168`, DSR `0.682`).
- `robt-vol-managed-long-trend` trimmed drawdown to `-24.25%` at `13.35%` volatility, but `ROBT`'s choppy `2021–2024` sideways-to-down range whipsawed the 200-day filter repeatedly, leaving net return at `+2.59%/yr` (Sharpe `+0.045`, DSR `0.551`).

## 6. Why Dual-Momentum Switches Cleared Candidate Status — and the Span Audit

Four of the six monthly two-ticker switches cleared `candidate` status, and two (`robt-smh-silicon-vs-robotics-duel` and `robt-qqq-superstar-vs-thematic-duel`) passed StepM on alpha:

- **`robt-smh-silicon-vs-robotics-duel` (Sharpe `+0.514`, StepM pass):** Beat `1/N`'s `+0.427` Sharpe while slashing maximum drawdown from `-72.98%` to `-28.51%`, with `6%` cost drag, `0.995` DSR, and `+2.55% ± 2.04%` FF5+momentum alpha ($R^2 = 38.1\%$).
- **`robt-vgt-broad-tech-duel` (Sharpe `+0.512`):** Delivered the highest full-sample net return (`+8.17%/yr`), halved `1/N`'s `-54.65%` drawdown to `-26.75%`, and cleared DSR (`0.992`), though it trailed `1/N`'s `+0.575` Sharpe and missed StepM.
- **`robt-qqq-superstar-vs-thematic-duel` (Sharpe `+0.479`, StepM pass):** Beat `1/N`'s `+0.308` Sharpe while collapsing maximum drawdown from `-82.96%` (dot-com crash) to `-24.29%`, clearing DSR (`0.994`) with `7%` cost drag and `+1.60% ± 1.75%` alpha.
- **`robt-gld-displacement-hedge-barbell` (Sharpe `+0.410`):** Posted the highest FF5+momentum alpha in the suite (`+3.98% ± 2.31%`) at just `5.7%` $R^2$ and `11.16%` volatility, clearing DSR (`0.970`) with `7%` cost drag.

### The Honest Span Audit: 2000–2026 vs. ROBT's Live Era (2018–2026)

A careful reader will notice that all four candidates begin in `2000–2005`, thirteen to eighteen years before `ROBT` listed on `2018-03-05`. During those pre-2018 years, the backtest holds only the earlier-listed partner (`SMH`, `VGT`, `QQQ`, or `GLD`) or T-bills (`#1422`). To isolate what actually happened once `ROBT` entered the universe, we extracted exact post-`2018-03-05` compounded returns, volatilities, and drawdowns from `backtests/robt-*.json`:

| Strategy | Post-2018 Net/yr | Post-2018 Vol | Post-2018 DD | Post-2018 1/N/yr | Post-2018 1/N Vol | Post-2018 1/N DD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `robt-smh-silicon-vs-robotics-duel` | +11.87% | 15.8% | -20.6% | +21.15% | 32.3% | -43.7% |
| `robt-vgt-broad-tech-duel` | +10.99% | 16.5% | -25.2% | +15.49% | 25.8% | -37.6% |
| `robt-qqq-superstar-vs-thematic-duel` | +9.04% | 16.7% | -24.3% | +13.65% | 24.0% | -38.2% |
| `robt-gld-displacement-hedge-barbell` | +7.04% | 12.2% | -21.8% | +10.37% | 16.8% | -28.8% |
| `robt-iwm-small-cap-automation-duel` | +2.13% | 13.4% | -25.2% | +7.74% | 24.0% | -38.9% |
| `robt-tlt-duration-barbell` | +0.15% | 11.6% | -27.4% | +3.37% | 15.7% | -39.2% |

The post-2018 decomposition tells the true story. `robt-smh`, `robt-vgt`, `robt-qqq`, and `robt-gld` all compounded respectably during `ROBT`'s live era (`+7.04%` to `+11.87%/yr`) while cutting `1/N`'s volatility and drawdowns roughly in half (`-20.6%` to `-25.2%` vs. `-28.8%` to `-43.7%`). However, they achieved those returns primarily by **escaping `ROBT`** into mega-cap AI infrastructure (`SMH`, `VGT`, `QQQ`) or gold (`GLD`) whenever equal-weighted robotics lagged. When paired with another lagging universe (`IWM`, `+2.13%/yr`) or rate-sensitive long Treasuries (`TLT`, `+0.15%/yr`), dual momentum had nowhere profitable to hide.

## 7. Portfolio Conclusions

Three lessons stand out from testing `ROBT` across ten systematic rules:

1. **Equal-weighted thematic ETFs fight superstar-firm economics.** Babina et al. (2024) showed that AI investment rewards ex-ante scale. In live markets from `2018` to `2026`, diluting mega-cap leaders across `110` equal-weighted stocks cost `ROBT` more than `10` percentage points a year against `QQQ` and `20` percentage points a year against `SMH`.
2. **Wide spreads punish active timing.** At `19 bps` per trade, weekly timing rules on `ROBT` are dead on arrival (`124%` cost drag on `robt-short-term-momentum-weekly`, `-8.08%/yr` on `robt-vix-calm-regime-trend`). Any systematic use of `ROBT` must trade monthly or slower.
3. **No strategy earned a shared-pool allocation.** Even the two StepM-passing candidates (`robt-smh` and `robt-qqq`) failed the shared-pool null test (`p = 0.428` and `p = 0.234` vs. `0.05`) and failed excess-after-costs against `1/N`. For a portfolio seeking AI exposure, `ROBT` works best only as an optional breadth sleeve inside a slow relative-strength switch paired with mega-cap tech or gold — never as a standalone core holding.
