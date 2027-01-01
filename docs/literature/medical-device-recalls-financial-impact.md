# Product Recalls in the Medical Device Industry: An Empirical Exploration of the Sources and Financial Consequences

**Citation.** Sriram Thirumalai (Texas Christian University) and Kingshuk K. Sinha (University of Minnesota). "Product Recalls in the Medical Device Industry: An Empirical Exploration of the Sources and Financial Consequences". *Management Science* 57(2), February 2011, pp. 376–392. [doi.org/10.1287/mnsc.1100.1267](https://doi.org/10.1287/mnsc.1100.1267).

**Status.** **used**: motivates the recall-risk and quality-control analysis in `docs/tickers/ABT.md` alongside `product-recall-wealth-impact.md`.

**Read.** Read on 2026-12-31 from published INFORMS abstracts and bibliographic summaries of Thirumalai and Sinha (2011). Full regression tables and event-window appendices were not inspected verbatim.

## Summary

**Claim.** Across the medical device industry, average equity market penalties for FDA product recalls are not statistically significant. Recall likelihood rises with R&D intensity and product breadth, but falls as firms gain prior recall experience through organizational learning.

**Method.**

- **Sample.** Publicly traded U.S. medical device manufacturers matched to FDA device recall records from 2002 to 2005.
- **Event study.** The authors compute short-window abnormal stock returns around recall announcements and test firm-level moderators such as sales, product scope, growth prospects, and leverage.
- **Count models.** They estimate recall-incidence models linking R&D focus, product portfolio breadth, and cumulative prior recall count to future recall rates.

**Findings, as the source reports them.**

| Dimension | Reported finding |
| --- | --- |
| Aggregate recall CAR | Not statistically significant across the full medical device sample |
| Cross-sectional drivers | Losses vary with product scope, firm sales, growth prospects, and capital structure |
| Sources of recalls | Higher R&D intensity and broader product lines increase recall likelihood |
| Organizational learning | Prior recall experience reduces the likelihood of subsequent recalls |

## Where the claims go beyond the evidence

- **Short four-year window.** The 2002 to 2005 sample predates modern software-driven connected devices, cybersecurity recalls, and mass-tort infant formula litigation.
- **Average hides tail events.** An insignificant average abnormal return masks severe idiosyncratic drawdowns when a Class I recall hits a flagship product or triggers protracted litigation.
- **Selection of public firms.** Larger diversified firms absorb single-product recalls more easily than pure-play manufacturers, biasing aggregate event-study averages toward zero.

## Use in this repo

- **Contrast with `product-recall-wealth-impact.md`.** Jarrell and Peltzman (1985) found large brand-capital losses in consumer drugs and autos. Thirumalai and Sinha (2011) show diversified medtech firms often absorb routine FDA recalls.
- **Direct link to `ABT`.** Abbott spans high-R&D medical devices, diagnostics, and infant nutrition. Its 2022 Sturgis Similac recall triggered lasting litigation. That episode shows consumer recalls carry larger tail risk than routine device corrections.
- **Strategy implication.** Diversifying `ABT` against non-equity hedges such as gold and Treasuries caps single-company recall and litigation drawdowns without sacrificing long-run compounding.
