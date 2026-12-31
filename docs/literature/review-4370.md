# Summoning the Oracle to Slay It — Mitigating Look-Ahead Bias in Financial Backtesting with Large Language Models

## Citation

Weixian Waylon Li, Mengyu Wang and Tiejun Ma, University of Edinburgh. [FinCAD code](https://github.com/waylonli/FinCAD). Preprint, [arXiv 2605.24564v2](https://arxiv.org/pdf/2605.24564v2), 29 Aug 2026. [Summoning the Oracle to Slay It — Mitigating Look-Ahead Bias in Financial Backtesting with Large Language Models](https://arxiv.org/abs/2605.24564v2).

## Status

**planned**. #5055 will compare leakage controls with performance on later dates.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the decoding equation, benchmarks, ablations and portfolio setup. It did not rerun the study or inspect every figure.

## Summary

FinCAD learns a prompt that elicits remembered outcomes. A directional confidence probe sets a strength for each company and date. The decoder increases contextual logits and subtracts the scaled prior logits. The authors compare long-only trading decisions with ordinary decoding on Nvidia, Microsoft, Apple, Netflix and Amazon.

| Setting | Finding |
| --- | --- |
| Five models with 7–14 billion parameters, 2010–20 | Largest model-level mean return correction of −67.1% |
| 2025, three larger models | Mean Sharpe change within 0.10 and returns within $8,000 of baseline |
| Eleven-model leaderboard | Average rank correlation across subsets rises from 0.779 to 0.846 |

## Where the claims go beyond the evidence

**A lower return need not mean less leakage.** Subtracting a prior can erase valid company knowledge. The five companies are conspicuous survivors. One later year cannot separate that selection effect from market conditions.

**Access matters.** FinCAD needs token scores and control over decoding. It requires no update to weights. A text-only model endpoint cannot implement the method from final answers alone.

## Use in this repo

**Keep a genuine forward test.** Compare standard, masked and adjusted calls for the same dates. Freeze the prior prompt before evaluation. Record the extra forward pass per token and the probe in the cost calculation.

**Test alongside the existing warning.** Compare with `docs/literature/llm-lookahead-test.md`. Neither lower historical returns nor higher rank correlation justifies clearing the leakage warning in `open_familyoffice/evaluation/verdict.py`.
