# Investment Concentration in Historical Context

## Citation

Michael J. Mauboussin and Dan Callahan, Counterpoint Global, Morgan Stanley Investment Management. Consilient Observer, 23 December 2026. [Investment Concentration in Historical Context](https://www.morganstanley.com/content/dam/im/assets/publication/thought-leadership/consilient-observer/article_investmentconcentrationinhistoricalcontext.pdf).

## Status

**planned**. #5062 tests spending concentration against subsequent returns.

## Read

An AI assistant read the PDF introduction, concentration exhibits, intangible investment definitions and economic profit discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** A small set of companies dominates investment. The largest spenders and the largest companies overlap only partly.

**Method.** FactSet and Compustat cover US public firms. The authors subtract research spending from selling, general and administrative expenses before applying industry investment shares. They also remove maintenance from research spending. Economic profit equals invested capital times the gap between capital returns and weighted funding cost.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Top ten share of market capitalization on 14 December 2026 | 32.6% |
| Top ten share of capital spending in 2025 | 31%. Five of these companies also ranked among the ten largest by market value |
| Top ten investment relative to public company sales | 3.6% in 2017 and 6.1% in 2025 |
| Investment portions of 2025 SG&A excluding research and of research alone | $2.1 trillion and about $750 billion |
| Analysts’ 2026 capital spending estimate for the largest 3,000 US companies | About $2.2 trillion, up 44%. Five cloud companies account for roughly 55% of the increase |

## Where the claims go beyond the evidence

**Different denominators.** The historical spending series starts in 1962. Intangible exhibits exclude banks and insurers. Concentration by year cannot establish the return of firms that expand their assets.

## Use in this repo

**Connection.** The distinction matters for the investment factor. Capitalizing research changes book values and growth. `registry/datasets/sec-xbrl.yaml` provides filing dates but needs consistent industry and expense mappings.

**Test.** Reconstruct annual totals from known filings. Compare equal and capitalization weighted returns in the following year. Repeat with and without intangible investment and report industry effects.
