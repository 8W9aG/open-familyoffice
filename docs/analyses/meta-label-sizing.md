# Sizing by a calibrated probability of a win (#1430)

Run on 2026-12-09 by `scripts/metalabel_study.py`, net of costs and before tax, at the IBKR US stocks venue. The Sharpe ratio is over the bill rate. The method and its settings are in `scripts/metalabel_model.py`. The issue's plan set them before the first run, except the second label below. Every run of a strategy covers the same window, from its first forecast:

- `futures-risk-parity-commodities`: from 2002-03-18 to 2026-12-03, with 7,895 trades in all
- `time-series-momentum-long-nofut`: from 2004-03-01 to 2026-12-03, with 1,689 trades in all
- `commodity-momentum-tsmom`: from 2008-10-01 to 2026-12-04, with 440 trades in all
- `crypto-trend-ma`: from 2020-07-22 to 2026-12-03, with 404 trades in all

The DSR counts the 32 sized runs as trials. *Turnover* is the traded value a year over the capital. *Sharpe before costs* adds each period's trading costs back to its return. *Costs* is the return a year that they took.

A run whose name ends in *spread label* has the label of the issue's plan, which charges a trade its spread only. The others charge it the fee and the spread. The second label came after the first run's results, so the page gives both.

## The runs

| Strategy | Run | Sharpe | Sharpe before costs | p against on/off | A year | Volatility | Worst drawdown | Capital efficiency | Mean gross | Turnover a year | Costs a year | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `futures-risk-parity-commodities` | on/off | +0.54 | +0.78 | – | +5.3% | 6.8% | -20.6% | +3.6% | 1.00 | 0.73 | 1.62% | – |
| `futures-risk-parity-commodities` | #1429 sized | +0.55 | +0.76 | 0.83 | +7.1% | 10.3% | -30.0% | +3.5% | 1.59 | 0.72 | 2.14% | – |
| `futures-risk-parity-commodities` | filter | +0.33 | +0.63 | <0.01 | +3.8% | 6.5% | -20.6% | +2.3% | 0.91 | 4.23 | 1.96% | 0.00 |
| `futures-risk-parity-commodities` | kelly | -0.30 | +0.37 | <0.01 | +1.6% | 0.5% | -2.2% | -3.0% | 0.05 | 0.73 | 0.33% | 0.00 |
| `futures-risk-parity-commodities` | venn-abers | -0.09 | +0.53 | <0.01 | +1.7% | 0.8% | -2.9% | -0.8% | 0.09 | 1.31 | 0.49% | 0.00 |
| `futures-risk-parity-commodities` | epistemic | -0.40 | +0.35 | <0.01 | +1.5% | 0.7% | -3.0% | -4.0% | 0.07 | 1.17 | 0.50% | 0.00 |
| `futures-risk-parity-commodities` | filter, spread label | +0.33 | +0.63 | <0.01 | +3.8% | 6.5% | -20.6% | +2.3% | 0.91 | 4.23 | 1.96% | 0.00 |
| `futures-risk-parity-commodities` | kelly, spread label | -0.30 | +0.37 | <0.01 | +1.6% | 0.5% | -2.2% | -3.0% | 0.05 | 0.73 | 0.33% | 0.00 |
| `futures-risk-parity-commodities` | venn-abers, spread label | -0.09 | +0.53 | <0.01 | +1.7% | 0.8% | -2.9% | -0.8% | 0.09 | 1.31 | 0.49% | 0.00 |
| `futures-risk-parity-commodities` | epistemic, spread label | -0.40 | +0.35 | <0.01 | +1.5% | 0.7% | -3.0% | -4.0% | 0.07 | 1.17 | 0.50% | 0.00 |
| `time-series-momentum-long-nofut` | on/off | +0.52 | +0.57 | – | +6.0% | 8.3% | -15.3% | +5.0% | 0.87 | 3.27 | 0.38% | – |
| `time-series-momentum-long-nofut` | #1429 sized | +0.56 | +0.62 | 0.75 | +4.5% | 4.9% | -7.1% | +5.1% | 0.54 | 3.00 | 0.28% | – |
| `time-series-momentum-long-nofut` | filter | +0.44 | +0.49 | 0.06 | +5.1% | 7.9% | -14.9% | +4.3% | 0.80 | 3.84 | 0.44% | 0.00 |
| `time-series-momentum-long-nofut` | kelly | +0.13 | +0.23 | <0.01 | +1.9% | 1.0% | -2.9% | +1.5% | 0.08 | 0.60 | 0.10% | 0.00 |
| `time-series-momentum-long-nofut` | venn-abers | +0.23 | +0.32 | <0.01 | +2.2% | 1.5% | -3.6% | +2.5% | 0.14 | 1.02 | 0.14% | 0.00 |
| `time-series-momentum-long-nofut` | epistemic | +0.12 | +0.21 | <0.01 | +2.0% | 1.2% | -3.3% | +1.5% | 0.09 | 0.74 | 0.11% | 0.00 |
| `time-series-momentum-long-nofut` | filter, spread label | +0.44 | +0.49 | 0.06 | +5.1% | 7.9% | -14.9% | +4.3% | 0.80 | 3.84 | 0.44% | 0.00 |
| `time-series-momentum-long-nofut` | kelly, spread label | +0.13 | +0.23 | <0.01 | +1.9% | 1.0% | -2.9% | +1.5% | 0.08 | 0.60 | 0.10% | 0.00 |
| `time-series-momentum-long-nofut` | venn-abers, spread label | +0.23 | +0.32 | <0.01 | +2.2% | 1.5% | -3.6% | +2.5% | 0.14 | 1.02 | 0.14% | 0.00 |
| `time-series-momentum-long-nofut` | epistemic, spread label | +0.12 | +0.21 | <0.01 | +2.0% | 1.2% | -3.3% | +1.5% | 0.09 | 0.74 | 0.11% | 0.00 |
| `commodity-momentum-tsmom` | on/off | +0.09 | +0.29 | – | +1.9% | 9.8% | -50.8% | +1.6% | 0.57 | 1.28 | 1.91% | – |
| `commodity-momentum-tsmom` | #1429 sized | +0.24 | +0.41 | 0.23 | +2.7% | 5.7% | -25.1% | +4.9% | 0.28 | 0.80 | 0.99% | – |
| `commodity-momentum-tsmom` | filter | +0.21 | +0.38 | 0.43 | +2.7% | 7.2% | -28.1% | +4.5% | 0.33 | 0.92 | 1.21% | 0.00 |
| `commodity-momentum-tsmom` | kelly | +0.39 | +0.58 | 0.13 | +1.8% | 1.0% | -1.8% | +10.5% | 0.04 | 0.16 | 0.17% | 0.00 |
| `commodity-momentum-tsmom` | venn-abers | +0.36 | +0.54 | 0.15 | +1.9% | 1.3% | -3.2% | +8.8% | 0.05 | 0.21 | 0.24% | 0.00 |
| `commodity-momentum-tsmom` | epistemic | +0.36 | +0.54 | 0.17 | +1.8% | 1.0% | -1.8% | +9.3% | 0.04 | 0.18 | 0.19% | 0.00 |
| `commodity-momentum-tsmom` | filter, spread label | +0.21 | +0.38 | 0.43 | +2.7% | 7.2% | -28.1% | +4.5% | 0.33 | 0.92 | 1.21% | 0.00 |
| `commodity-momentum-tsmom` | kelly, spread label | +0.39 | +0.58 | 0.13 | +1.8% | 1.0% | -1.8% | +10.5% | 0.04 | 0.16 | 0.17% | 0.00 |
| `commodity-momentum-tsmom` | venn-abers, spread label | +0.36 | +0.54 | 0.15 | +1.9% | 1.3% | -3.2% | +8.8% | 0.05 | 0.21 | 0.24% | 0.00 |
| `commodity-momentum-tsmom` | epistemic, spread label | +0.36 | +0.54 | 0.17 | +1.8% | 1.0% | -1.8% | +9.3% | 0.04 | 0.18 | 0.19% | 0.00 |
| `crypto-trend-ma` | on/off | -1.12 | +0.91 | – | -48.2% | 50.3% | -99.6% | -95.7% | 0.59 | 67.12 | 100.74% | – |
| `crypto-trend-ma` | #1429 sized | -0.61 | +1.27 | 0.07 | -14.3% | 25.2% | -83.7% | -55.6% | 0.28 | 33.00 | 47.37% | – |
| `crypto-trend-ma` | filter | -1.13 | +0.88 | 0.47 | -48.4% | 50.1% | -99.6% | -98.6% | 0.58 | 66.32 | 99.70% | 0.00 |
| `crypto-trend-ma` | kelly | -1.19 | +0.42 | 0.73 | -0.4% | 2.9% | -17.7% | -148.5% | 0.02 | 2.89 | 4.65% | 0.00 |
| `crypto-trend-ma` | venn-abers | -1.29 | +0.43 | 0.36 | -3.8% | 5.3% | -32.2% | -149.6% | 0.05 | 5.71 | 9.06% | 0.00 |
| `crypto-trend-ma` | epistemic | -1.09 | +0.48 | 0.89 | -1.1% | 3.8% | -17.7% | -134.5% | 0.03 | 3.77 | 5.98% | 0.00 |
| `crypto-trend-ma` | filter, spread label | -1.12 | +0.91 | – | -48.2% | 50.3% | -99.6% | -95.7% | 0.59 | 67.12 | 100.74% | 0.00 |
| `crypto-trend-ma` | kelly, spread label | -1.11 | +0.71 | 0.95 | -0.8% | 3.5% | -19.1% | -114.1% | 0.03 | 4.07 | 6.34% | 0.00 |
| `crypto-trend-ma` | venn-abers, spread label | -1.20 | +0.69 | 0.51 | -4.5% | 6.3% | -38.0% | -119.3% | 0.06 | 7.59 | 11.74% | 0.00 |
| `crypto-trend-ma` | epistemic, spread label | -0.96 | +0.81 | 0.30 | -0.9% | 4.1% | -18.4% | -98.7% | 0.04 | 4.67 | 7.21% | 0.00 |

