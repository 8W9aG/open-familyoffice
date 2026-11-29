# Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets

**Citation.** Oriol Saguillo, Lucianna Kiffer and Guillermo Suarez-Tangil (IMDEA Networks, Madrid) and Vahid Ghafouri (Oxford Internet Institute). "Unravelling the probabilistic forest: arbitrage in prediction markets". [arXiv:2508.03474](https://arxiv.org/abs/2508.03474) v1, 5 August 2025. The issue says it appeared at AFT 2025 (LIPIcs vol. 354). Crossref doesn't list that version, but the paper thanks "the anonymous AFT reviewers". The data are Polymarket's on-chain trades, and market text from its API. The work "was supported by a Flashbots Research Proposal FRP-51". No code is linked in the parts read.

**Status.** **Planned.** #425 builds prediction-market strategies, and `costs.py` already has Polymarket's fees. No code in the repo uses this.

**Read.** Read on 2026-11-29 from the arXiv PDF, 36 pages. I extracted the text. I read the abstract, the introduction, and Sections 5 to 8, on finding linked markets, finding and measuring arbitrage, and the discussion. I read the definitions in Section 4 only in part, and didn't see the figures or read the appendices.

## Summary

**Claim.** Polymarket's prices are often inconsistent, so that buying every outcome of a market costs less than $1, or more. From April 2024 to April 2025, traders took about $40 million of such arbitrage. Almost all of it came from within single markets, and very little from pairs of linked markets.

**Method.**

- **Data.** Markets resolved from 1 April 2024 to 1 April 2025, with 86 million executed bids from Polymarket's on-chain contract.
- **Two kinds.** Rebalancing arbitrage within one market or condition, where the outcomes' prices don't sum to $1. Combinatorial arbitrage across two markets whose outcomes are logically linked.
- **Finding linked markets.** Markets are grouped by topic and end date. An LLM, DeepSeek-R1-Distill-Qwen-32B, lists each pair's joint outcomes. A checker then tests the definition, and the authors check the survivors by hand.
- **Finding opportunities.** Prices are volume-weighted over one block, carried forward up to 2.5 hours. An opportunity is a sum more than $0.02 from $1, at times when no outcome is above $0.95. The analysis keeps opportunities worth at least $0.05 on the dollar.
- **Measuring what was taken.** Each user's bids within about an hour are grouped, and profit is the guaranteed payout less the cost. Bids under $2 are dropped. Fees aren't charged, "because Polymarket currently does not charge per trade executed".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| All strategies, April 2024 to April 2025 | profit taken | $39,587,585 |
| Single conditions with at least one opportunity | count, of 17.2K | 7,051 |
| Single conditions, buying below $1 and selling above | profit taken | $5,899,287 and $4,682,075 |
| Within markets, buying "NO" and buying "YES" | profit taken | $17,307,114 and $11,092,286 |
| Market pairs judged dependent by the LLM | count, of 46,360 | 1,576 |
| The same, after the checker and a manual check | linked pairs | 13 |
| Linked pairs with any profit taken | count | 5 |
| The four pairs the text gives totals for | profit taken | about $95,000 |
| The largest account | profit | $2,009,632 |
| U.S. election opportunities | share exploited | about 1% |

## Where the claims go beyond the evidence

**The profit is an estimate from trades, not a ledger.** Profit is inferred from each user's bids within an hour, with each trade assumed to earn at least $1. A user's bids in that window may not be one planned arbitrage. The authors call the total an estimate, and "a deeper study of these strategies is left for future work".

**Fees and gas aren't charged.** The paper says Polymarket "does not charge per trade executed", which was true for most of its markets then. Polymarket now charges takers in some markets, as `costs.py` records. Gas on Polygon isn't counted either.

**The legs aren't atomic.** "Placing multiple orders in an order book is non-atomic", so one leg can fill and the other not. The paper keeps only opportunities worth $0.05 on the dollar because of that risk, but doesn't measure how often legs failed.

**The linked-market step rests on an LLM and a manual check.** Of 1,576 pairs the LLM called dependent, 13 survived. The rest were mostly "some weaker notion of dependency" or the LLM "conflating U.S. election outcomes". So the method finds few true pairs, and finding them needs a person.

**Credit.** The authors report the LLM's false positives, the small number of true linked pairs, and that the averaged prices "underestimate the margin of profit". They state the non-atomic risk and the funding.

## Use in this repo

**What a late, small trader could take (point 1).** Little, on this evidence. Most of the $39.6 million went to a few accounts with "bot-like behaviour", and the largest took $2.0 million. A small trader would compete with them for each opportunity, and arrive after them. The single-condition opportunities that weren't taken were mostly in the U.S. election, which won't come again soon. So the paper shows that arbitrage existed, not that it is still open.

**Fill and leg risk, and costs (point 2, #9).** A rebalancing arbitrage buys every outcome of a market. If one leg fails to fill, the position is a directional bet. The repo's cost model charges Polymarket's taker fee, rate × $p(1-p)$ per contract, with makers free (`costs.polymarket`). A taker on every leg pays that fee on each, which eats into a margin of a few cents. So a strategy here would need to rest orders as a maker, which raises the leg risk.

**Linked markets and resolution risk (point 3).** The paper used an LLM to propose links and a person to check them. Even then, two linked markets can resolve differently: Polymarket's oracle can be challenged, and "token holders can influence resolutions", as the paper notes. So a combinatorial arbitrage isn't risk-free until both markets resolve.

**Cross-venue arbitrage (point 4, #453).** This paper covers Polymarket only. I found no study of arbitrage between Polymarket and Kalshi in the parts read. #453's practitioner teardown would be the starting point.

**Against the other prediction-market reviews (point 5, #424, #77).** `polymarket-mean-reversion.md` finds a mean-reversion rule's edge goes at 0.1% a trade, and this paper's arbitrage margins are also a few cents. `kalshi-makers-takers.md` finds takers lose much more than makers. Together they say that in prediction markets, execution and fees decide whether a strategy pays.
