# Interest Rate Risk and Bank Equity Valuations

**Citation.** William B. English (Yale School of Management), Skander J. Van den Heuvel (Federal Reserve Board), and Egon Zakrajšek (Federal Reserve Board). "Interest Rate Risk and Bank Equity Valuations," *Journal of Monetary Economics*, vol. 98 (October 2018), pp. 80–97, DOI `10.1016/j.jmoneco.2018.04.010` ([DOI](https://doi.org/10.1016/j.jmoneco.2018.04.010)).

**Status.** **used** — informs `docs/tickers/JPM.md` and `JPM` yield-curve and rate-shock strategies by separating level surprises from yield-curve slope surprises in bank stock valuations.

**Read.** Read on 2026-12-28 from the published *Journal of Monetary Economics* abstract, Federal Reserve Finance and Economics Discussion Series summaries, and Boston Fed working-paper overview. Intraday event-window regression appendices were not read verbatim.

## Summary

**Claim.** Contrary to textbook maturity-transformation intuition, bank stock prices fall significantly after unanticipated increases in interest-rate levels or yield-curve steepening around FOMC announcements. Maturity mismatch softens the drop from slope surprises, while heavy reliance on core deposits deepens the drop from level surprises.

**Method.** The authors use high-frequency identification around Federal Open Market Committee (FOMC) policy announcements to isolate exogenous level and slope interest-rate surprises. They interact those surprises with bank-level maturity gaps and core-deposit ratios across publicly traded U.S. banks.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Average bank equity reaction | Unanticipated rate-level increase or curve steepening | Bank stock prices decline significantly |
| Maturity-gap interaction | Banks with larger asset-liability maturity mismatch | Negative reaction to slope surprises attenuates significantly |
| Core-deposit interaction | Banks relying heavily on core deposits | Share prices decline more after policy rate surprises |
| Balance-sheet channel | Bank income and balance-sheet regressions | Deposit disintermediation and volume shifts matter alongside margins |

## Where the claims go beyond the evidence

- **Intraday FOMC surprises differ from multi-month rate regimes.** High-frequency event windows measure immediate discount-rate and disintermediation shocks. Multi-month rate cycles also reflect real economic growth and credit quality that move bank earnings in the opposite direction.
- **Aggregate banking sample.** The cross-section includes many regional and community banks alongside universal money-center banks. Large diversified banks like `JPM` offset deposit disintermediation through markets trading and wealth-management inflows.
- **No trading rule tested.** The paper estimates structural event elasticities rather than an investable daily or monthly bank trading rule.

## Use in this repo

- **Tests the naive steep-curve narrative for `JPM`.** Practitioners often buy banks when `T10Y2Y` steepens or `DGS10` rises. This paper warns that rate hikes and steepening can hurt bank valuations through discount rates and deposit disintermediation.
- **Motivates explicit yield-curve and credit-spread tests.** Testing `JPM` conditioned on `T10Y2Y` slope regimes, `DGS10` rate momentum, and `BAMLH0A0HYM2` high-yield spreads lets our backtester separate whether `JPM` responds to rates, credit stress, or equity trend.
- **Complements `banking-on-deposits-maturity-transformation.md`.** Together with Drechsler, Savov & Schnabl (2021), this review explains why rate-based signals on `JPM` face competing margin, duration, and disintermediation effects.
