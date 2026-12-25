# How Are Stock Prices Affected by the Location of Trade?

**Citation.** Kenneth A. Froot (Harvard Business School and NBER) and Emil M. Dabora (Harvard University). "How are stock prices affected by the location of trade?" *Journal of Financial Economics*, Vol. 53, No. 2, August 1999, pp. 189–216. DOI: `https://doi.org/10.1016/S0304-405X(99)00020-3`. Earlier version: NBER Working Paper No. 6572 (May 1998). No public code archive appears on the journal page.

**Status.** **used** — Documents why Royal Dutch and Shell Transport traded far from their 60:40 cash-flow parity and co-moved with local equity indices. It motivates `docs/tickers/SHEL.md` and `shel-ewu-location-momentum`.

**Read.** Read on 2026-12-24 through published journal abstract, NBER working-paper summary, and academic citation records. The core empirical design and headline findings come from indexed summaries. Full regression tables and sub-period robustness appendices were not read verbatim.

## Summary

- **Claim.** Stock prices depend on where and by whom shares trade, not solely on fundamental cash flows. Twin shares with legally fixed cash-flow splits deviate widely from parity and move with their dominant local market indices.
- **Method.** The authors study three "Siamese twin" pairs from 1980 to 1995. The pairs are Royal Dutch and Shell Transport (60:40 split), Unilever N.V. and PLC, and SmithKline Beecham. They regress relative twin-share return differentials on local equity indices (S&P 500, FTSE, and Dutch indices) and exchange rates across daily and multi-day horizons.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Parity deviations | Royal Dutch / Shell (1980–1995) | Persistent multi-year departures from the fixed 60:40 cash-flow ratio |
| Local index comovement | Return differential vs. S&P 500 and FTSE | Relative price rises when the twin's dominant home market rises |
| Economic drivers tested | Tax, currency, and index-inclusion controls | Local investor sentiment and institutional segmentation explain the bulk of comovement |

## Where the claims go beyond the evidence

- **Post-unification structure.** Royal Dutch and Shell Transport unified in 2005 and eliminated the A/B dual-share line in January 2022. The classic twin-share arbitrage trade no longer exists in its 1980–1995 form.
- **Three-pair sample.** The study rests on three European twin pairs in the pre-electronic trading era. Cross-border liquidity and ETF arbitrage tightened after 1995.
- **Persistent segmentation.** Even after unification, index membership (FTSE 100 vs. S&P 500 exclusion) still segments investor clienteles across UK and US markets.

## Use in this repo

- **Explains `SHEL`'s UK-vs-US market beta.** In `docs/tickers/SHEL.md`, `SHEL` trades on the NYSE as a UK-domiciled ADR while its primary ordinary listing anchors London's FTSE 100. Local index comovement with `EWU` versus `SPY` reflects the same clientele effect.
- **Motivates location-regime testing.** `shel-ewu-location-momentum` tests whether conditioning `SHEL` exposure on UK equity momentum (`EWU`) and `SHEL` trend captures clientele-driven flows net of spreads and UK tax.
- **Connects to cross-listed pricing.** Together with `adr-multi-market-arbitrage.md`, this paper frames how London primary trading and New York ADR trading interact across time zones.
