# Scaling Past Memorization

**Citation.** Bradford Levy (University of Chicago Booth School of Business) and Humzah Merchant (Department of Computer Science, Brown University). "Scaling Past Memorization". [arXiv:2612.03106](https://arxiv.org/abs/2612.03106) v1, 2 December 2026, cs.AI, with q-fin.GN and q-fin.PM, CC BY 4.0. Preprint, no venue given. The paper gives no code or data link. Chicago Booth, its Center for Applied AI and the Chookaszian Accounting Research Center funded the work. The paper uses a model that it calls "GPT-6 Luna" to label numbers as relevant or not. The paper cites the authors' own earlier work on unlearning for look-ahead bias several times.

**Status.** **Used.** `docs/soundness.md` O10 counts, for a strategy that calls a language model, only the evidence after the model's release date. `verdict.py` adds its `LEAKAGE` note to such a strategy. This paper shows that more training data doesn't remove the memory that the rule guards against. It supports the rule and doesn't change it.

**Read.** Read on 2026-12-03 through a `web-fetch` subagent, from the arXiv abstract page and the HTML of v1. It read the abstract, the introduction, Sections 2, 3.1 to 3.3 and 4.1 to 4.4 in the source's own text. It also read the first part of the conclusion and Tables B.2 to B.5 that way. It got Tables 1 to 10, the figure captions and the rest of the conclusion only as a summary. It didn't see Appendix A, Appendix D, the figures, the prompts for the macro tasks, or the last 22,761 characters of the page. A model read the source for me.

## Summary

**Claim.** A language model keeps memorised content from before its knowledge cut-off, and more training data for a fixed model size removes that memory only slowly. Content that the model saw many times, such as macro data, stays memorised even at very high ratios of data to model size.

**Method.**

- **The measure.** Expected next-token accuracy over a passage. That is the mean probability that the model gives to each true next token, with the passage fed in token by token. It needs per-token probabilities, not only generated text.
- **The controlled experiment.** Models of 1B and 8B parameters, trained from scratch on 100B or 500B tokens of DCLM. A treatment run inserts 3,823 pieces of content, each from 0 to 256 times, at random times. A control run doesn't. The "probability gain" is the treatment model's accuracy minus the control model's, less the same difference for passages inserted zero times.
- **The observational study.** 164 open-weight checkpoints, from 268 million to more than 2 trillion parameters, and from 0.6 to 60,000 tokens per parameter. The text is Refinitiv press releases and Reuters articles, January 2020 to June 2026, that match Common Crawl. The study compares each model's accuracy before and after its cut-off, and uses a staggered difference-in-differences design with later-cut-off models as controls.
- **The targets.** All text, numeric tokens only, and the last token of each number. It also tests recall of index closes, monthly index returns and 13 US macro series. It tests forecasts of FOMC returns, Reuters-article returns, earnings-announcement returns and firm fundamentals.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Experiment, 500B tokens | gain from 1B to 8B parameters | +3.9 points |
| Experiment | gain from 100B to 500B tokens | −4.9 points |
| Experiment, final model, 500B tokens | gain for content seen once | 0.18 points |
| Experiment, final model, 500B tokens | gain for content seen 17 to 64 times | 25 points |
| Experiment, final model, 500B tokens | gain for content seen 65 times or more | 52 points |
| Scaling law | gain from twice the exposures | +38.3% |
| Scaling law | gain from twice the training data | about −11% |
| Checkpoints, press releases and Reuters | fall in accuracy after the cut-off, all text | 0.54% to 1.27% |
| Checkpoints, press releases and Reuters | fall after the cut-off, last token of each number | 2.90% to 9.63% |
| Checkpoints, staggered design | fall after the cut-off, US macro series | 8.93% |
| Checkpoints, staggered design | fall after the cut-off, daily index closes | 4.95% |
| Checkpoints, forecasts | fall after the cut-off, FOMC returns | 1.13% |
| Checkpoints, forecasts | fall after the cut-off, firm financial results | 1.38% |
| Extrapolation, US macro series | data per parameter needed to close the gap | about 792 times |
| Extrapolation, firm financial statements | data per parameter needed to close the gap | about 9.5 times |

## Where the claims go beyond the evidence

**Small models in the experiment.** The controlled models have 1B and 8B parameters. The authors state that frontier models have at least ten times as many active parameters, and train on 10 to 50 times as much data.

**The offsets are extrapolations.** The 792-times and 9.5-times figures extend a fitted slope far past the data. The authors say that they may not hold outside the observed range.

**Pre-cut-off trends.** Accuracy on macro data falls at least 12 months before the cut-off. The authors state these pre-trends, and suggest bulk data updates as a cause. A fall that starts before the cut-off is not only memory, so the post-cut-off falls may mix memory with a time trend.

**The checkpoint count disagrees.** The text gives 164 checkpoints, 157 for the scaling tests, 139 for the macro tests and 194 in Appendix C. The read found no reconciliation.

**No seeds and no correction.** The read found no seeds and no correction for the many tests. The paper clusters its standard errors, which is a credit.

**No code or data.** The read found no code or data link.

**Credit.** The control run with the same token volume is a clean design. The authors state the selection bias of the Common Crawl sample, and check it on a random sample. They say that in-sample estimates should assume some bias.

## Use in this repo

**Which facts stay memorised (point 1).** The paper finds that repeated content stays: macro series, index levels and headline financial results. Content seen once fades toward zero. No strategy in the registry calls a language model now, and the harness never sets `uses_model` (`open_familyoffice/evaluation/verdict.py`). A future language-model strategy would most likely read earnings releases, macro releases or news. Those are the kinds of fact that this paper finds most persistent. So such a strategy's backtest inside the training window would carry the largest bias.

**A memorisation check here (point 2).** The paper's measure needs the probability of each true next token over a passage. Open-weight models give it, and most closed APIs don't. Its test also needs many checkpoints with different cut-offs, to compare before and after each one. One strategy with one model can't run it. The Gao, Jiang & Yan test (`llm-lookahead-test.md`) needs one short query for each firm-date and the first-token probabilities. That test is cheaper, and fits one strategy better. I don't open an issue for a new check. The reviews of #419 and #420 closed those issues, and no strategy would use it now.

**The release-date rule (point 3).** The paper doesn't change it. It supports it in three ways:

- **More data doesn't fix it.** A model with many tokens per parameter still remembers macro data and headline results. So a model's size or training ratio is no reason to trust a backtest inside its window.
- **Masking doesn't fix it.** The authors say that masked input changes the data, so it estimates nothing out of sample unless the live strategy masks too. That agrees with `gpt-sentiment-lookahead.md` and `ktd-fin.md`.
- **Temperature zero doesn't fix it.** It changes the samples, not what the model knows.

The paper's own advice is a sample after the cut-off, which is O10's rule. O10 uses the release date, which is stricter than the cut-off (`llm-forecaster-pitfalls.md`).

**How large the bias is.** The falls in forecast accuracy after the cut-off are 0.1% to 1.4%. The authors say that this is the same size as the edge over chance in earlier work. `real-time-versus-replay.md` found that a replay inside the training data roughly quadrupled the alpha. Both say that an in-window backtest can make a weak signal look real. That supports the `LEAKAGE` note's call for a longer paper test.

**A question for the maintainer.** The paper names "highly over-trained models", with a ratio above 1,000, as a way to reduce the bias. Should O10 also prefer such models for a language-model strategy, or keep only the release-date rule? I would keep only the rule, because the paper still finds memorised macro data at such ratios.
