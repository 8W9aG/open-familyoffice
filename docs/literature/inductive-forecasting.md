# Can Language Models Forecast Inductively?

**Citation.** Liv G. d'Aliberti, Lillio Mok, Kate Sieck and Manoel Horta Ribeiro. "Can language models forecast inductively?" [arXiv 2612.33534](https://arxiv.org/abs/2612.33534) v1, 20 December 2026, 43 pages. The arXiv comment says that ICLR 2027 accepted it. Code is at [github.com/liv-daliberti/social_sim](https://github.com/liv-daliberti/social_sim). Data and saved forecasts are at [huggingface.co/datasets/od2961/inductive-forecasting-data](https://huggingface.co/datasets/od2961/inductive-forecasting-data) (CC BY 4.0). The Toyota Research Institute funded the work, and Princeton University gave computing time. The authors state that language models helped with the software and the manuscript.

**Status.** **Planned.** #4079 would add a test of whether a stated probability adds information to the market's price. This paper shows why a tie with the price is not enough. No code in the repo uses it yet.

**Read.** Read on 2026-12-24 from the arXiv HTML, v1. A language model (Claude) read it and wrote this page. It read the main text and Appendices E and F in the source's own words. It read Appendix B and Appendix D in part, and did not read Appendix C. It read the example prompts in Appendix G only in part. It did not see the figures as images. It also read the corrections file in the data release, and computed the numbers under *What the saved forecasts show* from that release (revision `f48c503f`).

## Summary

**Claim.** Language models can forecast inductively. They change a forecast for evidence that matters, infer how strongly evidence should count, and carry some of this skill to new domains after training. Transfer to a new predictive structure is less consistent.

**Method.** Four experiments.

- **Experiment 1, updating.** Ten model deployments forecast 100 open Polymarket questions with web search. Each then reads a fictional news item, with search off. The item supports the outcome, opposes it, or only shares its topic.
- **Experiment 2, inference from context.** In a synthetic world, news moves polls strongly in one city and weakly in another. A cue links a third city to one of the two. The error is measured against the simulated poll.
- **Experiment 3, transfer.** Qwen3-4B and Qwen3-8B are trained by reinforcement learning on one synthetic domain and structure. The test changes the domain, the structure or both. A control has the same targets, shuffled across episodes.
- **Experiment 4, real markets.** Models are trained on 1,736 resolved Polymarket questions with a Brier reward and three seeds. The tests are 1,024 markets and a separate 318. Questions are about politics, government, macroeconomics and geopolitics.
- **The prompt of Experiment 4.** It holds the question, the resolution rules, the cutoff date and up to 14 daily closing prices before the cutoff. The cutoff is 30 days before the earliest recorded resolution or closing time. The last price must be from 0.02 to 0.98.
- **Baselines of Experiment 4.** The last price before the cutoff, that price recalibrated on the training set, and four hosted models with no training.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Experiment 1, nine models | size of a revision for relevant evidence against topical evidence, given a revision | 1.9 to 7.5 times |
| Experiment 1, nine models | revisions of at least 3 points with the right sign | 88.7% to 99.0% |
| Experiment 3, Qwen3-8B, domain and structure both new | gain over the shuffled control, in mean absolute error | 0.126, 90% interval 0.018 to 0.242 |
| Experiment 3, Qwen3-8B, only the structure new | the same gain | −0.003, 90% interval −0.046 to 0.035 |
| Experiment 4, 318 markets | Brier score of Polymarket's price | 0.12655 |
| Experiment 4, 318 markets, Qwen3-1.7B | Brier score before and after training | 0.2253 and 0.1248 |
| Experiment 4, 318 markets, Qwen3-8B | Brier score before and after training | 0.1369 and 0.1286 |
| Experiment 4, 318 markets, Qwen3-32B | Brier score before and after training | 0.1266 and 0.1265 |
| Experiment 4, 318 markets, four hosted models | Brier score | 0.1266 to 0.1333 |
| Experiment 4, 1,024 markets | Brier score of Polymarket's price | 0.11369 |
| Experiment 4, 1,024 markets, trained 1.7B, 14B and 32B | Brier score with prices in the prompt | 0.1183, 0.1147 and 0.1150 |
| The same models | Brier score with the prices removed | 0.2468, 0.2413 and 0.2933 |
| The same markets | Brier score of a constant, the training set's YES rate | 0.21042 |

## What the saved forecasts show

The release holds each forecast, so the issue's questions have direct answers. These numbers are this page's own, not the paper's. Intervals are 95%, from a bootstrap that resamples whole Polymarket events (227 events in the 318 markets, 493 in the 1,024).

**The models see the price, and most return it.** Every prompt in the training and test sets holds the price history. The table gives the forecasts that equal the last price exactly, and the mean gap from it. Ranges cover the three seeds.

| Trained model | Markets | Equal to the last price | Mean absolute gap | Brier score less the market's |
| --- | --- | --- | --- | --- |
| Llama-3.1-8B | 318 | 97% to 98% | 0.0004 to 0.0006 | −0.0003 to +0.0001 |
| Qwen3-32B | 1,024 | 95% to 96% | 0.002 | +0.0013 to +0.0014 |
| Qwen3-14B | 1,024 | 88% to 94% | 0.003 to 0.005 | +0.0007 to +0.0013 |
| Qwen3-8B | 1,024 | 68% to 85% | 0.008 to 0.014 | +0.0024 to +0.0031 |
| Qwen3-4B | 1,024 | 39% to 53% | 0.027 to 0.045 | +0.0003 to +0.0058 |
| Qwen3-1.7B | 1,024 | 26% to 58% | 0.016 to 0.040 | +0.0033 to +0.0058 |

