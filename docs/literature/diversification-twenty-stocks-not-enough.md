# (I Can't Get No) Diversification: Why Twenty Stocks Are Not Enough

**Citation.** David Blitz (Robeco), Matthias X. Hanauer (Robeco and Technical University of Munich), and Harald Lohre (Robeco and Lancaster University). "(I Can't Get No) Diversification: Why Twenty Stocks Are Not Enough". SSRN Working Paper 7771338, November 2026. DOI: [10.2139/ssrn.7771338](https://doi.org/10.2139/ssrn.7771338).

**Status.** **used** — closes `#2875`, anchors portfolio-breadth and concentration analysis in `docs/tickers/DIV.md`, and guides how this repo evaluates concentrated ETFs and factor sleeves.

**Read.** Read on 2026-12-27 from the verbatim Crossref abstract in `#2875` and academic summaries. SSRN gates the full working-paper PDF, so exact tracking-error curves and factor-table numbers remain unread. Findings below separate the verbatim abstract from secondary summaries.

## Summary

- **Claim.** Holding 20 to 30 stocks leaves heavy idiosyncratic tracking error against a benchmark or factor. Eliminating idiosyncratic risk requires hundreds of stocks, and long-only low-volatility portfolios need at least 100 stocks.
- **Method.** The authors test four decades of global developed-market equity data across market, long-short factor, and long-only low-volatility portfolios. They vary holding counts and weighting schemes to trace idiosyncratic tracking error against factor dilution.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Total volatility illusion | Four decades of global developed markets | Total volatility conflates systematic market risk with diversifiable idiosyncratic risk | Verbatim abstract |
| Market diversification breadth | Long-only equity portfolios | Eliminating idiosyncratic risk requires hundreds of stocks rather than dozens | Verbatim abstract |
| Long-only low-volatility breadth | Long-only low-volatility sleeves | Needs at least 100 stocks to balance factor strength against idiosyncratic noise | Verbatim abstract |
| Long-short factor breadth | Value, quality, and low-volatility legs | Information ratios keep climbing well past 20 names, often peaking near 100 stocks per leg | Secondary summary |
| Construction sensitivity | Weighting and universe design | Portfolio construction choices strongly change how many stocks achieve diversification | Verbatim abstract |

## Where the claims go beyond the evidence

- **Gated working paper.** Without the full PDF, exact tracking-error numbers at 20, 50, 100, and 300 stocks and exact transaction-cost drag from wider breadth remain unverified.
- **Equal-weight liquidity friction.** Expanding a high-yield or low-volatility portfolio from 50 to 200 names pushes into smaller, less liquid securities with wider bid-ask spreads.
- **Momentum exception.** Secondary summaries note that fast-decaying signals like momentum peak at far fewer names than slow factors like value or low volatility.

## Use in this repo

- **Explains `DIV`'s 50-stock concentration risk.** `DIV` holds 50 equally weighted high-yield, low-beta securities (including REITs and MLPs), half the 100-stock floor Blitz, Hanauer, and Lohre cite for long-only low-volatility portfolios. That breadth gap helps explain `DIV`'s extreme left-tail skew (-2.86) and kurtosis (55.68) in `docs/tickers/DIV.md`.
- **Relates to earlier diversification reviews.** Complements `docs/literature/optimal-versus-naive-diversification.md` and `docs/literature/maximum-diversification.md` by showing that equal weighting alone cannot eliminate stock-specific tail risk when holding counts stay small.
- **Implication for small-universe backtests.** Concentrated strategies in `registry/strategies/` (such as single-stock or 5-stock S&P 100 rules) carry high idiosyncratic Sharpe error. Comparing concentrated rules against exposure-matched nulls and peer benchmarks remains essential.
- **Closes `#2875`.** Resolves the open literature issue on portfolio breadth and idiosyncratic risk.
