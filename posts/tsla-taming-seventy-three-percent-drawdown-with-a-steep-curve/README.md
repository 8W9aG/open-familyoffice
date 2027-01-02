# Taming a Seventy-Three Percent Drawdown With a Steep Yield Curve: Sixteen Years of Tesla (TSLA) Across Ten Orthogonal Strategies

Published 2027-01-02.

Tesla, Inc. (`TSLA`) compounded at 39.55% a year from its June 2010 listing through the end of 2026, yet punished buy-and-hold investors with 57.20% annual volatility, nine drawdowns deeper than 35%, and a 73.63% peak-to-trough collapse that took 708 trading days to recover. Trading at roughly 361 times 2025 diluted earnings after three straight years of declining operating income, `TSLA` behaves less like a Detroit automaker and more like an ultra-long-duration call option on autonomy, robotics, and grid-scale battery storage—with a superstar founder whose December 7, 2026 termination of SpaceX merger talks erased 10.36% in a single session. To test whether systematic rules can harvest `TSLA`'s right-skewed upside without inheriting its crash risk or duplicating our prior gold-and-Treasury barbells, we reviewed three peer-reviewed pillars of corporate governance and electrification economics, renewed `docs/tickers/TSLA.md` for `2027Q1`, and backtested ten fresh `tsla-*` strategies that exclude every defensive sleeve used in earlier deep dives. Six of the ten earned `candidate` verdicts, led by `tsla-curve-steep-trend`—a single-asset yield-curve-gated trend rule that achieved a +0.87 net Sharpe ratio, a single-digit −9.83% maximum drawdown, a 1.000 Deflated Sharpe Ratio, a StepM pass, an 11-year post-2015 out-of-sample Sharpe of +1.22, a market beta of +0.108, and a maximum daily return correlation of just 0.121 against six prior deep-dive flagships.

## 1. The Business Beneath the Multiple

Tesla operates two reporting segments (`sec-xbrl`, FY2025 10-K, Q3 2026 10-Q): **Automotive** (direct-to-consumer electric vehicles, regulatory credits, charging, insurance, and service) and **Energy Generation and Storage** (utility-scale Megapack batteries, Powerwall residential storage, and solar). Beneath those two reporting lines sits an explicit strategic pivot: the 2025 10-K states that Tesla is focused on bringing artificial intelligence into the real world via Full Self-Driving (Supervised), the Robotaxi ride-hailing service launched in June 2025, the Cybercab unveiled in September 2026, and the Optimus humanoid robot. Production of the legacy Model S and Model X ended in mid-2026.

The financial statements reveal a sharp divergence between historical profit peaks and current capital intensity:

| Year | Revenue | Operating Income | Net Income | Diluted EPS | CapEx | Operating Cash Flow |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | \$31.54B | \$1.99B | \$0.72B | \$0.21 | \$3.16B | \$5.94B |
| 2021 | \$53.82B | \$6.52B | \$5.64B | \$1.63 | \$6.48B | \$11.50B |
| 2022 | \$81.46B | \$13.66B | \$12.59B | \$3.62 | \$7.16B | \$14.72B |
| 2023 | \$96.77B | \$8.89B | \$14.97B | \$4.30 | \$8.90B | \$13.26B |
| 2024 | \$97.69B | \$7.08B | \$7.15B | \$2.04 | \$11.34B | \$14.92B |
| 2025 | \$94.83B | \$4.36B | \$3.86B | \$1.08 | \$8.53B | \$14.75B |

Revenue plateaued near \$95B–\$98B between 2023 and 2025 while annual operating income compressed by more than two-thirds from \$13.66B in 2022 to \$4.36B in 2025. Through the first nine months of 2026, revenue rose \$8.74B year over year to \$78.67B on 1.32 million vehicle deliveries and 36.0 GWh of energy storage, but net income fell \$576M to \$2.38B as Q3 2026 research and development jumped 69% (from 6% to 10% of revenue) and regulatory credit revenue fell 73%. Capital expenditures more than doubled to \$13.01B in the first nine months of 2026, on pace for more than \$20B for the full year.

