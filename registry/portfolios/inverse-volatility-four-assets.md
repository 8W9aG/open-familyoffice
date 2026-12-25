# Four long-only asset-class sleeves under inverse-volatility weights

Draw `draw-1208070146`: a revise draw for a weekly portfolio in the bonds market. It revises `inverse-volatility`, as a new trial in the same family. This thesis was written before any test.

## In brief

- **Claim:** Replacing three rejected sleeves and two duplicate SPY sleeves with four long-only asset-class rules beats `inverse-volatility` and `1/N` under 60-bar inverse-volatility weights.
- **Rule:** Hold `hyg-lending-standards`, `volatility-managed-spy`, `gold-real-yield` and `crypto-momentum-180d`, weighted by trailing 60-bar inverse volatility and rebalanced weekly.
- **Result:** Sharpe +0.54 against buy and hold's +0.60 from 1993 to 2026, with a drawdown of 42% against 88%; candidate.

## What failed in `inverse-volatility`

`inverse-volatility` weights six multi-asset strategies in inverse proportion to their trailing 60-bar book volatility (`weighting: inverse_volatility`, `window: 60`), rebalanced weekly. Its current recorded backtest (`1993-02-01` to `2026-12-07`, 9,923 daily periods) achieves a `candidate` verdict with a net Sharpe ratio of +0.47 over bills (+6.85% a year, 9.71% volatility, −17.5% max drawdown), against buy and hold's +0.48 (+10.28% a year, −55.4% max drawdown). Five failures and structural weaknesses stand out in its record and write-up:

