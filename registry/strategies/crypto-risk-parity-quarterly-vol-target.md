# Volatility-targeted quarterly risk parity across 14 Coinbase coins

Draw `draw-1226103538`: a revise draw for a quarterly strategy in the crypto market, revising `crypto-risk-parity-quarterly`. This thesis precedes any test.

## In brief

- **Claim:** Scaling a quarterly inverse-volatility book of 14 Coinbase coins to 30% annual volatility beats 1/N and caps drawdown below 50%.
- **Rule:** Each quarter, weight ready coins inversely by 90-day volatility and scale the book down to a 30% annual volatility target.
- **Result:** Sharpe +0.96 against the benchmark's +0.75 from 2016 to 2026, with a drawdown of 51% against 93%; candidate.

## The claim

This rule scales a quarterly inverse-volatility book of 14 Coinbase coins down to a 30% annual portfolio volatility target using a 90-day window. It should raise the net Sharpe ratio above quarterly 1/N and cut the maximum drawdown below 50%. It should also earn a positive mean excess over quarterly 1/N after costs.

## The mechanism

The parent trial, `crypto-risk-parity-quarterly`, weighted all ready coins by inverse 365-day volatility and kept gross exposure pinned at 100%. It failed four checks. Its net Sharpe ratio (+0.73) trailed quarterly 1/N (+0.75), and its mean excess over 1/N was −0.011% a day. StepM did not reject zero alpha, and its maximum drawdown reached 88.8% against the 50% cap.

Two structural defects caused that failure:

- **No portfolio-level risk budget.** In stocks and bonds, inverse-volatility weights pair assets with low or negative correlation. Across these 14 crypto coins, every coin loads heavily on the common crypto market factor. Reweighting among 14 volatile coins cut annualised volatility by only 2.4 percentage points (80.5% vs 82.9%). Maximum drawdown stayed at 88.8%.
- **A slow one-year volatility window.** A 365-day trailing window averages over a full prior year and reacts slowly when crypto volatility doubles during a crash.

This revision adds portfolio-level volatility targeting (`target_volatility: 0.30`) and shortens the trailing volatility window to one calendar quarter (`window: 90`). At each quarterly rebalance, the rule first sets relative coin shares proportional to $1/\sigma_i$ over the last 90 daily closes. It then measures the realised volatility of that weighted book over the same 90-day window, capturing cross-coin correlations. Finally, it scales total exposure by $\min(1,\, 0.30 / \sigma_{\text{port}})$. Scaled-out capital earns the three-month US Treasury bill rate (`DTB3`).

Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018) show that scaling both assets and the portfolio cuts left-tail losses and volatility of volatility. They also show that volatility targeting raises the Sharpe ratio of risk assets when volatility clusters after losses. Moreira and Muir (2017) show that cutting exposure after volatility spikes avoids high-risk, low-return periods. Crypto shows strong volatility clustering and sharp multi-quarter crashes. Investors who stay fully invested in spot crypto during high-volatility regimes absorb the worst drawdowns and fund the bill-protected Sharpe gain.

## The sources

