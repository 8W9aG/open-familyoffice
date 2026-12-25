# Crypto trend filtered by Kaufman's efficiency ratio, hourly

Draw `draw-1207064228`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Filtering a three-week hourly Bitcoin and Ether trend by Kaufman's efficiency ratio avoids choppy whipsaws and improves risk-adjusted returns.
- **Rule:** Hold each of BTC-USD and ETH-USD in a 50% sleeve when its 504-hour return is positive and efficiency ratio exceeds 0.07, else bills.
- **Result:** Sharpe −1.54 against 1/N's +0.78 from 2015 to 2026, with a drawdown of 100% against 90%; rejected.

## The claim

Trend following on spot Bitcoin and Ether loses money in choppy, sideways regimes where frequent signal flips incur steep exchange fees and bid-ask spreads. Filtering a three-week hourly trend signal with Kaufman's efficiency ratio (`efficiency(price, 504) > 0.07`) restricts long exposure to sustained, low-noise directional moves and sits in three-month US Treasury bills during noisy consolidation or downtrends. This rule should deliver a higher net Sharpe ratio and a much smaller maximum drawdown than buying and holding equal weights of `BTC-USD` and `ETH-USD`, while keeping turnover far lower than an unfiltered hourly trend rule.

## The mechanism

Two mechanisms operate together:

1. **Slow belief updating and trend persistence in crypto.** Because cryptocurrencies lack cash flows to anchor fundamental valuation, investors infer value from past prices and trend flows, producing multi-week momentum (Liu, Tsyvinski and Wu, 2022; Detzel et al., 2021). In a 24/7 market with leveraged derivatives, sharp regime transitions occur across weekends and overnight hours; evaluating the trend hourly lets the portfolio exit a collapsing trend within an hour rather than waiting days or weeks.
2. **Noise-regime separation (Kaufman, 2019).** Plain trend rules suffer severe whipsaw losses when price oscillates without net direction, repeatedly crossing the trend threshold and paying round-trip taker fees (`0.9%` per side on Coinbase Advanced US Intro tier, or `1.8%` round-trip plus spread). Kaufman's efficiency ratio measures the ratio of net price displacement over a window to the total path travelled:
   $$ER_t(n) = \frac{|P_t - P_{t-n}|}{\sum_{i=t-n+1}^{t} |P_i - P_{i-1}|} \in [0, 1].$$
   When price grinds cleanly in one direction, $ER_t(n)$ is high; when noise dominates, $ER_t(n)$ stays near the random-walk floor. The traders who lose to this rule are whipsawed short-term momentum chasers during choppy consolidation and unhedged passive holders who ride multi-month crypto drawdowns of 70%–90%.

## The sources