## The forecasts

| Strategy | Test trades | Win rate | Log loss, calibrated | Log loss, raw | Log loss, constant | Brier loss, calibrated | Brier loss, raw | Brier loss, constant | p against constant | Mean p1 − p0 | Mean ensemble spread |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `futures-risk-parity-commodities` | 7,734 | 54.2% | 0.6980 | 0.7015 | 0.6901 | 0.5044 | 0.5073 | 0.4969 | <0.01 | 0.014 | 0.058 |
| `futures-risk-parity-commodities`, spread label | 7,734 | 54.2% | 0.6980 | 0.7015 | 0.6901 | 0.5044 | 0.5073 | 0.4969 | <0.01 | 0.014 | 0.058 |
| `time-series-momentum-long-nofut` | 1,534 | 58.8% | 0.6938 | 0.6958 | 0.6791 | 0.4993 | 0.5013 | 0.4860 | <0.01 | 0.033 | 0.100 |
| `time-series-momentum-long-nofut`, spread label | 1,534 | 58.8% | 0.6938 | 0.6958 | 0.6791 | 0.4993 | 0.5013 | 0.4860 | <0.01 | 0.033 | 0.100 |
| `commodity-momentum-tsmom` | 284 | 54.9% | 0.7057 | 0.7524 | 0.6978 | 0.5103 | 0.5497 | 0.5042 | 0.79 | 0.074 | 0.133 |
| `commodity-momentum-tsmom`, spread label | 284 | 54.9% | 0.7057 | 0.7524 | 0.6978 | 0.5103 | 0.5497 | 0.5042 | 0.79 | 0.074 | 0.133 |
| `crypto-trend-ma` | 253 | 20.9% | 0.5421 | 0.5530 | 0.5169 | 0.3513 | 0.3658 | 0.3339 | 0.03 | 0.053 | 0.113 |
| `crypto-trend-ma`, spread label | 253 | 22.9% | 0.5495 | 0.5888 | 0.5446 | 0.3610 | 0.3996 | 0.3582 | 0.45 | 0.047 | 0.126 |

