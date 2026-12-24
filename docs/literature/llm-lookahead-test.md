# Detecting Lookahead Bias in LLM Forecasts

**Citation.** Zhenyu Gao, Wenxi Jiang and Yutong Yan (Department of Finance, CUHK Business School, The Chinese University of Hong Kong). "Detecting lookahead bias in LLM forecasts". [arXiv:2512.23847](https://arxiv.org/abs/2512.23847) v2, 12 June 2026, first posted 29 December 2025. It was first circulated as "A test of lookahead bias in LLM forecasts". Preprint, no venue given. Returns come from CRSP and Compustat, headlines from a scrape of Bloomberg News, and earnings calls from Thomson Reuters StreetEvents. The model is Meta's Llama-3.3-70B. The paper links a `CLAUDE.md` file that specifies its procedure. I didn't download it, and this page relies only on the paper. No funding is disclosed.

**Status.** **Planned.** `gpt-sentiment-lookahead.md` proposes that an LLM strategy here be tested only after the model's release, which the maintainer has yet to decide. This paper gives a check to run inside the training window as well. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the arXiv PDF, v2, 52 pages. I extracted the text. I read the abstract, the introduction, Section 2.1, Sections 3.1 and 3.2 on the data and setup, and the conclusion, in the source's own text. I read the proof in Section 2.2 and the results tables only in part, and didn't see the figures.

## Summary

**Claim.** A prompt with only a firm's name, ticker and a date shows whether an LLM recalls what happened to that firm on that date. Where it does, the LLM's forecasts from news are more accurate, which shows memorised outcomes leaking into them. The recall vanishes after the model's training cut-off.

**Method.**

- **The recall query.** Send the model the firm's name, ticker and date, and nothing else. Read the probabilities of its first answer token: up, down or unknown. The Lookahead Propensity is $\mathrm{LAP} = P_{up} + P_{down}$. Near 1, the model claims to know the outcome. Near 0, it abstains.
- **The test.** Regress the realised outcome on the LLM's forecast, LAP, and their product. A positive coefficient on the product is a one-sided test that memorised content enters the forecast.
- **Model.** Llama-3.3-70B, with a stated cut-off of December 2023. An open-weight model, so first-token probabilities are available.
- **Application 1.** Lopez-Lira and Tang's (2023) headline sentiment, predicting next-day returns. 91,357 Bloomberg headlines on 1,587 firms, January 2012 to December 2023, and 7,568 headlines in 2024 after the cut-off.
- **Application 2.** Earnings-call transcripts predicting capital expenditure two quarters ahead, after Jha, Qian, Weber and Yang (2024). 106,994 firm-quarters from 2006 to 2020, and 6,744 after the cut-off.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Headlines, in sample | next-day return per step of the LLM signal | 0.21% |
| Headlines, in sample | gain in the LLM's effect per standard deviation of LAP | 0.067 points, about 32% |
| Headlines, in sample | recall query's direction alone, predicting returns | t = 3.53 |
| Headlines, in 2024 | largest LAP of 7,806 queries | below 10⁻⁴ |
| Headlines, in 2024 | the LLM × LAP coefficient | not significant |
| Earnings calls, in sample | the LLM × LAP coefficient | t = 2.01 |
| Earnings calls, in sample | gain in the LLM's effect per standard deviation of LAP | about 12% |
| Kodak, 29 July 2020, recall query only | probability of "up" | about 0.9999 |

## Where the claims go beyond the evidence

**The post-cutoff test can hardly fail.** After the cut-off, LAP is almost exactly zero: below 10⁻⁴ for every query in 2024. The product of the forecast and a near-zero LAP has almost no variance, so its coefficient can't be significant. That LAP falls to zero is real evidence. But the interaction "losing significance" adds little to it.

**The test is one-sided.** A positive coefficient shows contamination. A zero coefficient doesn't show its absence, because memorised content can enter in ways that LAP doesn't measure. The authors call it "a one-sided diagnostic".

**One model.** Every result uses Llama-3.3-70B. The test needs first-token probabilities, which closed models give only in part, through their APIs. The paper doesn't show the test on a closed model.

**LAP measures recall of a direction.** The query asks whether the stock went up or down. A model can recall the event without the direction, or recall a different horizon. So LAP is a lower bound on what the model knows about that firm-date.

**Credit.** The authors state that the test is one-sided, and that evaluation only after the cut-off removes the bias. Their recall query alone, with no headline, predicts returns (t = 3.53), which is a strong and direct sign of memorisation. They run it on two tasks.

## Use in this repo

**What the test finds (point 1).** On Llama-3.3-70B, memorised outcomes raise the apparent power of a headline signal by about a third, inside the training window. That is the look-ahead that `gpt-sentiment-lookahead.md` couldn't separate from distraction. This paper measures it directly, and finds it real.

**Running it in the harness (point 2).** The test could run as a check on any LLM strategy, with three needs:

- **First-token probabilities** for the answer labels. Open-weight models give them, and some APIs give the top few. A strategy whose model gives none can't run the test.
- **One recall query per firm-date** the strategy trades. That costs one short prompt per trade, which the authors call "cost-efficient".
- **A regression with the product term,** on the backtest's own forecasts and outcomes.

A positive coefficient would reject the backtest inside the training window. A zero coefficient wouldn't clear it, because the test is one-sided. So the rule from `gpt-sentiment-lookahead.md` still stands: the verdict should rest on dates after the model's release. The look-ahead oracle (`open_familyoffice/evaluation/oracle.py`) checks the feed's dates, and can't run this test. The test would be a new check, and a change to the verdict is the maintainer's decision.

**Against masking and Look-Ahead-Bench (point 3).** Glasserman and Lin mask names in the input and compare returns. That measures look-ahead and distraction together, and can't hide the event. This paper asks the model directly what it recalls, which separates the two. Benhenda's Look-Ahead-Bench (arXiv 2601.13770) is a benchmark, which I haven't read. I'd review it at medium priority, after this page. That is a question for the maintainer.

**Several LLMs in the trial ledger (point 4, #7).** Each model has its own cut-off and its own memory. A strategy run on three models is three trials, and each needs its own test window after its own release. In my reading, picking the model with the best backtest inside its window may pick the one that remembers most. So the ledger should count each model as a trial, and the test window should start after the latest release of the models tried.
