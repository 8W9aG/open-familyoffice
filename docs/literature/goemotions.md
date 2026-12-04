# GoEmotions: A Dataset of Fine-Grained Emotions

**Citation.** Dorottya Demszky (Stanford Linguistics, work done at Google Research), Dana Movshovitz-Attias, Jeongwoo Ko, Alan Cowen and Gaurav Nemade (Google Research), and Sujith Ravi (Amazon Alexa). "GoEmotions: A dataset of fine-grained emotions". In *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (ACL 2020), pp. 4040–4054. [doi.org/10.18653/v1/2020.acl-main.372](https://doi.org/10.18653/v1/2020.acl-main.372), Anthology ID 2020.acl-main.372. Preprint [arXiv:2005.00547](https://arxiv.org/abs/2005.00547): v1 on 1 May 2020, v2 on 3 June 2020. Code and data are in [google-research/goemotions](https://github.com/google-research/google-research/tree/master/goemotions), and on [Hugging Face](https://huggingface.co/datasets/google-research-datasets/go_emotions). The paper names no funding.

Issue #812 gave the citation from memory. The authors, their order, the title, the year and the arXiv ID agree with the source. The issue gave the venue only as "ACL 2020", with no pages and no DOI. We add them from the ACL Anthology. The Hugging Face card gives the licence of the data as Apache 2.0. We did not open the repository's LICENSE file, so that is the card's statement, not ours. The data has no version string.

**Status.** **Not applicable.** [`docs/emotions.md`](../emotions.md) took its eight emotions from the NRC lexicon (#925, #965), not from GoEmotions. The repo measures emotions with GDELT's word counts, and has no news text that a GoEmotions classifier could read.

**Read.** Read on 2026-12-04 through a web-fetch subagent. It read the arXiv abstract page and the arXiv HTML of v2, in two parts by offset. All of it came back as the source's own text: Sections 1–7, the references and Appendices A–H. It also read the ACL Anthology page, the GitHub README and the Hugging Face card. We did not see the figures, which are images. These include the sentiment map of Figure 2 and the transfer results of Figures 3 and 7. We did not read the PDF, the model card or the data files. A model read the source for us.

## Summary

**Claim.** A large set of Reddit comments, each labelled with 27 emotions or Neutral, is reliable enough to train classifiers. All 27 emotions are distinct dimensions of how raters judge text. A BERT model trained on the data reaches a macro F1 of 0.46, and the data helps transfer learning to small emotion datasets.

**Method.**

- **Data.** English Reddit comments from 2005 to January 2019, from subreddits with at least 10,000 comments. The authors removed offensive comments and some NSFW subreddits, and kept comments of 3 to 30 tokens. A pilot emotion model, trained on 2,200 examples that the team reviewed, balanced the sample by sentiment. They dropped subreddits with too many neutral comments. Of 315,000 comments from 482 subreddits, raters labelled 58,009. Names become `[NAME]` and religion terms `[RELIGION]`.
- **Taxonomy.** 27 emotions and Neutral, chosen over three rounds of pilots, from Plutchik and from Cowen and Keltner's work. The pilots dropped boredom, doubt, heartbroken, indifference and calmness. They added desire, disappointment, pride, realization, relief and remorse. The 27 have no anticipation and no trust.
- **Raters.** Three raters for each comment, and two more when no label had two votes. All 82 raters are native English speakers from India. A rater could choose several emotions.
- **Analysis.** Agreement for each emotion, as the interrater correlation (IRC) and Cohen's κ. A leave-one-rater-out principal preserved component analysis (PPCA) tests how many emotions raters keep apart. A hierarchical clustering shows which emotions go together.
- **Model.** BERT-base with a sigmoid output for each label, and a biLSTM to compare with. The authors keep only labels that two or more raters chose, which keeps 93% of the data. The split is 80/10/10: 43,410, 5,426 and 5,427 comments.
- **Groupings.** The 28 labels are also mapped to Ekman's six emotions with Neutral, and to four sentiment groups. The Ekman map puts all positive emotions in joy, and all ambiguous ones in surprise. Anger takes annoyance and disapproval. Fear takes nervousness. Sadness takes disappointment, embarrassment, grief and remorse.
- **Transfer.** Three datasets from other domains: ISEAR, EmoInt and Emotion-Stimulus. Training sets of 100 to 1,000 examples, and 80% of each set, with ten random splits each.

**Findings, as the source reports them.** All numbers are from the arXiv HTML text.

| Setting | Measure | Value |
| --- | --- | --- |
| Table 2 | Comments labelled | 58,009, from 82 raters |
| Table 2 | Comments with one label, two labels | 83%, 15% |
| Table 2 | Two or more raters agree on a label | 54,263 (94%) |
| Table 2 | Three or more raters agree on a label | 17,763 (31%) |
| Sec. 4 | Neutral's share of all labels | 26% |
| Sec. 4.3, PPCA | Emotions that raters keep apart | all 27, Bonferroni-corrected p below $1.5 \times 10^{-6}$ |
| Table 7, IRC / κ | Highest: gratitude, admiration | 0.645 / 0.749, 0.535 / 0.468 |
| Table 7, IRC / κ | Lowest: grief, nervousness | 0.162 / 0.095, 0.164 / 0.144 |
| Table 7, IRC / κ | anger, disgust, fear | 0.207 / 0.307, 0.192 / 0.241, 0.266 / 0.394 |
| Table 7, IRC / κ | joy, sadness, surprise | 0.296 / 0.301, 0.346 / 0.336, 0.275 / 0.331 |
| Table 4, BERT, 28 labels | Macro precision, recall, F1 | 0.40, 0.63, 0.46 (std 0.19 across labels) |
| Table 4, BERT | Best F1: gratitude, amusement, love | 0.86, 0.80, 0.78 |
| Table 4, BERT | Worst F1: grief, relief, realization | 0.00, 0.15, 0.21 |
| Table 6, BERT, Ekman with Neutral | Macro F1 | 0.64 (std 0.10) |
| Table 6, BERT, Ekman | anger, disgust, fear, joy | 0.57, 0.53, 0.68, 0.82 |
| Table 6, BERT, Ekman | sadness, surprise, neutral | 0.59, 0.61, 0.66 |
| Table 5, BERT, sentiment | Macro F1 | 0.69 (std 0.09) |
| Sec. 5, biLSTM | Macro F1: 28 labels, Ekman, sentiment | 0.41, 0.53, 0.6 |

## Where the claims go beyond the evidence

**One site, one language, one group of raters.** All the text is from Reddit, and all the raters are from India. The authors state both biases. A model trained here may read news or filings in another way.

**The sample is not natural text.** A pilot model chose comments to balance sentiment and emotions, and the authors dropped subreddits with many neutral comments. The test set also drops labels with one vote. So an F1 on this test set probably overstates an F1 on text as it comes.

**No null for the classifier.** The paper gives no majority or random baseline. An F1 of 0.46 is hard to read without one, because labels are rare and unequal.

**One run, no seeds.** The std in Tables 4–6 is across labels, not across runs. The paper says that BERT is "significantly" better than the biLSTM, but names no test. Only the transfer results have intervals, from ten random splits.

**Raters keep 27 emotions apart, but the model does not.** The PPCA shows that raters' judgements have 27 dimensions. The classifier reaches an F1 of 0.00 on grief and 0.15 on relief. So the taxonomy is finer than what a model can read from a short comment.

**Six or seven classes.** The introduction says that the Ekman grouping has "six coarse categories". Table 6 shows seven, because it keeps Neutral. We report the table.

**Transfer results are only in figures.** The text says that the gains are significant for small training sets. Its numbers are in Figures 3 and 7, which we did not see.

**Credit.** The authors state the biases of Reddit, of the raters and of the word lists, and they release the data and the code. They give agreement for every emotion, so a reader can see which labels are weak.

## Use in this repo

**The repo chose another taxonomy (#965).** [`docs/emotions.md`](../emotions.md) uses the NRC lexicon's eight emotions ([`nrc-emotion-lexicon.md`](nrc-emotion-lexicon.md)). #812 named GoEmotions as one candidate. GoEmotions has no anticipation and no trust. #966 tests anticipation, so GoEmotions could not replace the NRC eight without a new trial.

**GoEmotions is closer to #812's own words.** #812 asked about fear, greed or euphoria, anger, regret, hope and boredom. GoEmotions has remorse for regret, optimism for hope, and excitement and desire for greed. `docs/emotions.md` maps these to NRC emotions by hand, for example regret to sadness. GoEmotions dropped boredom, as `docs/emotions.md` does. That is no reason to change the tests that #966 registered.

**The measure needs text, and the repo has counts.** A GoEmotions classifier reads a sentence. GDELT's GKG gives the repo only word counts from GCAM's dictionaries, not the articles. The repo stores the text of SEC filings (#568, #473). Filings are long and formal, and the authors trained GoEmotions models on Reddit comments of at most 30 tokens. So we expect a large loss of accuracy there, which no test here checked.

**A model brings the look-ahead rule.** A BERT model fine-tuned on GoEmotions is a language model. [`gpt-sentiment-lookahead.md`](gpt-sentiment-lookahead.md) sets the rule: use a model only on text dated after its release, or with names masked (#420). GoEmotions already masks names. It does not mask firms or products, which a reader of financial text would need.

**Agreement on emotions is low in sentences too.** Raters agree on anger, disgust, fear, joy, sadness and surprise with an IRC of only 0.19 to 0.35. The NRC page found low agreement on single words. Both suggest that a measure of emotion in text is noisy. So a null result in #966 is weak evidence of no effect, and #812's paper should say so.

**No follow-up issue.** The source suggests no work that the repo should do now. GDELT gives no text to classify, and #965 already chose the taxonomy.
