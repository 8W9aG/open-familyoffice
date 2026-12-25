# Hybrid News Sentiment Engine: Real-Time Market Analysis via Adaptive Ensemble Learning on News-Price Pairs

**Citation.** Andreas A. Aigner (Tradeflags.com). "Hybrid News Sentiment Engine: Real-Time Market Analysis via Adaptive Ensemble Learning on News-Price Pairs". [arXiv:2606.03457](https://arxiv.org/abs/2606.03457) v1, 2 June 2026, q-fin.ST, cross-listed in q-fin.CP. Preprint, no venue given. The paper says that a full paper will go to "an upcoming conference". The code is at [github.com/tradeflags/news-sentiment-engine](https://github.com/tradeflags/news-sentiment-engine), under the MIT license. The paper gives no data statement, no funding and no disclosure of tool or LLM use. The author runs the Tradeflags service that the paper describes. The paper says the work is not affiliated with the frameworks it compares, but it doesn't discuss this tie.

**Status.** **Planned.** The engine's lexicon score is a dictionary score of dated text, which is one of the testable forms for #812. The repo already has stronger forms of that score in `open_familyoffice/data/filings/tone.py` and `open_familyoffice/data/macro/emotions.py`. The paper reports no tested result, so it gives #812 no prior and no new method.

**Read.** Read on 2026-12-04. A web-fetch subagent read the abstract page and the HTML text of v1 in two fetches. It returned the abstract, Sections 1 to 7, Tables 1 and 2 and the formulas in the source's own text. I didn't see the PDF, the images of Figures 1 to 3, or the code.

## Summary

**Claim.** A system with no GPU can score financial headlines as they arrive. It combines a finance lexicon, a learner that groups similar headlines, and ensemble weights that recalibrate against later price moves. The paper says that this costs less and runs faster than FinBERT or GPT-4, at a similar quality.

**Method.**

- **News.** Headlines from the Tradeflags NewsFeed API. The engine fetches and scores a batch every three hours.
- **Lexicon.** 248 terms in four lists: positive (72), negative (84), uncertainty (48) and litigious (44). The lists follow Loughran and McDonald, with added terms from the 2020s. The score is (P − 1.2N − 0.4U − 0.3C) / (|T| + 3), clipped to [−1, 1]. The author set the weights by hand.
- **Headline clusters.** TF-IDF on the most recent headlines, with the top 2,000 terms. A headline joins the nearest cluster when the cosine similarity is at least 0.35, else it starts a new cluster. Each cluster keeps the mean later move of the E-mini S&P 500 future (ES) after its headlines. The cluster's mean, divided by 3 and clipped, is the statistical score.
- **The label.** Each headline has a snapshot of 11 prices: ES, NQ, CL, the S&P 500, the Dow, the Nasdaq-100, SPY, IWM, DIA, BTC and ETH. Only ES gives the label. At least 10 minutes after the headline, a job records the ES move from the snapshot to the price at that time.
- **Ensemble and calibration.** A confidence-weighted mean of the lexicon, cluster and an optional LLM score. The default weights are 0.20, 0.45 and 0.35, and the LLM is off by default. Every six hours, each weight becomes the signal's Spearman correlation with the label over the last seven days. Each weight has a floor of 0.05, and the weights sum to one.
- **Evaluation.** No dataset, sample period, split, baseline run or trading rule. Table 2 compares tools on cost, latency and features, not on accuracy.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Ensemble score against the later ES move, "early testing" | correlation | about 0.30 |
| GPT-4 scoring, same measure, no source given | correlation | about 0.40 |
| Ensemble after about 1,000 headlines, "estimated" | correlation | about 0.35 |
| Lexicon, one CPU core | time a headline | 0.1 ms |
| A batch of 50 headlines, one Xeon E-2288G core | time | under 2 seconds |
| Table 2, cost a million documents | this engine, FinBERT, GPT-4 | $0, $50–100, $30K–90K |
| Table 2, latency a document | this engine, FinBERT (GPU), GPT-4 | 0.1 ms, 50 ms, 2 s or more |

The paper reports no accuracy, F1, return, Sharpe ratio or trade.

## Where the claims go beyond the evidence

**No evaluation.** The three correlations have no dataset, window, sample size, correlation type or interval. One of them is an estimate, not a measurement. So the paper doesn't show that the score predicts anything.

**The label is not a fixed horizon.** The paper names the field `realized_pc_esf_5min`, but the author states that it "uses the current ES price at calibration time, not a precise 5-minute-forward window". Calibration runs every six hours. So the horizon goes from about 10 minutes to several hours, and other news falls inside it. The author names this noise in Sections 5.5 and 7.2.

**Weights fit in the sample that they score.** The ensemble weights and the reported fit use the same seven days. The cluster means use labels that come after the headline. The paper doesn't say when a cluster takes a label, so a later headline's score can include moves that it shouldn't know.

**No null and no baseline run.** No random score, shuffled label or plain Loughran–McDonald score runs on the same headlines. No test removes a signal to show what it adds.

**Settings chosen on data that the paper doesn't show.** The similarity cut of 0.35, the duplicate cut of 0.85 and the cluster pruning rules are "empirically determined". The greedy clusters also depend on the order of the headlines.

**Internal inconsistencies.** The abstract says "sub-second", and Section 4.6 says under 2 seconds a batch. GPT-4 costs $30 to $90 a million in Sections 1.1 and 7.1, and $30K to $90K in Table 2. The annual volatility uses 13 polls a day, but the job runs 8 times a day. The paper calls the squared Spearman correlation the share of variance explained.

**Credit.** The author released the code. The author also named the label's noise and the cold start of the cluster learner, and kept the lexicon free of any training window.

## Use in this repo

**The lexicon is a smaller form of what the repo has.** `open_familyoffice/data/filings/tone.py` scores filings with the full Loughran–McDonald lists and point-in-time tf.idf, so later filings never change earlier weights (#927). `open_familyoffice/data/macro/emotions.py` scores GDELT's dictionaries for each ticker by day, known at the next 00:00 UTC (#965). The paper's 248 hand-weighted terms add no list that these lack.

**The adaptive parts can't be tested as the paper runs them.** A test of the cluster score needs the cluster state as of each headline, with only labels known by then. It also needs walk-forward weights and a fixed horizon. The paper stores none of these point-in-time. The repo's harness fills at the next close (`docs/soundness.md`), and GDELT has 15-minute batches. So a minute-scale ES rule needs intraday futures data that no registered dataset has.

**A prior for #812, but a weak one.** The open market-psychology paper (#812) tests GDELT emotions at 5 and 21 days (`docs/emotions.md`). Mandal (2026, `news-sentiment-walk-forward.md`) gives a measured null for daily headline polarity. This paper gives no measure, so #812 should cite Mandal and Tetlock (`tetlock-media-sentiment.md`), not this paper, for the size of an effect.

**LLM scores.** The optional GPT-4 score needs the release-date rule of `gpt-sentiment-lookahead.md` and `llm-lookahead-test.md` before any test.

**No follow-up issue.** The paper suggests no method that the repo lacks and gives no result to replicate.
