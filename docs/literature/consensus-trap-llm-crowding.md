# The Consensus Trap: LLM-Driven Algorithmic Trading, Crowding, and Fragility in Digital Asset Markets

**Citation.** Yiyao Yang, College of Computing and Data Science, Nanyang Technological University, Singapore. "The Consensus Trap: LLM-Driven Algorithmic Trading, Crowding, and Fragility in Digital Asset Markets". [arXiv:2612.05866](https://arxiv.org/abs/2612.05866) v1, 3 December 2026, stat.AP with q-fin.TR. It has 51 pages, 12 figures and 15 tables, under CC BY-NC-ND 4.0. Preprint, no venue given. The paper links no code. Its data is Binance's public 1-minute klines (data.binance.vision). It gives no funding and no disclosure of AI tools.

**Status.** **Not applicable.** The design can't separate GPT-4 from the other events of March 2023. Its backtest is a model of profit, not a run on fills. The crowding signal needs taker-side volume that the repo's Coinbase candles don't have. The review answers the issue's three points, and none of them needs a change here.

**Read.** Read on 2026-12-04. The arXiv HTML gave 404, and the PDF (12.9 MB) was too large for the `web-fetch` subagent. So I took the v1 PDF and extracted its text with `pdftotext`. I read the full text in the source's own words: the abstract, Sections I to VIII, Tables 1 to 15 and the reference list. I didn't see Figures 1 to 12, only their captions and the text that describes them. I read the Appendix's Proposition only by its title.

## Summary

**Claim.** After GPT-4's launch, news-intensive crypto assets had narrower spreads in volatile hours. They also had a 48.3% larger worst one-minute drop. Cross-asset crowding of order flow carries 47% of that rise. A market maker that cuts its exposure on a crowding signal loses less in flash crashes.

**Method.**

- **The data.** Binance spot 1-minute klines of 20 USDT pairs, from 28 February to 29 March 2023. That is 15 days on each side of GPT-4's release, 14 March 2023 at 17:00 UTC. The klines give open, high, low, close, volume, trade count and taker-buy volume. The panel has 862,400 asset-minutes in 14,360 asset-hours.
- **The groups.** The author puts 10 assets in a "news-intensive" group: BTC, ETH, SOL, BNB, XRP, ADA, DOGE, AVAX, MATIC and LINK. The "news-sparse" group is LTC, ATOM, UNI, ETC, XLM, FIL, TRX, ALGO, VET and ICP. The paper assigns the groups "based on media coverage and institutional attention". It gives no count of news.
- **The outcomes.** `TailCrashRisk` is minus the worst 1-minute return in the hour. The spread is the mean 1-minute (high − low) / mid. Price discovery is minus the absolute AR(1) of 1-minute returns.
- **The "shock".** `Shock` is 1 in an asset's top 15% of hours by realised 1-minute volatility. The paper calls these hours "information arrivals". It uses no news data.
- **The crowding signal.** Each minute, OFI = (2 × taker-buy volume − volume) / volume for each asset. `AlgoCrowding` is minus the cross-sectional standard deviation of OFI over the 20 assets, averaged over the hour. It is one value an hour for the whole market.
- **The design.** Two-way fixed-effects regressions, asset and hour effects, with errors clustered by asset. The DID term is Post × NewsIntensive. The DDD term is Post × NewsIntensive × Shock.
- **The mechanism.** XGBoost with SHAP, with folds grouped by asset. A bootstrap mediation with 1,000 draws, after demeaning within each asset.
- **The systemic tests.** A two-state Gaussian mixture, an isolation forest and a correlation network. Welch t-tests compare the hours before and after the launch. Co-crash breadth is the share of the 10 news-sparse assets with a 1-minute drop worse than −0.4% in the hour.
- **The checks.** The DDD without 10 to 13 March, the days of SVB and the USDC depeg. A placebo launch on 5 March inside 28 February to 9 March. 300 permutations of the groups. Other shock thresholds, two-way clusters, no BTC and ETH, 5-minute bars, off-peak hours, and the upside jump in place of the crash.
- **The backtest.** On the 10 news-intensive assets after the launch, a market maker earns 0.72 × the high-low spread each hour. It loses 1.15 × the excess of `TailCrashRisk` over its median, and pays 1.9 bps an hour. An XGBoost classifier, with folds by asset, gives a crash probability from the last hour's features. Above the 80th percentile, exposure drops to 15%.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| DID, spread, tail crash, price discovery (Tables 1 to 3) | t | 0.03, 0.54, 0.16 |
| Before and after, all assets: spread, tail crash (Table 4) | change | +2.6 bps (t = 19.5), +4.4 bps (t = 13.3) |
| DDD, spread (Table 5) | β, t | −2.84 × 10⁻⁴, −2.63 ("23.4%" of the mean) |
| DDD, price discovery (Table 6) | β, t, p | 0.0113, 1.51, 0.13 |
| DDD, tail crash risk (Table 7) | β, t | 0.0013, 3.10 ("48.3%" of the mean, 0.0027) |
| XGBoost, tail crash risk, folds by asset (Table 8) | out-of-sample R² | 0.511 |
| Crash classifier, without and with crowding (Table 9) | PR-AUC | 0.339, 0.502 |
| Mediation by crowding (Table 10) | share, 95% bootstrap interval | 47.22%, 43.26% to 51.49% |
| Mediation by order splitting (Table 10) | share | 0.11% (interval spans 0) |
| Co-crash breadth, before and after (Table 11) | share of sparse assets | 12.92%, 19.97% (t = 3.72) |
| Cross-group correlation, before and after (Table 11) | 1-minute ρ | 0.558, 0.597 |
| DDD without 10–13 March (Table 12) | β, t | 0.0013, 3.23 |
| Placebo on 5 March, before SVB (Table 12) | β, t | −4.2 × 10⁻⁵, −0.05 |
| Permutations of the groups (text, Fig. 10) | placebo β | "cluster around 0.0009 − 0.0010" |
| DDD, days +1 to +7, days +8 to +15 (Table 15) | β | 9.5 × 10⁻⁴, 0.0017 |
| DDD, upside jump in place of crash (Table 15) | β, t | 0.0017, 3.92 |
| DDD, without BTC and ETH (Table 13) | β, t | 0.0014, 2.85 |
| Backtest, unhedged, hedged (Table 14) | annualised Sharpe | −8.88, 13.41 |
| Backtest, unhedged, hedged (Table 14) | maximum drawdown | −5.21%, −1.36% |
| Backtest, unhedged, hedged (Table 14) | hourly 99% ES | 0.71%, 0.30% |
| Backtest, 15 settings of threshold and exposure (text) | Sharpe range | 2.76 to 27.31 |

## Where the claims go beyond the evidence

**No measure of LLM trading.** The paper observes no LLM, no trader and no news. The author says so in Section VIII: the crowding measures rely on "observable high-frequency trading patterns", not "direct evidence of individual traders' AI adoption". So "LLM-driven" is the label of a before-and-after change, not a measured cause.

**March 2023 has other shocks.** The pre-period holds SVB and the USDC depeg, which the author tests. It also holds the ChatGPT API's launch on 1 March, which the paper doesn't name. The post-period holds the rally after the banking crisis. On 22 March, Binance ended zero-fee trading on BTC pairs except BTC/TUSD ([Kaiko](https://research.kaiko.com/insights/binance-volume-plummets-after-end-of-zero-fee-trading)). The paper's "full API diffusion phase", where the DDD rises 70%, is 22 to 29 March. BTCUSDT is in the treated group. The DDD without BTC and ETH, 0.0014, partly answers this.

**The "shock" and the outcome are both volatility.** `Shock` picks each asset's most volatile hours. `TailCrashRisk` is the worst minute of the hour, which grows with volatility. The upside jump gives the same DDD, 0.0017, as the crash. The paper reads that as "two-sided tail instability". It also fits a rise in the volatility of the large coins' volatile hours, with no crash mechanism.

**The permutation null is far from zero.** Random groups of 10 give a placebo DDD of about 0.0009 to 0.0010, against 0.0013. Measured against that null, the effect is about 0.0003 to 0.0004, or 11% to 15% of the mean, not 48.3%. The paper gives no permutation p-value. With 20 assets, the null has at most 184,756 splits, and 300 draws resolve it only coarsely.

**The groups are size, not news.** The treated group is the larger and more liquid coins. The author chose them with no stated count of news. Any change in March 2023 that hit large coins differently gives the same DDD.

**The mediation can't carry a causal share.** `AlgoCrowding` is one market-wide value each hour, and the DDD varies by asset. The mediation removes asset means but not hour effects. The bootstrap draws asset-hours independently, though the 20 assets share each hour. So the interval of 43% to 51% is too narrow, and the 47% is a correlation share.

**The systemic tests have no control.** Co-crash breadth, the mixture regime and the cross-group correlation are before-and-after Welch tests on autocorrelated hours. Any rise in market volatility after 14 March gives the same result. The abstract's "54.57%" is the rise from 12.92% to 19.97%.

**The backtest is not a trade.** It charges no fill. It assumes a market maker earns 72% of each hour's mean 1-minute high-low range, which is not a quoted spread. The friction is a flat 1.9 bps an hour, with no fee schedule. The folds split by asset, not by time, so a model trains on other coins in the same hours. Crashes come together across coins, so this leaks the hour's state. The 80th-percentile threshold appears to come from the whole test period. A Sharpe of 13.4 from 15 days, annualised by 8,760 hours, says little.

**The abstract goes past its tables.** It says LLMs "accelerate intraday price discovery". The DDD for price discovery has p = 0.13, and the DID has p = 0.88. Spreads rose after the launch on average (Table 4). They fell only in the volatile hours of the treated group. The text calls that DDD a 23.4% fall against a mean of 0.00128. But 2.84 × 10⁻⁴ / 0.00128 is 22.2%.

**One venue, one month.** Binance's USDT pairs, 30 days. No seeds for XGBoost, the mixture or the isolation forest. No correction for the many outcomes and checks.

**Credit.** The author states the limit of no trader-level data. The paper reports the null DID results in full, and the SVB exclusion and a clean placebo. It uses free public data, so another reader can rebuild the panel.

## Use in this repo

**Tail risk after March 2023 (point 1).** The paper's sample ends on 29 March 2023, so it says nothing about later years. Its effect is relative: large coins against small coins, in their most volatile hours, on the worst minute. The repo's crypto strategies run on Coinbase's daily and hourly bars (`registry/datasets/coinbase-exchange.yaml`). Their drawdown and CVaR (`metrics.cvar`, `crash.py`) are at that frequency, and a one-minute drop inside a bar doesn't enter them. The paper gives no reason to split a crypto backtest at March 2023, or to read its drawdown or CVaR differently across that date.

**The crowding signal (point 2).** The signal needs each minute's taker-buy volume for a cross-section of coins. `open_familyoffice/data/markets/coinbase.py` pulls only `/candles`, at daily and hourly granularity, which carry no side of trade. Coinbase's public trade feed does tag each trade's side, but the repo doesn't pull it. Some of the paper's 20 coins, such as BNB, have no Coinbase product. Binance's public klines have taker-buy volume, but Binance is not a registered dataset, and `crypto-wash-trading.md` warns about unregulated venues' volume. The repo has no market-making strategy to condition on the signal. So I open no issue: the paper's evidence for the signal doesn't justify a new dataset.

**The frictions (point 3).** The paper charges a flat 1.9 bps an hour and credits 72% of a high-low range as spread income. The repo charges each fill its venue's fee. `coinbase-advanced-us` in `open_familyoffice/costs/costs.py` is 0.50% for a maker and 0.90% for a taker, at the Intro tier. A single maker fill there costs about 26 hours of the paper's friction. The repo's cost model also takes the spread from the data and "never assumes a spread of its own" (`costs.py`). The paper's backtest breaks both rules, so its Sharpe ratios don't compare with the repo's crypto results.

**What it adds to the LLM pages.** `llm-trading-execution-realism.md` audits how LLM trading papers state costs and execution. This paper fits its pattern: a cost per hour with no fee schedule, and no fills. Unlike `llm-trend-chasing.md` and `lookahead-bias-mitigation.md`, it runs no model. So the leakage rule O10 in `docs/soundness.md` doesn't apply to it.
