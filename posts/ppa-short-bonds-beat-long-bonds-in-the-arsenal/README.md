# Short Bonds Beat Long Bonds in the Arsenal: Twenty-One Years of PPA Across Ten Systematic Tests

Published 2026-12-28.

Across 21.2 years of live daily trading, the Invesco Aerospace & Defense ETF (`PPA`) compounded at 13.14% a year with 20.79% volatility and a 0.61 Sharpe ratio over Treasury bills. That return stream hides violent drawdowns (-57.37% in 2007 to 2009 and -43.92% in 2020), a steep high-VIX return cliff, and strong volatility clustering. We onboarded `PPA`, reviewed three foundational papers on defense-equity fiscal shocks and geopolitical volatility, and tested ten systematic strategies after costs. Eight strategies finished as candidates, two failed outright, and only two cleared Romano-Wolf StepM multiple-testing control. The biggest surprise came from the Treasury bond tests: pairing `PPA` with short-term Treasuries (`VGSH`) passed StepM at a 0.654 Sharpe and -19.65% maximum drawdown, crushing long-term Treasuries (`TLT`, 0.395 Sharpe and -31.38% drawdown) by 0.259 Sharpe points.

## Inside the Wrapper: SPADE Rules, Concentration, and the Offshore Tax Trap

Invesco launched `PPA` on 2005-10-26 to track the SPADE Defense Index. Unlike pure-play defense contractor baskets, the SPADE index holds roughly 67 to 70 U.S.-listed companies spanning aerospace manufacturing, defense primes, homeland security, and government space operations. It rebalances quarterly using modified market-capitalization weights and caps any single stock at 10% at each rebalance.

By late 2026, fund assets stand near $7.66 billion with a 0.58% total expense ratio (0.50% management fee). The top ten constituents account for more than 60% of assets: GE Aerospace (~9.5%), `RTX` (~9.3%), `LMT` (~8.9%), Boeing (~7.0%), `GD` (~5.5%), Northrop Grumman (~5.2%), Howmet Aerospace (~4.2%), L3Harris (~4.0%), Honeywell Aerospace (~3.9%), and TransDigm (~3.7%). That mix blends multi-year Pentagon procurement with cyclical commercial aviation aftermarket revenue.

Trading liquidity on NYSE Arca is solid for monthly strategies. Over the 252 trading days ending 2026-12-28, median daily volume reached 226,050 shares ($36.92 million). Our registry (`registry/tickers/PPA.yaml`) models a 5 bps quoted spread, aligned with Invesco's 0.03% to 0.09% 30-day median bid-ask range.

One critical friction hits U.K. taxable investors. We checked HMRC's 2026-12-04 approved offshore reporting funds list by ISIN (`US46137V1008`) and fund name and found zero matches. `PPA` is therefore registered in `open_familyoffice/offshore_funds/__init__.py` as a non-reporting offshore fund. U.K. investors face offshore income gain taxation at marginal income rates on every profitable disposal, with no annual capital gains allowance. U.S., Australian, New Zealand, and UAE accounts follow standard U.S. ETF rules.

## What the Academic Literature Predicts

Defense equities occupy a unique corner of financial economics because their primary customer is the sovereign state. Three newly reviewed papers frame our empirical hypotheses alongside the repository's existing defense literature:

- **Defense equities lead fiscal outlays.** [Using Stock Returns to Identify Government Spending Shocks](../../docs/literature/defense-stock-fiscal-shocks.md) (Fisher and Peters, 2010) shows that innovations in accumulated excess returns of U.S. military contractors identify unanticipated government spending shocks ahead of national-accounts data, yielding a cumulative five-year fiscal multiplier near 1.5. This extends [Identifying Government Spending Shocks](../../docs/literature/identifying-government-spending-shocks.md) (Ramey, 2011) directly into tradable defense equities.
- **Fiscal shocks hit long-term bonds.** [How Does the US Government Finance Fiscal Shocks?](../../docs/literature/fiscal-shocks-debt-financing.md) (Berndt, Lustig, and Yeltekin, 2012) adds defense stock returns to a federal budget VAR. Primary surpluses finance ~70% to 73% of surprise spending shocks, while lower market values of existing Treasury debt absorb ~9%. Crucially, long-term debt absorbs far more fiscal valuation risk than short-term debt, creating a structural wedge between `TLT` and `VGSH` during defense-spending booms.
- **Geopolitical risk predicts volatility, not returns.** [Does Geopolitical Risks Predict Stock Returns and Volatility of Leading Defense Companies?](../../docs/literature/geopolitical-risk-defense-volatility.md) (Apergis, Bonato, Gupta, and Kyei, 2018) tests 24 leading defense firms from 1985 to 2016 using nonparametric quantile causality. Geopolitical risk shows zero return predictability across the panel, yet predicts realized volatility for 50% of defense companies. This complements [Measuring Geopolitical Risk](../../docs/literature/measuring-geopolitical-risk.md) (Caldara and Iacoviello, 2022) and argues for volatility-controlled exposure over headline chasing.

