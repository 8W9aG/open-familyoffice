# The Market for Borrowing Stock

**Citation.** Gene D'Avolio (Harvard University), "The Market for Borrowing Stock," *Journal of Financial Economics*, vol. 66, nos. 2–3 (2002), pp. 271–306, DOI `10.1016/S0304-405X(02)00206-4` ([DOI](https://doi.org/10.1016/S0304-405X(02)00206-4)).

**Status.** **used** — informs `docs/tickers/IBKR.md` by documenting the economics of equity lending supply, general collateral rates, and hard-to-borrow "special" fees that drive brokerage securities-lending revenue.

**Read.** Read on 2026-12-26 from the *Journal of Financial Economics* abstract and published summaries of the 2002 paper. Individual stock-level lending tables were not read verbatim.

## Summary

**Claim.** Most U.S. equities are easy and cheap to borrow as general collateral. High borrowing fees concentrate in a small subset of hard-to-borrow "special" stocks with low institutional ownership, high turnover, and wide investor disagreement.

**Method.** The author studies daily stock-loan supply, rebate rates, and loan fees from a large institutional lender across CRSP from April 2000 to September 2001. He regresses loan supply and specialness on institutional ownership, firm size, trading turnover, analyst forecast dispersion, and retail attention proxies.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Sample period | Institutional equity lender across CRSP | April 2000 to September 2001 |
| Impossible-to-borrow share | CRSP universe (mostly small stocks under \$5) | ~16% of stocks |
| Daily share of "loan specials" | Stocks trading at extra borrow fees | ~9% of stocks |
| Mean loan fee for specials | Annualized fee above general collateral | 4.30% per annum |
| Variance explained by institutional ownership | Cross-section of loan supply | ~55% of variability |

## Where the claims go beyond the evidence

- **Single intermediary and dot-com sample.** The dataset covers 18 months during the 2000–2001 technology unwind from one institutional custodian. Modern prime-brokerage and retail fully-paid stock-lending programs operate at much higher automation and scale.
- **No direct retail short-demand breakdown.** The study measures institutional lending supply rather than brokerage-level fee splits between clients and brokers.
- **Specialness is episodic.** High-fee specials surge during speculative retail episodes and dry up during calm markets, making securities-lending revenue inherently cyclical.

## Use in this repo

- **Explains `IBKR`'s high-margin securities-lending revenue.** Interactive Brokers shares stock-yield-enhancement fees with clients and retains the rest as high-margin net interest income (`\$426M` in Q3 2026 alone). D'Avolio's link between turnover, disagreement, and specialness explains why `IBKR` earns windfall lending fees during speculative equity booms and volatility spikes.
- **Cautions against naïve short-leg backtests.** Our daily backtester applies equity short-borrow costs uniformly rather than modeling dynamic specialness. The 4.30% mean special fee (and extreme squeeze tails) confirms why our strategies avoid unhedged single-name shorts in high-disagreement equities.
- **Informs `IBKR` research.** `docs/tickers/IBKR.md` cites this review in section 5 as the microeconomic mechanism behind brokerage stock-lending revenue.