Reliability: in each group of a fifth of the test trades, the mean calibrated forecast, then the share that won.

| Strategy | Group 1 | Group 2 | Group 3 | Group 4 | Group 5 |
| --- | --- | --- | --- | --- | --- |
| `futures-risk-parity-commodities` | 47.8% → 55.8% | 53.3% → 56.0% | 54.7% → 54.0% | 56.0% → 52.3% | 59.7% → 52.9% |
| `futures-risk-parity-commodities`, spread label | 47.8% → 55.8% | 53.3% → 56.0% | 54.7% → 54.0% | 56.0% → 52.3% | 59.7% → 52.9% |
| `time-series-momentum-long-nofut` | 48.5% → 57.7% | 56.1% → 66.4% | 58.1% → 55.6% | 61.3% → 57.0% | 68.1% → 57.3% |
| `time-series-momentum-long-nofut`, spread label | 48.5% → 57.7% | 56.1% → 66.4% | 58.1% → 55.6% | 61.3% → 57.0% | 68.1% → 57.3% |
| `commodity-momentum-tsmom` | 33.7% → 47.4% | 42.5% → 52.6% | 50.9% → 50.0% | 58.9% → 66.7% | 70.3% → 57.9% |
| `commodity-momentum-tsmom`, spread label | 33.7% → 47.4% | 42.5% → 52.6% | 50.9% → 50.0% | 58.9% → 66.7% | 70.3% → 57.9% |
| `crypto-trend-ma` | 16.1% → 27.5% | 19.0% → 32.0% | 20.7% → 13.7% | 25.1% → 12.0% | 32.8% → 19.6% |
| `crypto-trend-ma`, spread label | 18.8% → 31.4% | 21.7% → 26.0% | 23.2% → 19.6% | 25.9% → 16.0% | 32.8% → 21.6% |

