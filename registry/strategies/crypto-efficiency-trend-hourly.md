# Crypto trend filtered by Kaufman's efficiency ratio, hourly

Draw `draw-1207064228`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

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
