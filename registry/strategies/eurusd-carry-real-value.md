# Euro–dollar carry gated by five-year real value

Draw `draw-1207193941`: a revise draw of `eurusd-carry` for a monthly strategy in the fx market. This is trial 3 in `eurusd-carry`'s family, not a replacement. This thesis was written before any test.

## In brief

- **Claim:** Gating `EURUSD` carry on five-year real exchange-rate value avoids overvalued carry crashes and beats Treasury bills.
- **Rule:** Each month, hold `EURUSD` on the higher 3-month rate side when five-year real value agrees, else bills.
- **Result:** +1.1% a year against bills' +1.8% from 2004 to 2026 (Sharpe −0.14, drawdown 19%); rejected.

## The claim

Carry on `EURUSD` suffers its worst losses when the higher-yielding currency is already overvalued in real purchasing-power terms. Holding `eurusd-carry`'s direction only when the pair's five-year real exchange-rate change agrees with carry, and holding three-month Treasury bills otherwise, avoids fighting fundamental reversion. The gated rule earns more than bills after costs, with a higher net Sharpe ratio and a smaller drawdown than `eurusd-carry`.

## What failed in `eurusd-carry`

Trial 1 (`eurusd-carry`) held the higher-rate side of `EURUSD` every month. Over 2003 to 2026 it earned +1.3% a year net with a Sharpe ratio of +0.01 and a max drawdown of −40.5%, and was rejected. It stayed fully invested even when the high-rate currency was stretched above purchasing-power parity and primed to fall.

Trial 2 (`eurusd-carry-calm-fx`) gated carry on `EURUSD`'s 21-day realized volatility below its 252-day median. That reactive filter cut volatility from 11.1% to 5.7% and drawdown from −40.5% to −23.3%, lifting net Sharpe to +0.07, yet it was still rejected. Volatility spikes only after a sell-off starts and misses slow, low-volatility depreciations of an overvalued carry currency.

This trial tests a distinct, ex-ante mechanism: fundamental real exchange-rate valuation.

## The mechanism

Uncovered interest parity fails on average, so holding the higher-yielding currency earns carry. That premium is fragile when the high-rate currency has appreciated far above its long-run real equilibrium. Real exchange rates mean-revert over multi-year horizons toward purchasing-power parity (Asness, Moskowitz and Pedersen 2013). When a high-rate currency is also expensive in real terms, carry traders sit exposed to a sharp reversal that wipes out years of rate differentials (Jordà and Taylor 2012).

Filtering carry on real valuation keeps the book in the trade only when both forces point the same way: positive carry earns interest while real undervaluation provides a valuation cushion. When carry and real value disagree, the rule steps aside into three-month Treasury bills. The investors who pay the premium are hedgers and carry buyers who chase yield without regard to real overvaluation.

## The sources

- Jordà, Ò. and Taylor, A. M. (2012). The carry trade and fundamentals: Nothing to fear but FEER itself. *Journal of International Economics* 88(1), 74–90 (September 2012, doi:10.1016/j.jinteco.2012.03.001; NBER Working Paper 15518). Conditioning currency carry on fundamental equilibrium exchange-rate misalignment removes most of the negative skewness and crash losses of naive carry. Sample end: December 2008 (`2008-12-31`, monthly data from January 1986 to December 2008). Published: 2012.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Defines currency value as minus the five-year real exchange-rate change (nominal spot change plus domestic-minus-foreign inflation).
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. *Journal of Financial Economics* 127(2), 197–225. Reviewed in `docs/literature/carry.md`. The source of `eurusd-carry`'s base carry signal.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718. Reviewed in `docs/literature/carry-fx-volatility.md`. The source of trial 2's volatility gate.

## The exact rule