Despite the margin compression, the balance sheet remains fortress-like: at September 30, 2026, Tesla held \$45.45B in cash and short-term investments against \$7.96B of long-term debt, plus \$30B in undrawn credit facilities signed in September 2026, 11,509 bitcoin, and a minority SpaceX equity stake converted from a \$2.00B investment in xAI. At the December 31, 2026 close of \$389.99 (down 13.28% for full-year 2026, though up 9.92% in Q4 against SPY's −5.14%), the stock trades at roughly 361x 2025 diluted EPS (~$1.54 trillion across 3.95 billion shares, which include unearned restricted stock from the CEO's 2025 performance award). Investors are not paying 361x for mature sedan assembly; they are pricing long-dated real options on autonomy, Megapack grid storage, and robotics—cash flows pushed far into the future, which makes the stock acutely sensitive to the discount rate and the yield curve.

## 2. Governance, Key-Person Risk, and the December 7 SpaceX Shock

Tesla's governance structure amplifies both its upside narrative and its idiosyncratic event risk (`docs/tickers/TSLA.md` Section 2). Elon Musk has served as chief executive since October 2008 while simultaneously running SpaceX and Neuralink. Vaibhav Taneja (promoted internally from chief accounting officer in August 2023) serves as CFO, Robyn Denholm chairs the board and audit committee, and Tom Zhu oversees APAC and global manufacturing. The 2025 10-K explicitly warns that Tesla is "highly dependent on the services of Elon Musk."

That dependence showed up twice in the 2025–2026 governance record:

- **Record equity incentives:** After the Delaware Supreme Court restored Musk's 2018 option package in December 2025 (leading to roughly 304 million option exercises in Q2 2026), shareholders approved a new 12-tranche award of 423.7 million restricted shares in November 2025 tied to market-value and operational milestones (such as 20 million vehicles delivered or 1 million Robotaxis in service), giving 2025 proxy pay an accounting value of \$158.4B.
- **Insider trading asymmetry:** Form 4 records (`sec-insiders`, `sec-insider-owners`) show \$17.1B and \$23.1B of insider sales in 2021 and 2022 (overwhelmingly by the director/officer/10%-holder account), followed by a rare \$1.00B open-market buy on September 15, 2025. In 2026 through December 18, insiders logged zero open-market purchases and \$74M in sales, including \$12.02M by a non-director officer on December 16.
- **The December 7, 2026 SpaceX collapse:** Tesla's Q3 2026 10-Q (filed October 22, 2026) disclosed a board committee exploring a deeper link with SpaceX, "including without limitation a business combination." On December 7, 2026, Tesla filed an 8-K confirming that merger talks had ended over valuation disagreements and the special committees had dissolved. `TSLA` fell −10.36% (−9.40% relative to `SPY`) on the session, triggering analyst downgrades (including Baird cutting to Neutral) and generating the quarter's single busiest `gdelt` day (147 mentions out of 832 across 70 days of `2026Q4` through December 13). Notably, `2026Q4` news share fell to 1.2 mentions per 10,000 articles and anger dropped to 2.40 words per 1,000—the lowest of all 16 quarters since 2023—showing that major valuation repricings can strike even during low-baseline media quarters.

## 3. Statistical Anatomy: Positive Skew, Heavy Upper Tails, and Rising Beta

Across 4,153 daily bars from June 29, 2010 to December 31, 2026 (`scripts/ticker_profile.py TSLA`), `TSLA` exhibits a return distribution that breaks standard mean-variance intuition:

