# The Reliability Horizon — A Temporal Stress Test for Forecast Recalibration

## Citation

Adarsh Agrawal, Stony Brook University. Extended author version for the NeurIPS 2026 FMTS workshop. Preprint, [arXiv 2612.37000v1](https://arxiv.org/pdf/2612.37000v1), 14 Nov 2026. [The Reliability Horizon — A Temporal Stress Test for Forecast Recalibration](https://arxiv.org/abs/2612.37000v1).

## Status

**planned**. #1753 will compare prediction scores against market prices.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the screening protocol, venue comparisons, validation tables and sensitivity checks. It did not rerun the study or inspect every figure.

## Summary

Agrawal compares the same events across lead times. Cross-fitted calibration must improve reliability, preserve decision utility and survive later validation. The model tiers form one Holm family. Smoother Platt and beta transformations reduce log loss penalties without changing the deployment decision.

| Setting | Finding |
| --- | --- |
| Polymarket, one day to six months | 633 of 1,481 markets cover all horizons. No detectable worsening |
| Kalshi, 183 retrospective markets | Reliability gain 0.0387, 95% interval 0.0198–0.0591 |
| Kalshi, 67 later events | Gain 0.0312, interval 0.0094–0.0548 |
| Nine language models | Smallest raw p-value 0.0498, adjusted 0.1494. No confirmation on 111 later events or 312 prospective outcomes |

## Where the claims go beyond the evidence

**Selection uses future information.** The $100,000 Polymarket volume requirement uses eventual activity. Balancing horizons addresses changing membership within that universe. It cannot reveal the result for markets with lower volume. Lack of detectable change leaves small effects unresolved.

## Use in this repo

**Preserve the raw forecast.** Use `open_familyoffice/evaluation/stats/scoring.py` for paired Brier and log scores at fixed lead times. Add decision loss at the intended action threshold. A lower calibration error can still change the wrong decisions.

**Use a second clock.** Group related contracts by event as in #2144. Fit only on earlier resolutions, then check on later events using volume known at prediction time. Keep the unadjusted rule when evidence is inconclusive.
