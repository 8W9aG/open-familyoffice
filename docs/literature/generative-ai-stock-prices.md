# When Does Generative AI Move Stock Prices?

**Citation.** Weichen Zhang (Singapore Management University). "When Does Generative AI Move Stock Prices?" Working paper, manuscript dated November 2026, posted on SSRN (abstract 7811199) on 22 December 2026, [papers.ssrn.com/sol3/papers.cfm?abstract_id=7811199](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7811199). Preprint, no venue given. No code or data link. The study uses licensed datasets (I/B/E/S, Compustat Quarterly, CRSP, NYSE TAQ, S&P Capital IQ, Refinitiv 13F). It pairs them with public SEC EDGAR filings, Form ADV brochures, Kenneth French factors, and published AI model benchmarks. Note the one-month date mismatch between the manuscript title page (November 2026) and the Crossref index date (22 December 2026).

**Status.** **Not applicable.** Zhang finds no baseline complex-filing drift and no reasoning-era change in large caps above $2 billion or in consensus earnings surprises. The small- and mid-cap complex-filing drift that existed before September 2024 vanished after reasoning models arrived. The paper therefore adds no strategy or protocol change here, though it provides negative prior evidence for `#3380` and a monitoring note for `accruals-sp100`.

**Read.** Read on 2026-12-27 from the full 42-page PDF supplied by the maintainer (SSRN returned HTTP 403 to automated fetches). I read the title page, Sections 1 to 7, the references, Tables 1 to 8, and Appendix Tables A1 to A6 verbatim. I inspected Figures 1 to 4 as rendered pages and took all numbers from the verbatim text and tables.

## Summary

**Claim.** Lower text-reading costs from early generative AI do not move stock prices around earnings announcements. Multi-step reasoning models extract more precise signals from complex financial statements and shift information from 20-day post-earnings drift into announcement-day returns. That faster adjustment concentrates in small- and mid-cap stocks and in stocks held by funds that use generative AI.

**Method.**

