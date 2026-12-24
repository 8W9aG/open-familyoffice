# Weekly risk-adjusted dual momentum across bond ETFs

Draw `draw-1202071357`: an explore draw for a weekly strategy in the bonds market (the first weekly bond strategy in the registry). This thesis is committed before any test.

## In brief

- **Claim:** Bond ETFs with strong volatility-scaled momentum keep rising, so holding the best of them beats holding all four.
- **Rule:** Each week, hold up to the top two of AGG, IEF, HYG and TLT by six-month return over volatility, 50% each, if their six-month return is above zero, else bills.
- **Result:** Sharpe +0.14 against the equal-weight book's +0.16 from 2002 to 2026, with a drawdown of 12% against 39%, under decision rule version 6 (#1562); rejected.

## The claim

At the start of each week, evaluate four liquid US fixed-income ETFs spanning aggregate bonds, intermediate Treasuries, long-duration Treasuries, and high-yield corporate credit (`AGG`, `IEF`, `HYG`, `TLT`). Retain only those with positive trailing 126-bar (six-month) total return, rank the qualifying funds by volatility-scaled six-month momentum (`return(price, 126) / volatility(price, 126)`), and hold up to the top two at 50% weight each, parking any remaining cash in three-month US Treasury bills (`DTB3`). Over the 2002–2026 bond cycle (spanning easing regimes, flights to safety, credit expansions, and the 2021–2023 inflation rate shock), combining cross-sectional volatility-adjusted momentum with an absolute trend filter should produce a higher net Sharpe ratio, a shallower maximum drawdown, and positive mean excess return after costs and UK tax over an equal-weight `1/N` buy-and-hold benchmark across the same four ETFs.

## The mechanism

Fixed-income returns are driven by two slow-moving, persistent macro factors — policy-rate / duration cycles (`TLT`, `IEF`, `AGG`) and corporate credit cycles (`HYG`, partially `AGG`) — that exhibit opposite behavior during flights to safety (Baele, Bekaert, Inghelbrecht & Wei 2020) and persistent medium-term trend behavior across both sovereign yields (Moskowitz, Ooi & Pedersen 2012; Asness, Moskowitz & Pedersen 2013) and corporate bonds (Jostova, Nikolova, Philipov & Stahel 2013):

- **Slow policy adjustment and institutional inertia:** Central banks adjust policy rates gradually over multi-quarter cycles, while insurers, pension funds, and bond-index mandates rebalance duration and credit risk slowly. That creates serial correlation in both duration returns and credit-spread changes.
- **Why volatility scaling matters across bond ETFs:** Long-duration Treasuries (`TLT`, roughly 14%–16% annual volatility) move three to four times as much per percentage-point yield shift as aggregate bonds (`AGG`, roughly 4%–5% volatility) or intermediate Treasuries (`IEF`, roughly 6%–7% volatility). Ranking by raw return mechanically biases selection toward `TLT` whenever rates fall slightly. Dividing six-month return by six-month daily return volatility puts all four segments on an equal risk-adjusted basis before selecting the top two.
- **Why the absolute trend gate (`return > 0`) and `cap: 0.5` matter:** During deflationary shocks or flights to safety, Treasuries (`TLT`, `IEF`) rise while high-yield credit (`HYG`) falls, so cross-sectional ranking rotates out of credit into duration. During inflation and tightening shocks (such as 2022), *both* duration and credit sell off simultaneously; the absolute filter and 50% per-slot cap allow the book to step partly or fully into three-month Treasury bills rather than forcing exposure to losing bond segments.
- **Why weekly rebalancing:** Rate-shock pivots and credit flights to safety unfold over days and weeks rather than waiting for month-end, while the six-month lookback keeps weekly signal changes infrequent so trading costs remain low.

Those who lose to the rule are passive fixed-income holders who remain fully exposed to long-duration Treasuries through multi-year tightening cycles or to high-yield credit through widening recessions.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (reviewed in `docs/literature/value-momentum-everywhere.md`).
- Jostova, G., Nikolova, S., Philipov, A. and Stahel, C. W. (2013). Momentum in corporate bond returns. *Review of Financial Studies* 26(7), 1649–1693. <https://doi.org/10.1093/rfs/hht022>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Baele, L., Bekaert, G., Inghelbrecht, K. and Wei, M. (2020). Flights to safety. *Review of Financial Studies* 33(2), 689–746. <https://doi.org/10.1093/rfs/hhz055>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 126-bar (six-month) window, weekly cadence, top-two selection, and 50% slot cap are un-tuned design choices fixed before testing.

## The exact rule

