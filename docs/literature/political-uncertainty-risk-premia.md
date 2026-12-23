# Political Uncertainty and Risk Premia

**Citation.** Ľuboš Pástor (University of Chicago Booth School of Business) and Pietro Veronesi (University of Chicago Booth School of Business). "Political Uncertainty and Risk Premia". *Journal of Financial Economics* 110(3), December 2013, pp. 520–545. [doi.org/10.1016/j.jfineco.2013.08.007](https://doi.org/10.1016/j.jfineco.2013.08.007).

**Status.** **Used.** Motivates `pbr-brl-fx-regime`, `pbr-ewz-brazil-beta-spread`, `pbr-vix-trend-vol-target`, and the Brazilian political-regime analysis in `docs/tickers/PBR.md`.

**Read.** Read on 2026-12-23 from the published abstract, RePEc bibliographic record, and Princeton working-paper summary. The publisher gates the final journal PDF, so empirical regression tables were not inspected verbatim.

## Summary

**Claim.** Political uncertainty commands a risk premium that grows larger in weak economic conditions. It also raises stock volatility and cross-stock correlation, and erodes implicit government put protection.

**Method.**

- **Model.** A general equilibrium model where a government chooses whether to change policy. Investors learn about the political cost of policy changes, and asset prices react to political news.
- **Empirical proxy.** The Baker-Bloom-Davis economic policy uncertainty index matched against U.S. equity returns, realized volatility, and cross-stock return correlations across expansions and recessions.
- **Evaluation.** Tests of how policy uncertainty interacts with macro weakness to shift risk premia, volatility, and return comovement.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Weak economic conditions | Political risk premium is larger during downturns | Policy changes carry higher stakes when output falls |
| Volatility and correlation | Stock volatility and correlations rise with policy uncertainty | Strongest when macro conditions are weak |
| Implicit government put | Policy uncertainty lowers put value | Market discounts credibility of state intervention |

## Where the claims go beyond the evidence

- **U.S. empirical calibration:** The empirical tests focus on U.S. policy uncertainty, whereas emerging-market state-controlled firms face direct board, dividend, and pricing intervention.
- **Proxy lag:** Newspaper-based uncertainty indices lag market prices. Tradable proxies such as sovereign FX (`DEXBZUS`), country equity (`EWZ`), or `VIX` react faster.
- **Asymmetric election cycles:** Fixed presidential election calendars concentrate uncertainty into known windows rather than smooth random arrivals.

## Use in this repo

- **State-dependent risk lens:** Explains why `PBR`'s realized volatility and correlation with `EWZ` surge during Brazilian fiscal and political stress in `docs/tickers/PBR.md`.
- **Testable strategies:** We test Brazilian real stress gating in `pbr-brl-fx-regime`, country-beta separation in `pbr-ewz-brazil-beta-spread`, and volatility-managed trend gating in `pbr-vix-trend-vol-target`.
