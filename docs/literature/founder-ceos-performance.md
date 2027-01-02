# Founder-CEOs, Investment Decisions, and Stock Market Performance

**Citation.** Rüdiger Fahlenbrach (Ohio State University and Swiss Finance Institute). "Founder-CEOs, Investment Decisions, and Stock Market Performance." *Journal of Financial and Quantitative Analysis*, Vol. 44, No. 2 (April 2009), pp. 439–466. DOI: <https://doi.org/10.1017/S0022109009090139>. The paper lists no public code or dataset link.

**Status.** **used** — informs the founder-led investment and capital-spending analysis in `docs/tickers/TSLA.md` and motivates long-horizon trend and risk-managed strategies on founder-led equities.

**Read.** Read on 2027-01-02 from bibliographic records and web-search summaries of the published *Journal of Financial and Quantitative Analysis* article. The full PDF text and robustness appendices were not read verbatim. Quantitative entries below come from the confirmed abstract and summary figures.

**Summary.**

- **Claim.** Large public US firms with founder-CEOs invest more in research and capital spending. They also carry higher valuations and earn positive four-factor abnormal stock returns.
- **Method.** The author builds a panel of 2,327 large publicly listed US firms covering roughly 14,000 firm-years from 1992 to 2002. Within this sample, 361 firms have a founder or co-founder as chief executive for part or all of the window (1,468 firm-years). The study compares R&D intensity, capital spending, M&A focus, Tobin's Q, and calendar-time four-factor alphas (1993–2002). Regressions control for firm traits, CEO traits, and industry.
- **Findings, as the source reports them.**

| Finding | Setting | Reported value |
| --- | --- | ---: |
| Sample size | Large US public firms, 1992–2002 | 2,327 firms (361 founder-CEO) |
| Equal-weighted four-factor alpha | Founder-CEO portfolio, 1993–2002 | +8.3% per year |
| Value-weighted four-factor alpha | Founder-CEO portfolio, 1993–2002 | +10.7% per year |
| Characteristic-adjusted alpha | Controlling for firm, CEO, and industry traits | +4.4% per year |

**Where the claims go beyond the evidence.**

- **Dot-com era concentration.** The 1993–2002 investment window overlaps the technology boom, when young founder-led technology firms enjoyed an extraordinary valuation tailwind.
- **Survivorship and selection.** Founders who retain the chief executive role at large public companies are a selected group whose firms already succeeded enough to enter the large-cap sample.
- **No implementation costs.** The reported alphas are gross portfolio returns before transaction costs, taxes, or capacity limits.

**Use in this repo.**

- **Explains TSLA's investment profile.** `docs/tickers/TSLA.md` notes that Tesla's research spending rose 69% year over year in Q3 2026. Capital spending more than doubled to $13.01 billion in the first nine months of 2026. Fahlenbrach's result frames this aggressive reinvestment as a recurring founder-CEO pattern rather than an anomaly.
- **Balances Titman, Wei, and Xie (2004).** While `docs/literature/capital-investments-stock-returns.md` warns that high capital expenditure firms underperform on average, founder-led reinvestment can produce right-skewed winners that punish naive shorting.
- **No protocol change needed.** The paper provides economic grounding for `TSLA` research and strategy theses without changing `docs/PROTOCOL.md`.