- **Main source:** Campbell R. Harvey, Edward Hoyle, Russell Korgaonkar, Sandy Rattray, Matthew Sargaison and Otto Van Hemert, "The Impact of Volatility Targeting" (*JPM* 45(1), Fall 2018, pp. 14–33). `docs/literature/impact-of-volatility-targeting.md` reviews this paper. Its samples end in 2017 (`sample_end: 2017`, `published: 2018`).
- **Risk-parity foundation:** Sébastien Maillard, Thierry Roncalli and Jérôme Teïletche, "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4), 2010, pp. 60–70, reviewed in `docs/literature/equal-risk-contribution.md` (`sample_end: 2008`, `published: 2010`), and Clifford S. Asness, Andrea Frazzini and Lasse H. Pedersen, "Leverage Aversion and Risk Parity", *Financial Analysts Journal* 68(1), 2012, pp. 47–59, reviewed in `docs/literature/leverage-aversion-risk-parity.md`.
- **Volatility-managed portfolios:** Alan Moreira and Tyler Muir, "Volatility-Managed Portfolios", *The Journal of Finance* 72(4), 2017, pp. 1611–1644, reviewed in `docs/literature/volatility-managed-portfolios.md` (`sample_end: 2015`, `published: 2017`).
- **What this rule changes.** Harvey et al. (2018) rebalance daily with a 20-day exponentially weighted half-life and a 10% volatility target on traditional assets. This rule rebalances quarterly (the draw's horizon) on the 14 Coinbase coins of `crypto-risk-parity-quarterly`. It uses a 90-day simple rolling window (one quarter, matching `crypto-vol-managed`). It scales down only to a 30% annual volatility target (matching `bito-vol-managed-monthly` and `crude-vol-managed-monthly`) with no leverage.

## What the dependency graph says

The latest dependency graph (`registry/graphs/all.json`) includes `yahoo-finance/BTC-USD`, `yahoo-finance/ETH-USD`, and `yahoo-finance/BITO`, and none of the other 12 Coinbase coins. No ticker report in `docs/tickers/` covers a crypto coin, and `registry/graphs/suggested-edges.json` has no edge targeting a crypto coin. The dependency graph therefore says nothing about cross-sectional risk weights or portfolio volatility scaling across these 14 coins. This thesis uses no graph edge and sets no `edges`.

## The exact rule

- **Family:** `crypto-risk-parity-quarterly` (trial 2 of the family).
- **Universe:** the 14 Coinbase Exchange coins in basket `crypto-coinbase` (`BTC-USD`, `ETH-USD`, `LTC-USD`, `BCH-USD`, `ETC-USD`, `ZRX-USD`, `XLM-USD`, `EOS-USD`, `REP-USD`, `LINK-USD`, `XTZ-USD`, `ALGO-USD`, `DASH-USD`, and `OXT-USD`).
- **Horizon:** `quarterly`.
- **Parameters:** `window: 90` (one calendar quarter of daily bars) and `target_vol: 0.30` (30% annual portfolio volatility target). This thesis fixes both values before testing from prior repo conventions and tunes neither value.
- **Sizing:** `weights: inverse_volatility`, `side: long`, `window: window`, `target_volatility: target_vol`. Each coin enters once it has 91 daily closes. At each quarterly rebalance, ready coins receive shares proportional to $1/\sigma_i$ over the last 90 daily returns, normalised to sum to 1. The interpreter then computes the 90-day annualised volatility of that weighted book and multiplies all shares by $\min(1,\, 0.30 / \sigma_{\text{port}})$. Unallocated capital earns the three-month US Treasury bill rate (`DTB3`).
- **No short leg and no leverage.** Regulated US spot venues do not lend most of these coins, and the crypto margin cap is 1.
- **Benchmark:** 1/N of the listed coins (the default when a spec omits `benchmark`), matching `crypto-risk-parity-quarterly`.
- This trial tests one window (`90`) and one volatility target (`0.30`). It tries no other parameter set.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above quarterly 1/N's after costs and a maximum drawdown below 50%. Mean excess over quarterly 1/N should be positive over the full sample and after 2017 (the sample end of Harvey et al. 2018).
- **Refuted:** a net Sharpe ratio at or below quarterly 1/N's, or a maximum drawdown above 50%. A mean excess over quarterly 1/N at or below zero also refutes the thesis.

## The result

The test ran `scripts/backtest.py crypto-risk-parity-quarterly-vol-target --family` on Coinbase Exchange daily bars of the 14 coins from 2016-01-02 to 2026-12-25 (4,011 periods). Each coin enters once it has 91 daily closes. Idle cash earns the three-month US Treasury bill rate (`DTB3`). Fills pay the harness's costs, and returns are after UK tax on closed positions.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +36.0% | +31.3% | +17.8% |
| Volatility | 38.1% | 81.6% | — |
| Sharpe ratio | +0.96 | +0.75 | +0.62 |
| Sortino ratio | +1.41 | +1.08 | — |
| Largest drawdown | 51.3% | 92.7% | 93.6% |

**The verdict is candidate, and the test partially refuted the thesis.** The rule met the Sharpe prediction (+0.96 vs +0.75) and cut maximum drawdown by 41.4 percentage points (51.3% vs 92.7%). However, it missed the 50% drawdown cap by 1.3 percentage points. Daily arithmetic mean excess over 100%-invested quarterly 1/N was also negative (−0.065% a day).

- **Clear gain over the parent trial.** Compared with `crypto-risk-parity-quarterly` (+29.4% a year, Sharpe +0.74, drawdown 88.8%), portfolio volatility targeting raised compound return by 6.6 percentage points a year and raised Sharpe by 0.22. StepM now rejects zero alpha at a 10% family-wise error rate, whereas the parent failed StepM. The DSR is 0.998 over 2 family trials, well above 0.95.
- **Why arithmetic mean excess stayed negative.** The strategy held an average gross exposure of 46.1%, parking 53.9% in bills. A lower-volatility book earns less daily return (+0.098% vs +0.160% a day) even while compounding faster (+36.0% vs +31.3% a year). Lower variance cuts volatility drag. Against exposure-matched buy and hold, daily mean excess was positive (+0.003% a day). The monthly Sharpe gap over quarterly 1/N was +0.0247, with a one-sided p-value of 0.1815 over 132 months (above the 10% gate).
- **After the source.** Harvey et al. (2018)'s samples end on 2017-12-31, leaving 3,281 daily periods out of sample. After 2017, the strategy earned a Sharpe ratio of +0.47 against quarterly 1/N's +0.24, nearly doubling risk-adjusted return. Because of the 46% average exposure, raw daily mean excess after 2017 was −0.006%. The harness's `after the source` check therefore raised a warning.
- **Exposure null and pool check.** Across 4,011 in-market periods, the exposure null ranked the strategy at the 89.9th percentile (`p = 0.102` vs 0.05). It narrowly missed the shared pool gate.
- **Turnover, costs, and fills.** Daily turnover was 0.25%, and costs took only 5% of gross Sharpe, well within Carver's one-third limit. The volume cap cut 53 fills on illiquid `OXT-USD`.
- **Factors and tails.** Against Fama and French's five factors plus momentum (2,723 days), market beta fell from 1.14 in the parent to 0.48 (±0.09). The RMW loading was −0.32 (±0.08), annualised alpha was +31.6% (±11.9%), and $R^2$ was 7.6%. The lower tail exponent was 2.57 ± 0.18, below 4, so kurtosis-based errors such as the DSR may understate tail risk.
- **Family update.** Rerunning `crypto-risk-parity-quarterly` with 2 family trials left its verdict unchanged (`candidate`, Sharpe +0.74, drawdown 88.8%).

## What it did without

- **Full covariance ERC.** The grammar weights coins by $1/\sigma_i$ and only accounts for correlations at the portfolio scaling step.
- **Market values.** Without historical daily market values (`wanted`), the test cannot compare against cap-weighted crypto or filter out illiquid altcoins such as `OXT-USD`.
- **Quoted spreads.** Smaller altcoins rely on range-based spread estimates rather than historical exchange order-book spreads (`wanted`).
- **XRP**, excluded for its 2021–2023 trading suspension and frozen prices.

## Literature issues opened

None. `docs/literature/` already reviews all cited sources: `impact-of-volatility-targeting.md` (Harvey et al. 2018), `equal-risk-contribution.md` (Maillard, Roncalli and Teïletche 2010), `leverage-aversion-risk-parity.md` (Asness, Frazzini and Pedersen 2012), and `volatility-managed-portfolios.md` (Moreira and Muir 2017).
