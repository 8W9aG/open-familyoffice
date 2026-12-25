# Chip War, through Its Author's Testimony

**Citation.** Chris Miller. *Chip War: The Fight for the World's Most Critical Technology*. Scribner, 2022. ISBN 978-1-9821-7200-8. **This page doesn't review the book**, which has no open copy. It reviews two of the author's own open statements on the same subject, both US government documents:

- Chris Miller. *China's Challenge to American AI Leadership: Computing Power, Brain Power, and Electrical Power*. Statement before the Senate Committee on Foreign Relations, Subcommittee on East Asia, 2 December 2025, [6 pages](https://www.foreign.senate.gov/imo/media/doc/5c78c941-bd21-2468-1d2c-957537481348/120225_Miller_Testimony.pdf).
- Chris Miller. Testimony before the U.S.-China Economic and Security Review Commission, *Taking a Bigger Byte: China's Expanding Strategy for Data Dominance*, 30 April 2026, [11 pages](https://www.uscc.gov/sites/default/files/2026-04/Chris_Miller_Testimony.pdf).

Miller is a nonresident senior fellow at the American Enterprise Institute and a professor at the Fletcher School, Tufts University. The statements are policy testimony, and they argue for policies.

**Status.** **Not applicable.** The testimonies give a view of where the chokepoints sit today, not a rule that a strategy could test. The issue's main questions are about the book's history: the memory cycles, and how ASML and TSMC gained their positions. These two documents don't answer them. One idea carries over: export controls and their announcements are dated events, and an event study must date them by announcement.

**Read.** Read on 2026-11-28, both PDFs in full, with `pdftotext`. I followed none of their cited sources. The book itself is unread, as the maintainer decided for books with no open copy (2026-11-27). If the maintainer later provides a copy, the history questions can be answered from it.

## Summary

**Claim.** In the Senate testimony, AI leadership rests on "computing power, brain power, and electrical power". "America has a substantial lead in computing power, China leads in electrical power". The U.S. also leads in brain power, "but America's edge is deteriorating dangerously".

**What the testimonies say.**

- **Chokepoints.** AI will intensify "the world's reliance on datacenter infrastructure that will function as a 'chokepoint' technology". Huawei "relies on imports from Korea for most or all its HBM and smuggled chips from Taiwan for most or all its GPUs".
- **The gap in production.** Citing the Institute for Progress, "in 2026 and 2027, China's production capacity for sub-7nm chips will be less than 5% of the West's".
- **Markets as evidence.** "Financial markets are also betting heavily on the Western ecosystem retaining its lead". His evidence: "TSMC's market capitalization is over $1 trillion", and SMIC "is valued at less than $100 billion".
- **Risks to the lead.** Four, in his list: software could matter more than compute, Chinese firms could surprise, smuggling could grow, and other countries could adopt Chinese chips.
- **Supply shocks.** The USCC testimony names two that China caused. China "restricted exports of chips from China made by the company Nexperia" in 2025, and "announced export controls on rare earth magnets in early 2025". It says the car industry "has failed to demonstrate that it is capable of managing its own China-related supply chain risk".
- **AGI.** "I am skeptical that we are headed toward an AGI threshold".

**Findings.** No study or data of the author's own. The numbers are cited from others: the Institute for Progress, the Department of Energy and media reports.

## Where the claims go beyond the evidence

**Market value isn't a forecast.** TSMC's value against SMIC's says what investors expect, and it already prices that expectation. It is no evidence that the expectation is right, and it gives no edge to anyone who reads it.

**Single numbers with no range.** The "less than 5%" production estimate is a median across sources. The testimony gives no spread, though it says estimates come from "US government sources, private sector consultancies, and media reporting".

**Advocacy, by its form.** Testimony argues for a policy, here on export controls, power and immigration. It doesn't weigh the evidence against it.

**Credit.** It names its sources in footnotes and states its own doubts plainly, such as on AGI. It lists the ways its main conclusion could fail.

## Use in this repo

**Policy events are dated, but only by announcement.** Export controls, chip bans and supply restrictions are news with a date. An event study of exposed stocks needs each event's first public announcement, not its effective date or a later summary (`event-studies.md`, `event-study-cross-correlation.md`). The tick's `seen_at` gives that date for events it records live (`open_familyoffice/store/store.py`). For past events, the date must come from a source that kept it, such as the SEC filings of the firms affected.

**Concentration is a tail risk to measure, not a story.** A portfolio heavy in semiconductors carries concentrated exposure to a few suppliers and to Taiwan. The stress report's crisis windows and its co-movement measure show how such a portfolio fell together in past stress (`open_familyoffice/evaluation/stats/stress.py`, #219). CVaR describes the tail better than volatility does (`expected-shortfall.md`).

**A narrative picks its winners afterwards.** A history of an industry, written in 2022, knows which firms won. Any rule taken from it must be tested only on data after the rule was written. Or it must be tested on firms chosen by a rule fixed in advance. Otherwise the test inherits the book's hindsight (#87).

**Related reviews.** `chokepoint-capitalism.md` (#119) covers market power from the side of the firms that hold it. `forecasting-tournament.md` (#86) covers how to forecast questions such as Taiwan and export controls.
