# Input Specificity and the Propagation of Idiosyncratic Shocks in Production Networks

**Citation.** Jean-Noel Barrot (MIT Sloan School of Management) and Julien Sauvagnat (Bocconi University). *Input Specificity and the Propagation of Idiosyncratic Shocks in Production Networks.* *The Quarterly Journal of Economics*, 131(3): 1543–1592, August 2016. DOI: [10.1093/qje/qjw018](https://doi.org/10.1093/qje/qjw018).

**Status.** **used** — informs `docs/tickers/TSM.md` and explains why foundry disruptions propagate across downstream fabless customers (`NVDA`, `AAPL`, `AMD`, `AVGO`).

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. *The Quarterly Journal of Economics* sits behind an Oxford University Press paywall, so this review relies on published academic summaries. The table omits unverified regression numbers rather than citing them from memory.

**Summary.**

- **Claim:** Firm-level natural disasters propagate strongly to downstream customers only when the affected supplier produces highly specific, hard-to-replace inputs.
- **Method:** Barrot and Sauvagnat match US public customer-supplier links from Compustat Segment files with county-level natural disasters. They measure sales growth and stock-return spillovers to customers and competitors of disaster-hit suppliers, conditioning on R&D intensity and patenting as proxies for input specificity.
- **Findings, as the source reports them:**

| Result | Setting | Reported finding |
| --- | --- | --- |
| Customer sales impact | Suppliers hit by major natural disasters | Significant sales drop at downstream customers |
| Input specificity channel | High-R&D and patented suppliers vs commodity suppliers | Propagation concentrates in specific, non-substitutable inputs |
| Spillover to other suppliers | Other suppliers sharing the same disrupted customer | Secondary spillovers hit linked firms in the network |
| Equity market reaction | Customer stock returns around supplier disasters | Customers lose market value when specific suppliers suffer shocks |

**Where the claims go beyond the evidence.**

- **US domestic sample:** Compustat Segment disclosures capture US-listed firms reporting customers above 10% of revenue and omit smaller or foreign private links.
- **Natural disasters versus geopolitics:** County-level weather disasters are exogenous and temporary, whereas geopolitical or export-control shocks can reshape supply chains permanently.
- **Paywalled primary text:** This review did not read the full QJE PDF verbatim and omits exact sales-drop percentages and standard errors.

**Use in this repo.**

- **Explains TSMC's chokepoint role:** TSMC manufactures the vast majority of leading-edge logic wafers (3nm and 2nm) for `AAPL`, `NVDA`, `AMD`, and `AVGO` (`docs/tickers/TSM.md`). High input specificity means Taiwan seismic or geopolitical shocks transmit directly across US mega-cap tech.
- **Complements supply-chain reviews:** Pairs with [Economic Links and Predictable Returns](economic-links-predictable-returns.md) and [Chip War](chip-war.md) to motivate testing `TSM` against its customers (`NVDA`, `AAPL`) and toolmakers (`ASML`).