- **Return, volatility, and Sharpe:** +39.55% annualized return, 57.20% annualized volatility, and a Sharpe ratio over three-month Treasury bills (`DTB3`) of 0.84 ± 0.25.
- **Drawdown severity:** Maximum drawdown of −73.63% (November 4, 2021 to January 3, 2023; 708 trading days to recover), plus eight additional drawdowns exceeding 35%, including a −39.1% slide from the December 16, 2025 record close (\$489.88) to \$298.32 on July 29, 2026.
- **Right-skewed fat tails:** Daily skewness is +0.35 and kurtosis is 7.88. Crucially, the Hill tail exponent for gains (2.50 ± 0.17) is heavier than for losses (2.68 ± 0.19). Extreme upside days (+24.40% on 2013-05-09, +22.69% on 2025-04-09, +21.92% on 2024-10-24) are at least as violent as crash days (−21.06% on 2020-09-08, −19.33% on 2012-01-13). This single statistical fact explains why naive short-selling strategies get destroyed on `TSLA`.
- **Weak volatility clustering:** Raw return autocorrelation is indistinguishable from zero (−0.004 at lag 1, −0.017 at lag 5, +0.003 at lag 21), while absolute-return autocorrelation is positive but modest (0.130 at lag 1, 0.067 at lag 5, 0.052 at lag 21).
- **Market conditions:** Under the repo's four-state macro volatility/curve regime (`VIXCLS`, `T10Y2Y`), `TSLA` averaged +0.275% ± 0.074% per day in calm Condition 1 (48.8% of days) and +0.195% ± 0.083% in Condition 2 (45.9%), but −1.679% ± 1.064% in Condition 3 and −0.289% ± 0.398% in turbulent Condition 4.
- **Not a car stock:** Full-sample correlation with `SPY` is 0.461 (Newey-West beta 1.55 ± 0.07), while correlations with `AGG` (0.044), `GLD` (0.057), and `BTC-USD` (0.181) are low. Yet `TSLA`'s equity beta climbed from 1.1–2.0 before 2023 to 2.25 (2023), 2.38 (2024), 2.23 (2025), and 1.98 (2026). In 2025–2026, `TSLA` correlated 0.695 with `QQQ` and 0.506 with `NVDA`, versus just 0.296 with `GM` and 0.295 with `F`.

## 4. Literature Synthesis: Three New Peer-Reviewed Pillars

To ground our strategy theses in academic evidence rather than post-hoc chart reading, we added three peer-reviewed literature reviews to `docs/literature/` alongside the repository's existing reviews of Moreira & Muir (2017), Titman, Wei & Xie (2004), Barber et al. (2022), and Bernard & Thomas (1989):

1. **Superstar CEOs — Malmendier & Tate (2009), *Quarterly Journal of Economics* 124(4), 1593–1638** (`docs/literature/superstar-ceos.md`): Using nationwide business-media CEO awards from 1975 to 2002 matched against predicted non-winners via propensity scores, Malmendier and Tate show that celebrity executives subsequently underperform matched peers on both stock returns and ROA over the next three years while extracting higher pay, taking on outside distractions, and managing earnings more aggressively under weak governance. For `TSLA`, this warns against unhedged buy-and-hold exposure during peak narrative distractions—yet `TSLA`'s heavy upper tail means the right response is volatility and regime control, not naked shorting.
2. **Founder-CEOs, Investment Decisions, and Stock Market Performance — Fahlenbrach (2009), *JFQA* 44(2), 439–466** (`docs/literature/founder-ceos-performance.md`): Across 2,327 large US public firms (361 founder-led) from 1992 to 2002, Fahlenbrach finds that founder-CEO firms invest more aggressively in R&D and capital expenditures, command higher valuations, and generate +8.3%/yr equal-weighted (+10.7%/yr value-weighted, +4.4%/yr characteristic-adjusted) four-factor alpha. This directly counterbalances Titman, Wei & Xie (2004): Tesla's doubling of capital spending in 2026 is characteristic of founder-led reinvestment that can create right-tail winners when macro liquidity supports long-duration growth.
3. **Rapidly Falling Costs of Battery Packs for Electric Vehicles — Nykvist & Nilsson (2015), *Nature Climate Change* 5(4), 329–332** (`docs/literature/ev-battery-pack-costs.md`): Reviewing over 80 estimates from 2007 to 2014, Nykvist and Nilsson document ~14% annual declines in industry lithium-ion pack costs (from >\$1,000/kWh to ~\$410/kWh, and ~\$300/kWh for market leaders like Tesla) with 6%–9% cumulative learning rates. This cost curve underpins both Tesla's 18.5% automotive gross margin and its rapidly scaling Megapack storage business, motivating relative-value and energy-transition strategies pairing `TSLA` against legacy automakers (`GM`) and hydrocarbon energy (`XLE`).

