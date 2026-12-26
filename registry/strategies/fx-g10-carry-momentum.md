# G10 currency carry and 12-month momentum combined by rank, quarterly

Draw `draw-1215082103`: an explore draw for a quarterly strategy in the fx market. This is a new unit in its own family. This thesis was written before any test.

## In brief

- **Claim:** Combining G10 currency carry and 12-month spot momentum by rank beats Treasury bills after costs with smaller drawdowns than standalone carry.
- **Rule:** Each quarter, weight seven dollar-quoted G10 pairs long-short by the sum of their carry and 252-day spot-return percentile ranks.
- **Result:** Sharpe +0.11 and +2.2% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 13.7%; rejected.

## The claim

Across seven G10 currencies, each quoted in US dollars (`EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `JPYUSD`, `CADUSD`, `CHFUSD`), combining a currency's cross-sectional carry rank and its trailing 12-month spot momentum rank in equal proportions earns a positive excess return over three-month US Treasury bills after spreads, commissions, and carry, with milder left-tail risk than standalone currency carry. Rebalancing quarterly and weighting each currency by its composite rank distance from the cross-sectional mean keeps the portfolio dollar-neutral and holds turnover low enough to survive retail FX spreads.

## The mechanism

Two distinct economic channels operate simultaneously and offset each other's weaknesses:

- **Carry (global volatility and liquidity risk premium).** Currencies with higher short-term interest rates earn excess returns over low-rate currencies because they depreciate sharply when global FX volatility spikes and funding liquidity dries up, while low-rate safe havens (`JPY`, `CHF`) appreciate in crises (Koijen et al. 2018; Menkhoff et al. 2012, *JF*; Mancini et al. 2013). Long-short currency carry therefore carries negative skewness (−0.68 to −0.92 in the literature) and suffers abrupt drawdowns during global recessions. The counterparties who pay this premium are risk-averse hedgers, international corporate treasurers, and central banks that accept lower expected returns for safe-haven liquidity insurance.
- **Cross-sectional currency momentum (slow adjustment and crisis hedge).** Currencies that have appreciated over the past year tend to continue outperforming recent losers as macroeconomic surprises, monetary policy cycles, and capital flows adjust gradually rather than instantaneously (Menkhoff et al. 2012, *JFE*; Asness et al. 2013). Crucially, Menkhoff et al. (2012, *JFE*) show that long-short currency momentum is virtually uncorrelated with carry (correlation 0.04, Table 5), has non-negative skewness (+0.06 vs carry's −0.69, Table 4), and gained (+0.80% a month) during the July 2007–June 2009 financial crisis while carry lost (−0.05% a month). Ilmanen (2011) likewise reports that in the 15 worst equity months since 1985, carry lost in 11 while trend gained in 13. The counterparties are investors who underreact to policy shifts and central banks that lean against exchange-rate moves.
- **Why combine them quarterly in a single quote convention.** Combining carry and spot momentum by equal cross-sectional percentile rank diversifies two near-orthogonal style premia inside one netted, dollar-neutral book: positions where carry and momentum disagree cancel internally rather than paying two-way spreads. Quoting all seven currencies against the US dollar ensures that `carry` ranks foreign short rates consistently (since the US short rate cancels across all seven pairs), `return` ranks foreign spot appreciation consistently, and equal gross long and short exposures cancel net US dollar risk—avoiding the mixed-quote distortion present in earlier units such as `g10-fx-carry` and `fx-g10-value-momentum`. Rebalancing quarterly limits turnover relative to monthly momentum rules whose developed-currency edge is eroded by spreads (Menkhoff et al. 2012, *JFE*, Table A.13).

## The sources

- **Main source for the out-of-sample split:** Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). "Carry". *Journal of Financial Economics* 127(2), pp. 197–225 (NBER Working Paper w19325, August 2013). Reviewed in `docs/literature/carry.md`. Documents rank-weighted long-short currency carry (Sharpe 0.68 gross, skewness −0.68, predictive slope 1.09 with t = 2.69). Sample end: **2012-09-30** (September 2012); published: **2018**. Using 2012-09-30 as the split date places the post-source window out of sample for every paper cited below.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). "Currency momentum strategies". *Journal of Financial Economics* 106(3), pp. 660–684. Reviewed in `docs/literature/currency-momentum.md`. Sample end: **2010-01-31**; published: **2012**. Shows MOM(f, h) is nearly uncorrelated with carry (0.04), has skewness +0.06 vs carry's −0.69, and gained during 2007–2009 while carry lost, while warning that standalone developed-currency momentum is weak after spreads (MOM(1,1) net return 0.79%, t = 0.44 on 15 developed currencies) and decays at longer holds.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). "Carry trades and global foreign exchange volatility". *Journal of Finance* 67(2), pp. 681–718. Reviewed in `docs/literature/carry-fx-volatility.md`. Sample end: **2009-08-31**; published: **2012-04-01**. Reports Sharpe 0.56 and skewness −0.92 for 15 developed currencies and traces carry losses to global FX volatility spikes.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). "Value and momentum everywhere". *Journal of Finance* 68(3), pp. 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Sample end: **2011-07-31**; published: **2013**. Provides the rank-minus-average-rank dollar-neutral factor construction and 50/50 multi-style combination framework, noting that momentum outside equities is stronger without skipping the most recent month.
- Ilmanen, A. (2011). *Expected Returns*. Wiley. Reviewed in `docs/literature/expected-returns-ilmanen.md`. Sample end: **2009**; published: **2011**. Documents the crisis complementarity of currency carry and trend/momentum.
- Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013). "Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums". *Journal of Finance* 68(5), pp. 1805–1841. Reviewed in `docs/literature/fx-liquidity.md`. Documents crisis spread widening and liquidity betas of G10 currencies.

## What the dependency graph says

Only one of the seven tickers has a ticker research report: `docs/tickers/CADUSD.md` (section 4) states that the latest graph build has no usable edge into `CADUSD`. The other six tickers (`EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `JPYUSD`, `CHFUSD`) have no ticker reports yet. In the `all-2020-01-01` suggested-edges build (`registry/graphs/suggested-edges.json`), `fred/IR3TIB01USM156N -> yahoo-finance/CHFUSD=X` (lag 2 months, sign −1, Granger, q = 1.6e-15) indicates that higher US short rates forecast a weaker Swiss franc against the dollar—which agrees in direction with the carry leg of this thesis (higher US rates reduce `CHFUSD` carry). The build's other edges into these seven pairs are daily reciprocal or alternate-feed FX series (`USDCHF=X`, `DEXSZUS`, `6E=F`, `DX-Y.NYB`, `DEXUSEU`, `DEXJPUS`), equity/gold series at 2–5 day lags (`MGC=F`, `MO`, `ENZL`), or cross-country monthly macro series into `AUDUSD` (`CP0000EZ19M086NEST` at lag 3, `IR3TIB01NZM156N` at lag 4, sign −1). This rule rests on the published carry and momentum literature and uses none of the dependency graph's edges.