- **Sample.** 159,365 pre-open and after-close quarterly earnings announcements across 5,913 US common stocks (NYSE, Nasdaq, NYSE American) from January 2014 to August 2026. Regular-hours announcements drop out. Same-day Form 10-Q or 10-K filings occur in 56.7% of events, and pre-close filings (by 16:00 ET) in 42.6%.
- **AI capability frontiers.** Sixteen commercial models from OpenAI, Anthropic, Google DeepMind, and DeepSeek define three daily `[0, 1]` frontiers. Releases span 30 November 2022 to 31 August 2026, with all frontiers set to zero before ChatGPT. `LanguageFrontier` scales MMLU accuracy. `ContextFrontier` measures the share of pre-ChatGPT filings that fit inside the best model's context window. `ReasonFrontier` averages raw AIME and scaled GPQA-Diamond accuracy. It stayed at or below 0.351 through mid-2024, jumped to 0.664 with OpenAI o1-preview on 12 September 2024, and reached 0.980 in February 2026.
- **Complexity and cash-flow backing.** `FilingComp` multiplies the same-day 10-Q/K indicator by a `[0, 1]` accounting rank. That rank averages four gaps: non-GAAP minus GAAP diluted EPS, special items, operating accruals versus cash flows, and earnings versus revenue surprises. `CashFlowBacking` is single-quarter operating cash flow minus income before extraordinary items, divided by lagged assets, ranked and standardized.
- **Identification.** Triple-difference regressions with firm and date fixed effects interact announcement-day returns (`EAR`), `FilingComp`, and `ReasonFrontier`. Standard errors cluster two ways by firm and calendar quarter, and controls add rival frontiers, model-release dummies, and four text or attention frictions. Intraday tests use 5-minute NYSE TAQ returns (July 2019 to December 2025) around EDGAR acceptance timestamps. Institutional tests fix 2022Q3 Form 13F holdings of 12 Form ADV GenAI-adopting managers before ChatGPT against two placebo groups.
- **Model experiment and portfolios.** Qwen3-32B runs with reasoning off and on across 300 post-cutoff fiscal Q2 and Q3 filings (5 May 2025 to 13 August 2026). Each filing packet anonymizes firm names and rescales dollar amounts. Out-of-sample long-short (`Q5 - Q1`) 20-day portfolios use prior-year breakpoints across 1,037 active trading days (at least 20 stocks per leg, 35.4% of market days). Net returns deduct round-trip costs of 12, 26, and 52 bps by market-cap tier.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Table 2 Col. (1), 20-day drift (`N = 155,422`) | `EAR x FilingComp` baseline / `x ReasonFrontier` | `+0.0383` (`t = 2.32`) / `-0.1248` (`t = -4.76`) |
| Table 2 Col. (2), + industry & frontier slopes | `EAR x FilingComp x ReasonFrontier` | `-0.1291` (`t = -4.53`) |
| Table 2 Cols. (3)–(4), 5-day / 40-day drift | `EAR x FilingComp x ReasonFrontier` | `-0.0766` (`t = -4.55`) / `-0.1420` (`t = -3.16`) |
| Table A3 Panel B Col. (6), days `[+21, +40]` | Post-drift reversal check | `-0.0232` (`t = -0.91`) |
| Figure 2 Panel A, top complexity tercile `Q5 - Q1` | 20-day spread: pre-LLM / early LLM / reasoning | `3.14%` / `4.22%` / `0.63%` |
| Figure 2 Panel B, high-complexity 20-day slope | Baseline vs `ReasonFrontier = 1` | `0.0688` (`t = 4.98`) to `-0.0195` (`t = -1.57`) |
| Table 3 Panel A, pre-close 10-Q/K (`N = 58,023`) | Cash-flow backing Day 0 / 20-day drift interaction | `+0.6473%` (`t = 3.90`) / `-0.6621%` (`t = -2.71`) |
| Table 3 Panel A, 21-day total / no pre-close 10-Q/K | Cash-flow backing interaction | `-0.0148%` (`t = -0.06`) / `+0.0934%` (`t = 0.65`) |
| Table 3 Panel B, TAQ pre-open (`N = 28,961`) | Close-to-09:35 open / regular hours interaction | `+0.7094%` (`t = 5.45`) / `-0.0378%` (`t = -0.36`) |
| Table 3 Panel B, TAQ intraday arrival (`N = 4,908`) | Pre-filing / `[+0, +60m]` / `[+0, Close]` | `+0.1130%` (`t = 0.24`) / `+0.1817%` (`t = 2.09`) / `+0.2736%` (`t = 2.46`) |
| Table 4 Panel B, ChatGPT + OpenAI o1 dummies | Post-ChatGPT / incremental post-o1 | `-0.0264` (`t = -0.76`) / `-0.0811` (`t = -2.83`) |
| Table 5, Qwen3-32B on 300 post-cutoff filings | Cash-flow backing accuracy (off vs on) | `24.0%` to `87.0%` (`z = 21.41`) |
| Table 5, single-table items (revenue, net income) | Accuracy with reasoning off | `94.3%` and `94.3%` |
| Table 6 Panel A, complexity components | Non-GAAP gap / Special items interaction | `-0.1037` (`t = -4.10`) / `-0.0936` (`t = -2.92`) |
| Table 7 Panel A, GenAI-adopting 13F ownership | 20-day drift / next-quarter SUE interaction | `-0.0320` (`t = -2.33`) / `+0.0007` (`t = 4.04`) |
| Table 7 Panel B, market-cap tiers | `< $500M` / `$0.5–2B` / `> $2B` interaction | `-0.2301` (`-3.46`) / `-0.2205` (`-3.10`) / `+0.0562` (`1.00`) |
| Table 7 Panel B, analyst coverage tiers | `< 3` / `3–10` / `> 10` analysts interaction | `-0.1701` (`-2.03`) / `-0.1225` (`-3.21`) / `-0.0421` (`-0.67`) |
| Table A3 Panel B Col. (1), consensus SUE | `SUE Rank x ReasonFrontier` | `-0.0647` (`t = -0.13`) |
| Table 8, equal-weighted high-complexity `Q5 - Q1` | Net 6-factor alpha: pre-Sep 2024 vs reasoning era | `32.55%` (`t = 3.87`) vs `-3.43%` (`t = -0.21`), drop `-35.98 pp` (`t = -1.98`) |
| Table A6 Panel A, capped value-weighted `Q5 - Q1` | High-complexity pre vs reasoning era (gross) | `15.72%` (`t = 1.37`) vs `-1.02%` (`t = -0.05`) |

## Where the claims go beyond the evidence

**Short reasoning-era window.** The reasoning era covers less than two years (12 September 2024 to 31 August 2026). That gives only 206 active portfolio trading days across roughly eight earnings seasons. Macro shocks, rate cycles, or small-cap factor swings in 2024–2026 can still shift a short subperiod even with date fixed effects and six-factor controls.

**Aggregate time-series shock.** `ReasonFrontier` is a single monotone step function shared by all firms, and only 12 advisory firms qualify as GenAI adopters from Form ADV text. Although fixed 2022Q3 holdings and two placebo groups help, those 12 firms (including Two Sigma, D. E. Shaw, and Millennium) may differ in unobserved trading speed or technology investments unrelated to reasoning LLMs.

**Annualized alpha over invested days.** Table 8 annualizes daily returns by 252 over the 1,037 active trading days (35.4% of calendar trading days). Holding cash on inactive days cuts calendar-year abnormal returns to about `0.354 x alpha` (roughly 11.5% net pre-2024, not 32.6%). The author states this scaling in Section 6.3, but the headline table numbers look nearly three times larger than calendar-year returns.

