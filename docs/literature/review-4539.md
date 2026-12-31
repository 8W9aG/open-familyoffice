# NFT Wash Trading — Quantifying Suspicious Behaviour in NFT Markets

## Citation

Victor von Wachter, Johannes Rude Jensen, Ferdinand Regner and Omri Ross, FC 2022 workshops, proceedings 2023. [NFT Wash Trading — Quantifying Suspicious Behaviour in NFT Markets](https://di.ku.dk/english/research/phd/phd-theses/2023/Car_Victor_PhD_Thesis.pdf#page=110). [DOI](https://doi.org/10.1007/978-3-031-32415-4_20).

## Status

**Planned.** #5064 will measure additional flags on past transactions only.

## Read

On 2026-12-31, AI read the thesis version, chapter C, algorithms and Tables C.1–2. I did not independently label the wallets.

## Summary

**Claim.** Repeated ownership paths can inflate sales volume without transferring economic exposure.

**Method.** Trace chronological sales and transfers for each NFT in 52 large Ethereum collections. Flag cycles and rapid resale chains under 12 hours with dollar prices within 5% of the initial sale.

| Setting | Finding |
| --- | --- |
| January 2018 to 21 November 2021 | 18,117 addresses or 3.93% |
| Flagged sales | 36,385 or 2.04%, including 30,467 cyclical and 5,918 rapid |
| Associated volume | USD 149.5 million or 2.17% |

## Where the claims go beyond the evidence

**Limits.** A cycle does not prove common control. Genuine arbitrage can also complete quickly near the initial price. Reviewing examples and distributions supplies no labelled false-positive rate.

## Use in this repo

**Application.** `open_familyoffice/nft/wash.py` version 1 checks prior sellers over 30 days and repeated pairs. It can detect the closing resale of a multi-wallet cycle. It misses intervening gifts and never relabels the first sale. `docs/analyses/nft-collections.md` reports 27% of Blur volume and 5% of OpenSea volume in 2023. Neither shares the paper’s dates, venues or dollar denominator.
