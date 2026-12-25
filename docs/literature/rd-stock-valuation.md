# The Stock Market Valuation of Research and Development Expenditures

**Citation.** Louis K. C. Chan, Josef Lakonishok and Theodore Sougiannis (University of Illinois), *"The Stock Market Valuation of Research and Development Expenditures,"* *The Journal of Finance*, Vol. 56, No. 6 (December 2001), pp. 2431–2456. DOI: `10.1111/0022-1082.00411`.

**Status.** **used**: motivates the intangible-capital and pullback-valuation analysis in `docs/tickers/JNJ.md` and the defensive valuation/trend rules in `jnj-recall-shock-reversion` and `jnj-equity-bond-risk-parity`.

**Read.** Read on 2026-12-24 via the NBER working-paper summary and *Journal of Finance* bibliographic abstracts. Full portfolio tables and sensitivity checks were not inspected verbatim.

## Summary

- **Claim:** US accounting expenses R&D immediately rather than capitalising it, yet average returns of R&D firms match non-R&D firms. Mispricing appears among beaten-down firms with high R&D relative to market value.
- **Method:** Portfolio sorts on US equities comparing R&D-to-sales and R&D-to-market-value ratios, plus a parallel check on advertising outlays. The authors measure subsequent multi-year excess returns and return volatility.
- **Findings, as the source reports them:**

| Portfolio / Test | Setting | Reported result |
| --- | --- | --- |
| All R&D firms vs. non-R&D firms | Broad US equity sample | Similar average historical returns |
| High R&D-to-market-value firms | Stocks with poor past returns | Large subsequent excess returns |
| Growth subset | Growth-oriented equities | R&D-intensive firms outperform low-R&D peers |
| Volatility link | Firm-level R&D intensity | Higher R&D intensity correlates with higher return volatility |

## Where the claims go beyond the evidence

- **Value-factor overlap:** Scaling R&D by market value mixes intangible capital with standard price-to-fundamentals value effects. Poor past returns also overlap with long-term reversal.
- **Pre-2000 sample:** The study ends before modern biotech, biologics patent cliffs and mega-cap tech intangible accounting.
- **Single-stock concentration:** High R&D-to-market-value works in diversified portfolios, not as a guarantee on a single drugmaker facing a patent cliff or mass tort.

## Use in this repo

- **Frames JNJ's drawdown behaviour:** `JNJ` spends heavily on pharma and medtech R&D while trading with a `0.53` SPY beta. When litigation or trial misses depress price, intangible pipeline value remains off the balance sheet.
- **Testable implication:** `jnj-recall-shock-reversion` tests whether short-term pullbacks in `JNJ` mean-revert, while `jnj-pharma-peer-rotation` and `jnj-medtech-peer-rotation` test whether relative strength separates durable R&D compounders from laggards.
- **Data gap:** `sec-xbrl` covers recent years of R&D expense but not the full 1962–2026 `yahoo-finance` price span.
