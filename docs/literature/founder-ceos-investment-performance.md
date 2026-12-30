# Founder-CEOs, Investment Decisions, and Stock Market Performance

**Citation.** Rüdiger Fahlenbrach (Fisher College of Business, Ohio State University), "Founder-CEOs, Investment Decisions, and Stock Market Performance," *Journal of Financial and Quantitative Analysis*, vol. 44, no. 2, April 2009, pp. 439–466 (<https://doi.org/10.1017/S0022109009090139>). No private funding disclosure affects the empirical design.

**Status.** **used** — provides the empirical counterpart to dual-class entrenchment in `docs/tickers/META.md` by documenting higher R&D, higher capital expenditure, and focused M&A in founder-led U.S. large caps.

**Read.** Read on 2026-12-30 from the published abstract and verified bibliographic summaries. The full journal PDF and regression appendices did not come back verbatim. Only headline sample sizes and return figures from verified summaries appear below.

## Summary

**Claim.** Large U.S. public firms led by their founder invest more in R&D and capital expenditures and execute more focused acquisitions. During 1993–2002, they also carried higher valuations and earned higher benchmark-adjusted stock returns than successor-CEO firms.

**Method.** The author examines 2,327 large U.S. public corporations and identifies firms whose chief executive is also the company founder. He compares capex, R&D intensity, acquisition focus, Tobin's Q, and monthly calendar-time returns against successor-CEO peers. Regressions control for size, book-to-market, momentum, industry, and CEO traits.

**Findings, as the source reports them.**

| Finding | Setting | Value |
| --- | --- | --- |
| Sample size | Large U.S. public firms | 2,327 firms |
| Founder-CEO share | Large U.S. public firms | ~11% |
| Return sample window | Equal-weighted calendar-time portfolio | 1993–2002 |
| Benchmark-adjusted return | Equal-weighted founder-CEO portfolio | +8.3% per year |
| Risk- and characteristic-adjusted alpha | Controlling for size, factors, industry, CEO traits | +4.4% per year |
| Investment policy | Founder-CEO vs successor-CEO | Higher R&D, higher capex, more focused M&A |

## Where the claims go beyond the evidence

- **Single ten-year boom-bust window.** The 1993–2002 return window captures the late-1990s technology expansion and early-2000s crash. A ten-year sample in one market cannot establish a permanent risk-adjusted alpha.
- **Equal-weighted concentration in smaller growth firms.** Founder-led firms skew younger, faster-growing, and more concentrated in technology than successor-led firms. Equal-weighting amplifies small-growth exposure relative to value-weighted benchmarks.
- **Survivorship and selection of founders who remain CEO.** Founders who stay in office at large public companies are a selected subset whose earlier ventures succeeded. Extrapolating that average to a mature trillion-dollar firm risks conflating past selection with future edge.
- **No trading-cost or turnover test.** The calendar-time portfolio analysis abstracts from execution costs and rebalancing frictions around CEO transitions.

## Use in this repo

- **Counterweight to overinvestment heuristics.** Alongside [Extreme Governance](extreme-governance-dual-class.md) and [Capital Investments and Stock Returns](capital-investments-stock-returns.md), this paper explains founder-led capital surges. Meta's multi-year AI infrastructure spend can produce extreme two-sided outcomes rather than uniform underperformance.
- **Context for `META` research.** `docs/tickers/META.md` cites Fahlenbrach (2009) when describing Mark Zuckerberg's founder tenure, focused historical acquisitions (Instagram, WhatsApp), and heavy R&D and capex cycles.
- **No standalone founder-flag dataset.** Our store tracks SEC Form 4 insider trades (`sec-insiders`) and 8-K officer changes (`sec-edgar`), not a point-in-time founder-CEO indicator across the market.
