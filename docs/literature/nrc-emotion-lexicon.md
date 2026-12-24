# Crowdsourcing a Word–Emotion Association Lexicon

**Citation.** Saif M. Mohammad and Peter D. Turney (Institute for Information Technology, National Research Council Canada, Ottawa). "Crowdsourcing a word–emotion association lexicon". *Computational Intelligence* 29(3), 2013, pp. 436–465 (Wiley-Blackwell). Preprint [arXiv:1308.6297](https://arxiv.org/abs/1308.6297), one version, submitted on 28 August 2013. The lexicon is the NRC Word-Emotion Association Lexicon (EmoLex), on the [lexicon's page](https://saifmohammad.com/WebPages/NRC-Emotion-Lexicon.htm). The National Research Council Canada funded the work, and its ethics committee approved the survey.

Issue #812 gave the citation from memory. It agrees with the arXiv page on the authors, the title, the journal, the volume, the issue and the pages. Two mismatches remain. The arXiv HTML header prints "2011" and "Volume: 59", which disagree with the journal's 2013 and volume 29. These look like errors in the template. We did not find a journal DOI on the arXiv page.

**Status.** **Used.** [`docs/emotions.md`](../emotions.md) takes its eight emotions from this work (#965), and the hypotheses of #966 use seven of them. The lexicon's word lists are not used. GDELT's GCAM gives counts from WordNet Affect and LIWC, not from EmoLex. So the repo uses the taxonomy and its labels, not the measure.

**Read.** Read on 2026-12-04 through a web-fetch subagent. It read the arXiv abstract page and the arXiv HTML of v1, in three parts by offset, all as the source's own text. That covers Sections 1–13, Tables 1–14 and the acknowledgments. The PDF came back as binary, so nothing here comes from it. The subagent also read the lexicon's page for its version, size and terms of use. We did not see the figures, the HIT form as an image, or the ethics and data statement PDF. A model read the source for us.

## Summary

**Claim.** Crowdsourcing can make a large lexicon of words and their emotions quickly and cheaply, with good quality. A question that checks that the annotator knows the word's sense removes most bad answers. The question "is this term *associated* with an emotion" brings more agreement than "does this term *evoke* an emotion".

**Method.**

- **Taxonomy.** Plutchik's eight basic emotions: anger, anticipation, disgust, fear, joy, sadness, surprise and trust. Positive and negative polarity are annotated apart from the emotions.
- **Terms.** 10,170 term–sense pairs in all (Table 1). From the Macquarie Thesaurus come 200 frequent unigrams and 200 frequent bigrams per part of speech, by Google n-gram counts. The Ekman subset of WordNet Affect gives 640 word–sense pairs, and the General Inquirer gives 8,132.
- **Annotation.** Amazon Mechanical Turk, five annotators per term, one HIT for each sense of each term, \$0.04 a HIT. Each HIT starts with a word-choice question: four words, one correct, three random distractors. The authors drop an annotator who answers it wrong for that term. Then the HIT asks the polarity and each of the eight emotions on four levels. The levels are not, weakly, moderately and strongly associated. A last question asks whether the word is an emotion itself.
- **Cleaning.** Assignments with an unanswered question were dropped (about 2,666). So were the assignments of 1,045 terms whose word-choice question was bad (5,225). An annotator with less than 66.67% of word-choice answers right lost all their assignments. 111 annotators more than two standard deviations from the mean agreement with the majority were dropped.
- **Agreement.** The percentage of terms on which three, four or five of five annotators agree. Also Fleiss's κ on two levels (associated or not), with Landis and Koch's bands. A pilot of about 2,100 terms compared "associated" with "evokes".
- **Checks.** The emotions given to WordNet Affect's terms and to the General Inquirer's positive and negative terms. No statistic of accuracy against these lists is given, and no outcome outside the annotations is predicted.

**Findings, as the source reports them.** All numbers are from the arXiv HTML text.

| Setting | Measure | Value |
| --- | --- | --- |
| After cleaning (Sec. 9) | Terms in the master set, of 10,170 | 8,883, about 4.4 assignments each |
| After cleaning (Sec. 9) | Assignments, annotators | 38,726, from about 2,216 annotators |
| Cost (Sec. 9) | Total, with Amazon's fee | about US\$2,100, an hourly pay of about \$2.40 |
| Table 3, 8,883 terms | No association with any emotion (micro-average) | 82.7% |
| Table 3, 8,883 terms | Strongly associated with at least one emotion | 22.5% |
| Table 4, two levels | Terms with at least one emotion (EmoLex) | 54% |
| Table 4, two levels | Share of terms per emotion: anger, anticipation, disgust, fear | 13%, 12%, 10%, 14% |
| Table 4, two levels | Share of terms per emotion: joy, sadness, surprise, trust | 16%, 12%, 6%, 16% |
| Table 4, General Inquirer positive terms | Marked trust / joy | 33% / 40% |
| Table 4, WordNet Affect terms | Marked with their own WordNet Affect emotion: anger, disgust, fear | 83%, 94%, 74% |
| Table 4, WordNet Affect terms | Marked with their own WordNet Affect emotion: joy, sadness, surprise | 78%, 94%, 66% |
| Table 4, WordNet Affect surprise terms | Marked joy | 42% |
| Table 6, two levels | At least four of five agree (micro-average) | 84.7% |
| Table 8, Fleiss's κ, two levels | anger, disgust, fear, joy, sadness | 0.39, 0.31, 0.32, 0.36, 0.39 (fair) |
| Table 8, Fleiss's κ, two levels | anticipation, surprise | 0.14, 0.18 (slight) |
| Table 8, Fleiss's κ, two levels | trust, micro-average | 0.24, 0.29 (fair) |
| Table 9, pilot, all five agree | "evokes" against "associated" (micro-average) | 55.8% against 61.0% |
| Table 14, Fleiss's κ, polarity | negative, positive, micro-average | 0.62, 0.45, 0.54 |
| Q12 | Terms judged an emotion themselves | 826 of 8,883 (9.3%) |
| Lexicon page | Version, entries, scores | 0.92 (released 10 July 2011), 14,182 unigrams, 0 or 1 |

## Where the claims go beyond the evidence

**"Good quality" rests on agreement only.** The paper checks the annotations against each other and against two older word lists. It never asks whether a score from the lexicon predicts anything outside the annotations. Agreement among annotators is not validity.

**Agreement is fair at best, and slight for two emotions.** The micro-average κ is 0.29. Anticipation (0.14) and surprise (0.18) are "slight". The authors say that κ can be low when one class dominates, as "no emotion" does here. That is true, but it doesn't give a better number.

**The text and Table 8 disagree on trust.** The text says that anticipation and trust have "only slight agreement". Table 8 prints trust as 0.24, which is "fair". We report the table.

**The counts don't agree across the paper and the page.** The conclusions say "more than 10,000 word–sense pairs", and that all 10,170 terms have polarity. But only 8,883 terms survived cleaning. The released lexicon has 14,182 unigrams, which the paper doesn't explain. It probably comes from later work.

**Words out of context, in no domain.** Each term is judged alone, and the page gives its domain as "General". The paper makes no test on any one kind of text, such as news or finance. A word's sense in a financial article can differ from its usual sense.

**No null.** No random baseline for agreement is given beyond κ's own correction for chance. No interval or test is given for any number.

**Credit.** The authors state the limits of words out of context, of fuzzy intensity levels and of κ. They say that they can't control the annotators' background. They release the lexicon, and they report the pilot that chose "associated" over "evokes".

## Use in this repo

**The taxonomy is used, the lexicon is not (#965).** [`docs/emotions.md`](../emotions.md) names its eight emotions after this lexicon. Each is measured by GCAM's WordNet Affect 1.1 and LIWC dimensions in `open_familyoffice/data/macro/emotions.py`, because GDELT's GKG gives counts, not the article text. So a score in the repo counts WordNet Affect's or LIWC's words, not EmoLex's. The page already says that GCAM has no NRC lexicon.

**Table 4 shows how far the labels match.** Annotators gave WordNet Affect's own emotion to 74% of its fear terms, 66% of its surprise terms and 94% of its sadness and disgust terms. They gave joy to 42% of WordNet Affect's surprise terms. So `wna surprise` counts words that readers often feel as joy. The paper has no check for anticipation or trust, because its WordNet Affect subset has only Ekman's six.

**The two weakest emotions are tested in #966.** People agree least on anticipation (κ 0.14) and surprise (κ 0.18). #966 tests anticipation with a negative sign and surprise two-sided. Words that people can't agree on add noise, which makes a real effect harder to find. That is no reason to change the tests, which were registered before any return was read. #812's paper should report this as a limit on what a null result means.

**Dropping trust loses less than it seems.** In Table 4, 33% of the General Inquirer's positive words are trust words and 40% are joy words. Trust overlaps much with positive polarity, so `joy` and Loughran–McDonald's positive tone may already carry much of it. That is a guess, which no test here has checked.

**General word lists misread financial text.** This lexicon, like WordNet Affect and LIWC, is general. [`loughran-mcdonald-dictionaries.md`](loughran-mcdonald-dictionaries.md) shows that 73.8% of the Harvard negative counts in 10-Ks are words that aren't negative in finance. The same risk applies to `liwc anxiety` or `wna negative-fear` in financial news. GDELT gives no word-level counts, so the repo can't check which words drive a score.

**The lexicon is for research use only.** The page allows non-commercial research and education, and forbids passing the data to others. If a later issue scores text that the repo stores itself (#568, #473), EmoLex could measure trust directly. That would need its own registry entry, and the data would stay in the private store.

**No follow-up issue.** The source suggests no work that the repo should do now. The point on weak agreement goes to #812 as a comment.