- **No statistically significant alpha (`StepM` failed) and negative excess return.** StepM on alpha at a 10% family-wise error rate fails to reject zero (FF5 + momentum alpha is +0.0003 ± 0.0107), and mean excess return over buy and hold is −0.000202 a period (−0.000099 even over exposure-matched buy and hold).
- **Four execution and data warnings fail (`tax`, `regulated venues`, `futures roll`, `borrow fee`).** All four trace to `time-series-momentum`, which takes short positions (outside the harness's UK tax rules and charged a 0.20% default borrow fee), trades unadjusted continuous futures (`GC`, `CL`) with uninvestable roll jumps, and trades unregulated `EURUSD`.
- **Three rejected sleeves absorb 42.9% of portfolio weight.** `time-series-momentum` (rejected, Sharpe +0.26) receives 37.8% mean weight because cross-asset diversification lowers its 60-bar volatility; `bond-risk-premia` (rejected, Sharpe −0.03, −37% max drawdown on `TLT`) receives 3.6% weight and contributes +0.0000005 a period; and `crypto-momentum` (rejected, Sharpe +0.09, −98% max drawdown from 7-day churn) receives 1.4% weight.
- **Three redundant SPY sleeves triple-count equity exposure.** `inverse-volatility.md` documents 0.997–1.000 equal-weighted capital overlap across `volatility-managed-spy`, `equity-premium-timing` and `macro-cues`. Together those three SPY-only sleeves hold 57.1% mean weight (in addition to SPY inside `time-series-momentum`), leaving market beta at +0.36 and down-beta at +0.39. Its own `#596` greedy climb drops `bond-risk-premia` and the two redundant SPY sleeves, retaining only `volatility-managed-spy`.

## The claim

Replacing `inverse-volatility`'s three rejected sleeves and dropping its two redundant SPY sleeves — leaving four long-only, regulated-venue strategies, one per asset class (high-yield credit, US equities, gold and crypto), under the same `inverse_volatility` weighting (`window: 60`) and weekly rebalance — lifts the portfolio's net Sharpe ratio above `inverse-volatility`'s +0.47 and above the equal-weight (`1/N`) mix of the same four sleeves, passes StepM on alpha at 10% FWE, and eliminates all four execution warnings (`tax`, `regulated venues`, `futures roll`, `borrow fee`).

## The mechanism

Diagonal inverse-volatility weighting (`1 / sigma` over 60 trailing bars) allocates the largest capital share to the calmest active sleeves and cuts exposure to high-volatility sleeves without estimating mean returns (Maillard, Roncalli and Teïletche, 2010; Carver, 2015). That property only helps when the low-volatility sleeves earn positive risk-adjusted returns and are not duplicates of one another:

- **Bonds (`hyg-lending-standards`, quarterly, `HYG`, `paper trade`):** Holds `HYG` when the Federal Reserve's Senior Loan Officer Opinion Survey (`DRTSCILM`) reports less net tightening of business-loan standards than the prior survey, and bills otherwise. It replaces the rejected `bond-risk-premia` (`TLT`, −0.03 Sharpe). Because `HYG` has low volatility (5.9% alone, −10% max drawdown), inverse-volatility weighting gives it a substantial weight whenever banks are easing credit, while it steps into cash during tightening cycles (2008, 2022). `HYG` (a liquid ETF with a 1 bps quoted spread) is chosen over its mutual-fund sibling `vwehx-lending-standards` because weekly inverse-volatility rebalancing would conflict with mutual-fund frequent-trading limits.
- **Equities (`volatility-managed-spy`, monthly, `SPY`, `candidate`):** Scales `SPY` exposure inversely to trailing 21-day variance (`min(1, 0.0256 / sigma^2)`). Kept as the single equity sleeve (the highest return contributor in `inverse-volatility` and the only SPY sleeve retained by its `#596` climb), removing the triple-counting from `equity-premium-timing` and `macro-cues`.
- **Commodities (`gold-real-yield`, weekly, `GLD`, `candidate`):** Holds `GLD` when the 10-year TIPS real yield (`DFII10`) is below its value 20 daily bars earlier, and bills otherwise. Replaces the unadjusted `GC` and `CL` futures inside `time-series-momentum` with a long-only, liquid gold ETF (1 bps quoted spread) driven by real rates.
- **Crypto (`crypto-momentum-180d`, weekly, `BTC-USD` and `ETH-USD`, `candidate`):** The direct family revision of `crypto-momentum`, lengthening the trend lookback from 7 days to 180 days on the same two regulated Coinbase coins so it avoids weekly fee churn while keeping weekly rebalancing.

Who loses: passive asset-class holders who stay fully invested in high-yield credit through bank tightening cycles, hold unscaled equity exposure through volatility spikes, hold gold while real yields rise, or chase short-horizon crypto reversals; and fixed-weight multi-asset allocators who let high-volatility sleeves dominate portfolio variance.

Two mechanical risks could offset these gains and are noted before testing:

1. **Zero-weight reallocation when a sleeve goes to cash.** In `portfolio_weights.book_returns`, an inactive sleeve (holding bills) gets weight 0, and the remaining active sleeves are scaled to sum to 1. Because `volatility-managed-spy` always holds a positive share of `SPY`, whenever `hyg-lending-standards`, `gold-real-yield` and `crypto-momentum-180d` exit to cash simultaneously, capital concentrates into `volatility-managed-spy` rather than resting in bills.
2. **Staggered asset start dates.** `SPY` begins in 1993, `GLD` in 2004, `HYG` in 2007 and `BTC-USD`/`ETH-USD` in 2015–2016. Without `time-series-momentum` (active from 1994 with short capability), the 1993–2004 span holds only `volatility-managed-spy`, which could produce a deeper early drawdown (such as 2000–2002) than `inverse-volatility`'s −17.5%.

## The sources

- **Maillard, Roncalli and Teïletche (2010)**, reviewed in `docs/literature/equal-risk-contribution.md`: equal risk contribution and inverse-volatility weighting sit between `1/N` and minimum variance without mean-return estimation.
- **Carver (2015)**, reviewed in `docs/literature/systematic-trading-carver.md`, and **Harvey et al. (2018)**, reviewed in `docs/literature/impact-of-volatility-targeting.md`: volatility scaling curbs left-tail risk from volatile sleeves.
- **DeMiguel, Garlappi and Uppal (2009)**, reviewed in `docs/literature/optimal-versus-naive-diversification.md`: `1/N` benchmark for out-of-sample portfolio allocation.
- **Moreira and Muir (2017)** (`docs/literature/volatility-managed-portfolios.md`), **Liu and Tsyvinski (2021)** (`docs/literature/crypto-risk-factors.md`), **Lown and Morgan (2006)** (literature issue `#1628`), and **Barsky, Epstein, Lafont-Mueller and Yoo (2021)** (literature issue `#1066`): the four underlying sleeve papers.
- No outside source tests this specific four-sleeve combination, so the portfolio has no `source` field, sample end or publication date, and no "after the source" split.
- **Selection-bias disclosure:** All four sleeves were selected with their individual backtest verdicts already known (`paper trade` or `candidate`), and `volatility-managed-spy` was retained using `inverse-volatility`'s `#596` climb. This test is therefore in-sample with respect to sleeve selection.

## The exact rule

- **Strategies:** `hyg-lending-standards`, `volatility-managed-spy`, `gold-real-yield`, `crypto-momentum-180d`.
- **Weighting:** `inverse_volatility`, `window: 60` trailing daily bars — unchanged from `inverse-volatility` to isolate the composition change from window tuning.
- **Rebalance cadence:** Weekly (`finest` horizon across the four sleeves: quarterly, monthly, weekly, weekly), with trades netted across strategies before IBKR/Coinbase costs (`portfolios.combined`).
- **Benchmarks:** Buy and hold and 1/N of the union of tickers (harness default), plus the 1/N equal-weight combination of the same four strategies (`scripts/backtest_portfolios.py`).
- **Family:** `inverse-volatility`, in words only. A portfolio spec has no `family` field yet (`#1554`), so the harness's deflated Sharpe ratio counts 1 trial instead of the family's 2 trials.

## The result expected, and what refutes it

**Expected:**

- Net Sharpe ratio over bills above `inverse-volatility`'s +0.47 and above the equal-weight (`1/N`) mix of the same four sleeves over the full span.
- Passes `StepM` on alpha at 10% FWE (fixing `inverse-volatility`'s failure) and passes all four clean-execution checks (`tax`, `regulated venues`, `futures roll`, `borrow fee`).
- Maximum drawdown well below buy and hold's −55.4% and no worse than −30% despite the 1993–2004 single-sleeve equity span.

**Refuted if:**

- Net Sharpe ratio over bills is at or below `inverse-volatility`'s +0.47, OR
- `StepM` on alpha at 10% FWE still fails to reject zero, OR
- Net Sharpe ratio fails to beat the equal-weight (`1/N`) mix of the same four strategies (indicating inverse-volatility weighting adds no risk-adjusted value once the sleeves are cleaned up), OR
- Maximum drawdown is worse than −30%.

## The test

Evaluated via `scripts/backtest_portfolios.py --only inverse-volatility-four-assets` on 2026-12-08 through `portfolios.evaluate_portfolio`, alongside the `1/N` equal-weight baseline (`equal-1-over-n`) of the exact same four sleeves, with Interactive Brokers US Stocks (`ibkr-us-stocks`) costs for ETFs, Coinbase exchange fees for crypto, UK tax regime, FRED three-month Treasury bills (`DTB3`) on idle cash, and seed `0`. The run spans `1993-02-01` to `2026-12-07` (`9,816` daily periods).

## The result

**Verdict: `candidate`.** The portfolio passes the look-ahead oracle, deflated Sharpe ratio (`0.996` against `0.95`, over 1 trial), position (`86.62%` mean gross exposure), trading speed (costs take `15%` of Sharpe before costs, within Carver's third), crisis windows, and **all four execution checks that `inverse-volatility` failed**: after-tax UK evaluation (`tax`), regulated venues (`regulated venues`), and zero futures-roll or short-borrow warnings. It fails `StepM` on alpha at 10% FWE (`FF5 + momentum` alpha `+0.0075 ± 0.0127`, `R² = 0.548`, `Mkt-RF` loading `+0.464`), fails `excess after costs and tax` (`−0.000314` a period vs buy and hold; `−0.000125` vs exposure-matched buy and hold), and carries the non-gating `tail exponent` warning (`2.66 ± 0.12`).

| Portfolio or benchmark | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD | Market beta / down-beta | Turnover | Costs' share of SR | Mean gross | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **inverse-volatility-four-assets (60)** | **+7.31%** | 11.44% | **+0.45 (0.17)** | +0.94 (0.25) | **−43.8%** | +0.45 / +0.48 | 0.026 | 15% | 86.6% | candidate |
| `equal-1-over-n` (same 4 sleeves) | +10.43% | 10.44% | **+0.76 (0.17)** | +1.46 (0.30) | −34.3% | +0.22 / +0.24 | 0.012 | 11% | 45.0% | candidate |
| `inverse-volatility` (prior record) | +6.85% | 9.71% | +0.47 (0.17) | +0.65 | −17.5% | +0.36 / +0.39 | 0.021 | 22% | 83.7% | candidate |
| Buy and hold (union of tickers) | +10.28% | 18.55% | +0.48 | +0.68 | −55.4% | +1.00 / — | — | — | 100.0% | — |

The daily correlation between `inverse-volatility-four-assets` and `equal-1-over-n` is `+0.606` (worst-5% crash correlation `+0.390`), and `+0.813` with the prior `inverse-volatility` record over `9,814` shared days.

### Member weights, contributions and standalone performance

| Sleeve | Mean weight | Return contrib. / period | Risk share | Alone (1993–2026) ret / vol / Sharpe / DD | Alone (2016–2026) ret / vol / Sharpe / DD |
| --- | --- | --- | --- | --- | --- |
| `hyg-lending-standards` | 17.7% | +0.0000224 | 3.95% | +4.5% / 4.5% / +0.44 / −10.3% | +3.1% / 4.4% / +0.19 / −6.6% |
| `volatility-managed-spy` | 68.1% | +0.0001942 | 74.51% | +8.9% / 12.9% / +0.53 / −37.5% | +12.0% / 12.7% / +0.77 / −21.7% |
| `gold-real-yield` | 10.9% | +0.0000419 | 8.81% | +5.9% / 10.4% / +0.36 / −39.3% | +10.2% / 11.4% / +0.70 / −16.0% |
| `crypto-momentum-180d` | 3.3% | +0.0000603 | 10.95% | +19.2% / 35.7% / +0.60 / −85.9% | +63.4% / 62.9% / +1.06 / −85.9% |

Over 2016–2026, when all four sleeves are active, their pairwise daily return correlations are genuinely low: `+0.022` (`SPY` vs `GLD`), `+0.049` (`HYG` vs `GLD`), `+0.073` (`GLD` vs crypto), `+0.094` (`HYG` vs crypto), `+0.188` (`SPY` vs crypto) and `+0.377` (`HYG` vs `SPY`). The `#596` greedy pool-score climb at a 10%/yr risk target selects only `['gold-real-yield', 'crypto-momentum-180d']`, stopping before adding `hyg-lending-standards` or `volatility-managed-spy`.

### Sub-period breakdown against `inverse-volatility` and buy and hold

| Span | Periods | Revised IV (ret / Sharpe / DD) | Prior `inverse-volatility` (ret / Sharpe / DD) | Buy and hold (ret / Sharpe / DD) |
| --- | --- | --- | --- | --- |
| 1993–2004 (`SPY` only) | 2,977 | +6.9% / +0.29 / −43.8% | +10.0% / +0.55 / −15.1% | +10.3% / +0.42 / −47.8% |
| 2004–2007 (+`GLD`) | 655 | +7.8% / +0.39 / −8.7% | +7.6% / +0.46 / −7.0% | +11.9% / +0.75 / −7.6% |
| 2007–2016 (+`HYG`) | 2,208 | +3.4% / +0.32 / −22.4% | +4.7% / +0.57 / −14.7% | +4.4% / +0.28 / −55.4% |
| 2016–2026 (all 4 live) | 3,976 | **+10.8% / +0.78 / −22.1%** | +5.0% / +0.32 / −17.2% | +14.7% / +0.73 / −33.8% |
| 2007–2026 (with `HYG`) | 6,184 | **+7.5% / +0.58 / −22.4%** | +4.9% / +0.42 / −17.2% | +10.0% / +0.51 / −55.4% |

### Did the thesis hold?

**Refuted.** Although the revision carries a `candidate` verdict and fixes every execution warning (`tax`, `regulated venues`, `futures roll`, `borrow fee`), it trips **all four** pre-committed falsification conditions:

1. **Full-span Sharpe trailed `inverse-volatility`:** `+0.45` vs `+0.47`.
2. **`StepM` still failed to reject zero alpha** at 10% FWE (whereas `equal-1-over-n` on the exact same four sleeves passed `StepM` with DSR `1.000`).
3. **`1/N` decisively beat `inverse_volatility`:** `equal-1-over-n` earned `+10.43%/yr` (`+0.76` excess Sharpe, `+1.46` Sortino, `−34.3%` max drawdown, `+0.22` market beta, `0.176` capital efficiency) against `inverse-volatility-four-assets`'s `+7.31%/yr` (`+0.45` excess Sharpe, `+0.94` Sortino, `−43.8%` max drawdown, `+0.45` market beta, `0.060` capital efficiency).
4. **Maximum drawdown hit `−43.8%`** (worse than the `−30%` refutation line), from `2000-09-01` to `2003-03-11`.

**Why it failed — confirming both pre-test mechanical risks plus a cadence interaction:**

- **Zero-weight cash reallocation concentrated risk into `SPY`.** Exactly as flagged before the test, `portfolio_weights.book_returns` gives an inactive (cash) sleeve weight `0` and rescales the remaining invested sleeves to sum to `1`. Because `volatility-managed-spy` always holds a positive share of `SPY`, it absorbed `68.1%` mean weight and **`74.5%` of total portfolio risk** whenever `hyg-lending-standards`, `gold-real-yield` or `crypto-momentum-180d` exited to bills. Under `1/N`, an exiting sleeve leaves its 25% share in bills (`45.0%` mean gross exposure vs `86.6%`), earning `+4.5%` during the 2008 financial crisis (5.6% drawdown) while `inverse-volatility-four-assets` lost `−3.4%` (7.3% drawdown).
- **Staggered inception and forced weekly cadence hurt 1993–2004.** From 1993 to 2004, only `volatility-managed-spy` had data, and `portfolios.py`'s `finest` horizon forced that monthly strategy to re-evaluate its 21-day variance target every week instead of monthly. That deepened its 2000–2003 drawdown from `−37.5%` (monthly alone, Sharpe `+0.36`) to `−43.8%` (weekly in the portfolio, Sharpe `+0.29`), while old `inverse-volatility` had short-capable `time-series-momentum` active from 1994 (`−15.1%` drawdown, Sharpe `+0.55`).
- **What did work:** Once `hyg-lending-standards` (2007+) and all four sleeves (2016+) are live, the clean four-asset mix beat old `inverse-volatility` clearly (`+0.58` vs `+0.42` Sharpe over 2007–2026; `+0.78` vs `+0.32` over 2016–2026). The bond sleeve upgrade also worked on its own terms: `hyg-lending-standards` held `17.7%` mean weight (nearly 5× `bond-risk-premia`'s `3.6%`) and contributed `45×` as much return per period (`+0.0000224` vs `+0.0000005`) for `3.95%` of total risk. Even so, `inverse_volatility` throttled `crypto-momentum-180d` to `3.3%` weight (`10.9%` of risk vs `76.8%` under `1/N`) while keeping `SPY` dominant. Future revisions of this pool should test `equal` or `shared_pool` weighting — or preserve each inactive sleeve's cash share instead of reallocating it to invested sleeves.

## What it did without

- **Family-aware DSR (`#1554`).** Portfolio specs cannot yet declare `family: inverse-volatility`, so the harness's DSR counts 1 trial rather than the family's 2 trials (and does not adjust for in-sample sleeve selection).
- **Pre-2007 bond and pre-2004 gold ETF history.** `HYG` begins in 2007 and `GLD` in 2004, leaving 1993–2004 single-asset equity-only.
- **Quoted spreads for crypto.** `BTC-USD` and `ETH-USD` use range-estimated spreads (`#1175`).
- **Per-sleeve rebalance horizons.** `portfolios.py` steps all holdings at the finest sleeve horizon (`weekly`), accelerating `volatility-managed-spy` from monthly to weekly.

## Datasets that would make it better

Recorded under `wanted` in `registry/portfolios/inverse-volatility-four-assets.yaml`:

- **ICE BofA US High Yield Total Return (`ice-bofa-us-high-yield-total-return`, paid, high impact):** Extends high-yield bond coverage from 2007 back to 1986 so the credit sleeve diversifies `volatility-managed-spy` through the 1993–2006 span, including 2000–2002.
- **Historical Coinbase top-of-book spreads (`coinbase-quoted-spreads`, paid, medium impact):** Replaces range-estimated spreads for `BTC-USD` and `ETH-USD` under weekly rebalancing.

## Literature issues opened

None. Every cited source is already reviewed in `docs/literature/` (`equal-risk-contribution.md`, `systematic-trading-carver.md`, `impact-of-volatility-targeting.md`, `optimal-versus-naive-diversification.md`, `volatility-managed-portfolios.md`, `crypto-risk-factors.md`) or tracked by an existing literature issue (`#1066` for Barsky et al. 2021; `#1628` for Lown and Morgan 2006).

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.47 to +0.55, the maximum drawdown from 44% to 42%, and the turnover from 2.59% to 2.39% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.55 to +0.55, the maximum drawdown from 42% to 42%, and the turnover from 2.39% to 2.38% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.