Existing repo reviews complete the picture: [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../../docs/literature/government-spending-political-cycles.md) (Belo, Gala, and Li, 2013) documents presidential-cycle return shifts in government-exposed industries, while [Economic Incentives and the Defense Procurement Process](../../docs/literature/defense-procurement-incentives.md) (Rogerson, 1994) and [Political Influence and the Renegotiation of Government Contracts](../../docs/literature/government-contract-renegotiation.md) (Brogaard, Denes, and Duchin, 2021) explain contract-margin and renegotiation mechanics.

## Anatomy of 21.2 Years of Daily Tape

Our local `yahoo-finance` series (`docs/tickers/PPA.md`) covers 5,325 daily bars from 2005-10-26 through 2026-12-28 with zero gaps longer than 5 calendar days. On 2026-12-28, `PPA` closed at $167.57, sitting 9.34% below its 2026-03-02 adjusted all-time high of $184.84. Total return reached +7.42% in 2026 year-to-date and +8.38% in Q4 2026.

Three statistical properties define the daily distribution:

1. **Moderate negative skew and heavy symmetric tails.** Daily skewness is -0.34 with kurtosis of 11.28 (normal = 3). Hill tail exponents sit nearly symmetrically at 2.75 +/- 0.17 (lower) and 2.79 +/- 0.17 (upper).
2. **Negative short-term return autocorrelation versus intense volatility clustering.** Raw return autocorrelation is negative at lag 1 (-0.028), lag 5 (-0.014), and lag 21 (-0.033) against a 0.014 Bartlett standard error. Absolute-return autocorrelation is massive: 0.269 at lag 1, 0.273 at lag 5, and 0.173 at lag 21. Short-horizon momentum should whipsaw, whereas volatility management has a strong empirical target.
3. **A sharp high-VIX return cliff.** Across `VIXCLS` and `T10Y2Y` regimes, calm-VIX sessions generated every dollar of cumulative return. Condition 1 (42.2% of days) averaged +0.104% +/- 0.020%/d (std 0.965%), and Condition 2 (48.0%) averaged +0.065% +/- 0.025%/d (std 1.272%). Both high-VIX regimes lost money with more than double the daily standard deviation: Condition 3 (1.7%) averaged -0.579% +/- 0.235%/d (std 2.263%), and Condition 4 (8.1%) averaged -0.093% +/- 0.114%/d (std 2.365%).

Cross-asset correlations clarify why diversification partners matter. `PPA` correlates at 0.843 with `SPY` (Newey-West beta 0.91 +/- 0.02), leaving little dispersion for broad-market rotation. By contrast, correlations with `AGG` (-0.045, beta -0.18 +/- 0.13) and `GLD` (0.075, beta 0.08 +/- 0.03) sit near zero.

Q4 2026 price action illustrated how political shocks and earnings compete inside `PPA`. On 2026-10-26, strong Q3 prime earnings lifted `PPA` +2.65% (+1.94% over `SPY`). Immediately after the November 3 U.S. midterm elections delivered Democratic control of Congress, `PPA` fell -3.01% on 2026-11-04 (-4.66% less `SPY`) as investors priced tighter scrutiny of future NDAA budgets, followed by -4.04% on 2026-11-05 (+0.36% less `SPY`). Buyers stepped in quickly on 2026-11-09 (+4.00%, +1.63% less `SPY`), and `PPA` gained another +1.59% (+1.54% less `SPY`) on 2026-12-09 after the FOMC hiked rates 25 bps to 4.00%–4.25%.

## The Ten-Strategy Empirical Gauntlet

We backtested ten `ppa-*` strategies sequentially through `scripts/backtest.py` with realistic spreads, commissions, and idle-cash Treasury bill yields: four standalone timing rules (including an explicit weekly momentum falsification test) and six monthly dual-momentum cross-asset switches.

