# Are Calibrated Decision Models Calibrated on Markets?

**Citation.** Jakub Zając and Michał Dyrek (AGH University of Krakow). "Are Calibrated Decision Models Calibrated on Markets? Geolocated News, Markov Switching and a System One Model for Nasdaq-100 Allocation". Preprint, [arXiv 2611.26716](https://arxiv.org/abs/2611.26716), v1, 19 November 2026, q-fin.ST, 14 pages. No venue given. The text names no code repository, and no funding. It states that every request to Jev, and every response, is cached. The news data are GDELT's.

**Status.** **Not applicable**, for now. No code in the repo uses Jev, sizes positions by Kelly, or recalibrates a model's probabilities. Two of its methods carry over to any future strategy that uses a language model's probabilities, as *Use in this repo* sets out.

**Read.** Read on 2026-11-29 from the arXiv PDF, 14 pages, with a text layer. I read the abstract, the knowledge probe, the test sample and the recalibration methods in the source's own text. I also read the results, and the discussion with its limitations. I read the tables only where the text quotes them, and the figures only from their captions. I didn't read the Markov model's estimation details or the geographic pipeline closely.

## Summary

**Claim.** Jev, a decision model said to be calibrated on benchmarks, is miscalibrated on a market question. It overstates the chance of a Nasdaq-100 decline by about ten points. A one-parameter shift to the historical base rate removes the offset, while standard recalibration makes the forecasts worse. Calibration matters for allocation when it is poor, but a lower calibration error does not by itself give a better portfolio.

**Method.**

- **The question.** Every Friday, will the Nasdaq-100 close lower four weeks later? The second question is whether it will close more than 10% lower.
- **The models.**
  - A two-regime Markov-switching model, estimated from 1990, with or without GDELT conflict features in its transition probabilities.
  - Jev (`typesafe/jev-1.14-20261014`), given prices, weekly headlines or geolocated news features.
  - A combination of the two.
- **The knowledge probe.** Jev's training cut-off is not published. The authors ask whether paired true and false statements about market events are true. The gap in its answers is 0.88 for 2022, and 0.21 to 0.45 for August to November 2024. It is −0.08 and 0.01 for January and April 2025. So Jev is tested only from January 2025: 85 to 88 weeks with known outcomes.
- **Recalibration.** Platt scaling and isotonic regression, each fitted on past pairs with known outcomes. The prior shift instead moves the mean of Jev's past forecasts, in logits, to the index's historical base rate since 1990. It uses no outcomes from the test period.
- **Allocation.** Weekly half-Kelly between QQQ and T-bills, clipped to [0, 1], with 5 basis points per unit of turnover, against buy-and-hold.
- **Statistics.** Diebold–Mariano tests on the Brier score and log-loss, and a block bootstrap for the difference in Sharpe ratio.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Markov model, 1,771 weeks from 1992 | Brier score, against climatology | 0.232 against 0.233 (DM p = 0.81) |
| Markov model, a decline of more than 10% | AUC, log-loss against climatology | 0.81, 0.152 against 0.191 (p = 0.006) |
| Raw Jev, 2025–2026 | mean forecast, observed frequency | 0.45–0.48, 37.5%–37.9% |
| Raw Jev, 2025–2026 | ECE, AUC | 0.08–0.10, 0.45–0.56 |
| Jev after the prior shift | ECE, Brier against climatology | 0.009–0.015, 0.234–0.236 against 0.235 |
| Jev after Platt or isotonic recalibration | Brier score | 0.246–0.280, worse than climatology |
| Raw Jev, a decline of more than 10% | mean forecast, base rate | 0.16–0.24, 0.042 |
| Half-Kelly, raw Markov, 1999–2026 | annual return, Sharpe ratio, maximum drawdown | 12.2%, 0.60, −56% |
| Buy-and-hold QQQ, 1999–2026 | the same | 10.7%, 0.46, −83% |
| The difference in Sharpe ratio | 95% interval | +0.14, [−0.07, +0.38] |
| Half-Kelly, 2025–2026 | raw Jev, Jev after the prior shift, buy-and-hold | 3–7%, 14.5–16.3%, 15.3% a year |

## Where the claims go beyond the evidence

**Twenty-two independent outcomes.** The authors say so themselves: 88 weeks of overlapping four-week windows give about 22 independent outcomes, and the allocation results for 2025–2026 "are only illustrations".

**No skill to calibrate.** No model predicts the direction better than the base rate. So the prior shift's success is a model reduced to climatology, not a model that discriminates. The authors make this point.

**One question, one index, one model version.** The study covers the Nasdaq-100's direction over four weeks, one Jev version, and one test window. The large-decline result comes from one of several horizons and event definitions that the authors tried.

**The full-period gain is not significant.** Half-Kelly on the raw Markov forecasts beat buy-and-hold on the Sharpe ratio by 0.14, with a 95% interval of −0.07 to +0.38. The authors call the gain "not statistically established".

**The headline return is a tie.** The digest's 14.5% after the prior shift is below buy-and-hold's 15.3% in the same period. The prior shift restores buy-and-hold, it does not beat it.

**Credit.** The authors measure Jev's knowledge cut-off rather than assume it, and evaluate only after it. They report their negative results, including the geographic features, and state which results come from a search.

## Use in this repo

**Jev's calibration, measured (#476).** `typesafe-jev.md` found that TypeSafe publishes no calibration measure, and no training cut-off. This paper supplies both, for one question. Its ECE on market outcomes is 0.08 to 0.10, and its knowledge reaches at least November 2024. The offset is the pattern the authors call prevalence shift. A model calibrated on balanced benchmark questions has no reason to know a market event's base rate. That supports `typesafe-jev.md`'s rule that any strategy using Jev must first score it on its own labelled data.

**A knowledge probe as a lookahead guard.** The probe pairs true and false statements about dated events, and reads the date when Jev stops telling them apart. That is a cheap test of a closed model's cut-off. It belongs with `llm-lookahead-test.md`'s tests. The soundness decision lets a strategy that calls a language model be backtested, with a leakage warning. A probe would date the leakage.

**The prior shift is a recalibration for few outcomes.** Platt and isotonic recalibration need outcomes, and with 26 to 87 past pairs they made Jev worse. The prior shift needs only the event's long-run base rate, which an index history gives for free. Take a future strategy that sizes a bet on a model's probability, such as a prediction-market strategy on a language model. It could anchor the model's mean to the base rate first. That is my reading, for a case the paper does not test.

**Calibration is not value.** The best strategy over 1999 to 2026 used the raw Markov forecasts, whose calibration error was higher, because they detected high-risk periods. A lower ECE alone is not a reason to prefer a forecaster. The verdict judges a strategy by its returns, not by the calibration of its signals, which this paper supports.

**No new issue.** Nothing in the repo uses Jev or Kelly sizing yet.
