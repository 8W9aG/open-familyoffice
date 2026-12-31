# Learning to Trade Efficiently with Financial World Models

## Citation

Humzah Merchant and Randall Balestriero (Brown), Bradford Levy (Chicago). Booth, the Center for Applied AI and Chookaszian supported the work. The title page says 25 December, a day after the arXiv stamp. Preprint, [arXiv 2612.41421v1](https://arxiv.org/pdf/2612.41421v1), 24 Dec 2026. [Learning to Trade Efficiently with Financial World Models](https://arxiv.org/abs/2612.41421v1).

## Status

**planned**. #5055 will compare predictive representations with simpler models at equal cost.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the training design, cost model, yearly performance, tables 4–5 and limitations. The printed code address loses separators during extraction. It did not rerun the study or inspect every figure.

## Summary

LeJEPA-WM encodes one-second Market-1T quotes and trades, predicts frozen representations and optimizes a small trading layer for net Sharpe. The study uses US common stocks at $5 or more. Positions last 15 minutes with a market ETF hedge. Entry and exit costs scale quoted spreads by the day’s effective-to-quoted spread ratio.

| Setting | Finding |
| --- | --- |
| 2015–24, rolling training | Five prior years per test. Three seeds for 2014 tuning |
| Liquid subset | At least $10 million daily volume on average, $1 billion capitalization and trades in at least 20% of minute bars |
| Liquid stocks, annual returns | World model 14.25%, frozen return predictor 10.49%, direct Sharpe training 11.43% |
| Same portfolios, daily-return Sharpe | 5.93, 6.84 and 2.54 respectively |
| Full sample Sharpe | 8.07, 7.38 and 4.22 respectively |

## Where the claims go beyond the evidence

**The ranking depends on the metric.** The frozen return predictor beats the world model on liquid-stock daily Sharpe. Training efficiency at a given compute budget cannot imply dominance on every metric.

**The decline has competing explanations.** All three paths flatten after 2021. Competition, regime changes and retrospective architecture selection can each contribute. The authors cannot identify the cause. The spread model cannot establish market impact for a larger order.

## Use in this repo

**Test frequency as a separate choice.** `registry/datasets/yahoo-finance.yaml` cannot reconstruct the original quote stream. Compare hourly and daily versions against lagged linear regression and direct Sharpe training on the same dates and costs. Include representation training in the compute budget.

**Prevent clock leakage.** Use the full-day spread ratio only for retrospective costing. At decision time use prior estimates. Report later-year returns separately and register each architecture in `open_familyoffice/evaluation/trials.py`.
