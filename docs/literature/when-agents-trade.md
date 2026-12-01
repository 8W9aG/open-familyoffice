# When Agents Trade: Live Multi-Market Trading Benchmark for LLM Agents

**Citation.** Lingfei Qian, Xueqing Peng, Yan Wang, Vincent Jim Zhang, Huan He and Jimin Huang (The Fin AI) lead 18 authors. Huang also works at University of Manchester. Co-authors include Zehan Li (DeepKin), Hanley Smith (PAAL AI), Yi Han (Georgia Tech) and Yueru He (Columbia University). The rest are Haohang Li, Yupeng Cao and Yangyang Yu (Stevens Institute of Technology), Alejandro Lopez-Lira (University of Florida) and Guojun Xiong (Harvard University). Peng Lu and Jian-Yun Nie (Université de Montréal) and Sophia Ananiadou (University of Manchester) complete the list. "When Agents Trade: Live Multi-Market Trading Benchmark for LLM Agents." Preprint, [arXiv 2510.11695](https://arxiv.org/abs/2510.11695), v2, 30 October 2025 (v1 13 October 2025), cs.CL, 12 pages. No venue. The PDF still carries unedited ACM 2018 and 2007 template placeholders. Mismatch: Zehan Li appears as sixth author in the PDF yet drops out of arXiv metadata (17 authors there vs 18 in the PDF). A live site runs at `ama.thefin.ai/live`, with no public code or dataset repository. The paper gives no funding, ethics or conflict-of-interest statement despite six authors at The Fin AI.

**Status.** **Not applicable.** The 2-month live window (~42 equity trading days, four single assets, zero costs, no significance tests and inconsistent per-model day counts) cannot separate agent skill. Its live-feed latency and dropped-day pitfalls still reinforce `papers/paper-trading-length/` (RQ5), #800 and #1001.

**Read.** Read on 2026-12-01 from the arXiv v2 PDF (12 pages, extracted to text) and the arXiv abstract HTML. A research subagent read the abstract, Sections 1 to 6, Table 1, References [1] to [47], Appendices A to C and Table 2 verbatim. I did not inspect the visual plots of Figures 1 to 6, v1 or the live website.

## Summary

**Claim.** Agent Market Arena (AMA) evaluates LLM trading agents on live multi-market data to prevent training-cutoff leakage. The paper claims LLM agents consistently beat buy-and-hold, and that agent architecture matters more than the underlying LLM backbone.

**Method.**

- **Assets and window.** Four isolated single-asset series across two markets: two U.S. equities (`TSLA`, `BMRN`) and two cryptocurrencies (`BTC`, `ETH`). Warm-up ran from 1 May to 31 July 2025 (Table 2 lists 90 trading days). Live evaluation ran from 1 August to 30 September 2025 (two calendar months).
- **Data stream and quality audit.** Daily feeds pull from OpenAI Web Search, Finnhub, NewsData, yfinance, CryptoNews, Binance, X and Reddit. `GPT-5-nano` summarizes each asset's news daily. Two annotators retrospectively scored 20 days each of `TSLA` and `BTC` (not `BMRN` or `ETH`) for date accuracy, coverage and bias awareness.
- **Agents and models.** Four agent architectures (`InvestorAgent`, `TradeAgent`, `HedgeFundAgent`, `DeepFundAgent`) each run across five LLMs (`GPT-4o`, `GPT-4.1`, `Gemini-2.0-flash`, `Claude-3.5-haiku`, `Claude-sonnet-4`) plus a majority-vote ensemble (`Vote`). Table 2 sets temperature to 0.5, retries to 3 and decision memory to 7.
- **Execution, costs and metrics.** Agents choose `BUY`, `SELL` or `HOLD` daily, mapped to weights +1, −1 and 0 in $r_t = w_t (P_t - P_{t-1})/P_{t-1}$. The simulation charges zero fees, spreads, slippage, borrow costs or tax. Table 1 reports `CR%`, `AR%` (using 252 days for all four assets), `AV%`, `SR` ($r_f = 0$) and `MDD%` against single-asset Buy & Hold.

**Findings, as the source reports them.**

| Setting (Table 1, p. 5, Aug–Sep 2025) | Metric | Value |
| --- | --- | --- |
| Buy & Hold on `TSLA` and `BMRN` | `CR%` / `SR` / `MDD%` | `TSLA`: +46.88% / 6.00 / 6.34%. `BMRN`: −6.89% / −1.37 / 15.03% |
| Buy & Hold on `BTC` and `ETH` | `CR%` / `SR` / `MDD%` | `BTC`: +0.66% / 0.28 / 11.95%. `ETH`: +18.56% / 1.77 / 20.23% |
| `InvestorAgent` (5 LLMs) on `TSLA` | `CR%` and `SR` range | +10.57% to +40.83%, `SR` 1.60 to 6.47 (`GPT-4.1`) |
| `TradeAgent` (5 LLMs) on `TSLA` and `BMRN` | `CR%` range | `TSLA`: −38.72% (`GPT-4.1`) to +21.91% (`Gemini-2.0-flash`). `BMRN`: −9.45% to +14.57% |
| `HedgeFundAgent` (all 5 LLMs and `Vote`) | `CR%` on `TSLA`, `BMRN`, `BTC`, `ETH` | −29.15%, +23.70%, −9.09%, +39.66% (identical across all 6 rows) |
| `DeepFundAgent` (5 LLMs) on `TSLA` and `ETH` | `CR%` range | `TSLA`: −15.43% to +13.89%. `ETH`: −13.11% to +18.03% |
| All 80 individual agent–model–asset runs | runs beating Buy & Hold on `CR%` | 23 of 80 (28.8%), or 13 of 60 (21.7%) excluding `HedgeFundAgent` |
| Same runs on rising assets (`TSLA`, `BTC`, `ETH`) | runs beating Buy & Hold (excl. `HedgeFundAgent`) | 2 of 45 (4.4%): `TradeAgent+Gemini` (+5.02%) and `DeepFund+Haiku` (+1.67%) on `BTC` |
| Majority-vote ensembles (`Vote`, 16 runs) | runs beating Buy & Hold on `CR%` or `SR` | 5 of 16 (31.3%) |
| Retrospective news audit (20 days each, `TSLA` and `BTC`, p. 4) | date accuracy, coverage, bias awareness | 87.5% (7 lagged 1–2 days), 92.5% (4 partial), 100% |

## Where the claims go beyond the evidence

**Table 1 contradicts the main claim.** The conclusion states that agents consistently outperform buy-and-hold. Across Table 1's 80 individual runs, 56 lose to buy-and-hold on cumulative return and one ties. Zero of 20 beat buy-and-hold on `TSLA`, and 16 of the 23 wins happen on `BMRN` (−6.89%), where holding cash wins.

**`HedgeFundAgent` repeats one identical record six times.** All five LLM backbones and `Vote` print bit-for-bit identical `CR`, `AR`, `AV`, `SR` and `MDD` across all four assets at temperature 0.5. Section 5.1 still treats this collapse or wiring bug as evidence that architecture beats backbone choice. Even within `TradeAgent` on `TSLA`, swapping backbones swings return by 60.6 percentage points (−38.72% to +21.91%).

**Implied trading-day counts diverge across models on the same window.** Solving $T = 252 \cdot \ln(1 + \text{CR}) / \ln(1 + \text{AR})$ on `TSLA` gives 41 days for Buy & Hold, 14 for `TradeAgent + GPT-4o`, 26 for `DeepFundAgent + Gemini-2.0-flash` and 51 for `TradeAgent + Claude-sonnet-4`. On `BMRN`, `TradeAgent + GPT-4o` implies 19 days against 54 for `DeepFundAgent Vote`. That signals dropped API days or inconsistent denominators, breaking comparability.

**Two months cannot rank Sharpe ratios, and inference is absent.** Over ~42 equity trading days, an annualised Sharpe ratio carries a standard error near $\sqrt{252/42} \approx 2.45$. The paper reports zero standard errors, intervals, repeat seeds or multiple-testing adjustments across 96 series, yet annualises two-month returns up to +962%.

**Corrupted numbers, broken formulas and zero costs.** `TradeAgent + Claude-3.5-haiku` on `BMRN` prints `CR` −9.45% and `AR` −40.61% alongside an impossible `SR` of +3.01. Section 3.3 prints an unannualised `SR` numerator and divides `MDD` by cumulative return $R_i$ instead of equity $1 + R_i$. It also uses backward returns $P_t / P_{t-1} - 1$, annualises 24/7 crypto by 252 days and charges zero trading or short-borrow costs.

**Action semantics and text inconsistencies.** Sections 3.2 and 3.3 define `HOLD` as keeping the current position. Yet the return equation ($w_t = 0$) and Appendix B prompt ("go flat position") make `HOLD` 100% cash. The paper also lacks a Limitations section and omits code, prompt repositories, `top-p` and max tokens promised in Appendix B. It mislabels Figure 3 as Figure 4 (p. 7) and refers to a non-existent "vote" action (p. 8).

**Credit.** Running models forward on live prices genuinely blocks pretraining-cutoff leakage. The small news audit also exposes real 1–2 day API date lags (17.5% of audited days) that backtests rarely see.

## Use in this repo

**Two months is far below RQ5's paper-trading floor.** `papers/paper-trading-length/README.md` (#32) studies how long a live paper trade needs at a 5% level and 80% power. Proving a live annual Sharpe ratio of 1 needs 6.2 years at a fixed length, or 3.3 to 3.6 years sequentially. Rejecting zero edge still takes 2.1 to 2.3 years. Like `livetradebench.md` (50 days), AMA's two-month window sits completely inside estimation noise.

**Live feeds drop days and lag dates.** The news audit found 1–2 day API latency on 7 of 40 audited days. Table 1's implied $T$ also ranges from 14 to 54 days on the same calendar window. `open_familyoffice/tick.py` already logs skipped or failed pulls explicitly and aligns strategies on shared market bars in `harness.py`. Any future LLM news or filing agent (#800) must stamp each fetched item with `seen_at` and archive raw snapshots rather than relying on live web search.

**Unstated execution timing and zero costs repeat #1001's warning.** AMA never states its daily execution clock, price type or weekend rule for crypto, and omits all fees, spreads and short-borrow costs (`costs.py`, `cash.py`, `spreads.py`). That reinforces #1001 (stating and enforcing execution timing in `harness.py` and `docs/soundness.md`) and shows that forward paper trades must charge full backtest costs.

**For the maintainer.** None. Existing RQ5 rules (`papers/paper-trading-length/`), `livetradebench.md`, #800 and #1001 already cover every lesson from this paper without changing `PROTOCOL_VERSION`.