- Ticker: `EURUSD` (Yahoo Finance daily close). Each held day earns the euro 3-month interbank rate less the US rate as carry, and a short pays it (#1081).
- Datasets (point-in-time FRED / ALFRED vintages, #1102):
  - `fred.DEXUSEU`: Federal Reserve H.10 daily USD-per-EUR noon buying rate, starting January 1999. Using `DEXUSEU` instead of Yahoo's `EURUSD` (which begins in December 2003) gives a full five-year lookback by early 2004, keeping the 2004 to 2008 span and the 2008 crisis in the test.
  - `fred.CP0000EZ19M086NEST`: Euro-area HICP, monthly, starting January 1996.
  - `fred.CPIAUCSL`: US CPI for all urban consumers, monthly, starting January 1947.
- Horizon: `monthly`, on daily bars.
- Family: `eurusd-carry` (trial 3 in the family).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters (canonical five-year horizons from Asness et al. 2013, zero tuning):
  - `spot_window: 1260` (five years of daily H.10 spot observations)
  - `cpi_months: 60` (five years of monthly CPI observations)
  - `zero: 0`
- Score: `carry` (euro-area 3-month interbank rate `IR3TIB01EZM156N` less US 3-month interbank rate `IR3TIB01USM156N`, read as known at each bar).
- Five-year real value of the euro against the dollar:
  `real_value = (0 − return(series(fred.DEXUSEU), spot_window)) − (return(series(fred.CP0000EZ19M086NEST), cpi_months) − return(series(fred.CPIAUCSL), cpi_months))`.
  Positive values mean the euro has depreciated in real terms over the past five years (euro undervalued). Negative values mean the euro has appreciated in real terms (euro overvalued, dollar undervalued).
- Gate (`when`): `(carry > $zero and real_value > $zero) or (carry < $zero and real_value < $zero)`.
  Hold `EURUSD` long when both carry and five-year real value favor the euro. Hold `EURUSD` short when both favor the dollar. Otherwise hold three-month Treasury bills.
- Sizing: `weights: equal`, `side: sign`.
- Source split: at Jordà and Taylor's sample end, `2008-12-31` (`published: 2012`).

## The result expected, and what refutes it

Expected: the book sits in Treasury bills roughly half the months, cuts max drawdown well below `eurusd-carry`'s −40.5%, earns positive mean excess over bills after costs, and beats `eurusd-carry`'s net Sharpe ratio (+0.01) while remaining positive after the `2008-12-31` sample end. Because one currency pair still lacks cross-sectional diversification, the net Sharpe ratio is expected to remain modest (roughly +0.15 to +0.40) and may still fall short of the 0.95 DSR bar over three family trials.

Refuted if any of the following hold:

- Mean excess return over three-month Treasury bills (`cash`) after costs is at or below zero.
- Net Sharpe ratio is at or below `eurusd-carry`'s +0.01.
- Deflated Sharpe ratio over the three family trials is below the harness's 0.95 level.
- Mean excess over bills after Jordà and Taylor's `2008-12-31` sample end is at or below zero.

## The result

The test: `scripts/backtest.py eurusd-carry-real-value --family`, on Yahoo's daily `EURUSD` from 2004-02-03 to 2026-12-06 (5,926 daily periods, 22.8 years). Using FRED's `DEXUSEU` back to January 1999 let the five-year real-value gate start in February 2004, keeping the 2008 crisis in the run. Held positions earn or pay FRED EUR–USD carry (#1081), idle cash earns three-month Treasury bills (`DTB3`), and fills pay `EURUSD`'s 1 bp spread plus `ibkr-fx` commissions (#1189) and the default 0.20% a year short-borrow fee (#554). Results are before UK tax because the book holds shorts.

The `--family` run refreshed trials 1 and 2 so all three records count 3 trials. Neither earlier member's verdict changed: `eurusd-carry` stayed rejected (DSR 0.282, net +1.2% a year, Sharpe +0.00, max drawdown −40.5%), and `eurusd-carry-calm-fx` stayed rejected (DSR 0.401, net +2.1% a year, Sharpe +0.07, max drawdown −23.3%).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.057 against the level 0.95 over 3 family trials. StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return after costs is −0.000049 a period against `cash` (and −0.000036 against exposure-matched buy-and-hold). The look-ahead oracle, position, and crisis-window checks passed. Warnings flagged trading speed (costs took 37% of gross Sharpe, above Carver's one-third limit), tax on shorts, unregulated FX venues, the default borrow fee, a heavy lower tail (exponent 2.25 ± 0.13), 2008 bad ticks in Yahoo's `EURUSD` bars, and the post-source check.

| Metric | Trial 3 (`eurusd-carry-real-value`) | Treasury bills (`DTB3`) | Trial 1 (`eurusd-carry`) | Trial 2 (`eurusd-carry-calm-fx`) |
| --- | --- | --- | --- | --- |
| Span | 2004-02 to 2026-12 | 2004-02 to 2026-12 | 2003-12 to 2026-12 | 2005-01 to 2026-12 |
| Total, net | +8.4% | +51.1% | +32.8% | +56.6% |
| A year, net | +0.4% | +1.8% | +1.2% | +2.1% |
| Volatility | 6.0% | 0.2% | 11.1% | 5.7% |
| Sharpe ratio, net | −0.21 | — | +0.00 | +0.07 |
| Sortino ratio | −0.30 | — | +0.01 | +0.10 |
| Max drawdown | −30.4% | −0.0% | −40.5% | −23.3% |
| Mean gross exposure | 36.0% | — | 99.9% | 53.9% |
| Costs (% of capital) | 7.0% | — | 4.8% | 17.4% |
| DSR (over 3 trials) | 0.057 | — | 0.282 | 0.401 |

**After the source.** Jordà and Taylor's sample ends on 2008-12-31. Before it (1,258 periods), the rule had a Sharpe ratio of +0.16 and mean excess of −0.006% a period over bills. After it (4,668 periods), the Sharpe ratio fell to +0.06 with mean excess of −0.005% a period. The edge failed on both sides of the split.

**The thesis did not hold.** Every one of the four pre-committed refutations triggered: mean excess over bills was negative, net Sharpe (−0.21) trailed `eurusd-carry` (+0.00), DSR (0.057) fell far below 0.95, and post-2008 excess over bills was negative. The gate trimmed max drawdown from −40.5% to −30.4%, yet destroyed return.

**Why the gate failed.** A regime breakdown shows a structural conflict between five-year trailing real value and persistent currency carry:

- **2004 to 2008 (+5.2% vs bills +16.3%, active 65% of days):** In 2008, the mechanism worked briefly—the gate sat in bills for 81% of the year and cut 2008's loss from naive carry's −9.5% to −2.9%. Earlier, in 2006 (−4.4%) and 2007 (−4.7%), the euro looked expensive after its 2002–2004 rally, so the gate stayed short EURUSD as it kept climbing.
- **2009 to 2014 (−8.1% vs bills +0.5%, active 40% of days):** After falling from its 2008 peak, the euro looked cheap on a five-year window while the ECB rate stayed above the Fed's. The gate went long EURUSD into the Eurozone debt crisis and ECB easing, losing −12.5% in 2014 and −10.0% in 2015.
- **2015 to 2026 (+12.0% vs bills +29.2% and naive carry +28.9%, active 23% of days):** Once US rates rose above euro rates and the dollar strengthened, five-year trailing real return flipped against the dollar. That locked the rule in bills for 77% of the decade—including all of 2017, 2018, 2019, 2023, 2024, and 2026—missing naive carry's +28.9% gain (post-2018 Sharpe +0.68).

Across three trials in `family: eurusd-carry`, unconditional carry (+1.2% a year, Sharpe +0.00), volatility-gated carry (+2.1% a year, Sharpe +0.07), and real-value-gated carry (+0.4% a year, Sharpe −0.21) have all been rejected. A single currency pair offers too few independent rate cycles, and gating it on a trailing five-year real change systematically exits sustained carry trends.

## What it did without

- **A multi-currency cross-section.** One pair cannot diversify idiosyncratic monetary regimes. Running real-value-gated carry across G10 currencies requires point-in-time CPI series bound per currency (`wanted: oecd-g10-cpi`).
- **True FEER fundamentals.** Five-year rolling real depreciation is a mechanical proxy for Jordà and Taylor's (2012) fundamental equilibrium exchange rate, which uses purchasing-power-parity benchmarks and current-account balances (`wanted: oecd-ppp-feer`).
- **Clean institutional spot and forward rates back to 1986.** Yahoo's `EURUSD` begins in December 2003 and contains 2008 bad ticks, while OECD three-month interbank rates are monthly averages published with a lag instead of daily forward points (`wanted: daily G10 FX spot and 1-month forward rates back to 1986`).
- **Tax rules for short positions.** The harness reports results before UK tax whenever a strategy shorts.

## Literature issues opened

- Opened #2172 to review Jordà and Taylor (2012), *The carry trade and fundamentals: Nothing to fear but FEER itself* (*Journal of International Economics* 88(1), 74–90). All other cited sources are already covered in `docs/literature/` (`value-momentum-everywhere.md`, `carry.md`, `carry-fx-volatility.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.49% | +0.48% |
| Sharpe ratio, net | -0.231 | -0.232 |
| Maximum drawdown | -29.7% | -29.8% |
| Costs, of capital | 1.6% | 1.7% |
| Deflated Sharpe ratio | 0.027 | 0.027 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.48% | +1.10% |
| Sharpe ratio, net | −0.232 | −0.143 |
| Maximum drawdown | −29.8% | −19.4% |
| Deflated Sharpe ratio | 0.027 | 0.096 |

The verdict does not change.