- **Kaufman, P. J. (2019).** *Trading Systems and Methods*, Sixth Edition, John Wiley & Sons (Chapter 1, pp. 9–12; reviewed from publisher excerpts in `docs/literature/kaufman-trading-systems.md`). Published October 2019, preface dated December 2019; no empirical sample end date is stated in the open excerpt. The spec records `published: 2019`, so the harness evaluates `2020-01-01` onward as pure out-of-sample.
- **Liu, Y., Tsyvinski, A. and Wu, X. (2022).** Common risk factors in cryptocurrency. *The Journal of Finance* 77(2), 1133–1172 (reviewed in `docs/literature/crypto-risk-factors.md`; sample ends in 2018). Documents strong cryptocurrency momentum over 1- to 4-week horizons.
- **Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021).** Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137 (open literature issue `#1064`). Models and documents technical trend predictability in Bitcoin.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, hourly bars from Coinbase Exchange (`coinbase-exchange`, regulated US venue, survivorship-free source, `coinbase-advanced-us` fee schedule).
- **Horizon:** `hourly`. The rule evaluates every hourly bar.
- **Lookback window:** `window: 504` (21 calendar days = 3 weeks of a 24/7 market, matching Liu, Tsyvinski and Wu's 3-week crypto momentum horizon and `eth-btc-momentum-hourly`).
- **Entry/hold condition (`when`):** Hold a coin long when both its 504-hour return is positive and its 504-hour Kaufman efficiency ratio exceeds `0.07`:
  ```text
  return(price, window) > $zero and efficiency(price, window) > $min_efficiency
  ```
- **Threshold derivation (pre-test, from first principles):** For a Gaussian random walk of $n$ steps with step standard deviation $\sigma$, $\mathbb{E}[|P_t - P_{t-n}|] = \sigma\sqrt{2n/\pi}$ and $\mathbb{E}[\sum_{i=1}^{n} |P_i - P_{i-1}|] = n\sigma\sqrt{2/\pi}$, giving a pure-noise baseline ratio of $ER_{\text{RW}}(n) = 1/\sqrt{n}$. At $n = 504$, $ER_{\text{RW}}(504) = 1/\sqrt{504} \approx 0.0445$. Requiring a $1.25\sigma$ directional displacement relative to the Gaussian expected path length gives $1.25\sqrt{\pi/2}/\sqrt{504} \approx 0.0698$, rounded to `min_efficiency: 0.07` (~1.57× the random-walk expectation).
- **Sizing:** `weights: equal`, `side: long`, `cap: half` (`half: 0.5`). Each coin owns an independent 50% sleeve so an entry or exit in one coin never forces a rebalance trade in the other; unallocated capital sits in three-month US Treasury bills (`DTB3`).
- **Benchmark:** default `1/N` buy-and-hold of `BTC-USD` and `ETH-USD`.
- **Parameters:** `window: 504`, `zero: 0`, `min_efficiency: 0.07`, `half: 0.5`. None were tuned on the data.

## The result expected, and what refutes it

**Expected:** Lower volatility and substantially smaller maximum drawdown than `1/N` buy-and-hold, positive gross and net risk-adjusted returns with a net Sharpe ratio above `1/N` (and holding in the post-2019 out-of-sample span), and markedly lower turnover and better cost-adjusted performance than an unfiltered `return(price, 504) > 0` hourly trend baseline.

**Refuted if:**

- Net Sharpe fails to exceed `1/N` or fails the harness's deflated Sharpe ratio (DSR) / StepM / out-of-sample checks.
- Boundary chatter around `efficiency(price, 504) = 0.07` generates excessive hourly flips such that Coinbase's 0.9% taker fee and range-estimated spread eat the gross edge (failing the trading-speed check) or actually increase turnover relative to the unfiltered 504-hour trend rule.
- The efficiency filter adds no gross risk-adjusted improvement over the unfiltered `return(price, 504) > 0` trend rule, refuting Kaufman's noise-filtering claim on hourly crypto.

## The result

Tested once on Coinbase Exchange hourly bars from `2015-01-22` to `2026-12-07` (`104,092` hourly periods, `BTC-USD` from `2015-01-22` and `ETH-USD` from `2016-05-22`, `coinbase-advanced-us` fees, UK tax regime, `DTB3` on idle cash).

**Verdict: `rejected`** (1 trial; DSR `0.020` against `0.95`; StepM fails to reject alpha against zero; mean excess over `1/N` is `−0.000126` per period; mean excess over exposure-matched buy-and-hold is `−0.000060` per period; look-ahead oracle passed; position check passed at `21.25%` mean gross exposure; survivorship, regulated venues, tax, and crisis windows passed; trading speed failed with costs taking `171%` of gross Sharpe).

| Metric | Strategy, net | Buy and hold (`BTC-USD`) | 1/N (`BTC-USD`, `ETH-USD`) |
| --- | --- | --- | --- |
| Total return | −99.7% | +22,462.2% | — |
| Return a year | −38.3% | +57.8% | +45.8% |
| Volatility | 46.5% | 70.3% | — |
| Sharpe ratio | −0.89 | +0.97 | +0.85 |
| Sortino ratio | −1.53 | +1.38 | — |
| Max drawdown | −99.9% | −84.2% | −90.2% |

- **Costs and activity:** Cumulative costs reached `768.3%` of capital (`171%` of gross Sharpe, failing Carver's one-third limit), with `1.0%` turnover per hourly rebalance, `21.3%` mean gross exposure, `31.0%` time in market, and `−194.2%` capital efficiency.
- **After the source (`#1342`):** Split at the publication year of Kaufman (2019) (`2019-12-31`), net Sharpe deteriorated from `+0.20` (benchmark `+1.29`, `43,318` periods) in-sample to **`−2.65`** (benchmark `+0.75`, mean excess `−0.014%`/period, `60,774` periods) out-of-sample. The `after the source` check fails.

### Signal before costs and direct test of Kaufman (2019)

Decomposing the exact hourly Coinbase bars before costs separates the signal from execution friction and tests Kaufman's low-noise claim directly against the unfiltered `return(price, 504) > 0` baseline:

| Asset and regime / rule | Share / active | Entries (flips) | Median / mean hold | Mean hourly return (t) | Per-trade gross mean (hit, t) | Gross Sharpe (pre-2020 / post-2019) |
| --- | --- | --- | --- | --- | --- | --- |
| `BTC-USD`: `ret504 > 0` & `ER > 0.07` (filtered) | 24.3% | 565 (1,130) | 4h / 44.8h | +2.11 bps (+4.19) | +1.00% (33.6%, +3.42) | +1.22 (+1.58 / +0.87) |
| `BTC-USD`: `ret504 > 0` (unfiltered) | 55.7% | 806 (1,612) | 4h / 71.9h | +1.40 bps (+4.70) | +1.12% (36.4%, +3.46) | +1.36 (+1.49 / +1.28) |
| `BTC-USD`: `ret504 > 0` & `ER <= 0.07` (excluded) | 31.4% | — | — | +0.84 bps (+2.37) | — | cond. +1.23 |
| `BTC-USD`: `ret504 <= 0` (downtrend) | 44.3% | — | — | +0.06 bps (+0.16) | — | cond. +0.07 |
| `ETH-USD`: `ret504 > 0` & `ER > 0.07` (filtered) | 20.5% | 546 (1,092) | 4h / 34.7h | +3.50 bps (+2.40) | +1.08% (31.5%, +2.33) | +0.74 (+0.93 / +0.82) |
| `ETH-USD`: `ret504 > 0` (unfiltered) | 51.4% | 898 (1,796) | 4h / 53.0h | +2.10 bps (+3.17) | +1.48% (33.1%, +2.22) | +0.98 (+1.16 / +1.01) |
| `ETH-USD`: `ret504 > 0` & `ER <= 0.07` (excluded) | 31.0% | — | — | +1.17 bps (+2.20) | — | cond. +1.22 |
| `ETH-USD`: `ret504 <= 0` (downtrend) | 48.6% | — | — | +0.17 bps (+0.36) | — | cond. +0.16 |

The thesis is **refuted**, with two clear empirical lessons:

1. **Kaufman's efficiency ratio separates conditional return rates, not unconditional Sharpe.** In both coins, low-noise uptrends (`ER > 0.07`) earned 2.5× to 3.0× higher conditional hourly returns (`+2.11` vs `+0.84` bps/h on `BTC-USD`; `+3.50` vs `+1.17` bps/h on `ETH-USD`), while downtrends earned near zero. However, the excluded high-noise uptrends (`ER <= 0.07`, ~31% of all hours) still earned positive risk-adjusted returns (`+1.23` conditional Sharpe on `BTC-USD`, `+1.22` on `ETH-USD`) at lower volatility than the high-efficiency regime. Dropping those hours lowered unconditional gross Sharpe from `+1.36` to `+1.22` on `BTC-USD` and from `+0.98` to `+0.74` on `ETH-USD`.
2. **Hourly boundary chatter destroys a strong gross trend signal under Coinbase Intro fees.** Although the filter cut total entries by 30%–39% relative to unfiltered hourly trend following, crossing a hard `ER = 0.07` threshold on hourly bars still produced `1,111` round-trip trades across the two sleeves with a **median hold of only 4 hours**. Average gross profit per trade (`+1.00%` on `BTC-USD`, `+1.08%` on `ETH-USD`) fell below Coinbase Advanced US Intro's `1.80%` round-trip taker fee alone, turning a positive gross Sharpe (including `+0.87` BTC / `+0.82` ETH gross post-2019) into `−0.89` net (`−2.65` net post-2019). Any future revision would need hysteresis or slower rebalancing (e.g., daily/weekly) and a lower-fee venue rather than hourly hard-threshold switching.

## What the test had to do without

- **Quoted hourly bid-ask spreads (`#1175`):** The harness uses a range-based spread proxy on Coinbase hourly bars, which widens during volatile breakout hours when the rule enters.
- **Lower fee tiers or maker execution:** `coinbase-advanced-us` models the Intro taker tier (`0.90%` per side). A higher-volume tier or passive limit execution would reduce fee drag, though 4-hour median holds from boundary chatter would remain fragile.
- **Broader regulated crypto cross-section:** Only `BTC-USD` and `ETH-USD` carry multi-year hourly regulated Coinbase Exchange histories in the registry.

## Wanted datasets

- `crypto-quoted-spreads` (Kaiko / Coinbase Advanced, paid, high impact), recorded under `wanted` in `registry/strategies/crypto-efficiency-trend-hourly.yaml`: historical hourly quoted bid-ask spreads and order-book depth for `BTC-USD` and `ETH-USD` on Coinbase Exchange.

## Literature issues

All cited sources are already covered in the repository:

- `docs/literature/kaufman-trading-systems.md` (`#506`): Kaufman (2019), *Trading Systems and Methods*, Sixth Edition.
- `docs/literature/crypto-risk-factors.md`: Liu, Tsyvinski and Wu (2022), *The Journal of Finance*.
- `#1064`: Detzel, Liu, Strauss, Zhou and Zhu (2021), *Financial Management*.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −1.55 to −1.54, and the largest drawdown stays at 99.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