| Strategy | Window | CAGR | Vol | Net Sharpe | B&H Sharpe | Max DD | DSR | StepM | FF5+Mom Alpha | Post-Split OOS | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| `ppa-gld-defense-gold-barbell` | 2005–2026 | 9.70% | 12.57% | 0.659 | 0.756 | -23.05% | 0.999 | Fail | +5.66% | 0.761 | candidate |
| `ppa-vgsh-defense-safe-harbor` | 2006–2026 | 8.71% | 10.97% | 0.654 | 0.544 | -19.65% | 0.998 | **Pass** | +3.80% | 0.791 | candidate |
| `ppa-vix-calm-regime-trend` | 2006–2026 | 8.73% | 12.83% | 0.587 | 0.622 | -30.46% | 0.996 | Fail | +3.37% | 0.706 | candidate |
| `ppa-spy-defense-vs-market-duel` | 1993–2026 | 8.39% | 13.31% | 0.516 | 0.558 | -31.97% | 0.998 | Fail | -0.67% | 0.635 | candidate |
| `ppa-vol-managed-long-trend` | 2006–2026 | 7.68% | 14.23% | 0.484 | 0.622 | -39.89% | 0.985 | Fail | +1.04% | 0.618 | candidate |
| `ppa-qqq-defense-vs-nasdaq-duel` | 2000–2026 | 6.60% | 14.14% | 0.407 | 0.349 | -25.24% | 0.983 | Fail | +0.33% | 0.648 | candidate |
| `ppa-tlt-fiscal-duration-barbell` | 2003–2026 | 6.00% | 12.09% | 0.395 | 0.621 | -31.38% | 0.973 | Fail | +2.56% | 0.650 | candidate |
| `ppa-lmt-etf-vs-prime-duel` | 1962–2026 | 9.20% | 13.30% | 0.384 | 0.306 | -29.49% | 0.999 | **Pass** | +0.18% | 0.710 | candidate |
| `ppa-yield-curve-steep-trend` | 2006–2026 | 5.44% | 13.40% | 0.344 | 0.622 | -39.36% | 0.940 | Fail | -0.68% | 0.472 | rejected |
| `ppa-short-term-momentum-weekly` | 2006–2026 | 2.51% | 10.64% | 0.121 | 0.616 | -24.61% | 0.710 | Fail | -1.65% | 0.286 | rejected |

None of the ten rules qualified for the shared pool (the closest was `ppa-vgsh-defense-safe-harbor` at `null_p = 0.149`, followed by `ppa-gld-defense-gold-barbell` at `0.248`). Yet the pattern of winners and losers tells a coherent economic story.

## Lesson 1: Why Short Treasuries Crushed Long Treasuries

The sharpest empirical finding in the entire suite is the gulf between `ppa-vgsh-defense-safe-harbor` and `ppa-tlt-fiscal-duration-barbell`. Both run the exact same monthly dual-momentum rule (126-day score, 200-day trend filter, 12% target volatility). Only the Treasury partner changes.

- **`VGSH` (1–3 year Treasuries):** 8.71% CAGR, 10.97% volatility, **0.654 Sharpe** (beating 0.544 buy-and-hold by +0.110), **-19.65% max drawdown** (versus -57.44% for 1/N), +3.80% +/- 2.07% FF5+momentum alpha, 0.791 post-2013 out-of-sample Sharpe, and a **StepM pass**.
- **`TLT` (20+ year Treasuries):** 6.00% CAGR, 12.09% volatility, **0.395 Sharpe** (trailing 0.621 buy-and-hold by -0.226), **-31.38% max drawdown** (worse than -27.25% for 1/N), +2.56% +/- 2.33% alpha, and a **StepM fail**.

Berndt, Lustig, and Yeltekin (2012) explain the mechanism. Long-duration Treasuries absorb fiscal-valuation and inflation shocks. When geopolitical conflict and defense spending collide with rising rates—as in 2022 to 2024—long bonds suffer severe capital losses right when investors expect safety. Short-term Treasuries (`VGSH`) avoid duration crashes, preserve dry powder during defense pullbacks, and collect higher front-end yields when rates rise.

## Lesson 2: Why Gold Earned the Highest Alpha Yet Failed StepM

