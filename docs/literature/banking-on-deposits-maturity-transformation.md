# Banking on Deposits: Maturity Transformation without Interest Rate Risk

**Citation.** Itamar Drechsler (Wharton School, University of Pennsylvania), Alexi Savov (Stern School of Business, NYU), and Philipp Schnabl (Stern School of Business, NYU). "Banking on Deposits: Maturity Transformation without Interest Rate Risk," *The Journal of Finance*, vol. 76, no. 3 (June 2021), pp. 1091–1143, DOI `10.1111/jofi.13013` ([DOI](https://doi.org/10.1111/jofi.13013)).

**Status.** **used** — informs `docs/tickers/JPM.md` and `JPM` rate-regime and fixed-income pairing strategies by explaining why large deposit franchises neutralize net interest-rate duration under normal conditions.

**Read.** Read on 2026-12-28 from the published *Journal of Finance* abstract, NBER/NYU working-paper summaries, and cited empirical results. Online robustness appendices and full Call Report tables were not read verbatim.

## Summary

**Claim.** Commercial banks perform maturity transformation without taking large net interest-rate risk because deposit market power makes retail deposits behave like fixed-rate liabilities. Banks hedge that low expense sensitivity by holding long-duration fixed-rate loans and securities.

**Method.** The authors use aggregate U.S. banking Call Report data (1955–2015) and bank-level panel regressions. They measure interest-expense betas and interest-income betas to the federal funds rate. They instrument bank-level expense betas with local branch market concentration to isolate deposit market power from loan demand.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Aggregate interest-expense beta | U.S. commercial banks, 1955–2015 | Near 0.34–0.35 to federal funds rate changes |
| Aggregate interest-income beta | U.S. commercial banks, 1955–2015 | Near 0.34–0.35, matching expense beta one-for-one |
| Aggregate net interest margin | U.S. commercial banks across rate cycles | Stable across large nominal rate swings |
| Cross-sectional matching | Bank-level regressions instrumented by branch concentration | Lower expense-beta banks hold longer-duration assets |

## Where the claims go beyond the evidence

- **Deposit stability breaks under rapid hikes and uninsured runs.** The 1955–2015 sample predates 2022–2023 digital bank runs. When uninsured depositors flee for money-market funds, realized deposit duration collapses and unrealized bond losses hit equity.
- **Universal banks earn large non-interest fees.** Call Report net interest margins cover commercial banking, not investment banking, trading, and asset management. At `JPM`, capital-markets revenue creates equity-market sensitivity outside the deposit hedge.
- **No trading rule or out-of-sample equity test.** The paper explains balance-sheet hedging and accounting margins rather than testing bank stock timing rules.

## Use in this repo

- **Explains why `JPM` is not a simple bond proxy.** If `JPM`'s deposit franchise hedges its fixed-rate loan and securities book, naive rate-direction filters on `JPM` should add little edge over `JPM` trend or equity-cycle rules.
- **Motivates pairing `JPM` with `TLT` and `IEF`.** Because `JPM` hedges duration while long Treasuries carry pure duration risk, combining `JPM` with `TLT` tests rate diversification. Testing yield-curve regimes (`T10Y2Y`, `DGS10`) directly checks whether bank equity and Treasuries diversify each other.
- **Extends `deposits-channel-monetary-policy.md`.** That earlier review covers deposit outflows during hikes, while this paper explains the asset-duration hedge that stabilizes net interest margins at money-center banks like `JPM`.
