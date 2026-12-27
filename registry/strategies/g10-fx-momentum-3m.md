# Three-month time-series currency momentum across seven G10 FX pairs

Draw `draw-1202081023`: an explore draw for a monthly strategy in the FX market. This thesis is committed before any test.

## In brief

- **Claim:** Currency pairs keep moving the way their last three months moved.
- **Rule:** Each month, hold each of seven G10 pairs long if its 63-day return is positive and short if negative, weighted by inverse volatility.
- **Result:** Sharpe +0.01 and +2.1% a year, against bills' +2.3% a year, from 1997 to 2026, with a drawdown of 15%; rejected.

## The claim

At the start of each month, evaluate all seven major G10 US dollar currency pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`). Go long each pair whose trailing 63-bar (three-month) spot return is positive and short each pair whose trailing 63-bar spot return is negative (`side: sign`), weighted inversely by trailing 63-bar daily return volatility and scaled to unit gross exposure. Because `side: sign` is invariant to quote direction, the rule always holds the appreciating currency against the depreciating currency across both `XXXUSD` and `USDXXX` conventions, earning both spot moves and exact point-in-time three-month OECD interest-rate carry (`#1081`, `#1130`) on top of three-month US Treasury bill collateral (`DTB3`). Over 2003–2026, three-month volatility-weighted momentum across all seven G10 pairs should diversify single-pair noise, keep turnover lower than one-month formation, and earn positive net excess return after spreads over three-month Treasury bills (`benchmark: cash`).

## The mechanism

Currency momentum arises from slow macroeconomic and monetary-policy adjustment across developed economies (Okunev & White 2003; Menkhoff, Sarno, Schmeling & Schrimpf 2012; Moskowitz, Ooi & Pedersen 2012):

- **Gradual monetary-policy divergence and sticky capital flows:** Central banks (the Federal Reserve, ECB, Bank of Japan, Bank of England, RBA, RBNZ, Bank of Canada, and SNB) move policy rates in multi-quarter cycles rather than single jumps, and international portfolio rebalancing, corporate hedging, and central-bank FX interventions adjust slowly around those cycles. That produces medium-term serial correlation in exchange-rate trends.
- **Why three-month formation (`window: 63`) and monthly rebalancing:** Menkhoff et al. (2012, reviewed in `docs/literature/currency-momentum.md`) document currency momentum at 1- to 12-month formation horizons, noting that one-month formation (`MOM(1,1)`) incurs over 70% monthly turnover and erodes sharply under spreads on developed currencies (Table A.13). Widening formation to three months (`63` trading days) targets multi-month central-bank and macro trends while cutting monthly turnover roughly in half.
- **Why all seven G10 majors with inverse-volatility sizing:** Earlier single-pair FX tests in this registry (`eurusd-carry`, `eurusd-real-value`, `eurusd-real-value-band`) suffered from single-pair concentration. Expanding to all seven major G10 USD pairs (registering `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF` alongside `EURUSD` and `USDJPY`, each wired to its already-registered OECD three-month interbank rate) diversifies currency-specific shocks, while 63-day inverse-volatility weights prevent higher-volatility commodity currencies (`AUD`, `NZD`) from dominating lower-volatility majors (`EUR`, `CAD`, `CHF`).

Those who lose to the rule are slow-moving central-bank intervention desks, unhedged international investors, and corporate treasuries that adjust currency exposures with a lag as rate differentials and growth trends shift.

## The sources

- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Currency momentum strategies. *Journal of Financial Economics* 106(3), 660–684 (reviewed in `docs/literature/currency-momentum.md`, which explicitly notes that developed-currency momentum after spreads is historically thin — 1.56%–3.83%/yr gross and 0.79%/yr net on 15 developed currencies — making this a genuinely uncertain empirical test in the 2003–2026 sample).
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Okunev, J. and White, D. (2003). Do momentum-based strategies still work in foreign currency markets? *Journal of Financial and Quantitative Analysis* 38(2), 425–447. <https://doi.org/10.2307/4126758>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 63-bar (three-month) formation and volatility window and the seven-pair G10 USD universe are un-tuned standard choices fixed before testing.

## The exact rule

