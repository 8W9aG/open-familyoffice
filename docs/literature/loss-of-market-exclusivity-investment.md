# Loss of market exclusivity and pharmaceutical investment

## Citation

Matthew J. Higgins (Georgia Institute of Technology and NBER), Mathias J. Kronlund (University of Illinois), Ji Min Park, and Joshua Pollet (University of Illinois). *The Role of Assets in Place: Loss of Market Exclusivity and Investment*. National Bureau of Economic Research Working Paper 27588, circulated July 2020, revised August 2020. [DOI 10.3386/w27588](https://doi.org/10.3386/w27588). No public replication code or commercial IMS/IQVIA dataset is released.

## Status

**used.** The Eli Lilly report ([LLY](../tickers/LLY.md)) cites this paper on the patent-cliff mechanism behind Lilly's 2000 to 2009 Prozac drawdown. It also frames today's revenue concentration in tirzepatide and orforglipron.

## Read

Reviewed on 2026-12-25 via NBER bibliographic metadata and indexed academic summaries. Direct HTTP fetch of the NBER landing page returned HTTP 403, so the full PDF and regression tables were not read verbatim. All numerical figures below come from indexed summaries and are marked as unverified against the working paper PDF.

## Summary

- **Claim:** Predetermined cash-flow shocks from drug patent expirations force firms to cut research spending, buybacks, and cash reserves. This happens even when future investment opportunities do not change.
- **Method:** Natural-experiment panel study linking USPTO patent expiration records, generic entry within six months, and IMS/IQVIA drug-level revenues. The authors match those series to Compustat financials for public drug makers.
- **Findings, as the source reports them:**

| Setting | Reported figure |
| --- | --- |
| Matched loss-of-exclusivity (LOE) events (unverified from summary) | 115 events |
| Change in R&D spending over two years after LOE (unverified from summary) | About −25% |
| Corporate payouts and liquidity after LOE (unverified from summary) | Significant drops in stock repurchases and cash balances |
| Capital expenditure response versus R&D (unverified from summary) | Smaller impact on standard capex than on R&D |

## Where the claims go beyond the evidence

- **Working paper without full-text verification here.** Because the NBER server blocked automated retrieval, standard errors, fixed-effects specifications, and robustness checks could not be audited directly.
- **Small event count concentrated in large branded drugs.** One hundred fifteen exclusivity losses across public drug makers provide limited power for cross-sectional asset pricing tests or out-of-sample trading rules.
- **Exogeneity of generic timing.** Patent litigation, settlements, authorized generics, and lifecycle extensions (such as new formulations) mean exclusivity loss is partly endogenous to management strategy rather than purely predetermined.
- **No equity return trading rule.** The study tests corporate finance pecking-order predictions (R&D, buybacks, cash) rather than net-of-cost stock return predictability around patent cliffs.

## Use in this repo

- **Explains `LLY`'s secular boom-bust cycles.** Directly connects to `LLY`'s −68.24% drawdown from 2000 to 2009 after the Prozac patent invalidation. It also frames today's concentration risk where tirzepatide and orforglipron generate 66% of revenue ([LLY](../tickers/LLY.md)).
- **Justifies cross-pharma and trend-filtered rotation.** Patent cliffs create multi-year cash-flow and R&D contractions in individual drug makers while rival pipelines expand. Relative-strength rotation across pharma peers (`LLY`, `JNJ`, `MRK`, `ABBV`, `PFE`) and trend-filtered exits can side-step single-franchise decay.
- **Highlights a missing dataset.** Our `sec-xbrl` store lacks product-level revenue and research spending (`docs/tickers/LLY.md` section 3), so patent-cliff exposure cannot yet be measured directly in a systematic filter.