`ppa-gld-defense-gold-barbell` posted the highest raw Sharpe (0.659), highest annualized return (9.70%), and highest FF5 plus momentum alpha (+5.66% +/- 2.42% at just 0.20 market beta and 15.8% $R^2$) of all ten tests. It also cut maximum drawdown from -33.88% to -23.05%.

Why did it fail StepM? Because its 1/N buy-and-hold benchmark already compounds at 12.14% a year with a 0.756 Sharpe (0.932 post-2013 versus 0.761 for the switch). When two assets carry a 0.075 daily correlation and both enjoy secular tailwinds, a winner-take-all monthly switch (`top_k: 1`) forfeits simultaneous rallies. Static diversification between `PPA` and `GLD` is already so effective that tactical switching struggles to clear the multiple-testing hurdle.

## Lesson 3: Why All Four Standalone Timing Rules Trailed Buy-and-Hold

None of the four standalone `PPA` rules beat buy-and-hold's 0.622 Sharpe:

- **`ppa-vix-calm-regime-trend`** came closest (0.587 Sharpe, 8.73% CAGR, +3.37% alpha) and slashed maximum drawdown almost in half from -57.44% to -30.46%. That confirms the Condition 3 and Condition 4 VIX cliff, even though monthly rebalancing cannot dodge intramonth shocks like March 2020.
- **`ppa-vol-managed-long-trend`** delivered 0.484 Sharpe and -39.89% max drawdown. Pure 200-day trend plus 63-day volatility scaling reduced tail risk by 17.6 percentage points but re-entered too slowly after V-shaped recoveries.
- **`ppa-yield-curve-steep-trend`** was **rejected** (0.344 Sharpe, 5.44% CAGR, -0.68% alpha, 64.6% time in market). Gating defense stocks on `T10Y2Y > 0` falsely sidelined `PPA` during the prolonged 2022 to 2024 yield-curve inversion while NATO re-armament drove defense backlogs to records.
- **`ppa-short-term-momentum-weekly`** was **rejected** cleanly (0.121 Sharpe, 2.51% CAGR, DSR 0.710, `null_p = 0.998`, -1.65% alpha, 0.936 cumulative cost drag). Negative lag-1, lag-5, and lag-21 autocorrelation turned weekly trend chasing into pure whipsaw, confirming our pre-test falsification prediction.

## Lesson 4: Equity Duels and the Prefix Effect

Among the three equity duels, `ppa-spy-defense-vs-market-duel` (0.516 Sharpe vs 0.558 B&H, -0.67% alpha) suffered from the 0.843 daily correlation between `PPA` and `SPY`, leaving too little relative dispersion after turnover. `ppa-qqq-defense-vs-nasdaq-duel` beat its full-sample benchmark (0.407 vs 0.349 Sharpe) and cut drawdown from -82.96% to -25.24%, but trailed badly post-2013 (0.648 vs 0.982) as mega-cap tech compounded.

`ppa-lmt-etf-vs-prime-duel` passed StepM (0.384 vs 0.306 Sharpe, -29.49% vs -95.31% max drawdown, DSR 0.999). Honest scrutiny requires noting a major caveat: because `LMT` starts in 1962 while `PPA` launched in October 2005, the first 43 years test trend-filtered `LMT` alone. Avoiding legacy Lockheed's 1970s near-bankruptcy drives the StepM pass; post-2013, the duel trails 1/N slightly (0.710 vs 0.803).

## Practical Portfolio Takeaways

Four actionable conclusions follow from this research:

1. **Use short-duration Treasuries (`VGSH`) as the tactical ballast for `PPA`.** `ppa-vgsh-defense-safe-harbor` is the cleanest systematic survivor in the suite: StepM pass, -19.65% max drawdown, 0.654 full-sample Sharpe, and 0.791 post-2013 Sharpe.
2. **Hold `PPA` and `GLD` together rather than switching winner-take-all.** Their 0.075 correlation makes static pairing hard to beat with monthly rotation.
3. **Skip yield-curve gates and weekly momentum on defense equities.** Defense budgets ignore curve inversions, and negative short-term autocorrelation punishes fast trading.
4. **Mind U.K. offshore tax status.** Because `PPA` is not on HMRC's reporting-fund list, U.K. taxable investors should evaluate UCITS alternatives or tax-sheltered wrappers before trading it.

Looking into Q1 2027, the new U.S. Congress convenes in January with FY2027–FY2028 defense authorization in focus, while `PPA`'s top primes report full-year 2026 earnings and backlog guidance in late January and early February.
