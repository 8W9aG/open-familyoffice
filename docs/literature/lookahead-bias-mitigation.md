# Lookahead Bias in Large Language Models: Measurement and Mitigation

**Citation.** Joseph Engelberg, William Mullins and Luka Vulicevic are at UC San Diego. Songrun He is at The Chinese University of Hong Kong. Linying Lv and Asaf Manela are at Washington University in St. Louis, and Jimmy Wu at the University of Iowa. "Lookahead Bias in Large Language Models: Measurement and Mitigation". [arXiv:2612.05165](https://arxiv.org/abs/2612.05165) v1, 3 December 2026, q-fin.GN with cs.CL and econ.EM. Preprint, no venue given. The models are on Hugging Face at [manelalab](https://huggingface.co/manelalab), and the neutering code is at [LukaVuli/Entity_Neutering](https://github.com/LukaVuli/Entity_Neutering). I didn't read either. The paper states no funding. The authors thank Claude Opus 4.6 for review, copy-editing and proofreading. After the first submission, Manela and Wu began to consult for a firm that develops chronologically consistent language models. Two mismatches: the HTML byline says October 2026, against 3 December 2026 on arXiv. The abstract page says "Joseph Engelberg and 5 other authors" but lists seven.

**Status.** **Used.** `docs/soundness.md` O10 counts, for a strategy that calls a language model, only the evidence after the model's release. `verdict.py` adds its `LEAKAGE` note to such a strategy. This survey supports that rule, and its two tools are possible additions that the maintainer must decide on.

**Read.** Read on 2026-12-04 through a `web-fetch` subagent, from the arXiv abstract page and the HTML of v1, in two fetches by offset. It read Sections 1 to 7, the references and Appendix A in the source's own text. It didn't see the figure images, only their captions. It didn't read the cited papers that hold the details, Engelberg et al. (2026, SSRN 5182756) and He et al. (2025, 2026), or the code. So this page doesn't know the neutering prompts or which model does the masking. A model read the source for me.

## Summary

**Claim.** A language model can make a backtest of a text strategy look better, because it may know what came after the text. Two tools reduce this bias. Entity neutering changes the text, and chronologically consistent models change the model. Each has a cost, and the paper says when to use each.

**Method.**

- **Entity neutering** (after Engelberg et al., 2026). A language model masks the terms that identify the firm or the date, and paraphrases the text to remove memorised passages. The model decides what to mask, from no fixed list. A new instance of the model then tries to name the firm. If it can, the loop masks and paraphrases again. The loop stops when the firm can't be named.
- **Chronologically consistent models** (after He et al., 2025 and 2026). ChronoBERT, about 149 million parameters, and ChronoGPT, about 1.5 billion. The first vintage trains on about 7 billion tokens published before 2000. Each later vintage adds one year of text with verified dates, up to 2024. ChronoGPT-Instruct is tuned on more than 425,000 prompt-response pairs, filtered to knowledge from before 2000. A footnote says that a revised version has 8 billion parameters.
- **The application.** A language model embeds news text, and a fixed regression maps the embedding to an expected return (Chen, Kelly and Xiu, 2026). Only the embedding model changes. The neutering test uses more than 500,000 Dow Jones articles, 2000 to 2022, and next-day returns. The model comparison runs from January 2008 to July 2023, with a test from January to July 2024. The paper doesn't give the number of articles or firms for this part.
- **Memorised levels.** Gemma 3 and Gemma 4 models forecast the S&P 500's next close, 2000 to 2024. They are set against the historical mean, a random walk, AR(2), MA(2) and ARMA(2,2).
- **Measurement.** Compare the signal from raw text with the signal from neutered text. Or compare a chronologically consistent model with a model that isn't. Compare first the signals, by correlation and disagreement, then the predictions, by coefficients, R² and Sharpe ratios.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Neutering, after the first masking step | GPT-5 nano names the firm | 11.3% |
| Neutering, after at most nine steps | GPT-5 nano names the firm | 0.11% |
| Neutering, final text | GPT-5 nano dates it within two weeks | 0.03% |
| Neutering, news, small to large firms | rate at which the firm is named | 0.02% to 0.24% |
| Neutering, 10-K MD&A, small to large firms | rate at which the firm is named | 0.03% to 0.85% |
| 390,060 articles, 2008–2023, ChronoBERT1999 | raw and neutered sentiment agree | 95.81% (κ = 0.916) |
| Same articles, GPT-5 nano | raw and neutered sentiment agree | 96.72% (κ = 0.933) |
| Next-day returns, Engelberg et al. | upper bound of the gain from lookahead | 12% to 36% |
| Strongly negative news, VIX low and high | that upper bound | 27% and 56% |
| Instruction-tuned model | share of predictability that stays without lookahead | at least 54% to 62% |
| Long-short news sentiment, 2008–2023 | Sharpe ratio, gross, any model | about 4.8 to 4.9 |
| ChronoGPT2023, before and after its cut-off | Sharpe ratio, gross | 5.09 and 4.55 |
| Llama-3.1-8B, before and after its cut-off | Sharpe ratio, gross | 5.12 and 6.19 |
| After the cut-off, 146 trading days | Ledoit–Wolf test of equal Sharpe ratios | p = 0.22 |
| Before the cut-off, 4,026 trading days | the same test | p = 0.84 |
| S&P 500 next close, Gemma 4 31B | MAPE and directional accuracy | 2.56 and 58.14% |
| S&P 500 next close, historical mean | MAPE and directional accuracy | 0.81 and 53.52% |

**The guidance.** Entity neutering "retains frontier capability at the cost of having to correctly specify the channels of lookahead bias". Chronologically consistent models "guarantee temporal consistency at the cost of model capability". Neutering is for work that needs a frontier model and can name each channel of the bias. ChronoBERT and ChronoGPT are for work where "temporal consistency is essential but frontier-model capability is not". If either comparison shows large gaps, add channels, or use a larger chronologically consistent model.

## Where the claims go beyond the evidence

**The bounds are only as good as the list of channels.** The 12% to 36% is an upper bound only "under the assumption that the econometrician has specified all the lookahead channels". Neutering hides the firm and the date, not the event. A model can recall a merger of a known size without the firm's name. `gpt-sentiment-lookahead.md` makes the same point about Glasserman and Lin's masks.

**The check uses the same family of model.** The loop stops when a model can't name the firm. A model that can't name the firm can still know the outcome, and the paper doesn't test recall of the outcome on neutered text. The date-only recall query of `llm-lookahead-test.md` would test that.

**A large gap has two causes.** The authors say so. A gap between the two kinds of model "may reflect lookahead bias or simply the greater capability" of the frontier model. So the comparison measures the bias only together with the gap in capability.

**No intervals on the headline bounds.** The 12% to 36%, the 27% and 56%, and the 54% to 62% come with no standard errors. The paper reports two p-values and two kappas, and no seeds or corrections.

**The post-cutoff test is short.** 146 trading days can't separate 4.55 from 6.19 (p = 0.22). The authors say the gap "is estimated imprecisely".

**Sharpe ratios near 5 are gross.** The authors say so in a footnote. A daily long-short on news turns over much of the book each day, so costs would cut these numbers a lot.

**Most detail is in other papers.** The neutering prompts, the masking model and the vintage table are in the cited papers, not this one. The survey is by the tools' own authors, and two of them now consult for a firm that builds such models. They disclose this.

**Credit.** The authors state that their patterns are "not guarantees", that the bounds need every channel named, and that the post-cutoff test is imprecise. They release the models and the code. They test the memorised S&P 500 levels against simple nulls, and the 58% directional accuracy of the larger models shows the bias plainly.

## Use in this repo

**What the repo already does.** O10 counts only the evidence after a model's release, and `verdict.py`'s `LEAKAGE` note marks every strategy that calls a language model. The paper agrees: "In live deployment, lookahead bias cannot inflate performance". Paper trading here is that live test. `real-time-versus-replay.md` measured 75.1% alpha in a replay against 18.9% in real time. This paper's bounds, up to 56% in high-VIX periods, point the same way.

**Entity neutering and the masked-input form (point 1).** The form in `.claude/skills/literature-review/project.md` lets a dated-text strategy test "with masked inputs". Neutering is a stronger mask than Glasserman and Lin's fixed list, because a model chooses what to hide and checks the result. But it still hides names and dates, not events. So it doesn't make a backtest inside the training window out of sample. It can measure the bias, as a raw against neutered comparison, and the repo could report that gap. That needs a model call per document and per loop step, up to nine.

**Chronologically consistent models (point 2).** ChronoBERT and ChronoGPT are public, with one vintage a year from 1999 to 2024, at 149 million and 1.5 billion parameters. A vintage whose cut-off ends before a test window starts can't know that window. A strategy that uses such a model has a test window that can start at the vintage's cut-off, not at a frontier model's release. That could give years of clean backtest, not months. NoLBERT (#1043) and StoriesLM do the same with fixed windows. #1043 reviews NoLBERT. #1973 adds the comparison with an admissible model as a check for the first language-model strategy here.

**The guidance as a rule (point 3).** The verdict's note could cite the paper's rule. A model whose cut-off is before the text's date is "chronologically consistent and limits lookahead bias". That is the release gate that #1970 proposes, stated for the model's cut-off. In my reading, a model trained only on dated text has a stronger cut-off than a frontier model's stated one. `llm-forecaster-pitfalls.md` warns that the stated cut-off can be wrong, because later tuning adds later facts. ChronoGPT-Instruct filters its tuning data for that reason.

**How large the bias was (point 4).** In next-day returns from news, at most 12% to 36% of the gain, and 27% to 56% by VIX. At least 54% to 62% of the predictability stayed with the instruction-tuned model. The memorised S&P 500 levels gave 58% directional accuracy against 53.5% for the historical mean. So the bias is real, but news sentiment kept much of its power without it, before costs.

**A question for the maintainer.** May a strategy that uses a chronologically consistent model count backtest evidence from after its vintage's cut-off, in place of evidence from after its release? That changes O10 and the decision rule, so it needs a `PROTOCOL_VERSION` bump (`open_familyoffice/evaluation/verdict.py`). This page doesn't change the rule. No registered strategy calls a language model yet, so the question waits for the first one.
