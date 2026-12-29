# Sixteen Percent Underwater, Five Percent Alpha Paired: Stress-Testing the Treasury Curve's Belly (VGIT)

Published 2026-12-29.

Vanguard Intermediate-Term Treasury ETF (`VGIT`) sits in the mathematical center of the U.S. government bond market. It holds nominal U.S. Treasury notes and bonds maturing in 3 to 10 years, with an average effective duration near 4.8 years and a 0.03% expense ratio.

That middle segment — the "belly" of the yield curve — promises a compromise. It offers more crisis protection and term premium than 1- to 3-year bills and short notes (`VGSH`), without the violent convexity swings of 20-year bonds (`TLT`).

Seventeen years of daily market data (`2009-11-23` through `2026-12-28`, `4,299` trading sessions) test that promise against a brutal reality. From August 2020 through October 2022, `VGIT` fell 16.05% on a total-return basis. More than four years later, it still has not recovered that peak. Over its entire life, `VGIT` compounded at 2.06% per year at 4.38% annual volatility, producing a Sharpe ratio over three-month Treasury bills (`DTB3`) of just 0.14 +/- 0.24.

We onboarded `VGIT`, reviewed three foundational fixed-income papers, profiled its full tape, and ran ten systematic strategies through our backtesting harness. The verdict split right down the middle of asset-class design. Every single pure-Treasury timing rule — all six of them — failed our deflated Sharpe ratio gate, even when they cut `VGIT`'s maximum drawdown by two-thirds. Every single cross-asset sleeve pairing `VGIT` with equities or gold — all four of them — cleared the gate as a `candidate`, with three passing the Romano-Wolf `StepM` multiple-testing filter and one generating +5.48% +/- 1.93% annualized five-factor alpha at virtually zero equity beta.

## 1. Anatomy of the 3- to 10-Year Belly

`VGIT` (`CUSIP 92206C706`, `ISIN US92206C7065`) launched on November 19, 2009 under Vanguard Scottsdale Funds and tracks the Bloomberg U.S. Treasury 3-10 Year Bond Index. Joshua C. Barrickman, CFA, manages the portfolio inside Vanguard's Fixed Income Group. Total fund net assets stand near $50.9 billion ($42.5 billion in the ETF share class), with a 30-day SEC yield near 4.87% as of late December 2026.

Liquidity is institutional grade. Over the 252 trading days through 2026-12-28, median daily dollar volume reached $214.1 million on `Nasdaq`, with a closing price of $57.16 on 2026-12-28. Vanguard reports a 30-day median bid-ask spread of 0.02% (2 basis points), which we record in `registry/tickers/VGIT.yaml`.

Tax structure is unusually clean on both sides of the Atlantic:

- **United States:** `VGIT` distributes monthly U.S. Treasury interest, which faces ordinary federal income tax but generally avoids state and local income tax.
- **United Kingdom:** We verified `VGIT` (`US92206C7065`, reference `V0020-0006`) directly against HMRC's `20261204_Master-Weblist.ods`. HMRC granted approved offshore reporting-fund status effective 2010-09-01, matching `VGSH`. UK disposals therefore fall under capital gains tax rather than punitive offshore income gains (`open_familyoffice/offshore_funds/__init__.py`).

## 2. What the Fixed-Income Literature Says

To anchor our strategy hypotheses before running a single backtest, we added three cornerstone Treasury papers to `docs/literature/` alongside our existing bond canon:

