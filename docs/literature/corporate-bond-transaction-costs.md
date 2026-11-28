# Corporate Bond Market Transparency and Transaction Costs

**Citation.** Amy K. Edwards and Michael S. Piwowar (Office of Economic Analysis, U.S. Securities and Exchange Commission) and Lawrence E. Harris (University of Southern California, formerly the SEC's Chief Economist). "Corporate Bond Market Transparency and Transaction Costs". Draft 1.0, 21 September 2004, SSRN 593823. The paper states no funding. It carries the SEC's usual disclaimer that it gives "the authors' views". **A mismatch:** the issue cites the published version, "Corporate Bond Market Transaction Costs and Transparency", *The Journal of Finance* 62(3), 1421–1451, 2007. The maintainer supplied the 2004 draft, so this page reviews the draft. The published numbers may differ.

**Status.** **Not applicable** for now. The repo trades no individual corporate bonds, and `costs.py` has no bond venue. Its bond exposure comes through ETFs, which trade on exchanges. If the project adds a bond venue, this paper gives the cost by trade size and rating that it should charge.

**Read.** Read on 2026-11-28 from the PDF that the maintainer supplied, 25 pages with a text layer. A subagent read the whole text, Tables 1 to 7 and the figure captions. I checked the main quotes against the text. The figures are images, and I didn't see them.

## Summary

**Claim.** Corporate bond trades cost much more than equity trades for retail sizes, and the cost falls steeply with trade size. Costs are lower for bonds whose prices TRACE publishes, and they fell when TRACE began to publish them.

**Method.** Every corporate bond trade reported to TRACE in 2003, with price, size and the dealer's side. After cleaning, the sample is 6,649,758 trades in 16,746 bonds, worth $5.0 trillion. For each bond, a regression on the returns between consecutive trades estimates the cost as a function of size. A bond index models the change in true value. The cost is an effective half-spread in basis points of price, so a round trip costs twice as much. Cross-sectional regressions explain the costs by bond features. Two difference-in-differences tests compare bonds that became transparent on 1 March and 14 April 2003 with bonds that stayed opaque or were always transparent.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Effective half-spread, mean across bonds (Table 4) | at $10k, $20k, $100k | 79, 69, 38 bp |
| The same | at $200k, $1M, $5M | 27, 11, 4 bp |
| A retail round trip of $20,000 | cost | "1.38 percent of price (69bps × 2)" |
| Equity spreads for retail sizes | for comparison | "less than 40 basis points" |
| High yield against investment grade | cost | "almost twice as costly to trade" |
| Rating, over A and above, $20k (Table 5) | added half-spread | BBB +3.6, BB or B +15.7, C or below +26.0 bp |
| Transparency, 1 March 2003, $20k, against always-transparent bonds (Table 6) | change in half-spread | −12.1 bp (t −9.9) |
| Transparency in general | saving | "roughly five basis points and probably more" |
| Sample | trades per bond per day | mean 1.9, median 0.6 |

## Where the claims go beyond the evidence

**One year, 2003.** Every number is from a year in which only about half of traded bonds were transparent. Full TRACE publication and electronic trading changed costs after that. The table gives the size of the gap, not today's cost.

**The cost is an estimate from a model.** True value is not observed. It comes from a bond index and the time between trades. Most bonds trade less than once a day, so a cost estimate at a size the bond rarely trades in is imprecise. The share of positive estimates falls from 90.8% at $20k to 60.9% at $10M. The authors state this.

**The cross-section has no structural model.** The authors leave out trading activity because it is endogenous. They say "it is always possible some omitted variable or some nonlinearity" accounts for the results. The event studies answer this for transparency, not for the other features.

**Editing errors in the draft.** It gives one phase as bonds "greater than 100 million dollars and less than one million dollars", where the table means $1 billion. It labels BB and B as "other investment quality". A footnote says results are "largely affected" by an adjustment it then calls invariant. The 2007 version may have fixed these.

**Stale prices are not addressed.** A bond that trades less than once a day has a stale last price. Returns and correlations from those prices are smooth. The paper doesn't discuss this, though the issue asks about it.

**Credit.** The method gives each estimate its standard error, and the authors show which sizes their data can identify. The transparency result rests on two event studies with controls, not only on the cross-section.

## Use in this repo

**Bond ETFs are not bonds.** The repo's bond exposure is through ETFs, which trade on exchanges with spreads of a few basis points. The costs here apply only to a strategy that trades individual bonds.

**A bond venue should charge by size and rating.** A one-way half-spread from Table 4, interpolated in log size, plus the rating add-on from Table 5. At $20k that is 69 bp for A-rated bonds and 95 bp for C and below. The cost at $20k is about six times the cost at $1M, so one flat rate can't fit both. The costs should be updated with a later study, since 2003 costs are high for today.

**Smoothed prices inflate Sharpe ratios.** Infrequent trades smooth a return series, which lowers its volatility and its correlation with other assets. Soundness check M1 (`docs/soundness.md`) already reports the first autocorrelation and the Ljung–Box Q beside every Sharpe ratio. A bond series needs that check before any comparison with equities.

**Transparency is a venue choice.** A venue that publishes prices costs less. The same holds for the prediction markets and crypto venues in `costs.py`, where the order book is public.
