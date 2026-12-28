# Market Structure and Transaction Costs of Index CDSs

**Citation.** Pierre Collin-Dufresne (EPFL and Swiss Finance Institute), Benjamin Junge (Capital Fund Management) and Anders B. Trolle (HEC Paris). "Market Structure and Transaction Costs of Index CDSs." *The Journal of Finance* 75(5), 2719–2763, 2020 ([doi.org/10.1111/jofi.12953](https://doi.org/10.1111/jofi.12953)). Two open texts exist: the [accepted manuscript](https://research-api.cbs.dk/ws/files/65764929/anders_b_trolle_et_al_market_structure_acceptedmanuscript.pdf) and a [working version of 12 September 2017](https://aeaweb.org/conference/2018/preliminary/paper/HA3dNy8B). The Swiss Finance Institute and the French programme Investissements d'Avenir gave support. The authors declare no conflict of interest. They name no code or data to download, and their quotes come from Markit and GFI. Crossref lists no correction or retraction.

**Status.** **Used.** `papers/cdx-lead-credit-funds/` cites its cost of a CDX trade and its finding that clients' trades move the price for good. Both citations hold in the final text. The review adds one follow-up, #4613.

**Read.** Read on 2026-12-28 by an AI agent, from the text of both PDFs. It read the accepted manuscript in full, with Tables I to VIII, and looked at Figure 4 as an image. For the 2017 version, it read each sentence that a script did not match in the final one. Nobody read the Internet Appendix, which holds the details of the algorithms and the robustness checks. Nobody read the journal's typeset pages.

## Summary

**Claim.** The US market for credit default swap (CDS) indices still has two tiers after the Dodd-Frank Act. Clients pay more than dealers do, because their trades move the price more, and most of that move is permanent.

**Method.**

- **Trades.** Public reports from 2 October 2013 to 16 October 2015, from three repositories: Bloomberg's, DTCC's and ICE's. The authors keep trades on a swap execution facility (SEF). They study outright trades in the newest five-year series of CDX.IG and CDX.HY.
- **Who traded.** The reports didn't name the platform. The authors infer it from the format of the report, and check the volumes against Clarus FT. Four platforms serve clients and four serve dealers.
- **Packages.** The reports didn't flag these either. An algorithm finds index rolls, curve trades, and hedges of swaptions and tranches. The authors drop them, because their prices "generally do not reflect the par spread at which outright trades are executed".
- **Costs.** The effective half-spread is the distance from the trade's price to the middle of the latest quotes. It splits into the price impact, which is the move of that middle over 15 minutes, and the realised half-spread, which is the rest. Client trades use Markit's indicative quotes. Dealer trades use the order book of GFI's platform.
- **Dynamics.** A cointegrated vector autoregression on each update of Markit's quote, with 20 lags. It gives the permanent impact of one trade.

**Findings, as the source reports them.** Units are basis points (bp) of the index's spread, unless the row says otherwise.

| Setting | CDX.IG | CDX.HY |
| --- | --- | --- |
| Client trades a day, median size | 114, \$50M | 164, \$10M |
| Dealer trades a day, median size | 24, \$50M | 27, \$10M |
| Effective half-spread, client and dealer | 0.138 and 0.098 | 0.676 and 0.494 |
| The same in cents for each \$100 | 0.66 and 0.48 | 3.04 and 2.24 |
| Price impact over 15 minutes, client and dealer | 0.102 and 0.060 | 0.492 and 0.247 |
| Realised half-spread, client and dealer | 0.036 and 0.038 | 0.183 and 0.248 |
| Permanent impact of one trade, client and dealer | 0.042 and 0.019 | 0.185 and 0.039 |
| Share of the efficient price's variance from client trades | 15.07% | 21.12% |
| Share that no trade explains | 84.07% | 78.70% |
| Client's gain against GFI's best quote | 0.229 | 1.291 |
| Client trades that beat that quote | 95.8% | 96.4% |

Client costs rise with size, from 0.604 bp for at most \$5M of CDX.HY to 0.804 bp above \$25M. Dealers trade most of their volume on GFI through protocols with a fixed price and no certain execution. The impact of those trades is small. Trades in GFI's order book cost and move the price more than client trades do.

**What the final version changes.** Each cost, impact and permanent impact in the table above is the same in both versions. Three things differ:

- **Dealer profits are gone.** The 2017 version estimates that dealers earn \$0.437M a day on CDX.IG and \$0.811M on CDX.HY, if they close each trade at the mid-market level. At the order book's quotes they lose. The final version has no such estimate.
- **The spread of client costs is new.** Section VII and Table VIII sort client trades into quartiles by cost. The impact rises more across them than the dealer's margin does.
- **The conclusion is firmer.** In 2017, the clients' good prices "may explain the endurance" of the two tiers. In 2020, the structure "is a consequence of the characteristics of client trades".

## Where the claims go beyond the evidence

**The two costs have different yardsticks.** Client trades are measured from Markit's quotes and dealer trades from GFI's. Figure 7 lets a reader put CDX.IG client trades on GFI's scale. For buyers, GFI's half-spread is 0.302 bp and the gain is 0.230 bp, so the cost is about 0.07 bp. That is below the 0.098 bp that dealers pay. So the headline gap can change sign with the yardstick. This is our arithmetic on averages, and the text that we read doesn't discuss it.

**The quartiles of Table VIII are partly mechanical.** Cost is the sum of impact and margin, and the quartiles sort on that sum. A stale quote raises the measured cost and the measured impact together. So part of the pattern would appear with no price discrimination at all.

**"Information" is an interpretation.** The model shows that quotes don't come back after a client's trade. The authors write that this "is suggestive of clients trading on information". The model also assumes that its errors have constant variance, and its t-statistics rest on that.

**Trades explain a minority of the price.** For CDX.HY, 78.70% of the variance of the efficient price comes from quotes that move with no trade. The abstract and the conclusion don't say so.

**The sample is two calm years.** CDX.HY averaged 346.2 bp. The costs in a crisis are unknown.

**Credit.** The authors say that they can't compare this market with one where all trade with all. They also state that GFI's data lack depth. They test the period of mandatory SEF trading, another source of quotes and longer windows, in the appendix.

## Use in this repo

**Our filters find what theirs had to infer.** `open_familyoffice/data/markets/credit/dtcc.py` keeps the newest five-year series and drops flagged packages, corrections and trades priced later. Today's reports flag a package and name the platform. We checked the filters on 50 weekdays, every twelfth one from September 2024 to December 2026:

| Check on the prints that we keep | CDX.IG | CDX.HY |
| --- | --- | --- |
| Prints | 13,818 | 15,404 |
| Median a day | 254.5 | 265 |
| Bloomberg and Tradeweb, the client platforms | 93.8% | 94.0% |
| tpSEF, a dealer platform | 5.9% | 5.8% |
| GFI, the main dealer platform in the source | 0.1% | 0.2% |
| Blocks | 11.6% | 13.6% |
| At a hedge's usual level (a multiple of 0.5 bp or 0.125 points) | 3.5% | 2.1% |
| The same, for the flagged packages that we drop | 21.0% | 19.0% |
| Same second, size and platform as another series, as in a roll | 1 | 1 |

- **CDX.HY needs no new filter.** Few prints sit at a hedge's usual level, and most of those are close to the prints around them.
- **CDX.IG keeps a few hedges.** A tenth of its 456 prints at such a level are 0.24 bp or more from their neighbours. That is about 0.3% of all prints. `spread` is a median of ten prints, so one of them can't move it far.

**We read mostly client trades.** In the source's sample, Bloomberg's own repository took its platform's reports. So DTCC held only about a quarter of the CDX.HY trades. Now Bloomberg's platform gives 74% of our CDX.HY prints. MarketAxess, ICE Swap Trade and most of GFI are missing. The paper on #4598 names an incomplete record as a limit, and this shows which part is missing. Most of the trades that carry the lasting impact are there.

**The impact is over before we could trade on it.** In Figure 4, a client's trade reaches its full effect on CDX.HY after about 20 updates of Markit's quote. At one update each 89 seconds, that is about half an hour. The first updates carry most of it. The quote then stays there, with no drift to follow. This is the impact on the index's own quotes, and it says nothing direct about HYG or JNK. It fits the finding of `papers/cdx-lead-credit-funds/` that the index's move says almost nothing about the funds' next hour after a wait of 15 minutes.

**The paper's premise is weaker than it reads.** The paper argues that clients' trades carry information that other markets may learn late. In the source, client trades explain 21% of the variance of CDX.HY's price. The rest is news that reaches the quotes with no trade, and other markets can see it at the same moment. The source also notes that dealers often hedge CDX with S&P 500 futures. So a link to SPY may come from hedging and not from information. The paper is published, and nothing in it is wrong, so it needs no addendum.

**Blocks are marked, and the paper waited for all trades.** It holds each trade back for 15 minutes, the rule for a block. The file's `Block trade election indicator` marks only 14% of CDX.HY prints as blocks. The rest may be public at once. #4613 asks whether those trades alone lead HYG and JNK.

**The cost doesn't enter a backtest.** CDX tickers here are signals and can't be held. If that changes, charge a client about 3 cents for each \$100 of CDX.HY each way, and more above \$25M. That cost comes from 2013 to 2015, so measure it again first.

**No qualitative rule to test.** The paper has no judgement or forecast that a checklist or a scored probability would fit.