1. **Three-factor yield-curve geometry ([Common Factors Affecting Bond Returns](../../docs/literature/common-factors-bond-returns.md)).** Litterman and Scheinkman (1991) applied principal component analysis to U.S. Treasury returns and proved that three factors — level, steepness, and curvature — explain roughly 97% to 98% of return variance across maturities. Sitting in the 3- to 10-year belly, `VGIT` isolates core level and curvature exposure while shedding the extreme long-end convexity that turns `TLT` into a 15%-volatility macro bet.
2. **Why steep curves beat the expectations hypothesis ([Yield Spreads and Interest Rate Movements: A Bird's Eye View](../../docs/literature/yield-spreads-interest-rate-movements.md)).** Campbell and Shiller (1991) tested postwar U.S. yields from 1 month to 10 years and rejected the strict expectations hypothesis. When the yield curve is steep, intermediate and long yields tend to fall rather than rise over short horizons, delivering capital gains on top of positive carry. That complements [The Information in Long-Maturity Forward Rates](../../docs/literature/fama-bliss-forward-rates.md) (Fama and Bliss, 1987) and motivates gating `VGIT` on the `T10Y2Y` slope.
3. **Why Treasury supply punishes duration ([Bond Supply and Excess Bond Returns](../../docs/literature/bond-supply-excess-bond-returns.md)).** Greenwood and Vayanos (2014) built a preferred-habitat model where risk-averse arbitrageurs must absorb shifts in maturity-weighted government debt (`MWD/GDP`). Heavy long-term issuance raises term spreads by roughly 40 basis points per standard deviation and forces duration repricing until expected excess returns rise. Post-2020 fiscal deficits combined with quantitative tightening illustrate this mechanism directly in `VGIT`'s tape.

Three additional existing reviews frame `VGIT`'s cross-asset behavior: [The Aggregate Demand for Treasury Debt](../../docs/literature/aggregate-demand-treasury-debt.md) explains why Treasury safety and liquidity convenience yields compress standalone excess returns over `DTB3`; [Flights to Safety](../../docs/literature/flights-to-safety.md) explains sharp bond rallies during equity stress; and [Do Actions Speak Louder Than Words?](../../docs/literature/monetary-policy-actions-statements.md) shows that intermediate yields respond more to FOMC forward-guidance surprises than to already-priced rate moves.

## 3. Statistical Anatomy of VGIT (2009 to 2026)

Our profile (`scripts/ticker_profile.py VGIT`, `docs/tickers/VGIT.md`) covers `4,299` daily bars (`4,298` returns) from `2009-11-23` through `2026-12-28`, with zero gaps longer than 7 calendar days (longest 5 days during Hurricane Sandy in October 2012):

| Metric | VGIT (2009-11-23 to 2026-12-28) | Interpretation |
| --- | ---: | --- |
| Annualized total return | +2.06% | Modest nominal compounding over 17.1 years |
| Annualized volatility | 4.38% | More than 3x `VGSH` (1.39%), under one-third of `TLT` |
| Sharpe ratio over `DTB3` | 0.14 +/- 0.24 | Statistically indistinguishable from zero standalone |
| Maximum drawdown | -16.05% | 2020-08-04 to 2022-10-20; still unrecovered |
| Skewness / Kurtosis | +0.10 / 5.52 | Nearly symmetric returns with moderate fat tails |
| Hill tail alpha (lower / upper) | 3.17 / 3.01 | Balanced tail thickness in both directions |
| Lag-1 raw autocorrelation | -0.042 (SE 0.015) | Statistically negative ETF closing-price bounce |
| Abs-return autocorr (lags 1, 5, 21) | 0.184 / 0.195 / 0.141 | Strong rate-volatility clustering |
| Correlation / beta to `SPY` | -0.226 / -0.06 | Reliable negative equity beta across the full sample |
| Correlation / beta to `AGG` | +0.849 / +0.79 | Tracks broad bond index without corporate credit risk |
| Correlation / beta to `GLD` | +0.283 / +0.07 | Shared real-rate sensitivity with gold |

Two regime patterns jump out of the profile:

- **Flight-to-safety asymmetry across `VIXCLS` and `T10Y2Y`:** During calm markets (Condition 1, 49.6% of days), `VGIT` averages +0.002% per day. During high-VIX steep-curve panics (Condition 3, 0.8% of days), it surges to **+0.158% +/- 0.072% per day**. In high-VIX flat/inverted stress (Condition 4, 5.3% of days), it still averages **+0.047% +/- 0.026% per day**.
- **Calendar rhythm and Q4 2026 FOMC repricing:** Daily returns tilt highest in January (+0.033% +/- 0.014%), July (+0.025% +/- 0.013%), and Fridays (+0.019% +/- 0.010%), and weakest in September (-0.017%). In Q4 2026 (`scripts/ticker_news.py VGIT`), `VGIT` slipped -0.14% (-0.48% less `SPY`) on the split 10-2 FOMC hold of October 28, then rallied +0.26% (+0.21% less `SPY`) on December 9 when the widely anticipated unanimous 25-bps hike to 4.00%-4.25% triggered a 9-to-13-bps relief drop in 10-year yields.

## 4. Ten Systematic Strategies: Full Backtest Leaderboard

We built ten prelive strategies in `registry/strategies/vgit-*.yaml`: four standalone `VGIT` timing rules, two pure-Treasury maturity switches (`TLT` and `VGSH`), and four cross-asset safe-harbor sleeves (`SPY`, `QQQ`, `GLD`, and a `SPY`+`GLD`+`VGIT` trio). All ten ran sequentially through `scripts/backtest.py` with full spread costs, `DTB3` cash yields, deflated Sharpe ratio (DSR), Romano-Wolf `StepM`, exposure-null p-values, and Fama-French five-factor plus momentum regressions:

| Strategy | Span | Net Ret | Vol | Sharpe | Max DD (BM DD) | DSR | StepM | Null p | FF5+Mom Alpha | Beta | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| `vgit-gld-real-rate-barbell` | 2005-2026 | +7.29% | 9.13% | 0.635 | -21.35% (-29.41%) | 0.998 | Pass | 0.022 | +5.48% +/- 1.93% | 0.011 | **candidate** |
| `vgit-spy-gld-all-weather-belly` | 1993-2026 | +8.12% | 9.54% | 0.634 | -20.41% (-46.50%) | 1.000 | Pass | 0.446 | +1.78% +/- 1.25% | 0.272 | **candidate** |
| `vgit-spy-equity-belly-switch` | 1993-2026 | +5.81% | 9.71% | 0.396 | -31.82% (-49.41%) | 0.989 | Fail | 0.860 | -1.29% +/- 1.13% | 0.338 | **candidate** |
| `vgit-qqq-nasdaq-belly-switch` | 2000-2026 | +5.62% | 11.52% | 0.383 | -27.08% (-82.96%) | 0.977 | Pass | 0.581 | +0.63% +/- 1.54% | 0.350 | **candidate** |
| `vgit-steep-curve-trend` | 2010-2026 | +2.56% | 2.77% | 0.383 | -5.18% (-16.56%) | 0.941 | Pass | 0.031 | +1.60% +/- 0.62% | -0.047 | rejected |
| `vgit-vix-flight-to-safety` | 2010-2026 | +2.03% | 1.88% | 0.270 | -3.36% (-16.56%) | 0.866 | Fail | 0.132 | +0.90% +/- 0.41% | -0.032 | rejected |
| `vgit-weekly-bond-momentum` | 2010-2026 | +2.09% | 2.80% | 0.198 | -5.23% (-16.56%) | 0.790 | Fail | 0.148 | +1.16% +/- 0.63% | -0.048 | rejected |
| `vgit-vgsh-curve-ladder` | 2010-2026 | +2.08% | 2.88% | 0.195 | -4.83% (-11.76%) | 0.786 | Pass | 0.031 | +1.14% +/- 0.65% | -0.046 | rejected |
| `vgit-vol-managed-trend` | 2010-2026 | +1.85% | 2.84% | 0.095 | -6.69% (-16.56%) | 0.649 | Fail | 0.325 | +0.82% +/- 0.66% | -0.046 | rejected |
| `vgit-tlt-belly-long-switch` | 2003-2026 | +2.01% | 7.29% | 0.064 | -17.61% (-34.21%) | 0.622 | Fail | 0.560 | +1.66% +/- 1.42% | -0.116 | rejected |

## 5. Discovery One: Why All Six Pure-Treasury Rules Failed the Gate

On paper, timing `VGIT` alone looks tempting. Five of the six pure-Treasury rules beat buy-and-hold Sharpe, and every single one slashed maximum drawdown dramatically:

- `vgit-steep-curve-trend` came within 0.009 of passing DSR (`0.941` versus the `0.95` threshold). Grounded in Campbell and Shiller (1991), it held `VGIT` only when both `T10Y2Y` and trailing 126-day return were positive. That simple curve filter cut drawdown by more than two-thirds (-5.18% versus -16.56%), lifted Sharpe from 0.023 to 0.383, passed Romano-Wolf `StepM`, cleared the exposure-null test (`p = 0.031`), and delivered +1.60% +/- 0.62% five-factor alpha. Yet over a 16-year bond sample with low nominal excess return over `DTB3`, a 0.383 Sharpe still leaves just enough statistical doubt to miss DSR.
- `vgit-vix-flight-to-safety` proved how surgical the flight-to-safety bid really is. Sitting in bills 84.8% of the time and stepping into `VGIT` only when `VIXCLS > 20` and 63-day momentum is positive produced a -3.36% max drawdown and a 1.579 post-2015 out-of-sample gross Sharpe (versus 0.252 for buy-and-hold). But 15.2% market exposure caps total compounding at +2.03% per year (DSR 0.866).
- `vgit-vgsh-curve-ladder` also passed `StepM` and the exposure-null test (`p = 0.031`), cutting drawdown from -11.76% to -4.83% and flipping Sharpe from -0.068 to +0.195, yet stopped at DSR 0.786.
- `vgit-weekly-bond-momentum` (0.198 Sharpe) beat monthly `vgit-vol-managed-trend` (0.095 Sharpe) by exiting rate hikes faster, but more than doubled daily turnover (1.41% versus 0.63%) without clearing DSR (0.790).
- `vgit-tlt-belly-long-switch` was the weakest strategy in the entire suite (0.064 Sharpe, DSR 0.622, -17.61% DD). Because Litterman and Scheinkman's level factor dominates both the belly and the 20-year wing simultaneously, parallel rate shocks hit `VGIT` and `TLT` together, leaving almost no cross-sectional sanctuary inside pure duration.

The lesson is clear: `VGIT`'s standalone excess return over bills is too thin — and its post-2020 duration shock too long — for any single-asset or curve-only timing rule to pass rigorous multiple-testing gates on 17 years of data.

## 6. Discovery Two: The Real-Rate Barbell (`vgit-gld-real-rate-barbell`)

Everything changes when `VGIT` pairs with an asset that thrives when nominal Treasuries break.

`vgit-gld-real-rate-barbell` runs a monthly 126-day dual-momentum switch between `GLD` and `VGIT`, gated by a 200-day positive trend filter and scaled to 10% target volatility. Both gold and intermediate Treasuries rally when real interest rates fall (0.283 daily correlation). When inflation and fiscal issuance drive nominal yields higher — the exact Greenwood and Vayanos (2014) shock that buried `VGIT` from 2020 to 2026 — gold breaks higher while `VGIT` trends down, and the switch rotates cleanly into `GLD`.

Across 21.2 years (`2005-10-04` through `2026-12-28`, `5,341` bars), `vgit-gld-real-rate-barbell` cleared every single statistical gate in our harness:

- **Return and risk:** +7.29% net per year at 9.13% volatility — a **0.635 Sharpe ratio** (0.902 Sortino) against 0.499 for static 1/N buy-and-hold, with maximum drawdown cut from -29.41% to -21.35%.
- **True uncorrelated alpha:** FF5 plus momentum alpha reached **+5.48% +/- 1.93% per year** with a market beta of **0.011** (down-market beta 0.010) and an $R^2$ of just **2.4%**. Almost none of its return comes from equity-market exposure.
- **Statistical rigor:** Deflated Sharpe 0.998, Romano-Wolf `StepM` pass, exposure-null p-value **0.022** (beating random timing at the same market exposure), and post-2012 out-of-sample gross Sharpe of **0.709** versus **0.394** for 1/N buy-and-hold.

## 7. Discovery Three: All-Weather Belly and Equity Crash Shields

Pairing `VGIT` with equities — or combining all three macro pillars — produced three more `candidate` sleeves with distinct trade-offs:

- **`vgit-spy-gld-all-weather-belly` (`SPY` + `GLD` + `VGIT`, top 2):** Over 33.1 years (`1993-12-02` to `2026-12-28`, `8,323` bars), equal-weighting up to the top two trending assets delivered the highest net return in the suite (**+8.12% per year** at 9.54% volatility, **0.634 Sharpe**, 0.881 Sortino) while cutting 1/N maximum drawdown by more than half (**-20.41% versus -46.50%**). It passed DSR (1.000) and `StepM`, held a low 0.272 equity beta, and stayed competitive post-2011 out-of-sample (0.881 gross Sharpe versus 0.904 for 1/N). Its only blemish is an exposure-null p-value of 0.446: it earns its keep by staying invested in trending risk assets 86.8% of the time rather than through market timing alone.
- **`vgit-qqq-nasdaq-belly-switch` (`QQQ` + `VGIT`):** Over 27 years (`2000-01-04` to `2026-12-28`), pairing Nasdaq-100 growth equities with `VGIT` slashed maximum drawdown by **55.9 percentage points** (from -82.96% to -27.08%) while matching 1/N's return (+5.62% versus +5.69%) at less than half the volatility (11.52% versus 24.63%). It passed both DSR (0.977) and `StepM` (0.383 Sharpe versus 0.282 for 1/N).
- **`vgit-spy-equity-belly-switch` (`SPY` + `VGIT`):** Cleared DSR (0.989) and cut `SPY`+`VGIT` drawdown from -49.41% to -31.82%, but failed `StepM`, posted negative five-factor alpha (-1.29% +/- 1.13%), and trailed 1/N out-of-sample (0.434 versus 0.911 gross Sharpe). In calm equity bull markets, rotating out of `SPY` into intermediate Treasuries imposes an opportunity-cost tax unless gold is also in the universe.

## 8. Caveats and Practical Verdict

Three structural caveats govern every number above:

1. **Pre-2009 ticker inception:** `VGIT` launched in November 2009 (and `GLD` in November 2004). Multi-asset backtests starting in 1993, 2000, or 2005 therefore trade only the assets live on each date (`SPY`, `QQQ`, or `GLD` against three-month Treasury bills) until `VGIT` enters the tape in late 2009.
2. **One secular rate-hike shock:** Our 2009 to 2026 `VGIT` window spans a decade of zero-lower-bound disinflation followed by a single historic tightening cycle (2022 to 2026). Curve-gated rules like `vgit-steep-curve-trend` saw only one full `T10Y2Y` inversion.
3. **Secular gold tailwind:** `vgit-gld-real-rate-barbell` benefited from two powerful gold bull markets (2005-2011 and 2023-2026). Its 0.022 exposure-null p-value proves the rotation added value over random exposure, not that gold will compound at historical rates forever.

The empirical verdict on `VGIT` is unambiguous. Do not buy or time intermediate Treasuries expecting standalone excess return over bills — the convenience yield and fiscal duration supply keep standalone Sharpe too close to zero. Use `VGIT` for what the belly of the curve actually does best: a liquid, 2-basis-point, tax-clean, negative-beta safe harbor paired with gold (`vgit-gld-real-rate-barbell`) or an equity-and-gold trio (`vgit-spy-gld-all-weather-belly`).
