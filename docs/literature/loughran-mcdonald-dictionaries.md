# When Is a Liability Not a Liability? Textual Analysis, Dictionaries, and 10-Ks

**Citation.** Tim Loughran and Bill McDonald (University of Notre Dame). "When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks". *Journal of Finance* 66(1), 2011, pp. 35–65. [doi.org/10.1111/j.1540-6261.2010.01625.x](https://doi.org/10.1111/j.1540-6261.2010.01625.x). The journal details come from Crossref. The word lists are free on the authors' site, the [Notre Dame Software Repository for Accounting and Finance](https://sraf.nd.edu/). It also holds their method for parsing 10-Ks. Filings come from SEC EDGAR, returns from CRSP, and the fraud sample from a litigation dataset given to the authors. No code is shared, and no funding is disclosed.

**Status.** **Planned.** #568 stores the text of 10-K and 10-Q filings by section (`sec-text`), and #927 would add tone by these word lists to it. `lazy-prices.md` uses these word lists to classify the tone of a change. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the published PDF, 31 pages, which the maintainer gave for this review (#417). I extracted the text and read Sections II to IV.D and V, and Tables II and IV in the source's own figures. I read Sections IV.E to IV.G only in part. I didn't read the Internet Appendix, which holds the parsing method and the word lists.

## Summary

**Claim.** Word lists from other fields misread financial text. The Harvard negative list counts many words in 10-Ks that aren't negative in finance, such as *tax*, *cost*, *liability* and *foreign*. They make up almost three-quarters (73.8%) of its counts. The authors build six lists for financial text. Their negative list relates to the market's reaction to a 10-K. Weighting words by how rare they are reduces the noise in either list.

**Method.**

- **Data.** Every 10-K and 10-K405 on EDGAR from 1994 to 2008, without amendments. After filters, 50,115 filings from 8,341 firms. Firms must trade on the NYSE, Amex or NASDAQ at a price of at least $3, and a 10-K must have over 2,000 words. One filing per firm a year.
- **Parsing.** A bag of words, without tables and exhibits. Exhibits hold standard language, such as the CEO's certification, which has words like *untrue* and *fraud*.
- **Word lists.** The authors read every word in at least 5% of 10-Ks and classed it by its usual meaning in finance. That gives six lists: negative (Fin-Neg, 2,337 words with inflections), positive (353), uncertainty, litigious, and strong and weak modal words. They compare Fin-Neg with the Harvard-IV-4 negative list, inflected to 4,187 words (H4N-Inf).
- **Weights.** Each list as a share of all words, and as a tf.idf weight that damps common words and favours rare ones.
- **Tests.** The excess return over the 4 days from the filing, on each list, with controls, in quarterly Fama–MacBeth regressions. Also volume, later volatility, fraud and earnings surprises, and a long-short portfolio over the next 12 months.

**Findings, as the source reports them.** 1994 to 2008.

| Setting | Number | Value |
| --- | --- | --- |
| Harvard negative words in 10-Ks that aren't negative in finance | share of counts | 73.8% |
| Fin-Neg, share of a 10-K's words (Table II) | mean, standard deviation | 1.39%, 0.55% |
| 4-day excess return from the filing | mean, standard deviation | −0.12%, 6.82% |
| 4-day return on H4N-Inf, as a share (Table IV) | coefficient, t-statistic | −7.42, −1.35 |
| 4-day return on Fin-Neg, as a share | coefficient, t-statistic | −19.54, −2.64 |
| The same, with tf.idf weights | t-statistics, H4N-Inf and Fin-Neg | −3.16, −3.11 |
| Either regression | average R² | about 2.5% |
| Long-short on Fin-Neg or H4N-Inf over the next 12 months, from 1997 | four-factor alpha | positive, not significant |

## Where the claims go beyond the evidence

**The lists were built on the same 10-Ks they test.** The authors read every common word in the 1994 to 2008 filings, then test the lists on those filings. They argue that a long list built by reading, not by fitting returns, is hard for managers to avoid. That is fair, but it isn't an out-of-sample test of the list.

**The effect at the filing is small.** The authors say so: "Textual analysis is not the ultimate key to the returns cipher", and the R² is about 2.5%. From Tables II and IV, one standard deviation of Fin-Neg, 0.55% of a 10-K's words, goes with about −0.11 points of 4-day return. That is my own calculation, against a 4-day standard deviation of 6.82%.

**Weighting closes most of the gap.** With tf.idf weights, the Harvard list is as significant as Fin-Neg (t of −3.16 against −3.11). So the paper's two remedies, a finance list and term weights, overlap. The authors recommend both.

**Credit.** The authors report the portfolio test that fails, and they say the R² is low. They show that some misread Harvard words, such as *cancer*, *capital* and *mine*, stand in for industries. They publish all six lists for others to use.

## Use in this repo

**The word lists (point 1).** The lists are free from the authors' site, and they are the standard measure of tone in financial text. A strategy here that reads tone from filings should use Fin-Neg and the other lists, with tf.idf weights, and not a general list. The lists are published, so using one fixed version adds no trial of its own (#7).

**The effect size and horizon (point 2).** Tone relates to the 4-day return from the filing, but weakly. The paper's own long-short over the next 12 months has no significant alpha. So on this paper's evidence, tone alone isn't a tradable strategy. The tradable horizon is the 4 days after the filing, and the effect there is small beside trading costs. Tone is more useful as an input, for example to classify the changes that `lazy-prices.md` finds.

**What the EDGAR fetcher needs (point 3, #568).** The fetcher (`fetchers.sec_edgar`) stores only events. #568 would store each 10-K's text by section, at its acceptance time. This paper adds three needs:

- **Strip exhibits and tables.** Their standard language adds negative words that carry no news.
- **Keep the full document and the MD&A.** The paper finds the MD&A no more informative than the whole 10-K. 55% of firms put the MD&A in an exhibit in 1994, and 9% in 2008, so the MD&A sample changes over time.
- **Store the counts for tf.idf.** The weight needs the number of documents with each word, known at each date. A weight from all 15 years uses the future. A point-in-time weight uses only the filings known so far. This point is mine, not the paper's.

**A baseline for an LLM (point 4, #419).** Any LLM reading of filings must beat this dictionary, with tf.idf weights, on filings after the model's training cut-off. `llm-strategy-honest-evaluation.md` and #419 (Glasserman and Lin, on look-ahead bias in GPT sentiment) set the rules for that test. A dictionary has no training period, so it has no look-ahead bias. The LLM does. Unless the LLM's gain holds after its cut-off, the dictionary is the better choice.