**Equal-weighted small-cap concentration and trading costs.** Significant pre-2024 alpha and its post-2024 collapse appear only in equal-weighted portfolios tilted toward stocks under $2 billion. Capped value-weighted portfolios show no significant pre-reasoning high-minus-low spread (`-0.07%`, `t = -0.01`) and no significant decline (`-26.23%`, `t = -1.01`). Fixed Novy-Marx and Velikov (2016) round-trip costs (52 bps below $500 million) also omit short-borrow fees and capacity limits in illiquid small caps.

**Single model family in the filing experiment.** Section 5.2 tests only Qwen2.5, DeepSeek-R1-Distill-Qwen, and Qwen3 at 32B parameters without tool use. Commercial funds using proprietary models or hybrid Python-plus-LLM pipelines may show different error profiles than an unassisted 32B open-weight model.

**Credit.** Zhang uses post-cutoff filings in the model experiment and checks wild cluster bootstrap and Driscoll-Kraay standard errors. He tests pre-2023 fixed complexity, verifies intraday timing with TAQ around EDGAR timestamps, and reports value-weighted nulls and the `0.354` active-day scaling openly.

## Use in this repo

**Large-cap PEAD (`pead-sp100-sue`) is outside Zhang's mechanism.** `pead-sp100-sue` holds S&P 100 mega-caps ranked on GAAP seasonal-random-walk SUE (`registry/strategies/pead-sp100-sue.yaml`). In Zhang's Table 7 Panel B, large caps above $2 billion show neither baseline complex-filing drift (`-0.0081`, `t = -0.37`) nor a reasoning-era decline (`+0.0562`, `t = 1.00`). Stocks with more than 10 analysts show the same null (`-0.0421`, `t = -0.67`). Consensus SUE also shows no reasoning-era change (`-0.0647`, `t = -0.13`, Table A3 Panel B) and earned `-23.0%` cumulative six-factor abnormal returns through September 2024. That aligns with our own `pead-sp100-sue` backtest (`backtests/pead-sp100-sue.json`, verdict `candidate`, net Sharpe +0.67 vs buy-and-hold +0.97 from 2011 to 2026), which already trailed buy-and-hold before September 2024.

**Why not to expand PEAD into small- and mid-cap complex filings.** `registry/strategies/pead-sp100-sue.md` lists a small- or mid-cap universe under *What it did without*. Zhang's Table 8 shows that net six-factor alpha in high-complexity small and mid caps dropped sharply after 12 September 2024. It fell from `32.55%` (`t = 3.87`) before reasoning models to `-3.43%` (`t = -0.21`) afterward. Building a small-cap complex-filing PEAD strategy now would target a drift that reasoning models already compressed.

**Prior evidence for `#3380` (analyst-consensus PEAD).** Issue `#3380` plans a PEAD test on `alpha-vantage-earnings` consensus surprises over the S&P 100 universe. I commented on `#3380` with Zhang's consensus-SUE and large-cap nulls. Consensus SUE earned `-23.0%` cumulative six-factor return through September 2024 and `-18.9%` through August 2026, setting a sceptical prior for large-cap consensus SUE.

**Monitoring note for `accruals-sp100`.** Zhang's Section 4.2 tests quarterly cash-flow backing (`OCF - IB` scaled by lagged assets, the negative of Sloan 1996 accruals). Twenty-day post-announcement drift fell from `0.6308%` to `-0.0313%` as announcement-day sensitivity doubled. Our `accruals-sp100` strategy (`backtests/accruals-sp100.json`, verdict `candidate`) holds S&P 100 mega-caps, where Zhang's size split finds no complexity-drift break. Even so, its excess return over buy-and-hold fell from `+4.93%` a year before 12 September 2024 (`t = 1.54`, 3,760 days) to `-0.15%` a year after (`t = -0.01`, 567 days). We should watch `accruals-sp100` in forward paper trading rather than changing its rule on a short window.

**Splitting our backtests at 2024-09-12 lacks statistical power.** Between 12 September 2024 and 15 December 2026, `backtests/pead-sp100-sue.json` and `backtests/accruals-sp100.json` contain only 567 trading days (2.25 years). Over 2.25 years, the standard error of an annualized Sharpe ratio is roughly `0.68` to `0.81`. For `pead-sp100-sue`, the pre-versus-post Sharpe difference has a standard error near `0.75` (raw Sharpe `0.79` pre vs `0.33` post). Its excess return shifted from `-2.93%` to `-14.19%` a year, with a post information-ratio standard error of `0.80`. Detecting a real break at 80% power would require a true Sharpe drop above `2.0`. The harness therefore cannot reliably gate strategies on a post-September-2024 split.

**Question for the maintainer.** Should the evaluation harness add a non-gating structural-break warning for post-2024 decay on filing-based strategies? Or should it leave regime decay to paper trading and the existing post-publication checks (`post-publication-decay.md`, `strategy-decay.md`)?
