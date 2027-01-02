# Superstar CEOs

**Citation.** Ulrike Malmendier (University of California, Berkeley) and Geoffrey Tate (University of California, Los Angeles). "Superstar CEOs." *The Quarterly Journal of Economics*, Vol. 124, No. 4 (November 2009), pp. 1593–1638. DOI: <https://doi.org/10.1162/qjec.2009.124.4.1593>. The paper lists no public code or dataset link.

**Status.** **used** — informs the governance and key-person analysis in `docs/tickers/TSLA.md` and motivates volatility-managed and market-neutral strategies around high-profile founder-led firms.

**Read.** Read on 2027-01-02 from bibliographic metadata and web-search summaries of the published *Quarterly Journal of Economics* article and NBER working paper records. The full PDF text and appendix tables were not read verbatim. Quantitative findings below report only claims confirmed across the publisher and working-paper abstracts.

**Summary.**

- **Claim.** Chief executive officers who win major national business-media awards later underperform their prior record and matched non-winning peers on stock returns and profitability.
- **Method.** The authors compile nationwide CEO awards from major business magazines between 1975 and 2002. Sources include *Business Week*, *Financial World*, *Forbes*, *Chief Executive*, *Industry Week*, and *U.S. News & World Report*. They match award winners against predicted non-winners from ExecuComp using nearest-neighbor propensity scores on pre-award traits. They track returns, four-factor alphas, return on assets, executive pay, outside activities, and earnings management over the next three years.
- **Findings, as the source reports them.**

| Finding | Setting | Reported direction |
| --- | --- | --- |
| Post-award stock returns | 3-year window vs matched control CEOs, 1975–2002 | Significantly negative abnormal returns |
| Post-award operating performance | Return on assets over 3 years post-award | Significantly negative vs matched peers |
| Executive compensation | Total pay and pay relative to other top officers | Significant increase after award |
| Outside distractions | Books written and external board seats taken | Significant increase after award |
| Earnings management | Discretionary accruals and earnings-target beats | Significant increase, strongest under weak governance |

**Where the claims go beyond the evidence.**

- **Selection on media visibility.** Propensity score matching controls for observable pre-award performance, yet media editors still select on unobserved narrative momentum that can mean-revert faster than statistical matches capture.
- **Historical sample window.** The dataset ends in 2002, before social media and direct CEO-to-retail communication channels changed how executive celebrity affects stock prices.
- **No trading-cost analysis.** The paper evaluates academic abnormal returns rather than a net-of-cost implementable strategy, and shorting high-attention firms carries elevated borrow and squeeze risk.

**Use in this repo.**

- **Matches the TSLA governance profile.** `docs/tickers/TSLA.md` documents a chief executive who leads SpaceX and Neuralink at once. His 2025 equity award carries an accounting value of $158.4 billion and drives large event swings.
- **Supports defensive risk control over naive shorting.** While the paper predicts negative average abnormal returns after peak celebrity, `TSLA` displays positive skew (0.35) and heavy upper tails (Hill alpha 2.50). Rules in this repo should therefore manage volatility or pair `TSLA` against orthogonal assets rather than run unhedged shorts.
- **No protocol change needed.** The paper provides economic motivation for ticker analysis and strategy theses under `docs/PROTOCOL.md` without changing any decision threshold.
