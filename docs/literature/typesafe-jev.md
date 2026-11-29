# TypeSafe AI's Jev, a Typed Decision Model

**Citation.** TypeSafe AI. *Jev*, "System One" decision model, versions `jev-1.13.0` and `jev-1.14.0` (released 14 October 2026). Product documentation, no paper and no venue. [typesafe.ai](https://typesafe.ai/), [docs.typesafe.ai](https://docs.typesafe.ai/introduction), the website [Terms of Use](https://typesafe.ai/legal/terms) (19 September 2026), the [Master Customer Agreement](https://typesafe.ai/legal/mca) and the [Acceptable Use Policy](https://typesafe.ai/legal/acceptable-use-policy) (both 23 September 2026). Also a third-party write-up by Flavio Copes, on [his site](https://flaviocopes.com/jev.md). Every performance claim is TypeSafe's own. The weights are closed, and no training data or cut-off is stated.

**Status.** **Not applicable**, for now. The repo can't backtest a strategy on Jev, because no training cut-off is stated and its outputs can't be pinned to a reproducible answer. A future strategy that used it would need the checks below first. Using it at all would need the maintainer to read the Master Customer Agreement, as for paid data (#6, #340).

**Read.** Read on 2026-11-29. A `web-fetch` subagent read the home page and the docs: the introduction, index, model reference, confidence and Score pages, primer, changelog, error page and API schema. It also read all three legal pages and the Copes write-up. The Copes page came back verbatim for about half its length and as a model summary after that. I then read the model reference, the API schema and the primer myself. I checked the versions, price, alias rule and data-handling line. I also checked that no cut-off, sampling setting or log-probability appears. I didn't read the Choice, Noul and Box pages, the privacy policy, the blog posts or the console's rate-limit page.

## Summary

**Claim.** Jev answers typed questions about a "state" (text, JSON or images) and returns values, not prose. Each answer comes with probabilities that TypeSafe calls calibrated, from a training method it names "Reinforcement Learning for Calibrated Decisions" (RLCD). It is fast and cheap: input costs $0.042 per million tokens, output is free, and a quoted call takes about 0.1 seconds.

**Method, as the docs describe it.**

- **Questions.** Choice returns the most likely option, the probability of each, and a confidence. Score returns an expected level on a rubric of 1 to 10 levels, the probability of each level, and a confidence. Noul returns one probability of "yes". Box returns a box on an image.
- **Confidence.** A published formula from the probabilities, for example $(p_{max} - 1/n)/(1 - 1/n)$ for a Choice of $n$ options. It is 1 when all probability is on one outcome and 0 when it is spread evenly.
- **Versions.** Versioned IDs such as `jev-1.14.0`, and aliases such as `jev-latest`. The docs say that "an alias moves when a new release ships, so its answers can change without any change to your code".
- **Limits.** 64,000 tokens a request by default, 262,000 with a header that the docs say is "slower and less accurate". Rate limits per organisation, set in the console.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Price, Jev 1.13 and 1.14 | input, per million tokens | $0.042 |
| Price | output | free |
| Home page's comparison | time for one task | 0.114 s |
| Home page's comparison | against an unnamed workflow | "193.6x faster, 444.6x cheaper" |
| Calibration | published measure (Brier, ECE or reliability plot) | none |
| Training data and cut-off | statement | none |
| Sampling settings (temperature, seed) | in the API | none |
| Token log-probabilities | in the API | none |

## Where the claims go beyond the evidence

**"Calibrated" has no published measure.** The docs define calibration correctly, and name the method. But no page gives a Brier score, an expected calibration error or a reliability plot, on any data. The docs' own advice for Score is to "check the answers against known examples".

**The speed and cost figures are TypeSafe's, against an unnamed baseline.** The "193.6x faster" is a comparison on one workflow, linked to a page the reader didn't read. Nobody outside TypeSafe has measured it, as far as the pages show.

**The Copes claim on Score levels is unverified.** The issue cites the write-up as saying Score levels are only weakly calibrated. That line is in the part of the page that came back as a summary, so I can't check it. TypeSafe's own Score page doesn't say it.

**Answers may change from call to call.** The API has no temperature or seed. The docs don't say whether the same question has the same answer twice. The home page mentions "a new sampler", which suggests sampling.

**Credit.** The docs publish the confidence formulas, say plainly that probabilities describe groups and not single answers, and warn that aliases change answers. The model is not trained on customer requests, by the docs' own statement.

## Use in this repo

**As a strategy component (point 1).** Jev could ask a filing typed questions, such as "is the tone of this risk factor section more negative than last year's?" as a Choice. At $0.042 per million tokens, a 10-K of about 50,000 tokens costs about $0.002 to read, by my own estimate of the length. That is cheap enough to read every filing in EDGAR. But the baseline is `loughran-mcdonald-dictionaries.md`, which is free, fixed and has no look-ahead. Jev is worth its cost only if it beats the dictionary on filings after its own training, and that can't be checked without a cut-off.

**Look-ahead without a cut-off (point 2).** `gpt-sentiment-lookahead.md` proposes testing an LLM strategy only after the model's release. Jev 1.14.0 was released on 14 October 2026, so a test window would start then, with no earlier backtest. The recall test of `llm-lookahead-test.md` needs a date-only question and the probabilities of the answer. Jev can take a date-only question as a Choice of up, down or unknown, and it returns the probability of each option. So the test can run, in principle, without log-probabilities. That is my reading of the API, not something TypeSafe documents. Masking (Glasserman and Lin) works with any model, since it changes only the input.

**Checking the calibration (point 3, #109).** Before any probability from Jev sized a position, the project would score it on its own labelled data:

- **Data.** Questions with known answers, from the same kind of text the strategy uses, and dated after the model's release.
- **Scores.** The Brier score and the log score (`proper-scoring-rules.md`), with a reliability plot by probability bin.
- **Baseline.** The base rate, and the dictionary for tone.

Calibration on one kind of question doesn't carry to another, so each strategy's questions need their own check.

**Versions and the ledger (point 4, #7).** A trial records the versioned ID, never `jev-latest`. When a version retires, its trials can't be rerun. The Master Customer Agreement promises only "commercially reasonable efforts to provide advance notice" of changes, and states no support period. A paper trade on a retired version must stop, and its replacement is a new trial with a new test window. The same question may give two answers, so a trial must also record the answers it got. A rerun then compares with those answers, and doesn't call the model again.

**Terms (point 5).** The website terms cover only the site, and say a separate agreement governs the product. That is the Master Customer Agreement. It warns that the service "may produce inaccurate or erroneous output", and makes the customer responsible for checking it. It caps liability at the greater of 12 months' fees and $50. None of the three legal pages mentions publishing results, or use in financial or trading decisions. The website's "intended for visitors located within the United States" line is in the site terms, not the agreement. Reading the agreement before use is the maintainer's decision (#6, #340).

**Against other models (point 6).** A general LLM API can answer the same typed questions, and some return token log-probabilities, which the recall test can use directly. An open-weight model can be pinned and run locally. With a fixed seed, it gives the same answer twice. Its training data is still unknown, but its version never moves. For a backtest, those two properties matter more than speed or cost. So an open-weight model is the better first choice here, and Jev would have to show calibration and stability to replace it.