**No trained model beats the price.** On the 318 markets, no seed of the five models in the paper's comparison, or of Llama-3.1-8B, has an interval wholly below the market's score. All three seeds of Qwen3-4B, and two of Qwen3-8B, are worse than the market there. On the 1,024 markets, every seed of every trained model has a higher Brier score than the price. For Qwen3-1.7B, all three intervals exclude 0.

**The small model's gain is mostly sorting, and the sorting is the price's.** On the 318 markets, Qwen3-1.7B gains about 0.100 in Brier score. A decomposition into ten bins gives about two thirds of that to sorting and one third to calibration. A constant at the holdout's own YES rate scores 0.207, so a better base rate alone could explain at most about 0.018. The area under the ROC curve (AUC) rises from 0.65 to between 0.87 and 0.88, and the price's own AUC is 0.87. With the prices removed, the trained model's AUC is 0.49 on the 1,024 markets, which is chance.

**The forecast adds nothing stable to the price.** The test is a logistic regression of the outcome on the logits of the price and of the Qwen3-1.7B forecast.

| Markets | Coefficient on the forecast, by seed |
| --- | --- |
| 318 | +0.77 (0.12 to 1.80), +0.65 (−0.49 to 2.11), +0.91 (0.22 to 1.70) |
| 1,024 | −0.23 (−0.86 to 0.21), −0.30 (−1.80 to 0.21), −0.02 (−0.52 to 0.48) |

Two seeds appear to add information on the small set. The larger set does not repeat it. The larger models stay too close to the price for this test to say anything.

**The dates are clean for the trained models.** Training questions close by 30 July 2025, and the test cutoffs start on 1 January 2026. The base models are older than that. Hugging Face lists Llama-3.1-8B from July 2024, the Qwen3 models from April 2025 and Qwen3-4B-Instruct-2507 from August 2025. The paper gives no cutoff dates for the four hosted models, so their scores may include recall.

## Where the claims go beyond the evidence

**"Reach prediction-market accuracy" describes a copy.** The main text says that trained models reach the market's accuracy and calls this transfer of forecasting skill. The paper never reports how often a forecast equals the price in the prompt. Its own ablation points the same way. With the prices removed, each of the three trained models that it tests scores worse than a constant.

**The ablation is not a test of price-free training.** The models learned with prices and lost them only at the test. The authors say so. A model trained without prices could do better, and the paper does not try it.

**The cutoff uses hindsight.** Each forecast is 30 days before the recorded end of the market. For a market that ended early, nobody knew that date at the time. The set also holds only markets that had resolved by the archive's date in July 2026. `llm-forecaster-pitfalls.md` calls this logical leakage.

**The test period is short.** Both test sets have cutoffs from January to June 2026, and 161 of the 318 markets have a cutoff in May. Clustering by event does not remove drivers that events share, such as one war or one election season.

**The intervals leave out the training seeds.** The paper's intervals for Experiment 4 hold the three fitted models fixed, at 90%. For Qwen3-1.7B the seeds differ enough to change the answer on added information.

**The headline of joint transfer is fragile.** The gain of 0.126 has a 90% interval above 0. A second test in the appendix gives p = 0.091, and two of eight seeds go the other way. With only the structure new, the gain is about zero.

**Updating did not improve with training.** In a separate diagnostic, training made models better at ignoring irrelevant news. It did not consistently improve the direction of their response to relevant news.

**Credit.** The authors ran the ablation that weakens their own result. They state that better accuracy does not establish the learning that they isolate elsewhere. They split training and test by event, question template and date. They published the forecasts of Experiment 4 and a list of corrections, which made the checks on this page possible.

## Use in this repo

**It does not contradict #3637.** That paper reports that language models that never see a price lose to the market's price. Here, models tie with the price only when they see it. Without it they lose by a wide margin. The two results agree.

**A tie with the price needs a second test.** `compare` in `open_familyoffice/evaluation/stats/scoring.py` tests whether two forecasters' losses differ. A copy of the price passes it as "no worse than the market", and has nothing to trade. #4079 adds the missing test: the forecast's coefficient beside the price, and the share of forecasts that equal it.

**One small sample is not enough for that test.** On 318 markets, two of three seeds appear to add information. On 1,024 markets, none does. A unit that relies on added information should show it on a second set of markets. The review of the AIA Forecaster (#3859) should ask this of its blend.

**What a unit's prompt holds decides what its score means.** `llm-forecaster-pitfalls.md` warns that a model can retrieve the crowd's forecast. This paper puts the forecast in the prompt. A unit that trades a model's probability against a price should record whether the model saw a price. The check of requests in #1970 concerns data from after the decision, and would not flag this case.

**Release dates fit the existing rule.** `docs/soundness.md` O10 counts only evidence after a model's release date. The trained models here meet that rule. `llm-lookahead-test.md` describes a recall test that could check the hosted models, whose dates the paper does not give.

**No strategy follows.** The paper reports no trade, spread or fee. A forecast that equals the last price has no edge before costs, and loses the costs.

**A possible dataset.** The release has 3,590 dated questions with rules, 14 daily prices and outcomes, under CC BY 4.0 for the authors' part. Polymarket's terms still cover the underlying data. A forecaster unit could use it as a test set if its model is older than the questions. No unit needs it now.
