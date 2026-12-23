# What Does the Individual Option Volatility Smirk Tell Us About Future Equity Returns?

**Citation.** Yuhang Xing (Rice University), Xiaoyan Zhang (Purdue University), and Rui Zhao (BlackRock). "What Does the Individual Option Volatility Smirk Tell Us About Future Equity Returns?". *Journal of Financial and Quantitative Analysis* 45(3), June 2010, pp. 641–662. [doi.org/10.1017/S0022109010000220](https://doi.org/10.1017/S0022109010000220).

**Status.** **Used.** Motivates `mu-options-iv-vol-target`, which gates `MU` volatility-targeted exposure using `alpha-vantage-options` term structure (`term_slope`) to avoid pre-shock options stress.

**Read.** Read on 2026-12-23 from the published abstract and working-paper summaries. The publisher gates the final journal PDF, so exact sub-sample tables were not inspected verbatim.

## Summary

**Claim.** Stocks with the steepest out-of-the-money put implied-volatility smirks underperform stocks with flat smirks over the next six months, and suffer worse subsequent earnings shocks.

**Method.**

- **Sample.** Optionable U.S. equities in OptionMetrics matched to CRSP and Compustat, 1996 to 2005.
- **Signal.** Volatility smirk (`SKEW`), defined as the implied volatility of out-of-the-money puts minus at-the-money calls with matched maturity.
- **Portfolio rule.** Sort stocks into quintiles on `SKEW` and evaluate Fama-French-Carhart four-factor risk-adjusted returns up to six months ahead.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Flat minus steep smirk quintiles | ~10.9% per year risk-adjusted | Unverified from gated PDF. Persists for at least six months |
| Next-quarter earnings | Steep-smirk firms suffer worst shocks | Consistent with informed bearish flow in OTM puts |

## Where the claims go beyond the evidence

- **Cross-sectional design:** Like Cremers and Weinbaum (2010), the result rests on a broad cross-section rather than timing one volatile semiconductor equity.
- **Proxy mismatch:** Our `alpha-vantage-options` dataset stores ATM `iv_spread` and `term_slope`, not 25-delta OTM put smirk directly.
- **Transaction costs:** Weekly rebalancing across single-name equity options or high-turnover equity portfolios faces bid-ask drag.

## Use in this repo

- **Options-surface risk filter:** `mu-options-iv-vol-target` uses `term_slope` inversion as a stress gate alongside volatility targeting on `MU`.
- **Dataset enhancement:** Recording 25-delta put-call skew in `alpha-vantage-options` would allow an exact replication of the Xing, Zhang, and Zhao (2010) smirk signal.