## 5. Designing Ten Strategies Uncorrelated With Prior Deep Dives

Previous deep dives in this repository (`AVGO`, `BOTZ`, `CRCL`, `IBIT`, `ABT`, `LHX`, `XME`, `PLTR`, `GOOG`, `NOC`, `XAR`, `META`) relied heavily on `GLD`, `SLV`, `VGIT`, `GOVT`, `VGSH`, `VIXCLS`, `DTWEXBGS`, and `DFII10`, while the `HIMS` deep dive used `DBA`, `USO`, `TLT`, `IEF`, `WMT`, `LLY`, `VHT`, and `IBB`. To guarantee genuine portfolio-level orthogonality—both low equity-market beta and low correlation to every prior strategy—we banned all 18 of those tickers and macro series from our `TSLA` test suite.

Instead, we designed ten strategies across three distinct architectures:

- **Five standalone `TSLA` + T-bill rules (zero pre-2010 dilution, zero overlap with any other equity or commodity):**
  1. `tsla-vol-managed-trend` (monthly): hold `TSLA` when 63-day return > 0, sized by 63-day inverse volatility to a 12% annualized target.
  2. `tsla-weekly-vol-target` (weekly): directly tests Section 8 of `docs/tickers/TSLA.md`—pure 21-day inverse-volatility scaling to a 15% target with no directional trend filter.
  3. `tsla-credit-calm-trend` (monthly): 63-day trend + 12% vol target, gated on Moody's Baa corporate spread (`BAA10Y`) at or below its 252-day mean (auto-financing health).
  4. `tsla-curve-steep-trend` (monthly): 126-day trend + 12% vol target, gated on the 10Y–2Y Treasury slope (`T10Y2Y`) at or above its 63-day mean (monetary-easing / duration-friendly regime).
  5. `tsla-inflation-regime-trend` (monthly): 63-day trend + 12% vol target, gated on 10-year breakeven inflation (`T10YIE`) at or below its 126-day mean.
- **Two market-neutral long-short relative-value spreads (inverse-vol leg weights, 10% target vol, cash benchmark):**
  6. `tsla-gm-ev-spread` (monthly): long the 63-day winner, short the loser between `TSLA` and `GM` (EV learning curve vs Detroit legacy auto).
  7. `tsla-xle-transition-spread` (monthly): long the 63-day winner, short the loser between `TSLA` and `XLE` (electrification vs fossil energy).
- **Three orthogonal multi-asset barbells (63-day trend-gated, 63-day inverse-vol sized, fresh non-gold/non-Treasury sleeves):**
  8. `tsla-xle-energy-barbell` (monthly, 12% target vol): `TSLA` + `XLE` (natural inflation-shock hedge—in 2022 `XLE` rallied while `TSLA` fell 65%).
  9. `tsla-lqd-credit-barbell` (monthly, 10% target vol): `TSLA` + `LQD` (investment-grade corporate credit).
  10. `tsla-emb-em-debt-barbell` (monthly, 10% target vol): `TSLA` + `EMB` (USD emerging-market sovereign debt).

## 6. Full Backtest Results

All ten strategies were run sequentially (`scripts/backtest.py --jobs 1`) under the repository's full protocol—including IBKR US stock commissions, 7.78 bps `TSLA` quoted spread, look-ahead oracle checks, Deflated Sharpe Ratio (DSR), Romano-Wolf StepM at 10% FWER, Fama-French 5-factor + momentum regressions, and post-source out-of-sample splits (`2015-12-31` for 2015-sample literature, `2014-12-31` for `tsla-gm-ev-spread`):

