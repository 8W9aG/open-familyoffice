# Real Time versus Replay: Measuring Lookahead Bias in AI Predictions

**Citation.** Zefeng Chen and Darcy Pu (Guanghua School of Management, Peking University). `Real time versus replay: Measuring lookahead bias in AI predictions`. Working paper, 18 November 2026. [SSRN 7728739](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7728739). Preprint, no venue given. The digest (#718) gave no authors, and these come from the paper's title page. The real-time forecasts come from the authors' companion paper (Chen and Pu, 2026, "Can agentic AI predict stock returns in real time?"), reviewed in [`agentic-ai-real-time.md`](agentic-ai-real-time.md). The paper gives no funding disclosure and releases no data or code.

**Status.** **Used.** `docs/soundness.md` O10 already counts, for a strategy that calls a language model, only the evidence after the model's release date. This paper measures what that rule guards against. It doesn't change the rule.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 53 pages, with a text layer. I read the abstract, the introduction, Section 2 and the conclusion in full. I skimmed Sections 3 to 5 and the appendices for the tables the text cites. I didn't see the figures.

## Summary

**Claim.** Asking a language model to forecast past stock returns, from dates inside its training data, overstates its skill. The model uses facts it learned after those dates.

**Method.**

- **Real time.** Since April 2025, the authors recorded a model's daily ratings and price targets for each Russell 1000 stock, before anyone knew the outcomes. Grok supplied them to 18 December 2025, and Gemini after that.
- **Replay.** Later, GPT-5.6 Sol, whose stated training cutoff is 16 February 2026, answered the same questions for the same stocks and dates. It got only the company and the date, with no prices or news and with search turned off. The prompt invited it to use "the full breadth of information retained in your training data".
- **The comparison.** Top-20 portfolios by quarterly score, over 142 common open-to-open intervals from 22 August 2025 to 17 March 2026, scored by Carhart four-factor alpha. Also quintile long-short portfolios.
- **Attribution.** A difference-in-differences around the stated training cutoff. Also a decomposition that takes the gap just after the cutoff as the newer model's real ability.
- **Direct evidence.** The written reports, checked for takeovers that the firms had not yet announced on the forecast date.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Annualised Carhart alpha | Top-20, replay against real time, 142 intervals | 75.11% against 18.89% |
| Sharpe ratio, annualised | The same (Table A.7) | 3.52 against 1.16 |
| Cumulative gross return | The same, against the Russell 1000 | 56.2% and 15.6%, against 5.0% |
| Extra six-factor alpha of the replay | Quintile long-short, 2025 Grok dates | 56.66 points (95% interval 31.76 to 81.56) |
| Share of the gap from hindsight | Luna–Gemini decomposition, two screens | 83.2% or 47.2%. The rest, 16.8% or 52.8%, is model ability |
| Takeovers named before announcement | 15 deals | 857 reports name a later deal, and at least 163 use it to justify a score |
| Rank-correlation advantage of the replay | Gemini benchmark, 20 dates before and 20 after the stated cutoff | 0.061 before, −0.011 after |
| Adding the actual previous close to the replay prompt | 400 stock-dates, quarterly Spearman correlation | 0.289 to 0.174 at high effort, about 40% lower |

The digest's three claims hold in the paper's text. The alphas are 75.1% against 18.9%, and 47% to 83% of the gap is lookahead. A model that forecasts dates inside its training data overstates its skill.

## Where the claims go beyond the evidence

**Seven months of returns.** The main comparison covers 142 intervals from August 2025 to March 2026. A Sharpe ratio of 1.16 over that span has a wide interval. The paper's 95% interval for the long-short premium runs from 31.76 to 81.56 points.

**The attribution depends on the screen.** The hindsight share is 83% under one screen of the scores and 47% under another. The range is the paper's honest answer, but it is wide. The authors say that "the archive cannot recover the later model's unobserved real-time ability".

**Different models on each side.** Real time is Grok or Gemini, and replay is Sol. So the premium mixes hindsight with a better model, which is why the paper needs the decomposition.

**Stated cutoffs.** The analysis uses each model's stated training cutoff. Suppose a model learned from data after its stated cutoff. Then the post-cutoff benchmark is itself contaminated, and the paper understates hindsight.

**Credit.** The paper keeps the forecasts actually issued, which no replay can recreate, and it traces hindsight to particular decisions through the written reports. It reports where the premium is small, after the cutoff and at short horizons, and adjusts for multiple tests.

## Use in this repo

**The rule for language-model strategies.** `docs/soundness.md` O10 counts only the evidence after the model's release date. Its list of decisions lets such a strategy be backtested. The verdict then warns of a large amount of leakage, and asks for a longer paper test. This paper measures that leakage: a backtest from dates inside the training data roughly quadrupled the alpha, from 18.9% to 75.1%. It supports the existing rule, and suggests the warning should say how large the bias can be. The verdict's `uses_model` flag (`verdict.py`) is where that warning lives.

**Release date or training cutoff.** O10 uses the release date, which is later than the training cutoff. That is the safer choice. The paper finds the replay's advantage vanishes after the stated cutoff, but a stated cutoff may be earlier than the real one. The release date leaves a margin.

**Real time is a paper trade.** The paper's real-time record is exactly what the harness's paper trade produces: forecasts kept as the strategy made them. The paper-trading paper (`papers/paper-trading-length/`, #32) sets how long such a test needs. For a language-model strategy, the paper trade is the only clean evidence, so its length matters more.

**Against the other reviews.** `llm-lookahead-test.md` reviews Gao, Jiang and Yan's test for lookahead in a model's forecasts, which this paper cites. `gpt-sentiment-lookahead.md` reviews Glasserman and Lin, who anonymise firms to expose the same bias. This paper adds a measure of its cost in portfolio returns, against a real-time record.

**For the maintainer.** None. The paper supports the existing rule. Whether the verdict's warning should quote a size, such as "replays overstated alpha several times over", is a wording choice within that rule.
