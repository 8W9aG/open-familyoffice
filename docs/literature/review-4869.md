# QuantitativeFinance-Bench — Benchmarking AI Agents on Real-World Quantitative Finance Tasks

## Citation

Zeyu Cao, Jessica Zhao, Ke Bai and colleagues. The byline lists 29 authors without affiliations. Preprint, [arXiv 2612.44333v1](https://arxiv.org/pdf/2612.44333v1), 28 Dec 2026. [QuantitativeFinance-Bench — Benchmarking AI Agents on Real-World Quantitative Finance Tasks](https://arxiv.org/abs/2612.44333v1).

## Status

**planned**. #5055 will add known-answer checks to an evaluation audit.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on benchmark design, failure attribution, expert review and task examples. It did not rerun the study or inspect every figure.

## Summary

Practitioners write tasks with reference solutions and numerical checks. Agents execute code in isolated containers. Every required assertion must pass. Finance-Zero supplies a single-call comparison. The authors separately classify errors in calculations, conventions and labeling.

| Setting | Finding |
| --- | --- |
| 86 tasks | More than 3,300 assertions across pricing, risk, trading and related work |
| GPT-5.5, first attempt | 42.6% for Finance-Zero and 61.7% for Codex CLI |
| Error classification | 50 initial reviews, then 20 calibration trials across 13 configurations. Cohen’s kappa rises from 0.69 to 0.89 over five rounds |
| Volatility targeting example | Arithmetic averaging gives about 0.213 against a required 0.234 |

## Where the claims go beyond the evidence

**The judge sees repeated refinement.** A small calibration sample guided changes in the rubric. The final agreement on that sample need not transfer to fresh failures. The numerical checks determine success independently.

**Accurate execution differs from discovery.** `docs/literature/quantmodelbench.md` evaluates research process and portfolio results. `docs/literature/autoalphabench.md` asks whether selected signals survive later data. Passing a parity check cannot settle either question.

## Use in this repo

**Test conventions explicitly.** `tests/test_metrics.py` checks annualization and downside signs. `tests/test_portfolios.py` checks weighted targets. `tests/test_volatility_managed.py` checks a fixed target and reduced exposure after higher volatility. None of these examples establishes a universal day-count basis.

**Use known answers.** Reorder assets and require identical portfolio returns. Reverse positions before costs and require a sign reversal. Compare covariance-based volatility with a two-asset calculation, including a perfect hedge. Test leap days separately for each declared day-count basis. These belong in #5055 alongside a test that transposes the wrong axis.