## The exact rule

- **Tickers:** `EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `JPYUSD`, `CADUSD`, `CHFUSD` (all seven G10 currencies quoted as USD per unit of foreign currency). Each held pair earns or pays its point-in-time FRED OECD three-month base-minus-quote short-rate gap as carry, and idle collateral cash earns three-month US Treasury bills (`DTB3`).
- **Horizon:** `quarterly`.
- **Parameters:** `window: 252` (one year of weekday bars for the momentum leg), `zero: 0` (structural constant used to form the sum of two percentiles as `a - (0 - b)` in the rule grammar).
- **Score:** `percentile(carry) + percentile(return(price(days=weekdays), window))`, written in canonical grammar form as `difference(percentile(carry), difference(value(zero), percentile(return(price(days=weekdays), window))))`. Using spot return (excluding carry) for the momentum leg keeps the two legs distinct rather than double-counting carry; using the full 252-weekday-bar return follows Asness et al. (2013)'s observation that momentum outside equities does not benefit from skipping the most recent month.
- **Sizing:** `weights: score`, `side: long_short` (no `top` cutoff). Each currency is weighted in proportion to its composite score minus the cross-sectional mean score, scaled to 50% gross long and 50% gross short (unit gross exposure, zero net US dollar exposure).
- **Benchmark:** `cash` (three-month US Treasury bills).

## The result expected, and what refutes it

- **Expected:** A modest positive excess return over three-month Treasury bills after spreads, commissions, and carry, with lower downside tail risk (milder skewness and drawdown) than pure G10 carry (`g10-fx-carry`) and a net Sharpe ratio well below the gross academic figures (0.56–0.68 for carry; 0.32–0.95 for momentum) because the universe has only 7 developed currencies (where Menkhoff et al. 2012 find weaker momentum), uses monthly OECD interbank rates in place of daily forwards, rebalances quarterly, and includes more than a decade of post-2012 out-of-sample history during which G10 rate spreads compressed for long stretches.
- **Refuted if:**
  1. The strategy's net mean return is at or below the three-month Treasury bill rate over the full sample, or
  2. The strategy's deflated Sharpe ratio fails the harness's threshold (0.95), or
  3. The excess return over bills fails to stay positive after the main source's sample end (`2012-09-30`).

## The result

The test: `uv run python scripts/backtest.py fx-g10-carry-momentum`, on Yahoo Finance daily FX bars, point-in-time FRED OECD three-month short-rate differentials as carry (#1081, #1415), quoted spreads (1–3 bps from 2024; range-estimated earlier), IBKR FX commissions, idle cash earning three-month Treasury bills (`DTB3`), and before tax (short positions are not covered by the tax model). Because the momentum leg requires 252 weekday bars for all seven pairs, the run spans `2004-10-04` to `2026-12-13` (5,776 daily periods).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.701 against the 0.95 threshold over 1 trial, and StepM does not reject zero alpha at a 10% family-wise error rate. The strategy also does not qualify for the shared pool (in-market PSR 0.701 vs 0.95, though its exposure-matched null p-value is 0.001).

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +62.7% | +50.1% |
| A year | +2.2% | +1.8% |
| Volatility | 4.2% | 0.2% |
| Sharpe ratio | +0.11 | — |
| Sortino ratio | +0.15 | — |
| Max drawdown | −13.7% | 0.0% |

Mean gross exposure was 99.8% with daily turnover of 0.95%. Transaction costs totalled 3.4% of capital, consuming only 5% of the pre-cost Sharpe ratio (well inside Carver's one-third limit), confirming that quarterly rebalancing kept trading drag low. In Fama–French five-factor plus momentum regressions (5,542 periods), the annualized alpha is −0.49% ± 0.82% (R² = 15.4%), with modest positive loadings on `Mkt-RF` (0.087 ± 0.007) and `Mom` (0.033 ± 0.005); the down-market equity beta is 0.089 vs 0.073 in up markets.

Combining carry with 12-month momentum did deliver the expected risk reduction relative to standalone quarterly carry (`g10-fx-carry`): annualized volatility fell from 7.8% to 4.2%, maximum drawdown shrank by more than half from −31.0% to −13.7%, and equity market beta dropped from 0.13 to 0.08, while the full-sample net Sharpe ratio was essentially unchanged (+0.112 vs +0.107). Even so, the lower tail remained heavy (lower tail exponent 2.65 ± 0.16, more than two standard errors below 4), reflecting shocks such as the January 2015 Swiss franc de-peg.

**After the source.** Splitting at the sample end of Koijen, Moskowitz, Pedersen and Vrugt (2018), `2012-09-30`:

- **Before (`2,077` periods):** mean excess over bills `+0.0071%` a period (roughly `+1.8%` a year), Sharpe `+0.74`.
- **After (`3,699` periods):** mean excess over bills `−0.0013%` a period (roughly `−0.3%` a year), Sharpe `+0.43` against bills' `+6.77`.

All of the strategy's excess return over bills occurred prior to October 2012; over the 14 years after the source's sample end, it slightly trailed three-month Treasury bills.

**The thesis did not hold.** Although the full-sample return slightly exceeded bills (+2.2% vs +1.8% a year) and the combination cut volatility and maximum drawdown sharply relative to pure carry, two of the three stated refutation conditions were triggered: the deflated Sharpe ratio (0.701) fell short of 0.95, and excess returns turned negative after `2012-09-30`.

## What it did without

- **Forward discounts and pre-2003 history.** Carry is approximated from monthly OECD three-month interbank rates rather than daily 1-month FX forward points, so the signal carries a monthly publication lag and misses post-2008 covered interest parity deviations. Yahoo Finance daily FX bars start in 2003, excluding the 1983–2003 era that accounts for much of the academic sample. Recorded under `wanted`.
- **Three Scandinavian G10 currencies.** `SEKUSD`, `NOKUSD`, and `DKKUSD` are not registered, narrowing the cross-sectional rank sort from ten developed currencies to seven. Recorded under `wanted`.
- **Before-tax evaluation.** Short currency legs are not covered by the repo's tax model, so the reported figures are before tax.

## Literature issues opened

None. All six cited sources are already reviewed in `docs/literature/` (`carry.md`, `currency-momentum.md`, `carry-fx-volatility.md`, `value-momentum-everywhere.md`, `expected-returns-ilmanen.md`, and `fx-liquidity.md`).
