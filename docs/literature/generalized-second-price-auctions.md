# Internet Advertising and the Generalized Second-Price Auction

## Citation

Benjamin Edelman (Harvard Business School), Michael Ostrovsky (Stanford Graduate School of Business), and Michael Schwarz (Yahoo! Research and University of California, Berkeley). "Internet Advertising and the Generalized Second-Price Auction: Selling Billions of Dollars Worth of Keywords." *American Economic Review*, Vol. 97, No. 1, March 2007, pp. 242–259. DOI: [10.1257/aer.97.1.242](https://doi.org/10.1257/aer.97.1.242). Working paper: [NBER WP 11765](https://www.nber.org/papers/w11765).

## Status

**used.** This paper models the keyword auction that generates most of Alphabet's Search revenue. It grounds the revenue-mechanism analysis in [GOOG](../tickers/GOOG.md).

## Read

Read on 2026-12-30 from the published abstract, theorem statements, and secondary academic summaries of the March 2007 *American Economic Review* article. We did not read the full PDF proofs or online appendices verbatim, so we cite only verified qualitative theorems and exact bibliographic details.

## Summary

- **Claim:** The Generalized Second-Price (GSP) auction that search engines use to sell keyword slots lacks a dominant-strategy truth-telling equilibrium. However, its locally envy-free equilibria allocate slots efficiently and raise at least as much revenue as the Vickrey-Clarke-Groves (VCG) mechanism.
- **Method:** Complete-information and generalized English auction game-theoretic model with $K$ advertisers competing for $N$ sponsored slots ordered by click-through rate. Each bidder pays the bid of the bidder immediately below plus one increment.
- **Findings, as the source reports them:**

| Result | Setting | Outcome |
| --- | --- | --- |
| Truth-telling | Static complete-information GSP | Not a dominant strategy and generally not a Nash equilibrium |
| Locally envy-free equilibria | No bidder prefers the adjacent slot and price | Always exist and map to stable assignments |
| Allocative efficiency | Any locally envy-free GSP equilibrium | Assigns top valuations to highest click-through slots |
| Seller revenue | Bidder-optimal locally envy-free GSP equilibrium | Equals VCG dominant-strategy revenue exactly |
| Seller revenue | Other locally envy-free GSP equilibria | Exceeds VCG revenue |

## Where the claims go beyond the evidence

- **Static complete-information assumption:** Real advertisers do not know rival valuations with certainty and adjust bids continuously through automated software.
- **Fixed click-through rates:** The baseline model treats click-through rates as separable slot constants. Modern Google Ads multiplies bids by advertiser-specific Quality Scores and machine-learned click probabilities.
- **No empirical revenue test:** The paper proves theoretical revenue bounds rather than estimating realized platform margins from auction logs. The authors note that strategic bid shading and cycling occurred in earlier Overture first-price auctions.

## Use in this repo

- **Grounds Alphabet's cash-flow engine:** Google Search and other advertising supplied over 70% of Alphabet's revenue in 2025 ([GOOG](../tickers/GOOG.md)). GSP auction theory explains why keyword demand scales directly with advertiser willingness to pay without requiring manual price setting.
- **Clarifies regulatory risk:** The US search antitrust judgment restricts default distribution payments rather than the auction format itself. Lower query share reduces the click-through rates that feed the auction.
- **No direct trading signal:** Auction equilibrium properties describe business durability rather than daily return timing. Our `goog-*` strategies test market-price dynamics instead of auction-level variables.
