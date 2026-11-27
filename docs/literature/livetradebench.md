# LiveTradeBench: Seeking Real-World Alpha with Large Language Models

**Citation.** Haofei Yu, Fenghai Li and Jiaxuan You (University of Illinois Urbana-Champaign). "LiveTradeBench: Seeking Real-World Alpha with Large Language Models." Preprint, [arXiv:2511.03628](https://arxiv.org/abs/2511.03628), v1, 5 November 2025, q-fin.TR, 16 pages plus appendix. No venue given. Code at [github.com/ulab-uiuc/live-trade-bench](https://github.com/ulab-uiuc/live-trade-bench), and a live leaderboard at trade-bench.live. Prices come from yfinance and Polymarket's public endpoints, and news from Google News. The paper states no funding.

**Status.** **Planned.** RQ5 (#32) asks how long to paper trade, and the verdict (#12) needs a benchmark. This paper is a live paper trade with no benchmark, and it shows what that omission costs. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the arXiv v1 PDF, 37 pages, extracted with `pdftotext`. I read the main text, the limitations and the appendix on data, prompts and models in the authors' own words. I saw the figures only as captions and axis labels, and read only the printed labels of Figures 5 to 7. I matched Figure 7's labels to bars by the text's ordering. I didn't run the authors' code. I recomputed correlations from Table 2, and I computed buy-and-hold baselines from public daily prices for the paper's window.

## Summary

**Claim.** A live benchmark avoids the information leakage of backtests. Run live, LLM trading agents show that general benchmark scores don't predict trading results, and that models have distinct portfolio styles. Some models use live signals to adapt.

**Method.**

- **The environment.** Each trading day an agent sees its holdings and prices from a 10-day window ending the day before. It also sees Google News from days t − 3 to t − 1. It outputs long-only weights that sum to 1, including cash. The environment rebalances at those weights.
- **Two markets.** 15 US stocks (AAPL, MSFT, NVDA, META, JPM, V, XOM, CAT, TSLA, PG, KO, AMZN, WMT, JNJ, UNH) plus cash at zero return. Ten binary Polymarket contracts plus cash.
- **The agents.** 21 LLMs from eight families, each in the same ReAct-style agent with tools and memory. Chat models run at temperature 0.3.
- **The run.** 50 trading days, 18 August to 24 October 2025. One run per model.
- **The metrics.** Cumulative return, Sharpe ratio, maximum drawdown, win rate and volatility.
- **The "random guessing" test.** Hold each day's portfolio from k days earlier, for k = 1, 2, 4, 8 and 16, and measure the change in cumulative return.
- **No costs.** The authors state that the paper ignores fees, spreads and liquidity.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Stocks, 21 models | cumulative return, lowest and highest | 1.78% (Qwen3-Thinking) and 6.25% (GPT-4.1) |
| The same | Sharpe ratio, highest | 2.64 (GPT-4.1) |
| Polymarket, 21 models | cumulative return, lowest and highest | −57.62% and 20.54% (Claude-Sonnet-3.7) |
| Sharpe ratio, stocks against Polymarket | correlation | "close to zero" |
| LMArena score against cumulative return, stocks | Spearman | 0.054 |
| The same, Polymarket | Spearman | −0.38 |
| Rolling-k test, stocks, k = 2 | change in cumulative return | +0.03% |
| Rolling-k test, Polymarket | change in cumulative return | about −2% as k grows |
| Figure 7: reasoning traces that cite news, stocks and Polymarket | share | 82.6% and 98.4% |

From Table 2, the Sharpe ratios of the two markets have a Pearson correlation of −0.02 and a Spearman of 0.06 (p = 0.80). That matches "close to zero". The win rates are multiples of 1/49, so each run had 49 daily returns. Every one of the 21 stock agents made money, and only 4 of 21 Polymarket agents did. The Polymarket mean was −22.1%.

**The missing baseline.** I computed buy-and-hold for the same window, 18 August to 24 October 2025, from yfinance adjusted closes. Equal weights in the paper's 15 stocks returned 7.53%. Rebalanced daily to equal weights, they returned 7.58%, with a Sharpe ratio of 3.86 (risk-free rate 0) and annualised volatility of 10.1%. SPY returned 5.57%. So no LLM agent beat equal-weight buy-and-hold of its own universe, and only 2 of 21 beat SPY. The 10.1% volatility matches the scale of the paper's σ column, which suggests that the authors annualise σ.

## Where the claims go beyond the evidence

**No passive baseline.** The paper compares models only with each other. All stock agents gained because the 15 stocks rose about 7.5% over the window. Equal-weight buy-and-hold beat every agent, so the stock results show no alpha. The title's "real-world alpha" isn't measured.

**50 days can't rank Sharpe ratios.** Over 49 daily returns, an annualised Sharpe ratio has a standard error of about √(252/49) ≈ 2.3. The 21 stock agents' Sharpe ratios have a spread of 0.63. So the ranking, and every comparison between models, is within noise. The paper reports no interval, test or repeat run.

**"Live" is a paper trade.** The environment rebalances at closing prices with no fees, spreads or slippage. On Polymarket, spreads on thin contracts can be large. The authors state the cost limit. A live trade would also face fills.

**The "random guessing" test has no random baseline.** Delaying decisions by k days tests whether fresh decisions do better than stale ones. It doesn't compare the agents with random allocations. In stocks, the effect at k = 2 is +0.03%, with no error given.

**Inconsistencies in the text.**

- Section 5.3 says that reasoning models have Polymarket volatility above 140. GPT-o3, one of the three it names, has 97.27.
- The text gives the LMArena correlation with cumulative return, and Figure 4 plots Sharpe ratio against LMArena score.
- Section 5.1 says "six representative model families" and lists seven. Table 2 adds Gemini, an eighth.
- Figures 5 and 6 call the 25–75% band a "confidence interval". It is the interquartile range across models.
- The text says "thee main limitations".

**Credit.** The authors state the lack of costs, the short context and the simple agent. They release code, and they keep a live leaderboard that extends the sample after publication.

## Use in this repo

**A forward test needs a passive benchmark.** This paper is the clearest case: 21 agents that all made money, and none that beat holding their own universe. The verdict (#12) should compare every forward or paper-trade result with buy-and-hold of the strategy's own market and with 1/N, as `reality-check-and-spa.md` suggests. The repo's paper trading should record both benchmarks over the same window.

**50 days is far too short to rank.** With a standard error of about 2.3 on an annualised Sharpe ratio, 50 days can't tell a 2.6 from a 0.6. That supports RQ5 (#32): the paper-trading length should come from MinTRL (#8), not from a calendar.

**Live data does stop price leakage.** Models released before August 2025 couldn't have seen these prices. The repo's paper trades of agent-written strategies have the same property, which no backtest has. That is why the forward window matters for the verdict, as Gençay's held-out interval does (`llm-strategy-honest-evaluation.md`).

**Costs must be in the paper trade.** The paper's agents rebalance daily at no cost. The repo's paper trades should charge the same costs as its backtests. Otherwise a high-turnover strategy looks better forward than it can be.

**The delay test is a cheap diagnostic.** Holding a strategy's positions from k steps earlier, and measuring the loss, shows whether the strategy uses fresh information. The harness (#87) could report it beside a random-allocation baseline, which is the null that the paper lacks.

**Prediction markets are hard.** The repo lists prediction markets as a market. Here, 17 of 21 agents lost money on Polymarket before costs. That is one window and ten contracts, so it is a warning, not a result.

**A question for the maintainer.** Should every paper trade record buy-and-hold of its own universe and 1/N from the same start date, so that the verdict can compare them directly?