- Tickers: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF`, daily Yahoo Finance spot series (`EURUSD=X`, `USDJPY=X`, `GBPUSD=X`, `AUDUSD=X`, `NZDUSD=X`, `USDCAD=X`, `USDCHF=X`), each carrying its FRED OECD three-month base and quote interbank rates (`IR3TIB01*`) for point-in-time FX carry (#1081, #1130).
- Horizon: `monthly`. The rule acts at the start of each month on daily bars.
- Parameters: `window: 63`.
- Signal (`score`): `return(price, window)` — trailing 63-bar (three-month) spot return of each pair.
- Sizing: `weights: inverse_volatility`, `side: sign`, `window: window` (long pairs with positive three-month spot return, short pairs with negative three-month spot return, sized inversely to 63-bar daily volatility and scaled to unit gross notional; idle cash earns `DTB3` on the full book because FX forwards post no capital).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: consistent with `docs/literature/currency-momentum.md`'s sober developed-market prior, modest positive excess return over `cash` before costs (roughly +1% to +3%/yr across spot plus carry), moderate monthly turnover (under 50% a rebalance), trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass), positive net excess return over `cash`, and DSR at or above 0.95. Note that because `side: sign` takes short positions, the harness's UK tax module does not cover short legs and reports net returns before tax.

Refuted if mean excess return over `cash` after costs is at or below zero, if DSR fails 0.95, if spread costs exceed Carver's one-third limit (noting that pairs without a quoted spread use daily range-based spread estimates, so we will decompose gross spot + carry separately from estimated spreads), or if gross three-month FX momentum returns across the seven G10 pairs fail to beat zero before costs over 2003–2026.

## The result

The test: `scripts/backtest.py g10-fx-momentum-3m`, on Yahoo Finance daily spot series for `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF` alongside FRED OECD three-month short-rate carry (`IR3TIB01*`) from 1996-11-01 to 2026-12-02 (7,819 periods), rebalancing monthly. Idle cash earns FRED's three-month bill rate (`DTB3`), short legs are reported before UK tax (as the tax module does not cover short positions), and the benchmark is `cash` (`DTB3`).

**Verdict label: rejected.** Every performance check failed: the deflated Sharpe ratio was **0.382** against 0.95 (over 1 trial), StepM did not reject zero alpha at a 10% family-wise error rate, mean excess return over `cash` after costs was **−0.000105** a period (failing both `excess after costs and tax` and `competitor`), and costs took **110%** of gross Sharpe (`trading speed` fail). Look-ahead oracle, position (98.9% mean gross exposure, 99.0% time in market), and risk-free rate passed. The run also triggered warnings for heavy left tails (Hill lower tail exponent 2.62 ± 0.13, #455, reflecting events such as the 2015-01-16 −16.15% SNB floor break in `USDCHF`), default short borrow fee (#554), unregulated FX venues (#231), and missing early `USDJPY` carry in 1,373 of 7,741 periods before early OECD rate availability (#1081).

| Metric | Strategy, net (before tax) | Cash (`DTB3`) |
| --- | --- | --- |
| Total | −20.4% | +99.2% |
| A year | −0.8% | +2.3% |
| Volatility | 8.0% | 0.2% |
| Sharpe ratio | −0.05 | +13.56 |
| Max drawdown | −56.9% | −0.0% |

Costs summed to 140.6% of capital across 30 years (110% of gross Sharpe), with 2.9% turnover a day-averaged rebalance (about 30.5% a monthly rebalance), 98.9% mean gross exposure, 99.0% time in market, and −2.8% capital efficiency.

**Net subperiod performance (`backtests/g10-fx-momentum-3m.json`):** `1996–2003` (`USDJPY`-only) **+65.6%** vs +31.8% `cash`; `2004–2009` **−1.3%** vs +16.6%; `2010–2019` **−38.0%** vs +5.9%; and `2020–2026` **−21.4%** vs +22.4%.

**Gross monthly spot and carry decomposition before costs (2004–2026).** Separating the underlying economic signal from estimated spreads confirms that the strategy failed **before** transaction costs — matching the prior in `docs/literature/currency-momentum.md`:

| Pair | Months (2004–2026) | Gross spot (ann.) | Gross carry (ann.) | Gross total excess (ann.) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- | --- |
| `USDJPY` | 275 | +2.29% | +0.38% | +2.67% | +1.34 | 53.8% |
| `EURUSD` | 273 | +2.30% | +0.09% | +2.39% | +1.27 | 53.5% |
| `GBPUSD` | 273 | +0.13% | −0.02% | +0.11% | +0.06 | 48.7% |
| `USDCHF` | 275 | −0.43% | −0.07% | −0.50% | −0.25 | 50.2% |
| `NZDUSD` | 272 | −1.12% | +0.15% | −0.97% | −0.35 | 49.3% |
| `AUDUSD` | 243 | −1.51% | +0.30% | −1.21% | −0.43 | 46.9% |
| `USDCAD` | 275 | −1.28% | +0.02% | −1.26% | −0.70 | 45.8% |

- **Portfolio-level gross excess over `DTB3` was indistinguishable from zero.** Across the full 1997–2026 sample (357 months), the inverse-volatility seven-pair portfolio earned only **+0.27%/yr** gross excess over `cash` (spot +0.21%, carry +0.05%, vol 8.0%, excess Sharpe **+0.03**, **t = +0.18**, max drawdown −16.1%, 30.5%/month turnover). Over the full seven-pair era (`2006–2026`, 243 months), gross excess was **+0.67%/yr** (spot +0.55%, carry +0.13%, excess Sharpe **+0.11**, **t = +0.48**).
- **Only the two reserve majors (`USDJPY`, `EURUSD`) trended at three months.** `USDJPY` (+2.67%/yr, t = +1.34) and `EURUSD` (+2.39%/yr, t = +1.27) showed modest positive three-month momentum, whereas all three commodity currencies (`AUDUSD`, `NZDUSD`, `USDCAD`) and `USDCHF` had negative gross returns (−0.50% to −1.26%/yr). Adding those five pairs diversified away rather than strengthened the signal.
- **Pre-2024 range-based spread drag amplified a weak signal into a large net loss.** All seven G10 pairs carry verified published tastyfx spreads (`1`–`3` bps) from 2024-01-01 onward (#841, #1175), while pre-2024 months still use `spreads.py`'s daily high-low range estimator, which consumed 140.6% of capital over 30 years. Even at institutional 1–3 bp interbank spreads across the entire sample (roughly 0.1%–0.2%/yr at 30.5%/month turnover), however, a +0.27% to +0.67%/yr gross return (t <= 0.48) fails DSR and StepM cleanly.

**The thesis did not hold.** Every pre-test refutation condition triggered: net excess return over `cash` was negative (−0.000105/period), DSR failed (0.382 vs 0.95), costs exceeded Carver's one-third limit (110% of gross Sharpe), and even before costs the seven-pair G10 portfolio earned only +0.27% to +0.67%/yr (t <= 0.48). This confirms Menkhoff et al. (2012, `docs/literature/currency-momentum.md`)'s developed-currency finding out of sample through 2026: three-month currency momentum across liquid G10 pairs is statistically indistinguishable from zero.

## What it did without

- **Historical quoted interbank spreads before 2024 (#841, #1175).** All seven G10 pairs now carry published tastyfx spreads (`1`–`3` bps) from `2024-01-01`, but pre-2024 months fall back to daily range-based spread estimates, overstating historical liquid FX costs. Even with zero costs, however, the gross decomposition above (+0.27% to +0.67%/yr, t <= 0.48) shows the strategy still fails statistical significance.
- **Minor and emerging-market currencies.** Menkhoff et al. (2012) found that currency momentum concentrates in high-idiosyncratic-volatility, high-country-risk minor currencies rather than liquid G10 majors. Those minor currencies are not registered in this repo and face capital-control and execution risks.
- **Short-leg UK tax and FX-forward borrow treatment (#554).** The harness charges the default 0.20%/yr equity short borrow fee on short FX legs (which do not incur stock-borrow fees in real FX forwards) and skips UK tax on short positions.
- **The full Okunev and White (2003) paper.** We read only its citation and summary findings before testing; #1274 asks for a full review. Menkhoff et al. (2012) and Moskowitz et al. (2012) are already reviewed in `docs/literature/`.

## Literature issues opened

- #1274: Okunev & White (2003), *Journal of Financial and Quantitative Analysis*.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.10% | +2.07% |
| Sharpe ratio, net | +0.015 | +0.011 |
| Maximum drawdown | -14.8% | -14.8% |
| Costs, of capital | 22.4% | 23.8% |
| Deflated Sharpe ratio | 0.532 | 0.524 |

The verdict does not change.
