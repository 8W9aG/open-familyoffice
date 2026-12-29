# Flights to Safety

## Citation

Lieven Baele (Tilburg University), Geert Bekaert (Columbia University and NBER), Koen Inghelbrecht (Ghent University), and Min Wei (Federal Reserve Board). "Flights to Safety." *The Review of Financial Studies*, Vol. 33, No. 2, pp. 689-746, February 2020. DOI: <https://doi.org/10.1093/rfs/hhz055>.

## Status

**used** — Quantifies the rarity and payoff of equity-to-Treasury flight-to-safety episodes. Motivates crisis-hedge and equity-Treasury rotation strategies on `GOVT` (`docs/tickers/GOVT.md`).

## Read

Read on 2026-12-28 from published bibliographic records, the Federal Reserve working-paper abstract, and academic summaries of the *Review of Financial Studies* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Flight-to-safety days are rare international episodes in which government bonds surge while equities fall, generating large negative stock-bond return differentials.
- **Method:** Regime-switching and ordinal-threshold classification applied to daily equity and government bond returns across 23 countries from 1980 to 2015. The authors identify flight-to-safety days jointly by negative equity shocks, positive bond shocks, and elevated market volatility.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Frequency across 23 countries | Flight-to-safety days occur on less than 2% of all trading days |
| Average bond-minus-equity differential | Sovereign bonds outperform equities by about 2.7% on flight-to-safety days |
| Volatility and macro link | Episodes cluster during equity stress spikes, economic downturns, and consumer-sentiment drops |
| International co-movement | U.S. flight-to-safety shocks spill over strongly into global sovereign bond markets |

## Where the claims go beyond the evidence

- **Ex-post regime identification.** Classifying flight-to-safety days requires contemporaneous joint shocks that a trader cannot observe before the close.
- **Inflation-regime sensitivity.** The 1980 to 2015 sample covers a long disinflationary era when stock-bond correlation stayed mostly negative.
- **Rare-event estimation noise.** With fewer than 2% of trading days in the regime, out-of-sample timing rules face high false-positive rates.

## Use in this repo

- **Frames `GOVT` as a crisis hedge rather than a standalone return engine.** `GOVT` spans the full 1- to 30-year Treasury curve (`docs/tickers/GOVT.md`), capturing both short-rate cuts and flight-to-safety duration rallies.
- **Complements stock-bond covariance research.** Pairs with [Macroeconomic Drivers of Bond and Equity Risks](campbell-sunderam-viceira-bonds.md) to explain why flight-to-safety hedges fail during inflation shocks like 2022.
- **Motivates VIX-gated and dual-asset `govt-*` strategies.** Supports testing `SPY`/`GOVT` and `QQQ`/`GOVT` crisis-rotation and barbell rules net of spreads and UK/US taxes.
