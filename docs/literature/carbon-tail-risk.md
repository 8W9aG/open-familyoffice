# Carbon Tail Risk

**Citation.** Emirhan Ilhan (Frankfurt School of Finance & Management), Zacharias Sautner (Frankfurt School of Finance & Management), and Grigory Vilkov (Frankfurt School of Finance & Management). "Carbon Tail Risk." *The Review of Financial Studies*, Vol. 34, No. 3, March 2021, pp. 1540–1571. DOI: `https://doi.org/10.1093/rfs/hhaa071`. No public code archive appears on the journal page.

**Status.** **used** — Shows that equity option markets price climate policy uncertainty as downside tail risk for carbon-intensive firms. It motivates `docs/tickers/SHEL.md` and `shel-vix-carbon-tail-vol-target`.

**Read.** Read on 2026-12-24 through published journal abstract and academic citation summaries. The core empirical design (`SlopeD` option skew metric) and main conclusions come from indexed summaries. Full option-surface regression tables and event-study appendices were not read verbatim.

## Summary

- **Claim.** Uncertainty about climate policy creates asymmetric downside tail risk for carbon-intensive firms. Investors pay a higher premium for out-of-the-money put protection on high-emission firms, and that cost rises when public attention to climate risk spikes.
- **Method.** The authors match OptionMetrics implied-volatility surfaces for S&P 500 firms to firm-level carbon intensity data. They measure downside tail-risk pricing using `SlopeD`, the slope of implied volatility across out-of-the-money puts (Black-Scholes deltas from −0.5 to −0.1). They then test its response to climate-policy shocks including the 2016 US election.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Downside tail pricing | `SlopeD` (OTM put IV slope) vs. carbon intensity | Significantly steeper downside skew for carbon-intensive firms |
| Policy-uncertainty shock | Public climate attention and regulatory events | Cost of downside tail protection increases when climate-policy uncertainty rises |
| Tail asymmetry | OTM puts vs. at-the-money options | Climate risk prices primarily into left-tail crash insurance rather than symmetric variance |

## Where the claims go beyond the evidence

- **US option-market sample.** The empirical tests cover S&P 500 firms with liquid OptionMetrics surfaces. European integrated majors like `SHEL` trade under stricter EU and UK climate litigation, which can amplify tail episodes further.
- **No direct options data in store.** Our local store tracks daily underlying equity bars and `VIXCLS`, not single-name `SHEL` option implied-volatility skews.
- **Proxy substitution.** Using `VIXCLS` as a market-wide crash-fear proxy captures broad risk-off regimes rather than pure climate-policy shocks.

## Use in this repo

- **Explains `SHEL`'s left-tail crash profile.** Integrated oil majors carry regulatory, litigation, and commodity crash tails alongside equity beta. Left-tail episodes dominate full-sample drawdowns in `docs/tickers/SHEL.md`.
- **Motivates volatility and tail-risk gating.** `shel-vix-carbon-tail-vol-target` tests whether stepping aside when `VIXCLS` spikes or trend breaks protects `SHEL` capital during macro and energy tail events.
- **Records a data gap.** Single-name option skew (`SlopeD`) belongs in `wanted` for future carbon-tail research on `SHEL`, `XOM`, and `CVX`.