- Tickers: `AGG` (iShares Core U.S. Aggregate Bond ETF), `IEF` (iShares 7–10 Year Treasury Bond ETF), `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF), and `TLT` (iShares 20+ Year Treasury Bond ETF), daily bars from Yahoo Finance (split- and dividend-adjusted as known at each date).
- Horizon: `weekly`. The rule acts once each week on daily bars.
- Parameters: `window: 126`, `zero: 0`, `top: 2`, `cap: 0.5`.
- Signal (`score`): `ratio(return(price, window), volatility(price, window))` — trailing six-month total return divided by trailing six-month daily return volatility.
- Condition (`when`): `return(price, window) > $zero` — only bond ETFs with positive trailing six-month total return are eligible.
- Sizing: `weights: equal`, `side: long`, `top: top`, `cap: cap` (50% each in the top two qualifying bond ETFs; 50% bond / 50% three-month Treasury bills when only one qualifies; 100% three-month Treasury bills when none qualifies).
- Benchmark: the default `1/N` equal-weight buy-and-hold portfolio across the four bond ETFs (`AGG`, `IEF`, `HYG`, `TLT`).

## The result expected, and what refutes it

Expected: a shallower maximum drawdown than `1/N` across the four bond ETFs (especially during the 2021–2023 rate-hiking drawdown), a higher net Sharpe ratio than `1/N`, positive mean excess return over `1/N` after IBKR costs and UK tax, deflated Sharpe ratio at or above 0.95, and trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass). In a gross weekly decomposition, selected bond slots should outperform deselected (negative-trend or lower-ranked) bond slots and avoid the steepest drawdowns during tightening regimes.

Refuted if mean excess return over `1/N` after costs and UK tax is at or below zero, if net Sharpe fails to beat `1/N`, if DSR fails 0.95, if weekly trading costs exceed Carver's one-third limit, or if gross forward weekly returns of qualifying top-two bond ETFs fail to beat `1/N` before costs (indicating that six-month bond momentum does not persist at a weekly horizon across these four ETFs).

## The result

The test: `scripts/backtest.py bond-etf-risk-adj-momentum`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG`, and `TLT` from 2002-07-31 to 2026-12-01 (6,124 periods), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), IBKR costs apply, and the default benchmark is buy-and-hold (`IEF` and `TLT` from 2002-07-30, while `1/N` adds `AGG` from 2003-09-29 and `HYG` from 2007-04-11; #1184). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/bond-etf-risk-adj-momentum.json`) has a DSR of 0.760, against 0.982 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The strategy passed **deflated Sharpe ratio** (**DSR 0.982** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **position** (63.6% mean gross exposure, 71.8% time in market), **trading speed** (costs took 20% of gross Sharpe, inside Carver's one-third limit), and **market competitor** (mean excess over `AGG` of **+0.000012** a period). It cut maximum drawdown by more than two-thirds (**−11.7%** vs **−39.1%** buy-and-hold and **−26.2%** `1/N`) and raised net Sharpe over buy-and-hold (**+0.43** vs **+0.33**). However, it failed **excess after costs and tax** (**−0.000024** a period against buy-and-hold) and trailed `1/N` slightly on net Sharpe (+0.43 vs +0.46) and annualized return (+2.5% vs +3.0%).

| Metric | Strategy, net | Buy and hold (`IEF`, `TLT`) | `1/N` (all 4 from listing) |
| --- | --- | --- | --- |
| Total | +82.3% | +101.7% | — |
| A year | +2.5% | +2.9% | +3.0% |
| Volatility | 6.3% | 10.6% | — |
| Sharpe ratio | +0.43 | +0.33 | +0.46 |
| Max drawdown | −11.7% | −39.1% | −26.2% |

Costs summed to 16.5% of capital over 24.3 years (20% of gross Sharpe), with 3.5% turnover a rebalance, 63.6% mean gross exposure, 71.8% time in market, and +1.4% capital efficiency.

**Net subperiod performance (`backtests/bond-etf-risk-adj-momentum.json`):**

| Subperiod | Strategy, net | Buy and hold (`IEF`, `TLT`) |
| --- | --- | --- |
| 2003–2007 (pre-GFC; `HYG` absent until Apr 2007) | +5.6% | +25.8% |
| 2008–2009 (Global Financial Crisis) | +15.8% | +6.1% |
| 2010–2020 (low-rate expansion) | +40.9% | +95.5% |
| 2021–2023 (inflation and Fed rate shock) | −1.4% | −26.0% |
| 2024–2026 | +6.6% | −4.1% |

The defensive rotation worked exactly as intended during both major fixed-income stress regimes: beating buy-and-hold by +9.7 percentage points in 2008–2009 and avoiding almost the entire 2021–2023 historic bond crash (−1.4% vs −26.0%).

**Why net return trailed in calm coupon-carry years — price-only `price` input omits bond dividends (#1251).** A gross weekly decomposition on the scratch store uncovered a major measurement gap between the rule's signal and bond ETF economics. In the rule interpreter (`interpreter_context.py`), `price` reads split-adjusted `Close` without reinvested dividends, whereas portfolio returns include monthly coupon distributions (`HYG` distributes roughly 6%–8%/yr and `AGG`/`IEF`/`TLT` roughly 2%–5%/yr). Comparing the exact same weekly top-two rule computed on price-only `Close` (what the harness ran) versus dividend-reinvested `Adj Close` (both evaluated on actual total returns) explains most of the gap:

| Gross weekly strategy (evaluated on total return) | Full 2003–2026 CAGR / Sharpe / Max DD | 4-ETF era (2007–2026) CAGR / Sharpe / Max DD | Mean exposure | Ticker selections (`AGG`/`IEF`/`HYG`/`TLT`) |
| --- | --- | --- | --- | --- |
| Risk-adj top-2 on `Close` (current DSL) | +3.16% / +0.56 / −10.4% | +3.61% / +0.61 / −10.4% | 64.7% | 415 / 451 / 353 / 390 |
| Risk-adj top-2 on total return (`Adj Close`) | +3.79% / +0.69 / −13.5% | **+4.33% / +0.77 / −10.4%** | 80.6% | 740 / 446 / 559 / 258 |
| Raw-return top-2 on total return (`Adj Close`) | +3.75% / +0.56 / −14.0% | +4.60% / +0.66 / −11.1% | 80.6% | — |
| `1/N` available bond ETFs | +3.74% / +0.59 / −23.5% | +3.60% / +0.57 / −23.5% | 100.0% | — |

- **Omitting coupons penalised `HYG` and `AGG` and cut exposure by 16 percentage points.** Because `Close` omits six months of monthly coupon income (1.5%–4.0%), sideways-priced high-carry bond ETFs repeatedly tripped `return(price, 126) <= 0` and got ranked below lower-yielding, higher-volatility `TLT`. Restoring coupon income into the momentum signal raises 4-ETF gross CAGR from +3.61% to **+4.33%** (beating `1/N`'s +3.60% by +73 bps/yr) and gross Sharpe from +0.61 to **+0.77** (vs +0.57 for `1/N`), while volatility scaling improves gross Sharpe over raw-return ranking (+0.77 vs +0.66; full sample +0.69 vs +0.56).
- **Slot-level total-return decomposition (2003–2026, before costs):** Selected top-two slots averaged **+8.30 bps/wk** (n = 2,003, t = +3.68, 57.2% hit rate) against **+5.57 bps/wk** (n = 1,145, t = +1.38, 53.0% hit rate) for lower-ranked positive-trend slots and **+7.58 bps/wk** (n = 1,518, t = +1.81, 55.9% hit rate) for excluded negative-trend slots (Welch t = +0.15 for selected vs excluded). Even in negative-trend weeks where all four ETFs were excluded (n = 133), T-bills earned +4.63 bps/wk vs +7.54 bps/wk for rebounding `1/N` bonds, reflecting that bond trend filters primarily earn their keep as **tail-risk / volatility reducers** (cutting max drawdown from −23.5% to −10.4%) rather than huge mean-return spreads.

**The thesis partially held while triggering two pre-test refutation conditions.** In the live harness, the rule passed DSR (0.982), StepM, trading speed (20% of gross Sharpe), and market competitor `AGG` (+0.000012/period), and slashed maximum drawdown from −39.1% to −11.7%. Yet because `price` excludes bond ETF dividends (#1251) and sitting 36.4% in cash plus UK tax and 16.5% costs weighed on calm-regime carry, net excess over the buy-and-hold benchmark was slightly negative (−0.000024/period) and net Sharpe (+0.43) trailed `1/N` (+0.46).

## What it did without

- **Point-in-time total-return `price` input (#1251).** Without dividend-reinvested prices in the rule grammar, `return(price, 126)` drops monthly coupon income on bond ETFs, cutting exposure from 80.6% to 63.6% and costing roughly 0.7%/yr and 0.16 Sharpe in the 4-ETF era. Once #1251 adds a causal total-return price input, this exact rule is a prime candidate for a revision trial.
- **Full four-ETF history before April 2007 (#1184).** `AGG` launched in September 2003 and `HYG` in April 2007, so the first five years of the backtest could only choose between `IEF` and `TLT` (and then `AGG`), with no high-yield credit sleeve for risk-on / flight-to-safety rotation.
- **The full papers.** We read only the citations and summary findings of Jostova, Nikolova, Philipov and Stahel (2013) and Baele, Bekaert, Inghelbrecht and Wei (2020) before testing. #1249 and #1250 ask for full reviews.

## Literature issues opened

- #1249: Jostova, Nikolova, Philipov & Stahel (2013), *Review of Financial Studies*.
- #1250: Baele, Bekaert, Inghelbrecht & Wei (2020), *Review of Financial Studies*.
- (Also filed #1251 for the price-only vs dividend-reinvested bond ETF signal gap discovered during post-test decomposition.)