## What it shows

I wrote this section by hand. The tables above come from the script. Except where I say so, the numbers are those of the label with the fee and the spread.

**The result: no sizing helped, so none goes into the rule language.** The plan's rule was a higher Sharpe ratio than both on/off and `filter` in at least 3 of the 4 strategies. The log loss also had to be better than the constant forecast's there. `kelly` and `venn-abers` have the higher ratio in 1 of 4, and `epistemic` in 2 of 4. One of those two is crypto, where every run loses money. The log loss is worse than the constant forecast's in all 4. With the planned label, the counts are 2, 1 and 2 of 4, and the log loss is again worse in all 4.

- **The model has no skill on these trades.** A constant forecast of the win rate to date beats the calibrated one in every strategy. The p-value is 0.03 or below in three of them. In futures risk parity, the trades with the highest forecasts won 52.9% of the time, and those with the lowest won 55.8%. The 8 price features don't tell which trades of these rules pay.
- **Calibration improved the probabilities, but not enough to make money.** The Venn-Abers probability has a lower log loss and Brier loss than the raw score in all 4 strategies. It moves an overconfident score towards the win rate. It can't add information that the score doesn't have. No run sized by the raw score, so this study doesn't measure what calibration alone did to the returns.
- **The uncertainty measures gave no clear gain.** `epistemic` has a higher Sharpe ratio than `venn-abers` in crypto only, about the same in commodity momentum, and a lower one in the other two. A penalty on uncertainty shrinks a position whose edge is already wrong.
- **Smaller positions pay more costs for each unit held.** In futures risk parity, `kelly` holds a mean gross of 0.05 and pays 0.33% a year. On/off holds 1.00 and pays 1.62%. But costs don't explain the result. Before costs, the three continuous sizings are still below on/off in 3 of the 4 strategies.
- **Commodity momentum is the exception, and it is weak evidence.** The three continuous sizings have Sharpe ratios of 0.36 to 0.39, against 0.09 on/off. The p-values of the differences are 0.13 to 0.17, on 284 test trades, and they hold a mean gross of 0.04 to 0.05. Their return a year is 1.8% to 1.9%, no more than on/off's 1.9%.
- **The simpler sizing of #1429 did better.** In these windows its Sharpe ratio is above on/off's in all 4 strategies, and above every sizing of the model in 3 of 4. None of its differences from on/off has a p-value below 0.05.

**Against Meyer, Barziy and Joubert (2023).** I didn't read the paper, which is behind a login. A co-author's [post](https://www.linkedin.com/posts/jacquesjoubert_meta-labeling-calibration-and-position-sizing-activity-7039983010598801408-7Y96) gives its abstract. It says that calibration "significantly improved" fixed position sizing methods, and that methods which estimate their functions from the training data gained no significant advantage. This study can't confirm or reject that, because it has no run on the uncalibrated score. It shows an earlier problem: here the second model has no skill to calibrate. The review of the paper is #1434.

**Limits.** These limits apply to every number above.

- **The second label came after the first results.** The plan's label left out the venue's fee, which is 90 bp a fill for crypto. Both labels are above, and the conclusion is the same with each. For the other three strategies the two labels give almost the same runs.
- **The DSR says little here.** Its variance is over 32 runs of four different strategies, and crypto's large losses widen it. So the ratio that a run must beat is very high, and each DSR is near 0. The comparison with on/off is the better test.
- **The trades are not independent.** Trades that open on one day share the market's move, and Venn-Abers assumes exchangeable trades. The reliability tables show how far the forecasts are from the outcomes.
- **Two strategies of #1429 had too few trades:** `pre-fomc-drift` with 261 and `equity-premium-timing` with 83, against the 300 that the plan asked for.
- **One model, one feature set.** Other features, such as macro series, could have skill. Each would be a new trial, and needs its own reason before the test.