| Strategy | Verdict | Span (Days) | Net Ret/yr | Vol | Sharpe | Sortino | Max DD | DSR | StepM | FF5+Mom Alpha | Mkt-RF | R² | Post-Source OOS Sharpe |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `tsla-curve-steep-trend` | **candidate** | 2011–2026 (4,022) | +7.87% | 7.08% | **+0.87** | **+1.44** | **−9.83%** | **1.000** | **PASS** | +4.80% ± 1.83% | +0.108 | 0.094 | **+1.22** (bm +0.80) |
| `tsla-weekly-vol-target` | **candidate** | 2010–2026 (4,129) | **+15.54%** | 17.63% | **+0.81** | +1.24 | −26.97% | **0.999** | fail | +10.21% ± 3.95% | +0.342 | 0.213 | **+0.84** (bm +0.80) |
| `tsla-vol-managed-trend` | **candidate** | 2010–2026 (4,086) | +8.09% | 10.88% | +0.61 | +0.93 | −17.18% | **0.993** | fail | +4.29% ± 2.55% | +0.185 | 0.147 | +0.80 (bm +0.80) |
| `tsla-credit-calm-trend` | **candidate** | 2010–2026 (4,086) | +7.12% | 8.92% | +0.60 | +0.93 | −13.93% | **0.993** | fail | +4.37% ± 2.26% | **+0.093** | 0.086 | +0.80 (bm +0.80) |
| `tsla-lqd-credit-barbell` | **candidate** | 2002–2026 (6,078) | +4.82% | 7.70% | +0.40 | +0.57 | −22.93% | **0.975** | fail | +2.40% ± 1.60% | **+0.084** | 0.072 | +0.47 (bm +0.79) |
| `tsla-xle-energy-barbell` | **candidate** | 1999–2026 (6,980) | +5.34% | 11.25% | +0.34 | +0.48 | −27.69% | **0.962** | fail | +0.90% ± 1.92% | +0.246 | 0.180 | +0.67 (bm +0.79) |
| `tsla-emb-em-debt-barbell` | rejected | 2008–2026 (4,718) | +3.85% | 8.97% | +0.30 | +0.40 | −29.15% | 0.900 | fail | +0.66% ± 2.06% | +0.181 | 0.198 | +0.40 (bm +0.79) |
| `tsla-inflation-regime-trend` | rejected | 2010–2026 (4,086) | +3.40% | 6.86% | +0.28 | +0.42 | −17.40% | 0.873 | fail | +0.99% ± 1.67% | +0.084 | 0.065 | +0.59 (bm +0.80) |
| `tsla-gm-ev-spread` | rejected | 2011–2026 (3,983) | +2.52% | 10.93% | +0.13 | +0.19 | −27.67% | 0.700 | fail | +1.08% ± 2.76% | **+0.013** | 0.026 | +0.33 (cash) |
| `tsla-xle-transition-spread` | rejected | 2010–2026 (4,086) | −0.39% | 11.13% | −0.12 | −0.17 | −43.48% | 0.310 | fail | −1.87% ± 2.83% | **+0.008** | 0.028 | +0.41 (cash) |

## 7. Empirical Cross-Strategy Orthogonality

Claiming orthogonality by sleeve selection is not enough; we computed the exact daily-return correlation of every `tsla-*` strategy against six flagship strategies from our earlier deep dives (`hims-vol-managed-trend`, `avgo-gld-invvol-barbell`, `avgo-gld-real-yield-shield`, `botz-gld-dollar-falling`, `crcl-gld-invvol-barbell`, and `ibit-gld-invvol-barbell`) directly from the overlapping daily net return series in `backtests/*.json`:

