# When Do Prophets Profit in Prediction Markets?

## Citation

Anri Gu, Alec Sun and Haifeng Xu (Chicago), Nicole Kagan (Kalshi Research) and Jibang Wu (NYU Shanghai). Preprint, [arXiv 2607.06166v4](https://arxiv.org/pdf/2607.06166v4), 10 Dec 2026. [When Do Prophets Profit in Prediction Markets?](https://arxiv.org/abs/2607.06166v4).

## Status

**planned**. #1753 will report contract forecast scores alongside market scores.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the betting rule, decomposition, historical tests, live pilot and sensitivity analysis. It did not rerun the study or inspect every figure.

## Summary

For a convex score generator G, the position equals the gradient at the forecast minus the gradient at market prices. Negative components buy the complementary outcome. Quadratic scoring gives twice the probability difference. Under sufficient liquidity the expected payoff combines relative forecast skill with a divergence term. The authors compare five heuristics and pilot the rule on Kalshi.

| Setting | Finding |
| --- | --- |
| Table 3, GPT-5.5 B, 842 events | Brier score gap −15.4 and divergence +32.2 produce +16.8% return on cost |
| One-month live pilot, $200 initial capital | +$160.67 including open positions, +$56.32 from closed or settled markets |
| Symmetric removal of three extremes per side | +24.2% return |
| Annualized pilot Sharpe | 95% block bootstrap interval from −0.89 to 7.69 |

## Where the claims go beyond the evidence

**Profit alone cannot establish skill.** The divergence term can outweigh a negative score gap. Historical comparisons assume no price impact. The authors warn that open marks account for 65% of the pilot profit. Removing the three best markets alone reverses the sign.

**Liquidity conditions matter.** Discrete sizes, spreads and fees can consume the theoretical edge. The theorem does not guarantee gains under arbitrary caps or rebalancing.

## Use in this repo

**Keep two ledgers.** Pair the forecast and market scores in `open_familyoffice/evaluation/stats/scoring.py` with fills from `open_familyoffice/betting/event_replay.py`. Align the sign because a smaller Brier loss is better. Use the executable side, include fees and lock capital until release.

**Test the sizing separately.** Compare equal stakes with quadratic positions on identical timestamped forecasts. Group uncertainty by event (#2144). A replay without saved forecasts cannot recover the original decisions.
