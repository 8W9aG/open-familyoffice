# Politicians and Firms

**Citation.** Andrei Shleifer (Harvard University) and Robert W. Vishny (University of Chicago). "Politicians and Firms". *Quarterly Journal of Economics* 109(4), November 1994, pp. 995–1025. [doi.org/10.2307/2118354](https://doi.org/10.2307/2118354).

**Status.** **Used.** Motivates `pbr-integrated-majors-spread`, `pbr-xom-cointegration-reversion`, and the state-ownership governance analysis in `docs/tickers/PBR.md`.

**Read.** Read on 2026-12-23 from the published abstract and RePEc bibliographic summary. The publisher gates the full journal PDF, so algebraic proofs were not inspected verbatim.

## Summary

**Claim.** Politicians use control rights over state-owned enterprises to pursue non-commercial goals such as excess employment, subsidies, and directed investment, and commercialization without privatization remains reversible.

**Method.**

- **Model.** A formal bargaining game between politicians who value political objectives and firm managers who value cash flow and autonomy, comparing state ownership, corporatization, and privatization.
- **Mechanisms.** Subsidies from the treasury and side payments or patronage arise as equilibrium transfers when control rights and cash-flow rights split.
- **Evaluation.** Comparative statics across ownership structures showing how transferring control rights changes firm efficiency and political extraction.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| State ownership | Politicians impose non-commercial objectives | Direct control over leadership enables intervention |
| Commercialization without privatization | Gains stay fragile and reversible | Ultimate control remains with the state |
| Privatization | Raises cost of political interference | Separates political patronage from firm control |

## Where the claims go beyond the evidence

- **Purely theoretical model:** The paper provides formal comparative statics rather than an equity return backtest. It does not quantify how fast stock markets price governance swings.
- **Hybrid mixed-capital firms:** Listed national oil companies like `PBR` mix majority state voting control with minority NYSE ADR holders. Periodic governance reforms can still last for years.
- **Resource rent scale:** Exceptionally low-cost geological assets, such as Brazil's pre-salt basins, can generate high free cash flow even under state-directed capital budgets.

## Use in this repo

- **SOE discount framework:** Explains why `PBR` trades at a persistent valuation discount to private supermajors `XOM` and `CVX` and why governance shifts trigger multi-year re-ratings in `docs/tickers/PBR.md`.
- **Testable strategies:** We test relative momentum between `PBR` and private supermajors in `pbr-integrated-majors-spread`, and test whether short-horizon `PBR` versus `XOM` dislocations mean-revert in `pbr-xom-cointegration-reversion`.
