# Chokepoint Capitalism

**Citation.** Rebecca Giblin and Cory Doctorow. *Chokepoint Capitalism: How to Beat Big Tech, Tame Big Content, and Get Artists Paid*. Beacon Press, Boston, 2022. ISBN 978-0-8070-0706-8 (hardcover), 978-0-8070-0707-5 (ebook). [Publisher's page](https://www.beacon.org/Chokepoint-Capitalism-P1847.aspx). The issue gives another subtitle: "How Big Tech and Big Content Captured Creative Labor Markets and How We'll Win Them Back". It also gives the ISBN 978-0-8070-0706-6. The copyright page has neither, so I cite the book's own. Giblin works in Melbourne, and Doctorow is a special advisor to the Electronic Frontier Foundation (EFF). The Australian Research Council and Melbourne Law School partly funded the book (grants FT170100011 and LP160100387). It is advocacy: the authors want readers to see "that it's the chokepoints that are the problem". It releases no data.

**Status.** **Not applicable** for now. No open issue builds a strategy from market power, and the book gives no test that the repo could run. Two ideas carry over: the risk that a venue changes its terms (#9), and a point-in-time rule for a qualitative screen (#87).

**Read.** Read on 2026-11-27 from the maintainer's ebook, as text extracted by `pdftotext`. The ebook has no printed page numbers, so I cite chapters. Two subagents read it in full. One read the front matter and Part 1 (chapters 1 to 11), the other Part 2 (chapters 12 to 19). Both sampled the endnotes. I checked the quotes and headline numbers below against the text. The illustrations, such as the flywheel figure, did not survive extraction. The book is current to about early 2022, and I did not check later outcomes.

## Summary

**Claim.** A few firms sit between creative workers and their audiences, like the neck of an hourglass. They use that position to take "a disproportionate share of the value from other people's work". The problem is the hourglass, not technology. The remedies are new rights for workers, rules that open the chokepoints, and collective action.

**Method.** A polemic built from case studies, with no model and no data set of its own, except for copyright terminations in chapter 15.

- **Part 1 (chapters 1 to 11)** has one case per firm or sector. The cases are Amazon and Audible, Google and Facebook in news, and the three major record labels. Then come Spotify, iHeartMedia in radio, Live Nation and Ticketmaster, the Hollywood talent agencies, the app stores, and YouTube.
- **The mechanism** is the "anticompetitive flywheel". Lock in users and suppliers, and keep out new entrants. Then pay suppliers "unsustainably low prices". The tools are network effects, DRM and the law against getting round it, long contracts, mergers, self-preferencing and switching costs.
- **Part 2 (chapters 12 to 19)** proposes remedies. They are transparency rights, collective action and a 25-year limit on copyright transfers. Then come interoperability, minimum pay for creative work, and co-operatives.

**Findings, as the source reports them.** The book's strongest numbers come from official sources.

| Setting | Number | Value |
| --- | --- | --- |
| Chapter 3, UK CMA, 2020 | Google's return, against a cost of capital of about 9% | over 40% |
| The same | Facebook's return | about 50% |
| Chapter 4, UK parliamentary inquiry into music streaming | major labels' turnover, and operating profit | +21%, +64% |
| Chapter 8, US GAO | ticket fees as a share of the ticket price | 27% |
| Chapter 10 | app store commission, against card processing | 30%, against 2% to 3% |
| Chapter 13, Audible, a former forensic accountant's estimate | Audible's effective take of revenue | 79% to 87% |
| Chapter 15, the authors' data on US §203 terminations | share of book terminations by 10 authors | about 70% |

On investors, chapter 1 says of Amazon and Spotify: "Once competition has been sufficiently quashed, those margins will fatten". Chapter 19 quotes an asset manager's test for tacit collusion. It works best in industries "with few players, rational management, barriers to entry, a lack of exit barriers and noncomplex rules of engagement".

**How chokepoints end.** In the book's own cases, lawsuits take 5 to more than 13 years. Examples are DOJ v. IBM, *Oracle v. Google* and the Massachusetts right-to-repair law. Publicity and inquiries get concessions in weeks or months: Audible's terms after a 2020 glitch, Sony's recoupment change after the 2021 UK inquiry. Australia's news code made Google and Facebook give way within weeks. Conduct remedies, such as the Live Nation consent decree, fail in the book's account: "A fine is a price."

## Where the claims go beyond the evidence

**Many key numbers come from advocates.** An Authors Guild letter, a *Jacobin* op-ed, a *Harper's* essay, the Writers Guild and the Future of Music Coalition carry central figures. Several numbers have no note: Amazon's 50% of US print books, Ticketmaster's 70% share, Google's 90% of searches. The firms' defences are summarised and then dismissed.

**Anecdotes stand in for data.** Many cases rest on one artist's cheque, one interview or one glitch day. The Audible return rate of "more like half" comes from one day of data. The co-operatives that chapter 18 praises are survivors, and Stocksy had money from its founders' earlier sale to Getty.

**The book's own evidence cuts against its widest claims.** Chapter 4 says the labels "are no longer the boogeymen", that royalty rates are higher than ever, and that independents hold 40% of the market. Chapter 11 calls YouTube "the only game in town", then says TikTok competes with it. The authors also concede that GDPR and the EU's upload filters entrenched the incumbents that rules aim at.

**Some numbers are wrong or misread.** Apple's "over $70 billion" of app revenue is consumer spending, of which Apple keeps 15% to 30%. iHeartMedia's debt fell "to $16.1 million from $5.75 billion", which inverts the order and drops a factor of a thousand. Chapter 1 calls Amazon's margins "razor thin", and chapter 2 adds $22 billion of advertising to its "bottom line".

**Self-citation for strong claims.** The reversion data, the studies of book availability and the claim that "Every economist" finds 25 years ample all cite Giblin's own work.

**The remedies are untested.** Automatic reversion, minimum pay for creative work and a music library for the public have no record. The book calls its ideas "the beginning of a conversation, not the end."

**Credit.** The authors cite official findings where they exist: the CMA, the UK inquiry, the GAO, DOJ filings and Live Nation's annual reports. They report evidence against their case, such as the independents' growing share. They name the risks of their own remedies.

## Use in this repo

**No strategy here yet.** A chokepoint is a thesis about durable excess profit, close to the quality and profitability factors. The book gives no measure the repo could compute, no list of firms by date and no returns. The CMA's return on capital against the cost of capital is the one measurable test it cites. A strategy on that idea would need its own source, an issue and the harness (#87).

**A screen must be point-in-time.** The book names its chokepoints in 2022, after they won. A backtest that buys "the firms the book names" uses hindsight, as a screen of today's survivors does (`crypto-survivorship-bias.md`). Any qualitative screen in the registry must record when each firm qualified, and from what source that existed at the time. #87 should reject a screen without such dates.

**Catalysts are event risk, with long and uncertain lags.** Antitrust cases take years, so an event study (`event-studies.md`) of their filing dates would need long windows. Inquiries and leaks move faster. None of this is a tested signal, and the book gives no price data.

**The repo's own venues are chokepoints (#9).** The book's cases of a venue that changes its terms after lock-in match the repo's risks.

- Bookmakers limited the winning accounts in `beating-the-bookies.md`. Ticketmaster earns from both sides of a sale, and Google's ad exchange trades on its users' data. The cost model of each venue (#9) should hold its account limits and its rule on winners.
- `registry/datasets/yahoo-finance.yaml` is free with no key, and its terms can change without notice. A dataset unit could record what the repo would lose if a source closed, and which source replaces it.

**Paper trading on a venue with limits overstates capacity.** As in `beating-the-bookies.md`, a venue that limits winners caps the stake. The verdict (#12) should not scale a paper result up past a venue's known limits.
