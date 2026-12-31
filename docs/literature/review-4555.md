# Predicting the Success of New Crypto-Tokens — The Pump.fun Case

## Citation

Giulio Marino (Pisa and INFN), Manuel Naviglio and Fabrizio Lillo (Scuola Normale Superiore), and Francesco Tarantelli (Bologna). Preprint, [arXiv 2602.14860v1](https://arxiv.org/pdf/2602.14860v1), 16 Feb 2026. [Predicting the Success of New Crypto-Tokens — The Pump.fun Case](https://arxiv.org/abs/2602.14860v1).

## Status

**planned**. #4559 will measure monthly graduation rates. The study gives an earlier comparison.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the curve, wallet rankings, test periods and limitations. It did not rerun the study or inspect every figure.

## Summary

The authors parse Solana transactions and estimate graduation frequency within reserve bins. They compare these rates with estimates conditional on prior participation by successful wallets and creators. They rank wallets using early profits and test them later in the month.

| Setting | Finding |
| --- | --- |
| 1 September to 1 October 2025 | 655,770 launches, 243,123 creator addresses and 4,338 graduations |
| Curve completion | 115 virtual SOL including 30 initial SOL, leaving 85 SOL for PumpSwap |
| Creator ranking | First half of September for selection, next two weeks for evaluation |

## Where the claims go beyond the evidence

**Check the denominator.** The authors report about 0.63%. Dividing their counts gives 0.66%. A different filter could explain this gap.

**Timing matters.** A top trader must enter before the forecast. Knowing the final list of wallets would leak the outcome. The illustrative trade omits fees and gas. It cannot establish a net gain after impact.

## Use in this repo

**Match the event.** `docs/analyses/pumpfun.md` counts 26,767 graduations among 939,612 launches from 9 August through 1 September 2026. Separate Mayhem Mode before comparing its 2.8% with 2025.

**Test the label only.** Freeze wallet rankings at a cutoff and compare subsequent calibration against reserve bins alone. Keep the first trade timestamp. `open_familyoffice/memecoins/curve.py` accounts for fees and impact that a graduation forecast misses. The project treats these tokens as data only.
