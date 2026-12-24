# From Knowing to Doing: A Memory-Controlled Benchmark for LLM Trading Agents on Stock Markets (KTD-Fin)

**Citation.** Taojie Zhu, Wentao Zhao, Rui Sun, Beidi Luan, Jiacheng Lu, Sinuo Wang, Jing Li, Daxin Jiang, Yonghong He and Zuo Bai. Nine authors work at Stepfun, with academic affiliations at Tsinghua University (Zhu, Zhao, He), Shanghai Jiao Tong University (Lu), Adelaide University (Wang) and FinStep (Bai). "From Knowing to Doing: A Memory-Controlled Benchmark for LLM Trading Agents on Stock Markets." Preprint, [arXiv 2605.28359](https://arxiv.org/abs/2605.28359), v1, 27 May 2026, cs.AI and q-fin.TR. No venue. The authors promise public code, scripts, masking protocols and data, yet give no link. The paper states no funding or conflict of interest, though Stepfun built the anchor model Step-3.5-Flash.

**Status.** **Planned.** #731 adds factor-versus-selection attribution to the tearsheet, and this paper shows raw LLM returns reverse rank after factor attribution. Its de-anonymisation probe also supports O10 and RQ5 (#32) on why masking alone can't replace post-release testing.

**Read.** Read on 2026-12-01 from the arXiv v1 HTML (70 KB). A research subagent read the abstract, Sections 1 to 6, Limitations, References and Appendices A to K verbatim. I didn't see the three figures, only their captions and the tables behind them.

## Summary

**Claim.** Backtests of LLM trading agents conflate pretraining memory with skill, and raw return conflates market and style exposure with stock selection. Under ticker and date masking on the CSI300, half of ten frontier LLMs beat buy-and-hold, yet nine of ten show negative selection alpha.

**Method.**

- **Market and rules.** Chinese A-share CSI300 constituents, long-only, starting cash CNY 1,000,000, daily steps on a Qlib simulator. Orders execute at next-day open under T+1 settlement and buffered board price limits (±9.5% main board, ±19.5% ChiNext/STAR, ±29.5% BSE).
- **Inputs and costs.** Price-only OHLCV and technical features cut off at T − 1 close, with no news, filings or fundamentals. Costs are 5 bps on buys, 15 bps on sells and CNY 5 minimum per order, with no market-impact or liquidity model.
- **Agents and modes.** Ten frontier LLMs (one per provider, temperature 0.0, three seeds on the long window) run in three modes: `memory-only`, `fixed-candidate`, and `open-research`. `open-research` uses a ReAct loop with six read-only tools and forced JSON order submission.
- **Masking and probe.** Four mask levels hide neither (`bright`), tickers (`stock-blind`, `asset_NNNN`), dates (`date-blind`, `day_+N`), or both (`blinded`). Board labels stay visible for limit-rule compliance. All ten LLMs attack 200 stratified `blinded` probes to test de-anonymisation.
- **Windows and baselines.** One long window of 548 trading days (2024-01-01 to 2026-04-10) and ten ~43-day regime windows (W1–W10, only W10 strictly post-cutoff for Step-3.5-Flash). Baselines are CSI300 buy-and-hold and 18 supervised Qlib models on nine VIF-screened factors ("Alpha9"), trading top-20 with a 0.06 rebalance threshold.
- **Attribution.** Daily cross-sectional WLS regressions over the nine Alpha9 factors split each portfolio's return into `Common` (unit market intercept), `Style`, and `Selection α`.

**Findings, as the source reports them.**

| Setting | Metric | Value |
| --- | --- | --- |
| Long window (548 days, `blinded`, 3-seed median), 10 LLMs | total return, range | −24.23% (`kimi-k2.6`) to +85.29% (`qwen3.6-plus`) |
| Same setting | LLMs beating CSI300 (+36.92%) | 5 of 10 (`qwen3.6-plus`, `gpt-5.5`, `doubao-seed-2.0`, `claude-opus-4-7`, `minimax-m2.7`) |
| Same setting, 10 LLMs | Sharpe ratio, range | −0.34 (`kimi-k2.6`) to 1.15 (`doubao-seed-2.0`) |
| Same setting, 10 LLMs | max drawdown and annualised turnover | −15.62% to −49.67%, and 14.18× to 101.23× |
| Same setting, 18 Qlib ML baselines | models beating CSI300, Sharpe and drawdown | 14 of 18, Sharpe 0.64 to 2.02 (SFM), drawdown −7.41% to −21.75% |
| Barra attribution (Table 5, seed-averaged), 10 LLMs | Common and Style contributions | +29.5% to +42.5%, and +11.8% to +29.2% |
| Same setting, 10 LLMs | Selection α | +0.2% (`claude-opus-4-7`) to −77.8% (`kimi-k2.6`), 9 of 10 negative |
| Rank reversal (Table 4 vs Table 5) | `gpt-5.5` and `claude-opus-4-7` | `gpt-5.5`: #2 return (+61.26%), #6 α (−14.9%). `claude-opus-4-7`: #4 return (+58.80%), #1 α (+0.2%) |
| Cohort factor tilts (Table 8, 2024–2026) | `MOM_ID` and `RV_60`, LLM vs ML | `MOM_ID` +1.06σ vs −0.12σ, `RV_60` +0.23σ vs −0.66σ |
| Anchor depth scan (`Step-3.5-Flash`, 5 seeds, Table 3) | `open-research` median return, `bright` vs `blinded` | −2.11% vs −1.83% |
| Mask check on 3 LLMs (10 windows × 3 seeds, Table 11) | median return, `bright` vs `blinded` | `gpt-5.5` −0.15% vs −1.43%, `claude-opus-4-7` −0.40% vs −1.44% |
| De-anonymisation probe (200 `blinded` cases, Table 12) | ticker top-1 and joint (top-5 and ±7d) | ≤ 3.0% and ≤ 1.5% (random 0.3% and 0.0%) |
| Same probe, individual recovery | date ±7d and ticker top-5, peak vs random | `glm-5.1` 16.0% and `gemini-3.1-pro` 14.7% vs 1.9%. `claude-opus-4-7` 10.2% vs 1.4% |

## Where the claims go beyond the evidence

**No code or data link.** The abstract and introduction promise a public release of code, scripts, masking protocols and data, yet no repository URL appears in the paper.

**No uncertainty or significance tests.** Section 4.1 promises interquartile ranges and Wilcoxon signed-rank tests, and Appendix K promises Wilson 95% intervals. None of the tables report intervals, standard errors, t-statistics or p-values. Over 548 days, annualised Sharpe ratios carry wide errors, so model rankings sit inside noise.

**Unreconciled returns across Tables 4 and 5.** Table 4 gives median geometric after-cost NAV returns, while Table 5 gives seed-averaged arithmetic Barra sums on close-to-close returns. The two tables diverge sharply in both directions: `gpt-5.5` shows +61.26% in Table 4 and +36.9% in Table 5, while `deepseek-v4-pro` shows +1.39% against +18.6%. The authors never reconcile the gap, and never run Barra attribution on the 18 Qlib baselines.

**Masking still leaks partial identity and dates.** The text highlights low top-1 ticker recovery (≤ 3.0%) and joint recovery (≤ 1.5%). Yet Table 12 shows `glm-5.1` recovering dates within ±7 days on 16.0% of probes (45.7% within ±90 days) against 1.9% (24.7%) random. `claude-opus-4-7` reaches 10.2% on top-5 ticker recovery against 1.4% random. Leaving board labels unmasked narrows the search space further.

**Missing null trading baselines and incomplete grid.** The benchmark includes no random-stock or equal-weight CSI300 portfolio baseline. Full four-mask results exist only for the anchor model, and Table 3 omits numeric rows for `stock-blind` and `date-blind`. Six of the ten short windows overlap in dates, and the authors don't state how they handle CSI300 historical survivorship.

**Internal inconsistencies.**

- Section 1 states Qlib baselines train on 2015–2022, while Section 4.1 and Table 4 state 2008–2022.
- Section 4.1 puts long-window wall-clock time at 6–12 hours per LLM, while Limitations states 24–72 hours.
- Section 3.4 states up to three schema retries, while Table 10 lists 2.
- Table 10 sets `max single weight = 1.00`, yet Appendix A anchor rationales cite a "10% single-name cap".
- Section 5.3 counts three agreed factors and five mirrored factors, omitting the ninth (`REV_ON`).

**Credit.** The authors state the single-market and price-only limits clearly. They test ten frontier models under one tool harness and run an attacker probe instead of assuming anonymisation works.

## Use in this repo

**Factor attribution changes who wins.** Five of ten LLMs beat CSI300 buy-and-hold on total return, yet nine of ten had negative Barra selection alpha. `gpt-5.5` dropped from #2 in return to #6 in selection alpha. `open_familyoffice/evaluation/verdict.py` strips single-factor market beta via `verdict.alphas`, but doesn't strip style tilts such as momentum or volatility. This strengthens #731 (factor-versus-idiosyncratic attribution in the tearsheet), which should report style exposures beside alpha and its error.

**Masking doesn't replace post-release testing.** Under full ticker and date masking, frontier models still recovered dates within a week up to eight times the random rate. Top-5 ticker recovery reached seven times random. That supports `docs/soundness.md` O10 and `verdict.py`'s `uses_model` warning. Anonymising past data lowers narrative fabrication, as in `gpt-sentiment-lookahead.md`, yet clean evidence still needs a forward paper trade after release (`papers/paper-trading-length/`, #32).

**LLM agents over-trade and chase volatility.** Even with zero news, masked LLMs loaded onto intraday momentum (+1.06σ) and volatility (+0.23σ), with annual turnover up to 101× and drawdowns to −49.7%. Any LLM-driven strategy tested in this repo (such as #800) needs the harness's full cost model, turnover checks and passive baselines (`M7`, `livetradebench.md`, `llm-strategy-honest-evaluation.md`).

**For the maintainer.** None. The paper supports existing O10 rules and open issue #731 without changing `PROTOCOL_VERSION`.