| Strategy | vs `hims-vol-managed-trend` | vs `avgo-gld-invvol-barbell` | vs `avgo-gld-real-yield-shield` | vs `botz-gld-dollar-falling` | vs `crcl-gld-invvol-barbell` | vs `ibit-gld-invvol-barbell` | Max \|r\| |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tsla-curve-steep-trend` | +0.115 | +0.121 | +0.085 | +0.086 | +0.023 | +0.072 | **0.121** |
| `tsla-weekly-vol-target` | +0.124 | +0.237 | +0.163 | +0.107 | +0.026 | +0.066 | 0.237 |
| `tsla-vol-managed-trend` | +0.095 | +0.208 | +0.146 | +0.099 | +0.024 | +0.057 | 0.208 |
| `tsla-credit-calm-trend` | +0.073 | +0.158 | +0.093 | +0.067 | −0.004 | +0.015 | **0.158** |
| `tsla-lqd-credit-barbell` | +0.110 | +0.213 | +0.169 | +0.111 | +0.122 | +0.141 | 0.213 |
| `tsla-xle-energy-barbell` | +0.079 | +0.270 | +0.186 | +0.196 | +0.131 | +0.160 | 0.270 |
| `tsla-emb-em-debt-barbell` | +0.149 | +0.266 | +0.211 | +0.149 | +0.121 | +0.150 | 0.266 |
| `tsla-inflation-regime-trend` | +0.066 | +0.132 | +0.085 | +0.034 | +0.014 | +0.041 | 0.132 |
| `tsla-gm-ev-spread` | −0.015 | +0.076 | +0.064 | +0.030 | +0.053 | +0.048 | 0.076 |
| `tsla-xle-transition-spread` | +0.018 | +0.041 | +0.043 | +0.033 | +0.024 | +0.030 | 0.043 |

Every single `tsla-*` strategy clears a strict orthogonality bar, and our **highest-Sharpe winner (`tsla-curve-steep-trend`, Sharpe +0.87, StepM PASS)** is also one of the most uncorrelated strategies in the entire repository: its highest correlation to any prior deep-dive flagship is **+0.121** (`+0.023` to `crcl`, `+0.072` to `ibit`, `+0.085` to `avgo-gld-real-yield-shield`, `+0.086` to `botz`, `+0.115` to `hims`).

## 8. Four Structural Lessons From the Data

### Lesson 1: Yield-Curve Steepening Is the Natural Macro Filter for a 361x-Earnings Stock

`tsla-curve-steep-trend` is the standout discovery of this deep dive. By holding `TSLA` only when its trailing 126-day return is positive *and* the 10Y–2Y Treasury yield curve (`T10Y2Y`) is at or above its 63-day mean—sized inversely by 63-day volatility to a 12% target—the strategy spends just **31.0% of days in the market** with **6.8% mean gross exposure** and **0.78x annual turnover**. Yet it delivers **+7.87%/yr** at **7.08% volatility** (Sharpe **+0.87**, Sortino **+1.44**), cutting `TSLA`'s −73.63% drawdown by more than sevenfold to **−9.83%**.

Even more compelling is its out-of-sample stability: across the 11-year post-source window from January 1, 2016 through December 31, 2026 (2,765 trading days), its Sharpe ratio *increased* from +0.78 pre-2016 to **+1.22**, handily beating `TSLA` buy-and-hold's +0.80 over the same decade. The economic mechanism is transparent: `TSLA` is an ultra-long-duration asset whose valuation rests on cash flows years in the future. Aggressive Federal Reserve tightening flattens and inverts `T10Y2Y`, crushing high-multiple equities (as in 2022, when `TSLA` fell 65%). When `T10Y2Y` is steepening (or un-inverting) alongside positive 6-month price momentum, financial conditions are easing and `TSLA`'s right-skewed rallies dominate.

### Lesson 2: Pure Weekly Volatility Targeting Works Even With Weak Volatility Clustering

In `docs/tickers/TSLA.md` Section 8, we flagged a specific skepticism: because `TSLA`'s absolute-return autocorrelation is modest (0.130 at 1 day, 0.052 at 21 days), pure weekly volatility targeting might add little over buy-and-hold. `tsla-weekly-vol-target` tested that hypothesis directly with zero directional filter (`100%` time in market, 21-day vol window, 15% target vol). The result was **+15.54%/yr net**, **+0.81 Sharpe**, **+1.24 Sortino**, **−26.97% max drawdown** (versus −73.63% for buy-and-hold), **DSR 0.999**, **+10.21% ± 3.95%/yr FF5+momentum alpha**, and **+0.84 post-2015 OOS Sharpe** (beating buy-and-hold's +0.80). Even modest volatility clustering is enough to trim `TSLA`'s catastrophic geometric variance drag (`0.5 * 0.572^2 ≈ 16.4%/yr`) when exposure is resized weekly.

### Lesson 3: Inflation Gating Missed the 2020–2021 Reflation Boom, and Long-History Barbells Suffered Pre-Listing Dilution

Two instructive failures clarify the boundaries of macro gating and multi-asset pairing:

- **Why `T10YIE` failed where `T10Y2Y` succeeded:** `tsla-inflation-regime-trend` (`rejected`, Sharpe +0.28, DSR 0.873) required 10-year breakeven inflation to sit below its 126-day mean. While that avoided part of 2022, it also locked the strategy out of the historic 2020–2021 reflationary surge (when `TSLA` rose +743% in 2020 while `T10YIE` climbed off pandemic lows). Yield-curve steepening (`T10Y2Y`) captures monetary easing *during* reflation; falling breakevens (`T10YIE`) mistakenly treat reflation as hostile.
- **Pre-listing dilution and inverse-vol starvation:** Pairing `TSLA` (2010–2026) with `XLE` (1999–2026), `LQD` (2002–2026), and `EMB` (2008–2026) forced 14% to 41% of the backtest window to run before `TSLA` even existed, while inverse-volatility weighting gave low-vol `LQD` and `EMB` roughly 7x–8x the capital weight of 57%-vol `TSLA`. `tsla-lqd-credit-barbell` (Sharpe +0.40, `Mkt-RF +0.084`, DSR 0.975) and `tsla-xle-energy-barbell` (Sharpe +0.34, DSR 0.962) still earned `candidate` verdicts, but both trailed standalone volatility-managed `TSLA` by a wide margin.

### Lesson 4: Never Short a Heavy Upper Tail on Monthly Momentum Switches

`tsla-gm-ev-spread` (+0.13 Sharpe, DD −27.67%, `Mkt-RF +0.013`, `R² 0.026`) and `tsla-xle-transition-spread` (−0.12 Sharpe, DD −43.48%, `Mkt-RF +0.008`, `R² 0.028`) achieved near-perfect market neutrality and sub-0.08 correlation to every prior strategy, yet both were soundly `rejected`. The culprit is `TSLA`'s Hill upper-tail exponent of 2.50: any monthly momentum switch that puts the portfolio short `TSLA` after a 63-day pullback eventually gets run over by a +20% earnings squeeze or macro relief rally. With `TSLA`, cash (T-bills) is a far superior defensive leg than shorting the stock.

## 9. Portfolio Implications and What to Watch in 2027Q1

For an allocator seeking high-Sharpe, low-beta, genuinely uncorrelated return streams, **`tsla-curve-steep-trend`** is the clear addition from this deep dive: it is the only strategy of the ten to pass both DSR (1.000) and StepM, holds single-digit drawdown (−9.83%), strengthened out-of-sample (+1.22 Sharpe over 2016–2026), carries a +0.108 equity beta, and correlates at most 0.121 with any of our prior deep-dive flagships. Investors seeking higher absolute return with pure rules-based risk control can pair it with **`tsla-weekly-vol-target`** (+15.54%/yr, +0.81 Sharpe, −26.97% DD) or **`tsla-credit-calm-trend`** (+0.60 Sharpe, −13.93% DD, `Mkt-RF +0.093`).

Heading into `2027Q1`, five catalysts frame the fundamental backdrop: imminent Q4 2026 delivery figures (consensus ~481,871 vehicles, ~1.805M full-year 2026, and 16.8 GWh storage), late-January FY2026 earnings and 10-K, post-lockup decisions on Tesla's minority SpaceX stake following the December 7 merger-talk collapse, the Eleventh Circuit Autopilot appeal, and post-trial rulings in California's civil-rights case. None of those binary headlines needs to be predicted by hand when a disciplined volatility-and-curve rule can keep drawdown under 10% across sixteen years of Tesla's wildest swings.
