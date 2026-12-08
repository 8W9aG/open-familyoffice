# Four long-only asset-class sleeves under inverse-volatility weights

Draw `draw-1208070146`: a revise draw for a weekly portfolio in the bonds market. It revises `inverse-volatility`, as a new trial in the same family. This thesis was written before any test.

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
