# Regimes for strategies: gate or size by the market's condition (#1532)

This study tests the market regime model of `conditions.py` on every strategy that passes. It fixes 4 conditions, with FRED's VIX and term spread as factors and the hidden Markov model. Each strategy has one of the variants below:

- A gate (B): hold only in the two calmest conditions.
- A scale (C, and E on top of D): size by the filtered probability of the calmest condition.
- A volatility target (D): the control, from #1429.
- A regime gate in place of the strategy's own hand-made gate (G).

The test, set on #1532 before the run: a regime variant counts only if it beats D, not only A. That is because most of a regime model's gain could come from holding less in volatile spells, and a volatility target does that directly.

## Decisions

**Keep all 49 strategies as they are.** No regime variant beats D in any strategy. No regime gate, and no sizing by regime, goes into any strategy. The grammar keeps `regime()`, `calm()` and `scale:`, for any later test.

The decision for each strategy is in the last columns of [Each strategy](#each-strategy).

## The model had a fault (2026-12-28, #4620)

The Markov model kept its probabilities as plain floats, and a small transition became exactly 0 for good. So 14% of the days had the wrong condition. The tables below are from the model with the fault, and the study's full evaluations are not run again. The 49 strategies' variants A to E are run again without tax or verdicts, for the paper [Regime Timing That Random Timing Beats](../../papers/regime-gates-random/README.md) (its addendum of 2026-12-28).

**The decisions stand.** With the fixed model, no regime variant beats D by the paired test in any strategy. The mean Sharpe ratio less D's is −0.47 under B, −0.55 under C and −0.59 under E. So the gate B is worse than the −0.33 below, and C and E are about the same. The variant G and the two strategies outside the set (#2345) are not run again.

## What it shows

- **The regime variants lose to D in every strategy, and to A too.** The Sharpe ratio falls by 0.33 under B, 0.57 under C and 0.61 under E, on average over 49 strategies. The 90% intervals are all below 0. B beats D in 1 of 49 strategies (`crypto-fed-holdings-growth`, p = 0.47), and C and E in none. No regime variant, in any strategy, has a higher Sharpe ratio than A. The loss is there in each decade and without the first year. B comes closest in the 2020s, where it beats D in 13 of 49 strategies, but its mean there is still −0.09.
- **They hold less, and they don't avoid the losses.** The median gross is 0.35 under B and 0.23 under C, against 0.76 under A and 0.26 under D. But the median largest loss is −60% under B and −55% under C, against −60% under A and −22% under D. So the regime gate cuts exposure without cutting the largest falls. A volatility target reads the strategy's own returns, so it cuts exposure when the strategy itself is volatile. The factors read only the stock and bond markets, and 26 of the 49 strategies trade crypto.
- **E has the shallowest losses, but only because it holds almost nothing.** E's median gross is 0.08, and its largest loss is shallower than D's in 37 of 49 strategies. Its Sharpe ratio is lower than D's in all 49.
- **`calm(markov)` acts as an on/off switch, not as gradual sizing.** It is below 1e-4 on about 75% of days (1990–2026), and exactly 0 on 10%. So C is close to a gate on the calmest condition alone, and holds less than B.
- **The hand-made gates do better than the regime gate.** In all 22 strategies with a gate on an outside series, G has a lower Sharpe ratio than A (by 0.45 on average). So the regime model can't replace these gates, and their thresholds stay. Each hand-made gate came from its own search, and the regime gate did not. So this comparison favours A, and it shows only that the model is no shortcut to a gate that is already tuned.
- **The test only confirms the point estimates.** By the point rule (any difference above 0), one strategy would add a gate. The paired test removes it.

## Limits

- **The sample favours A.** It holds only the strategies whose verdict was already `candidate` or `paper trade`, so A passed a search that the variants did not. The result says that a regime model doesn't improve these strategies. It doesn't say that a strategy built around a regime model can't pass.
- **One model and one setting.** The Markov model, 4 conditions, `FIRST` 252 and `REFIT` 63, set before the run. The mixture model, other factors and other thresholds weren't tried. Each would be another trial. The condition order of the mixture model is in question (#2230), and so is label stability (#2232).
- **Left out of the sample, and run later (#2345).** `pre-fomc-drift-hourly` is hourly, and `pre-fomc-drift-overlay` is rejected. Both ran later with the same variants, settings and test, in the section *Strategies outside the study's set* below. No regime variant beats D in either, so both keep their rules. On hourly bars, D's window of 63 bars is about 9 trading days, not a quarter. One hourly variant took up to 50 minutes here.
- **A strategy with code and no rule is split, not gated (#2345).** `polymarket-btc-monthly-taker-flow-fade` can't take a gate, so `scripts/regime_conditions.py` splits its recorded daily returns by the Markov condition of each day. Its 797 days fall in conditions 0 and 2 only, and it earned more than bills in both (Sharpe +1.58 and +1.14). The sample has no day in conditions 1 or 3.
- **Done later (#2597):** the paper [Regime Timing That Random Timing Beats](../../papers/regime-gates-random/README.md) gives the results by condition for each variant. It also gives the correlation of `calm` with D's volatility forecast, and the test against exposure-matched random gates. Random gates that hold as much as B, C or E do better than them in most strategies. So the regime model's timing is worse than chance, not only worse than D.
- **The paired test is slightly liberal.** On simulated pairs with the same Sharpe ratio, p < 0.0167 in about 2% of pairs, not 1.7%. Because no variant comes close to the threshold, this doesn't change any decision.
- **A fix during the run.** A `scale` below one millionth gave positions too small to trade, and 10 of the 267 runs (all C or E) failed in the stress tests. Such a scale now holds nothing (`regimes.scale.HELD`). The 10 runs were rerun after the fix, and the other C and E runs were not. A rerun of `crypto-vix-calm` C with the fix gives the same Sharpe ratio (0.4252), the same largest loss and the same verdict. Its returns differ in 19 of 4,147 periods, by at most 2e-7.
- **Credentials.** The first run had no SEC, Alpha Vantage or FRED keys. The strategies that lacked stored data, `asset-growth-sp100` and `greenwald-epv-sp100`, were rerun with the keys. The other runs read series that were already stored, so they may miss their newest data points.

<!-- Generated by scripts/regime_study.py report --outside from here. -->

## Strategies outside the study's set (#2345)

These strategies ran later, with the same variants, settings and test as the set above. They are not in the tables of the 49 strategies, whose sample was fixed before the run.

### By decade

| Difference | Decade | Strategies | Mean | Wins |
| --- | --- | --- | --- | --- |
| B-D | 1990s | 1 | -0.53 | 0 of 1 |
| B-D | 2000s | 2 | -0.21 | 1 of 2 |
| B-D | 2010s | 2 | -0.21 | 1 of 2 |
| B-D | 2020s | 2 | -0.04 | 0 of 2 |
| C-D | 1990s | 1 | -0.75 | 0 of 1 |
| C-D | 2000s | 2 | -0.14 | 1 of 2 |
| C-D | 2010s | 2 | -0.44 | 0 of 2 |
| C-D | 2020s | 2 | -0.34 | 0 of 2 |
| E-D | 1990s | 1 | -0.72 | 0 of 1 |
| E-D | 2000s | 2 | -0.26 | 1 of 2 |
| E-D | 2010s | 2 | -0.43 | 0 of 2 |
| E-D | 2020s | 2 | -0.36 | 0 of 2 |

### Each strategy

Each cell is the Sharpe ratio. Under B, C and E, p is the paired test against D. A dash is a variant with no run (named in the results file).

| Strategy | Span | A | B | C | D | E | G | Decision | Point rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pre-fomc-drift-hourly` | 2000–2026 | +0.75 | +0.34 (p 0.942) | +0.16 (p 0.994) | +0.60 | +0.09 (p 0.999) | – | keep | keep |
| `pre-fomc-drift-overlay` | 1994–2026 | +0.52 | +0.35 (p 0.842) | +0.20 (p 0.955) | +0.50 | +0.18 (p 0.957) | +0.28 | keep | keep |

### Each variant

| Strategy | Variant | Verdict | Sharpe | Largest loss | Turnover | Mean gross | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pre-fomc-drift-hourly` | A | paper trade | +0.75 | -4.9% | 0.00912 | 0.02 | 0.998 |
| `pre-fomc-drift-hourly` | B | rejected | +0.34 | -2.2% | 0.00346 | 0.01 | 0.768 |
| `pre-fomc-drift-hourly` | C | rejected | +0.16 | -0.9% | 0.00198 | 0.00 | 0.306 |
| `pre-fomc-drift-hourly` | D | paper trade | +0.60 | -4.0% | 0.00807 | 0.02 | 0.981 |
| `pre-fomc-drift-hourly` | E | rejected | +0.09 | -1.1% | 0.00245 | 0.01 | 0.160 |
| `pre-fomc-drift-overlay` | A | rejected | +0.52 | -52.4% | 0.0515 | 1.03 | 0.943 |
| `pre-fomc-drift-overlay` | B | rejected | +0.35 | -21.9% | 0.0286 | 0.32 | 0.720 |
| `pre-fomc-drift-overlay` | C | rejected | +0.20 | -11.6% | 0.0208 | 0.18 | 0.331 |
| `pre-fomc-drift-overlay` | D | rejected | +0.50 | -27.1% | 0.0473 | 0.73 | 0.930 |
| `pre-fomc-drift-overlay` | E | rejected | +0.18 | -12.9% | 0.0193 | 0.16 | 0.295 |
| `pre-fomc-drift-overlay` | G | rejected | +0.28 | -42.4% | 0.0201 | 0.59 | 0.530 |

### By condition, for a strategy with code and no rule

Condition 0 is the calmest. A day takes the condition of the factor rows visible at its start. A day held has a return that differs from the bill rate. The share is of the strategy's total excess return over bills. A dash is a condition with no day.

| Strategy | Span | Condition | Days | Days held | Mean excess a day | Sharpe | Share of excess |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `polymarket-btc-monthly-taker-flow-fade` | 2024-10-03 to 2026-12-08 | 0 | 317 | 127 | +0.0230% | +1.58 | 36% |
| `polymarket-btc-monthly-taker-flow-fade` | 2024-10-03 to 2026-12-08 | 1 | 0 | 0 | – | – | – |
| `polymarket-btc-monthly-taker-flow-fade` | 2024-10-03 to 2026-12-08 | 2 | 480 | 214 | +0.0271% | +1.14 | 64% |
| `polymarket-btc-monthly-taker-flow-fade` | 2024-10-03 to 2026-12-08 | 3 | 0 | 0 | – | – | – |

<!-- Generated by scripts/regime_study.py report --outside to here. -->

<!-- Generated by scripts/regime_study.py report below this line. -->

## How the tables were made

Run by `scripts/regime_study.py`, net of costs and before UK tax, on the backtest's own path. Each variant is a trial of its strategy's family. The Sharpe ratio is over bills, a year, on the periods that all of a strategy's variants share. These start at the first regime fit, so A and D are measured on the same span as B, C and E.

The variants, fixed on #1532 before the run: A as it is. B held where `regime(markov) <= 1`. C scaled by `calm(markov)`. D with a volatility target of 10% over 63 bars, up to a gross of 2 where the margin allows. E is D scaled by `calm(markov)`. G puts the regime gate in place of a gate on an outside series.

A variant beats D when three things are true. Its Sharpe difference from D is above 0. A moving-block bootstrap of the paired periods gives p < 0.0167 (0.05 over the 3 variants). The difference is above 0 in more than half the decades. The point rule counts any difference above 0. The 90% intervals across strategies resample strategies.

## Across strategies

| Difference | Strategies | Mean | 90% interval | Median | Wins | p < 0.0167 | Mean without the first year |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-D | 49 | -0.33 | -0.38 to -0.28 | -0.32 | 1 of 49 | 0 | -0.28 |
| C-D | 49 | -0.57 | -0.63 to -0.51 | -0.55 | 0 of 49 | 0 | -0.52 |
| E-D | 49 | -0.61 | -0.67 to -0.54 | -0.59 | 0 of 49 | 0 | -0.56 |
| G-D | 22 | -0.36 | -0.45 to -0.27 | -0.32 | 1 of 22 | 0 | -0.31 |
| G-A | 22 | -0.45 | -0.54 to -0.36 | -0.44 | 0 of 22 | 0 | -0.41 |

## By decade

| Difference | Decade | Strategies | Mean | Wins |
| --- | --- | --- | --- | --- |
| B-D | 1990s | 2 | -0.33 | 0 of 2 |
| B-D | 2000s | 16 | -0.17 | 8 of 16 |
| B-D | 2010s | 49 | -0.64 | 3 of 49 |
| B-D | 2020s | 49 | -0.09 | 13 of 49 |
| C-D | 1990s | 3 | -0.90 | 0 of 3 |
| C-D | 2000s | 16 | -0.46 | 4 of 16 |
| C-D | 2010s | 49 | -0.71 | 0 of 49 |
| C-D | 2020s | 49 | -0.50 | 3 of 49 |
| E-D | 1990s | 3 | -0.88 | 0 of 3 |
| E-D | 2000s | 15 | -0.36 | 4 of 15 |
| E-D | 2010s | 49 | -0.69 | 0 of 49 |
| E-D | 2020s | 49 | -0.52 | 3 of 49 |

## Each strategy

Each cell is the Sharpe ratio. Under B, C and E, p is the paired test against D. A dash is a variant with no run (named in the results file).

| Strategy | Span | A | B | C | D | E | G | Decision | Point rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `asset-growth-sp100` | 2010–2026 | +0.60 | +0.16 (p 0.649) | -0.23 (p 0.995) | +0.25 | -0.32 (p 1.000) | – | keep | keep |
| `bitcoin-attention` | 2016–2026 | +0.95 | +0.55 (p 0.966) | +0.67 (p 0.825) | +0.90 | +0.62 (p 0.883) | +0.50 | keep | keep |
| `bitcoin-momentum-180d-vol-target` | 2016–2026 | +1.05 | +0.63 (p 0.982) | +0.31 (p 0.999) | +1.05 | +0.31 (p 0.999) | – | keep | keep |
| `btc-halving-cycle` | 2015–2026 | +1.20 | +0.64 (p 0.987) | +0.56 (p 0.977) | +1.13 | +0.45 (p 0.996) | – | keep | keep |
| `crypto-baa-calm` | 2015–2026 | +0.96 | +0.53 (p 0.883) | +0.19 (p 0.993) | +0.79 | +0.12 (p 0.995) | +0.51 | keep | keep |
| `crypto-baa-regime` | 2015–2026 | +0.91 | +0.53 (p 0.854) | +0.24 (p 0.980) | +0.76 | +0.24 (p 0.977) | +0.51 | keep | keep |
| `crypto-dollar-falling` | 2015–2026 | +1.36 | +0.88 (p 0.905) | +0.49 (p 0.997) | +1.20 | +0.41 (p 0.999) | +0.48 | keep | keep |
| `crypto-dollar-falling-or-trend` | 2016–2026 | +0.91 | +0.46 (p 0.962) | +0.09 (p 0.999) | +0.90 | +0.15 (p 0.998) | +0.49 | keep | keep |
| `crypto-faber-10m` | 2016–2026 | +0.89 | +0.49 (p 0.953) | +0.38 (p 0.953) | +0.93 | +0.42 (p 0.959) | – | keep | keep |
| `crypto-fed-holdings-growth` | 2015–2026 | +0.82 | +0.61 (p 0.467) | +0.14 (p 0.919) | +0.54 | +0.02 (p 0.958) | +0.51 | keep | add a regime gate |
| `crypto-junk-rally` | 2015–2026 | +0.81 | +0.02 (p 0.998) | -0.24 (p 1.000) | +0.69 | -0.35 (p 1.000) | +0.40 | keep | keep |
| `crypto-lending-standards` | 2015–2026 | +0.76 | +0.24 (p 0.985) | -0.07 (p 0.999) | +0.82 | -0.05 (p 0.998) | +0.48 | keep | keep |
| `crypto-m2-liquidity` | 2015–2026 | +1.03 | +0.45 (p 0.997) | +0.04 (p 1.000) | +1.11 | +0.05 (p 1.000) | +0.48 | keep | keep |
| `crypto-m2-liquidity-3m` | 2015–2026 | +1.00 | +0.43 (p 0.998) | +0.03 (p 1.000) | +1.12 | +0.03 (p 1.000) | +0.48 | keep | keep |
| `crypto-mayer-multiple` | 2016–2026 | +1.05 | +0.58 (p 0.996) | +0.21 (p 1.000) | +1.21 | +0.30 (p 1.000) | – | keep | keep |
| `crypto-momentum-180d` | 2016–2026 | +1.06 | +0.49 (p 0.996) | +0.12 (p 0.999) | +1.12 | +0.16 (p 1.000) | – | keep | keep |
| `crypto-momentum-30d` | 2015–2026 | +1.04 | +0.47 (p 0.970) | +0.24 (p 0.991) | +0.94 | +0.16 (p 0.997) | – | keep | keep |
| `crypto-momentum-90d-capped` | 2015–2026 | +1.01 | +0.59 (p 0.648) | +0.35 (p 0.844) | +0.70 | +0.14 (p 0.965) | – | keep | keep |
| `crypto-nasdaq-trend` | 2015–2026 | +1.06 | +0.46 (p 0.983) | +0.24 (p 0.997) | +0.94 | +0.13 (p 0.999) | +0.40 | keep | keep |
| `crypto-range-breakout` | 2015–2026 | +0.98 | +0.61 (p 0.951) | +0.23 (p 0.998) | +1.02 | +0.15 (p 1.000) | – | keep | keep |
| `crypto-range-breakout-channel` | 2015–2026 | +1.09 | +0.51 (p 0.984) | +0.04 (p 1.000) | +1.11 | -0.03 (p 1.000) | – | keep | keep |
| `crypto-real-yield-or-trend` | 2016–2026 | +1.04 | +0.55 (p 0.974) | +0.41 (p 0.976) | +1.03 | +0.40 (p 0.988) | +0.41 | keep | keep |
| `crypto-real-yield-shock` | 2015–2026 | +1.05 | +0.39 (p 0.998) | +0.21 (p 0.996) | +0.94 | +0.09 (p 1.000) | +0.40 | keep | keep |
| `crypto-vix-calm` | 2015–2026 | +1.19 | +0.59 (p 0.996) | +0.43 (p 0.998) | +1.18 | +0.35 (p 1.000) | +0.40 | keep | keep |
| `crypto-vol-managed` | 2016–2026 | +1.07 | +0.52 (p 0.995) | +0.12 (p 1.000) | +1.07 | +0.12 (p 1.000) | – | keep | keep |
| `crypto-vol-managed-trend` | 2016–2026 | +0.81 | +0.63 (p 0.803) | +0.19 (p 0.994) | +0.81 | +0.19 (p 0.994) | – | keep | keep |
| `equity-premium-combination` | 2003–2026 | +0.54 | +0.27 (p 0.716) | +0.00 (p 0.996) | +0.35 | -0.05 (p 0.999) | +0.32 | keep | keep |
| `equity-premium-timing` | 2003–2026 | +0.55 | +0.32 (p 0.560) | +0.03 (p 0.991) | +0.35 | -0.03 (p 0.998) | +0.32 | keep | keep |
| `equity-premium-timing-sized` | 2003–2026 | +0.45 | +0.17 (p 0.991) | +0.00 (p 1.000) | +0.43 | +0.01 (p 1.000) | +0.17 | keep | keep |
| `es-vol-target` | 2000–2026 | +0.38 | +0.28 (p 0.687) | +0.16 (p 0.847) | +0.35 | +0.16 (p 0.840) | – | keep | keep |
| `etf-momentum` | 1994–2026 | +0.37 | +0.27 (p 0.963) | +0.22 (p 0.966) | +0.52 | +0.20 (p 0.971) | – | keep | keep |
| `eth-btc-rotation-monthly` | 2015–2026 | +0.89 | +0.29 (p 0.978) | +0.29 (p 0.954) | +0.79 | +0.17 (p 0.986) | – | keep | keep |
| `futures-risk-parity-commodities` | 2001–2026 | +0.55 | +0.48 (p 0.596) | +0.12 (p 0.968) | +0.53 | +0.15 (p 0.957) | – | keep | keep |
| `futures-risk-parity-commodities-vol-target` | 2001–2026 | +0.55 | +0.54 (p 0.513) | +0.16 (p 0.957) | +0.55 | +0.16 (p 0.957) | – | keep | keep |
| `gold-dollar-trend-dxy` | 2005–2026 | +0.50 | +0.43 (p 0.791) | +0.33 (p 0.874) | +0.57 | +0.36 (p 0.855) | +0.44 | keep | keep |
| `gold-real-yield` | 2005–2026 | +0.46 | +0.41 (p 0.492) | +0.19 (p 0.815) | +0.41 | +0.18 (p 0.835) | +0.44 | keep | keep |
| `greenwald-epv-sp100` | 2011–2026 | +0.63 | +0.22 (p 0.937) | +0.09 (p 0.975) | +0.51 | -0.06 (p 0.996) | – | keep | keep |
| `gross-profitability-sp100` | 2010–2026 | +0.74 | +0.19 (p 0.955) | -0.04 (p 1.000) | +0.49 | -0.07 (p 1.000) | – | keep | keep |
| `hyg-lending-standards` | 2007–2026 | +0.58 | -0.12 (p 0.962) | -0.23 (p 0.986) | +0.22 | -0.30 (p 0.995) | -0.08 | keep | keep |
| `insider-open-market-buyers` | 2008–2026 | +0.57 | +0.06 (p 0.939) | -0.26 (p 0.998) | +0.39 | -0.26 (p 1.000) | – | keep | keep |
| `macro-cues` | 1995–2026 | +0.37 | +0.30 (p 0.818) | +0.23 (p 0.900) | +0.42 | +0.21 (p 0.909) | +0.27 | keep | keep |
| `pead-sp100-sue` | 2011–2026 | +0.53 | +0.13 (p 0.918) | -0.27 (p 0.997) | +0.44 | -0.25 (p 0.997) | – | keep | keep |
| `sp100-momentum-12-1` | 2009–2026 | +0.52 | +0.15 (p 0.983) | +0.19 (p 0.938) | +0.52 | +0.29 (p 0.885) | – | keep | keep |
| `spin-offs` | 2001–2026 | +0.50 | +0.25 (p 0.907) | -0.11 (p 1.000) | +0.51 | -0.08 (p 0.998) | – | keep | keep |
| `spin-offs-capped-2y` | 2001–2026 | +0.44 | +0.22 (p 0.841) | +0.09 (p 0.925) | +0.40 | -0.00 (p 0.973) | – | keep | keep |
| `spin-offs-smallest-8` | 2009–2026 | +0.48 | +0.12 (p 0.831) | +0.15 (p 0.789) | +0.34 | +0.14 (p 0.805) | – | keep | keep |
| `us-intl-dual-momentum-daily` | 2001–2026 | +0.50 | +0.47 (p 0.511) | +0.18 (p 0.946) | +0.47 | +0.13 (p 0.967) | – | keep | keep |
| `volatility-managed-spy` | 1993–2026 | +0.53 | +0.34 (p 0.913) | +0.33 (p 0.874) | +0.52 | +0.31 (p 0.897) | – | keep | keep |
| `vwehx-lending-standards` | 1991–2026 | +0.97 | -0.03 (p 0.999) | -0.16 (p 1.000) | +0.71 | -0.22 (p 1.000) | +0.04 | keep | keep |

## Each variant

| Strategy | Variant | Verdict | Sharpe | Largest loss | Turnover | Mean gross | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `asset-growth-sp100` | A | candidate | +0.60 | -39.4% | 0.0131 | 0.98 | 0.993 |
| `asset-growth-sp100` | B | rejected | +0.16 | -39.4% | 0.00634 | 0.35 | 0.501 |
| `asset-growth-sp100` | C | rejected | -0.23 | -44.6% | 0.0053 | 0.26 | 0.015 |
| `asset-growth-sp100` | D | rejected | +0.25 | -38.0% | 0.00909 | 0.58 | 0.690 |
| `asset-growth-sp100` | E | rejected | -0.32 | -44.0% | 0.00443 | 0.20 | 0.003 |
| `bitcoin-attention` | A | candidate | +0.95 | -64.9% | 0.00551 | 0.33 | 0.978 |
| `bitcoin-attention` | B | rejected | +0.55 | -67.2% | 0.00472 | 0.21 | 0.791 |
| `bitcoin-attention` | C | rejected | +0.67 | -64.9% | 0.00197 | 0.13 | 0.894 |
| `bitcoin-attention` | D | candidate | +0.90 | -13.9% | 0.00159 | 0.07 | 0.969 |
| `bitcoin-attention` | E | rejected | +0.62 | -12.6% | 0.000561 | 0.02 | 0.857 |
| `bitcoin-attention` | G | rejected | +0.50 | -83.8% | 0.00724 | 0.54 | 0.695 |
| `bitcoin-momentum-180d-vol-target` | A | candidate | +1.05 | -57.6% | 0.008 | 0.52 | 0.960 |
| `bitcoin-momentum-180d-vol-target` | B | rejected | +0.63 | -44.2% | 0.0107 | 0.31 | 0.647 |
| `bitcoin-momentum-180d-vol-target` | C | rejected | +0.31 | -51.3% | 0.00895 | 0.21 | 0.184 |
| `bitcoin-momentum-180d-vol-target` | D | candidate | +1.05 | -57.6% | 0.008 | 0.52 | 0.960 |
| `bitcoin-momentum-180d-vol-target` | E | rejected | +0.31 | -51.3% | 0.00895 | 0.21 | 0.184 |
| `btc-halving-cycle` | A | candidate | +1.20 | -59.2% | 0.00145 | 0.40 | 1.000 |
| `btc-halving-cycle` | B | rejected | +0.64 | -65.1% | 0.00531 | 0.26 | 0.933 |
| `btc-halving-cycle` | C | rejected | +0.56 | -55.0% | 0.00315 | 0.16 | 0.875 |
| `btc-halving-cycle` | D | candidate | +1.13 | -10.9% | 0.00092 | 0.09 | 1.000 |
| `btc-halving-cycle` | E | rejected | +0.45 | -10.9% | 0.000979 | 0.04 | 0.718 |
| `crypto-baa-calm` | A | candidate | +0.96 | -74.8% | 0.0313 | 0.58 | 0.962 |
| `crypto-baa-calm` | B | rejected | +0.53 | -63.5% | 0.022 | 0.35 | 0.660 |
| `crypto-baa-calm` | C | rejected | +0.19 | -71.8% | 0.0169 | 0.24 | 0.173 |
| `crypto-baa-calm` | D | rejected | +0.79 | -21.4% | 0.00697 | 0.12 | 0.901 |
| `crypto-baa-calm` | E | rejected | +0.12 | -13.6% | 0.00405 | 0.05 | 0.105 |
| `crypto-baa-calm` | G | rejected | +0.51 | -90.3% | 0.0132 | 0.54 | 0.624 |
| `crypto-baa-regime` | A | rejected | +0.91 | -76.4% | 0.00798 | 0.59 | 0.949 |
| `crypto-baa-regime` | B | rejected | +0.53 | -76.3% | 0.0111 | 0.35 | 0.655 |
| `crypto-baa-regime` | C | rejected | +0.24 | -73.7% | 0.00964 | 0.26 | 0.229 |
| `crypto-baa-regime` | D | rejected | +0.76 | -21.2% | 0.0028 | 0.12 | 0.884 |
| `crypto-baa-regime` | E | rejected | +0.24 | -15.4% | 0.00257 | 0.05 | 0.225 |
| `crypto-baa-regime` | G | rejected | +0.51 | -90.3% | 0.0132 | 0.54 | 0.624 |
| `crypto-dollar-falling` | A | candidate | +1.36 | -75.7% | 0.00735 | 0.49 | 1.000 |
| `crypto-dollar-falling` | B | candidate | +0.88 | -75.7% | 0.00621 | 0.33 | 0.983 |
| `crypto-dollar-falling` | C | rejected | +0.49 | -66.8% | 0.00468 | 0.24 | 0.633 |
| `crypto-dollar-falling` | D | candidate | +1.20 | -20.3% | 0.00176 | 0.11 | 0.999 |
| `crypto-dollar-falling` | E | rejected | +0.41 | -20.3% | 0.00108 | 0.05 | 0.503 |
| `crypto-dollar-falling` | G | rejected | +0.48 | -88.0% | 0.00368 | 0.53 | 0.626 |
| `crypto-dollar-falling-or-trend` | A | candidate | +0.91 | -92.3% | 0.00566 | 0.82 | 0.987 |
| `crypto-dollar-falling-or-trend` | B | rejected | +0.46 | -92.3% | 0.0055 | 0.47 | 0.581 |
| `crypto-dollar-falling-or-trend` | C | rejected | +0.09 | -91.1% | 0.00484 | 0.36 | 0.061 |
| `crypto-dollar-falling-or-trend` | D | candidate | +0.90 | -24.0% | 0.0015 | 0.17 | 0.984 |
| `crypto-dollar-falling-or-trend` | E | rejected | +0.15 | -23.1% | 0.00108 | 0.07 | 0.106 |
| `crypto-dollar-falling-or-trend` | G | rejected | +0.49 | -88.0% | 0.00368 | 0.53 | 0.626 |
| `crypto-faber-10m` | A | candidate | +0.89 | -81.3% | 0.00639 | 0.61 | 0.998 |
| `crypto-faber-10m` | B | rejected | +0.49 | -84.9% | 0.00875 | 0.41 | 0.871 |
| `crypto-faber-10m` | C | rejected | +0.38 | -60.8% | 0.006 | 0.27 | 0.742 |
| `crypto-faber-10m` | D | candidate | +0.93 | -18.8% | 0.00255 | 0.15 | 0.998 |
| `crypto-faber-10m` | E | rejected | +0.42 | -9.6% | 0.00182 | 0.07 | 0.789 |
| `crypto-fed-holdings-growth` | A | candidate | +0.82 | -86.4% | 0.00488 | 0.47 | 0.995 |
| `crypto-fed-holdings-growth` | B | candidate | +0.61 | -53.3% | 0.00674 | 0.24 | 0.967 |
| `crypto-fed-holdings-growth` | C | rejected | +0.14 | -52.1% | 0.00425 | 0.13 | 0.366 |
| `crypto-fed-holdings-growth` | D | rejected | +0.54 | -20.0% | 0.00198 | 0.09 | 0.929 |
| `crypto-fed-holdings-growth` | E | rejected | +0.02 | -13.6% | 0.00122 | 0.02 | 0.184 |
| `crypto-fed-holdings-growth` | G | rejected | +0.51 | -90.3% | 0.0132 | 0.54 | 0.911 |
| `crypto-junk-rally` | A | candidate | +0.81 | -58.6% | 0.0102 | 0.43 | 0.995 |
| `crypto-junk-rally` | B | rejected | +0.02 | -75.5% | 0.00799 | 0.23 | 0.194 |
| `crypto-junk-rally` | C | rejected | -0.24 | -82.5% | 0.0062 | 0.17 | 0.022 |
| `crypto-junk-rally` | D | candidate | +0.69 | -16.2% | 0.00225 | 0.09 | 0.986 |
| `crypto-junk-rally` | E | rejected | -0.35 | -15.8% | 0.00136 | 0.04 | 0.005 |
| `crypto-junk-rally` | G | rejected | +0.40 | -87.6% | 0.00835 | 0.54 | 0.810 |
| `crypto-lending-standards` | A | candidate | +0.76 | -89.1% | 0.0049 | 0.53 | 0.995 |
| `crypto-lending-standards` | B | rejected | +0.24 | -89.1% | 0.00399 | 0.37 | 0.571 |
| `crypto-lending-standards` | C | rejected | -0.07 | -94.2% | 0.00367 | 0.28 | 0.104 |
| `crypto-lending-standards` | D | candidate | +0.82 | -28.2% | 0.00116 | 0.10 | 0.997 |
| `crypto-lending-standards` | E | rejected | -0.05 | -22.2% | 0.00073 | 0.05 | 0.124 |
| `crypto-lending-standards` | G | rejected | +0.48 | -88.0% | 0.00368 | 0.53 | 0.895 |
| `crypto-m2-liquidity` | A | candidate | +1.03 | -88.0% | 0.00222 | 0.89 | 1.000 |
| `crypto-m2-liquidity` | B | rejected | +0.45 | -88.0% | 0.00317 | 0.46 | 0.699 |
| `crypto-m2-liquidity` | C | rejected | +0.04 | -93.0% | 0.00347 | 0.32 | 0.066 |
| `crypto-m2-liquidity` | D | candidate | +1.11 | -21.7% | 0.00118 | 0.17 | 1.000 |
| `crypto-m2-liquidity` | E | rejected | +0.05 | -21.5% | 0.000755 | 0.06 | 0.072 |
| `crypto-m2-liquidity` | G | rejected | +0.48 | -88.0% | 0.00368 | 0.53 | 0.755 |
| `crypto-m2-liquidity-3m` | A | candidate | +1.00 | -88.0% | 0.00272 | 0.91 | 0.999 |
| `crypto-m2-liquidity-3m` | B | rejected | +0.43 | -88.0% | 0.00318 | 0.49 | 0.679 |
| `crypto-m2-liquidity-3m` | C | rejected | +0.03 | -93.5% | 0.00348 | 0.34 | 0.060 |
| `crypto-m2-liquidity-3m` | D | candidate | +1.12 | -21.7% | 0.00137 | 0.18 | 1.000 |
| `crypto-m2-liquidity-3m` | E | rejected | +0.03 | -22.4% | 0.000758 | 0.07 | 0.063 |
| `crypto-m2-liquidity-3m` | G | rejected | +0.48 | -88.0% | 0.00368 | 0.53 | 0.754 |
| `crypto-mayer-multiple` | A | paper trade | +1.05 | -88.0% | 0.00206 | 1.00 | 1.000 |
| `crypto-mayer-multiple` | B | rejected | +0.58 | -88.0% | 0.00405 | 0.56 | 0.903 |
| `crypto-mayer-multiple` | C | rejected | +0.21 | -91.2% | 0.00435 | 0.41 | 0.359 |
| `crypto-mayer-multiple` | D | candidate | +1.21 | -21.7% | 0.00128 | 0.21 | 1.000 |
| `crypto-mayer-multiple` | E | rejected | +0.30 | -21.5% | 0.00113 | 0.09 | 0.519 |
| `crypto-momentum-180d` | A | candidate | +1.06 | -86.0% | 0.0165 | 0.73 | 0.959 |
| `crypto-momentum-180d` | B | rejected | +0.49 | -79.0% | 0.017 | 0.43 | 0.438 |
| `crypto-momentum-180d` | C | rejected | +0.12 | -80.5% | 0.0136 | 0.28 | 0.047 |
| `crypto-momentum-180d` | D | candidate | +1.12 | -16.4% | 0.00472 | 0.15 | 0.974 |
| `crypto-momentum-180d` | E | rejected | +0.16 | -14.1% | 0.00338 | 0.06 | 0.065 |
| `crypto-momentum-30d` | A | candidate | +1.04 | -59.3% | 0.0155 | 0.52 | 1.000 |
| `crypto-momentum-30d` | B | rejected | +0.47 | -61.7% | 0.012 | 0.31 | 0.810 |
| `crypto-momentum-30d` | C | rejected | +0.24 | -61.9% | 0.00863 | 0.21 | 0.423 |
| `crypto-momentum-30d` | D | candidate | +0.94 | -15.7% | 0.00465 | 0.13 | 0.999 |
| `crypto-momentum-30d` | E | rejected | +0.16 | -12.7% | 0.0023 | 0.05 | 0.295 |
| `crypto-momentum-90d-capped` | A | candidate | +1.01 | -66.9% | 0.0161 | 0.55 | 0.957 |
| `crypto-momentum-90d-capped` | B | rejected | +0.59 | -68.6% | 0.0168 | 0.34 | 0.617 |
| `crypto-momentum-90d-capped` | C | rejected | +0.35 | -55.1% | 0.0135 | 0.23 | 0.259 |
| `crypto-momentum-90d-capped` | D | rejected | +0.70 | -20.2% | 0.00643 | 0.13 | 0.756 |
| `crypto-momentum-90d-capped` | E | rejected | +0.14 | -11.1% | 0.00416 | 0.05 | 0.060 |
| `crypto-nasdaq-trend` | A | candidate | +1.06 | -74.9% | 0.00665 | 0.80 | 1.000 |
| `crypto-nasdaq-trend` | B | rejected | +0.46 | -74.9% | 0.00874 | 0.51 | 0.800 |
| `crypto-nasdaq-trend` | C | rejected | +0.24 | -73.3% | 0.00755 | 0.37 | 0.437 |
| `crypto-nasdaq-trend` | D | candidate | +0.94 | -21.9% | 0.00208 | 0.17 | 0.999 |
| `crypto-nasdaq-trend` | E | rejected | +0.13 | -18.3% | 0.00187 | 0.08 | 0.237 |
| `crypto-nasdaq-trend` | G | rejected | +0.40 | -87.6% | 0.00835 | 0.54 | 0.715 |
| `crypto-range-breakout` | A | candidate | +0.98 | -63.5% | 0.0485 | 0.38 | 0.999 |
| `crypto-range-breakout` | B | rejected | +0.61 | -56.6% | 0.0331 | 0.22 | 0.909 |
| `crypto-range-breakout` | C | rejected | +0.23 | -58.4% | 0.0234 | 0.15 | 0.286 |
| `crypto-range-breakout` | D | candidate | +1.02 | -12.0% | 0.0116 | 0.08 | 1.000 |
| `crypto-range-breakout` | E | rejected | +0.15 | -12.9% | 0.00559 | 0.03 | 0.164 |
| `crypto-range-breakout-channel` | A | candidate | +1.09 | -60.6% | 0.0202 | 0.52 | 1.000 |
| `crypto-range-breakout-channel` | B | rejected | +0.51 | -66.5% | 0.0193 | 0.31 | 0.792 |
| `crypto-range-breakout-channel` | C | rejected | +0.04 | -73.4% | 0.0149 | 0.21 | 0.067 |
| `crypto-range-breakout-channel` | D | candidate | +1.11 | -16.2% | 0.00885 | 0.13 | 1.000 |
| `crypto-range-breakout-channel` | E | rejected | -0.03 | -22.5% | 0.00524 | 0.05 | 0.032 |
| `crypto-real-yield-or-trend` | A | candidate | +1.04 | -73.7% | 0.00564 | 0.73 | 0.990 |
| `crypto-real-yield-or-trend` | B | rejected | +0.55 | -73.7% | 0.00944 | 0.48 | 0.757 |
| `crypto-real-yield-or-trend` | C | rejected | +0.41 | -61.9% | 0.00709 | 0.33 | 0.560 |
| `crypto-real-yield-or-trend` | D | candidate | +1.03 | -20.6% | 0.0022 | 0.17 | 0.990 |
| `crypto-real-yield-or-trend` | E | rejected | +0.40 | -14.8% | 0.00194 | 0.08 | 0.529 |
| `crypto-real-yield-or-trend` | G | rejected | +0.41 | -87.6% | 0.00835 | 0.54 | 0.555 |
| `crypto-real-yield-shock` | A | candidate | +1.05 | -87.6% | 0.00421 | 0.85 | 0.994 |
| `crypto-real-yield-shock` | B | rejected | +0.39 | -87.6% | 0.00786 | 0.52 | 0.535 |
| `crypto-real-yield-shock` | C | rejected | +0.21 | -76.9% | 0.00708 | 0.34 | 0.231 |
| `crypto-real-yield-shock` | D | candidate | +0.94 | -22.2% | 0.00178 | 0.16 | 0.987 |
| `crypto-real-yield-shock` | E | rejected | +0.09 | -18.3% | 0.00174 | 0.07 | 0.091 |
| `crypto-real-yield-shock` | G | rejected | +0.40 | -87.6% | 0.00835 | 0.54 | 0.555 |
| `crypto-vix-calm` | A | candidate | +1.19 | -52.9% | 0.00983 | 0.52 | 1.000 |
| `crypto-vix-calm` | B | rejected | +0.59 | -60.3% | 0.00859 | 0.32 | 0.899 |
| `crypto-vix-calm` | C | rejected | +0.43 | -57.0% | 0.0069 | 0.25 | 0.711 |
| `crypto-vix-calm` | D | candidate | +1.18 | -14.8% | 0.00246 | 0.11 | 1.000 |
| `crypto-vix-calm` | E | rejected | +0.35 | -12.6% | 0.00164 | 0.05 | 0.551 |
| `crypto-vix-calm` | G | rejected | +0.40 | -87.6% | 0.00835 | 0.54 | 0.661 |
| `crypto-vol-managed` | A | paper trade | +1.07 | -69.0% | 0.00236 | 0.77 | 0.999 |
| `crypto-vol-managed` | B | rejected | +0.52 | -75.7% | 0.00378 | 0.41 | 0.820 |
| `crypto-vol-managed` | C | rejected | +0.12 | -75.9% | 0.00367 | 0.32 | 0.160 |
| `crypto-vol-managed` | D | paper trade | +1.07 | -69.0% | 0.00236 | 0.77 | 0.999 |
| `crypto-vol-managed` | E | rejected | +0.12 | -75.9% | 0.00367 | 0.32 | 0.160 |
| `crypto-vol-managed-trend` | A | paper trade | +0.81 | -67.3% | 0.0061 | 0.48 | 0.987 |
| `crypto-vol-managed-trend` | B | rejected | +0.63 | -66.9% | 0.00395 | 0.28 | 0.929 |
| `crypto-vol-managed-trend` | C | rejected | +0.19 | -67.3% | 0.00329 | 0.22 | 0.259 |
| `crypto-vol-managed-trend` | D | paper trade | +0.81 | -67.3% | 0.0061 | 0.48 | 0.987 |
| `crypto-vol-managed-trend` | E | rejected | +0.19 | -67.3% | 0.00329 | 0.22 | 0.259 |
| `equity-premium-combination` | A | candidate | +0.54 | -44.6% | 0.00189 | 0.90 | 0.991 |
| `equity-premium-combination` | B | rejected | +0.27 | -33.8% | 0.0032 | 0.36 | 0.747 |
| `equity-premium-combination` | C | rejected | +0.00 | -39.3% | 0.00295 | 0.23 | 0.095 |
| `equity-premium-combination` | D | rejected | +0.35 | -48.7% | 0.00426 | 0.72 | 0.889 |
| `equity-premium-combination` | E | rejected | -0.05 | -52.5% | 0.0036 | 0.23 | 0.042 |
| `equity-premium-combination` | G | rejected | +0.32 | -33.8% | 0.00248 | 0.29 | 0.462 |
| `equity-premium-timing` | A | candidate | +0.55 | -39.5% | 0.000888 | 0.87 | 0.992 |
| `equity-premium-timing` | B | rejected | +0.32 | -33.8% | 0.00286 | 0.38 | 0.848 |
| `equity-premium-timing` | C | rejected | +0.03 | -36.2% | 0.00295 | 0.24 | 0.131 |
| `equity-premium-timing` | D | rejected | +0.35 | -44.0% | 0.00377 | 0.71 | 0.887 |
| `equity-premium-timing` | E | rejected | -0.03 | -50.4% | 0.00359 | 0.24 | 0.057 |
| `equity-premium-timing` | G | rejected | +0.32 | -33.8% | 0.00248 | 0.29 | 0.462 |
| `equity-premium-timing-sized` | A | candidate | +0.45 | -49.8% | 0.00449 | 0.87 | 0.971 |
| `equity-premium-timing-sized` | B | rejected | +0.17 | -49.8% | 0.0052 | 0.43 | 0.474 |
| `equity-premium-timing-sized` | C | rejected | +0.00 | -56.3% | 0.00437 | 0.30 | 0.095 |
| `equity-premium-timing-sized` | D | candidate | +0.43 | -56.9% | 0.0052 | 0.90 | 0.959 |
| `equity-premium-timing-sized` | E | rejected | +0.01 | -62.4% | 0.00503 | 0.33 | 0.100 |
| `equity-premium-timing-sized` | G | rejected | +0.17 | -49.8% | 0.0052 | 0.43 | 0.474 |
| `es-vol-target` | A | candidate | +0.38 | -30.3% | 0.00648 | 0.79 | 0.973 |
| `es-vol-target` | B | rejected | +0.28 | -16.3% | 0.0105 | 0.33 | 0.891 |
| `es-vol-target` | C | rejected | +0.16 | -10.2% | 0.00989 | 0.19 | 0.652 |
| `es-vol-target` | D | candidate | +0.35 | -30.3% | 0.013 | 0.89 | 0.954 |
| `es-vol-target` | E | rejected | +0.16 | -16.9% | 0.0129 | 0.24 | 0.658 |
| `etf-momentum` | A | candidate | +0.37 | -60.4% | 0.0135 | 1.00 | 0.983 |
| `etf-momentum` | B | rejected | +0.27 | -30.1% | 0.00967 | 0.31 | 0.902 |
| `etf-momentum` | C | rejected | +0.22 | -13.8% | 0.00706 | 0.17 | 0.825 |
| `etf-momentum` | D | candidate | +0.52 | -26.3% | 0.0138 | 0.69 | 0.996 |
| `etf-momentum` | E | rejected | +0.20 | -14.4% | 0.0056 | 0.13 | 0.786 |
| `eth-btc-rotation-monthly` | A | candidate | +0.89 | -89.6% | 0.0303 | 1.00 | 0.999 |
| `eth-btc-rotation-monthly` | B | rejected | +0.29 | -89.8% | 0.0219 | 0.55 | 0.579 |
| `eth-btc-rotation-monthly` | C | rejected | +0.29 | -72.2% | 0.0149 | 0.37 | 0.590 |
| `eth-btc-rotation-monthly` | D | candidate | +0.79 | -32.7% | 0.00692 | 0.20 | 0.994 |
| `eth-btc-rotation-monthly` | E | rejected | +0.17 | -21.9% | 0.00336 | 0.08 | 0.363 |
| `futures-risk-parity-commodities` | A | candidate | +0.55 | -20.6% | 0.00336 | 1.00 | 0.972 |
| `futures-risk-parity-commodities` | B | rejected | +0.48 | -7.6% | 0.00966 | 0.39 | 0.948 |
| `futures-risk-parity-commodities` | C | rejected | +0.12 | -6.9% | 0.00918 | 0.21 | 0.323 |
| `futures-risk-parity-commodities` | D | candidate | +0.53 | -29.0% | 0.00636 | 1.59 | 0.969 |
| `futures-risk-parity-commodities` | E | rejected | +0.15 | -14.4% | 0.0152 | 0.36 | 0.403 |
| `futures-risk-parity-commodities-vol-target` | A | candidate | +0.55 | -30.0% | 0.00322 | 1.58 | 0.973 |
| `futures-risk-parity-commodities-vol-target` | B | candidate | +0.54 | -14.3% | 0.0138 | 0.64 | 0.969 |
| `futures-risk-parity-commodities-vol-target` | C | rejected | +0.16 | -14.5% | 0.0144 | 0.36 | 0.446 |
| `futures-risk-parity-commodities-vol-target` | D | candidate | +0.55 | -30.0% | 0.00322 | 1.58 | 0.973 |
| `futures-risk-parity-commodities-vol-target` | E | rejected | +0.16 | -14.5% | 0.0144 | 0.36 | 0.446 |
| `gold-dollar-trend-dxy` | A | candidate | +0.50 | -49.1% | 0.0151 | 0.74 | 0.964 |
| `gold-dollar-trend-dxy` | B | rejected | +0.43 | -20.2% | 0.0118 | 0.29 | 0.929 |
| `gold-dollar-trend-dxy` | C | rejected | +0.33 | -14.9% | 0.011 | 0.20 | 0.852 |
| `gold-dollar-trend-dxy` | D | candidate | +0.57 | -34.3% | 0.0145 | 0.48 | 0.978 |
| `gold-dollar-trend-dxy` | E | rejected | +0.36 | -9.3% | 0.00884 | 0.15 | 0.878 |
| `gold-dollar-trend-dxy` | G | rejected | +0.44 | -15.1% | 0.00938 | 0.35 | 0.933 |
| `gold-real-yield` | A | rejected | +0.46 | -39.2% | 0.0483 | 0.50 | 0.946 |
| `gold-real-yield` | B | rejected | +0.41 | -14.3% | 0.0209 | 0.19 | 0.923 |
| `gold-real-yield` | C | rejected | +0.19 | -12.5% | 0.0155 | 0.12 | 0.636 |
| `gold-real-yield` | D | rejected | +0.41 | -31.5% | 0.0337 | 0.34 | 0.925 |
| `gold-real-yield` | E | rejected | +0.18 | -12.2% | 0.0122 | 0.09 | 0.610 |
| `gold-real-yield` | G | rejected | +0.44 | -15.1% | 0.00938 | 0.35 | 0.932 |
| `greenwald-epv-sp100` | A | candidate | +0.63 | -47.8% | 0.00751 | 0.76 | 0.993 |
| `greenwald-epv-sp100` | B | rejected | +0.22 | -48.0% | 0.0033 | 0.30 | 0.628 |
| `greenwald-epv-sp100` | C | rejected | +0.09 | -49.6% | 0.00394 | 0.22 | 0.337 |
| `greenwald-epv-sp100` | D | candidate | +0.51 | -22.1% | 0.00332 | 0.30 | 0.968 |
| `greenwald-epv-sp100` | E | rejected | -0.06 | -22.9% | 0.0017 | 0.09 | 0.115 |
| `gross-profitability-sp100` | A | candidate | +0.74 | -31.1% | 0.00488 | 1.00 | 0.999 |
| `gross-profitability-sp100` | B | rejected | +0.19 | -31.1% | 0.00399 | 0.35 | 0.480 |
| `gross-profitability-sp100` | C | rejected | -0.04 | -33.7% | 0.00402 | 0.26 | 0.087 |
| `gross-profitability-sp100` | D | rejected | +0.49 | -32.3% | 0.00574 | 0.74 | 0.947 |
| `gross-profitability-sp100` | E | rejected | -0.07 | -39.1% | 0.00382 | 0.23 | 0.066 |
| `hyg-lending-standards` | A | rejected | +0.58 | -10.3% | 0.00593 | 0.50 | 0.936 |
| `hyg-lending-standards` | B | rejected | -0.12 | -6.6% | 0.00348 | 0.23 | 0.010 |
| `hyg-lending-standards` | C | rejected | -0.23 | -6.6% | 0.00339 | 0.17 | 0.002 |
| `hyg-lending-standards` | D | rejected | +0.22 | -14.1% | 0.00986 | 0.76 | 0.238 |
| `hyg-lending-standards` | E | rejected | -0.30 | -15.6% | 0.00585 | 0.31 | 0.000 |
| `hyg-lending-standards` | G | rejected | -0.08 | -22.1% | 0.00307 | 0.33 | 0.010 |
| `insider-open-market-buyers` | A | candidate | +0.57 | -39.7% | 0.0202 | 1.00 | 0.974 |
| `insider-open-market-buyers` | B | rejected | +0.06 | -26.6% | 0.0166 | 0.34 | 0.259 |
| `insider-open-market-buyers` | C | rejected | -0.26 | -20.7% | 0.015 | 0.23 | 0.004 |
| `insider-open-market-buyers` | D | rejected | +0.39 | -28.0% | 0.0174 | 0.70 | 0.888 |
| `insider-open-market-buyers` | E | rejected | -0.26 | -23.6% | 0.0126 | 0.20 | 0.003 |
| `macro-cues` | A | candidate | +0.37 | -30.4% | 0.00538 | 0.56 | 0.982 |
| `macro-cues` | B | rejected | +0.30 | -13.1% | 0.00523 | 0.24 | 0.938 |
| `macro-cues` | C | rejected | +0.23 | -12.7% | 0.00401 | 0.16 | 0.838 |
| `macro-cues` | D | candidate | +0.42 | -20.9% | 0.00657 | 0.51 | 0.988 |
| `macro-cues` | E | rejected | +0.21 | -17.5% | 0.00422 | 0.16 | 0.802 |
| `macro-cues` | G | rejected | +0.27 | -33.8% | 0.00517 | 0.30 | 0.900 |
| `pead-sp100-sue` | A | candidate | +0.53 | -31.2% | 0.0294 | 0.96 | 0.978 |
| `pead-sp100-sue` | B | rejected | +0.13 | -33.9% | 0.0269 | 0.40 | 0.479 |
| `pead-sp100-sue` | C | rejected | -0.27 | -32.9% | 0.0218 | 0.27 | 0.014 |
| `pead-sp100-sue` | D | rejected | +0.44 | -18.6% | 0.0244 | 0.62 | 0.943 |
| `pead-sp100-sue` | E | rejected | -0.25 | -18.6% | 0.0165 | 0.21 | 0.017 |
| `sp100-momentum-12-1` | A | candidate | +0.52 | -44.9% | 0.0301 | 1.00 | 0.985 |
| `sp100-momentum-12-1` | B | rejected | +0.15 | -30.6% | 0.0149 | 0.34 | 0.506 |
| `sp100-momentum-12-1` | C | rejected | +0.19 | -23.4% | 0.0114 | 0.23 | 0.617 |
| `sp100-momentum-12-1` | D | candidate | +0.52 | -20.8% | 0.0189 | 0.55 | 0.984 |
| `sp100-momentum-12-1` | E | rejected | +0.29 | -13.3% | 0.00727 | 0.15 | 0.799 |
| `spin-offs` | A | candidate | +0.50 | -60.1% | 0.00687 | 0.94 | 0.984 |
| `spin-offs` | B | rejected | +0.25 | -59.8% | 0.00762 | 0.37 | 0.762 |
| `spin-offs` | C | rejected | -0.11 | -44.5% | 0.00588 | 0.19 | 0.021 |
| `spin-offs` | D | candidate | +0.51 | -16.3% | 0.00705 | 0.24 | 0.993 |
| `spin-offs` | E | rejected | -0.08 | -17.2% | 0.00213 | 0.04 | 0.031 |
| `spin-offs-capped-2y` | A | candidate | +0.44 | -65.9% | 0.00631 | 0.66 | 0.981 |
| `spin-offs-capped-2y` | B | rejected | +0.22 | -49.2% | 0.00687 | 0.27 | 0.694 |
| `spin-offs-capped-2y` | C | rejected | +0.09 | -43.8% | 0.00569 | 0.17 | 0.298 |
| `spin-offs-capped-2y` | D | candidate | +0.40 | -32.4% | 0.00718 | 0.26 | 0.966 |
| `spin-offs-capped-2y` | E | rejected | -0.00 | -18.4% | 0.00277 | 0.05 | 0.102 |
| `spin-offs-smallest-8` | A | candidate | +0.48 | -73.6% | 0.0114 | 0.96 | 0.974 |
| `spin-offs-smallest-8` | B | rejected | +0.12 | -60.4% | 0.0101 | 0.35 | 0.388 |
| `spin-offs-smallest-8` | C | rejected | +0.15 | -49.8% | 0.00856 | 0.24 | 0.464 |
| `spin-offs-smallest-8` | D | rejected | +0.34 | -32.6% | 0.00794 | 0.29 | 0.876 |
| `spin-offs-smallest-8` | E | rejected | +0.14 | -13.9% | 0.00277 | 0.06 | 0.441 |
| `us-intl-dual-momentum-daily` | A | candidate | +0.50 | -25.9% | 0.0487 | 0.77 | 0.994 |
| `us-intl-dual-momentum-daily` | B | candidate | +0.47 | -14.6% | 0.0246 | 0.35 | 0.989 |
| `us-intl-dual-momentum-daily` | C | rejected | +0.18 | -12.0% | 0.0205 | 0.20 | 0.628 |
| `us-intl-dual-momentum-daily` | D | candidate | +0.47 | -15.5% | 0.0413 | 0.59 | 0.989 |
| `us-intl-dual-momentum-daily` | E | rejected | +0.13 | -12.4% | 0.0203 | 0.18 | 0.476 |
| `volatility-managed-spy` | A | candidate | +0.53 | -37.5% | 0.00593 | 0.84 | 0.999 |
| `volatility-managed-spy` | B | rejected | +0.34 | -20.3% | 0.00564 | 0.28 | 0.937 |
| `volatility-managed-spy` | C | rejected | +0.33 | -10.9% | 0.00442 | 0.17 | 0.931 |
| `volatility-managed-spy` | D | candidate | +0.52 | -43.6% | 0.019 | 1.32 | 0.998 |
| `volatility-managed-spy` | E | rejected | +0.31 | -23.7% | 0.00913 | 0.30 | 0.909 |
| `vwehx-lending-standards` | A | paper trade | +0.97 | -9.3% | 0.00669 | 0.52 | 1.000 |
| `vwehx-lending-standards` | B | rejected | -0.03 | -9.8% | 0.00256 | 0.18 | 0.003 |
| `vwehx-lending-standards` | C | rejected | -0.16 | -5.6% | 0.00205 | 0.10 | 0.000 |
| `vwehx-lending-standards` | D | candidate | +0.71 | -22.8% | 0.0131 | 1.01 | 0.999 |
| `vwehx-lending-standards` | E | rejected | -0.22 | -13.4% | 0.00413 | 0.20 | 0.000 |
| `vwehx-lending-standards` | G | rejected | +0.04 | -19.7% | 0.00234 | 0.27 | 0.015 |
