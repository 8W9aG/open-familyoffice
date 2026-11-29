# From Iran to Taylor Swift: Informed Trading in Prediction Markets

**Citation.** Joshua Mitts (Columbia Law School) and Moran Ofir (University of Haifa). "From Iran to Taylor Swift: informed trading in prediction markets". Working paper, 2026, on SSRN: [doi.org/10.2139/ssrn.6426778](https://doi.org/10.2139/ssrn.6426778), with a later version at [doi.org/10.2139/ssrn.7259741](https://doi.org/10.2139/ssrn.7259741). Preprint, no venue given. **This page doesn't review the paper's own text.** SSRN refuses automated reads, so the page reviews the authors' own account in two open sources:

- their post on the [Harvard Law School Forum on Corporate Governance](https://corpgov.law.harvard.edu/?p=179899), 25 March 2026.
- an [interview with Mitts](https://www.law.columbia.edu/news/archive/professor-joshua-mitts-prediction-markets-and-informed-trading) from Columbia Law School, 5 August 2026.

The data are Polymarket's on-chain trades. No funding is disclosed in the sources read.

**Status.** **Planned.** The paper-trading fills (#87) and the prediction-market strategies of #425 are where it bears. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 through a `web-fetch` subagent, which read the Forum post and the interview as verbatim text. Both SSRN pages returned 403. So I haven't seen the screens' thresholds and weights, the permutation test's design or any table. The paper wasn't read.

## Summary

**Claim.** Many trades on Polymarket look informed: large, well-timed bets that win far more often than chance. A screen flags 210,718 wallet–market pairs from February 2024 to February 2026, and they earned about $143 million. The law does little to stop it, especially on Polymarket.

**Method, as the authors describe it.**

- **Data.** "All Polymarket contracts from February 2024 to February 2026": "over 93,000 distinct markets and nearly 50,000 unique wallet addresses".
- **The unit.** The wallet–market pair, "as an insider may have advance knowledge about one event but not others".
- **The screen.** "Five signals—cross-sectional bet size, within-trader bet size, profitability, pre-event timing, and directional concentration", combined "into a composite score". The screen "is buy-side only" and "excludes positions below $500".
- **The test.** A permutation test of the flagged pairs' win rate against "the null distribution of random chance".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Polymarket, February 2024 to February 2026 | markets, wallets | over 93,000, nearly 50,000 |
| Flagged wallet–market pairs | count | 210,718 |
| Flagged pairs | win rate | 69.9% |
| The same, against the permutation null | standard deviations above | more than 60 |
| Flagged pairs | aggregate anomalous profit | about $143 million, "almost certainly a lower bound" |
| The Iran strike contract | new wallets, combined profit | six, about $1.2 million |

## Where the claims go beyond the evidence

**Profit is one of the screens.** The screen selects pairs partly for "profitability", and the result is that flagged pairs win 69.9% of the time. Selecting on profit and then finding a high win rate is partly circular. A permutation test against "random chance" would reject for any screen that keeps the winners. So the test shows the screen picks winners, not that the winners were informed. Without the paper, I can't tell how the test handles this.

**The authors can't separate information from luck.** They say "we cannot rule out the possibility that we are identifying unlikely coincidental patterns". They also say they can't see a trader's whole portfolio, and a profitable trade may be "a hedge against another position". Mitts calls it "just a statistical screen".

**The cases are anecdotes.** The Iran strike, Taylor Swift's engagement and the others are chosen examples. The sources read give no breakdown by market type.

**Credit.** The authors state plainly that the screen can't prove inside information, and that informed trading is mostly "very difficult, if not impossible, to detect". They call their profit a lower bound. They also judge each wallet one market at a time, so one trade doesn't mark a wallet everywhere.

## Use in this repo

**Trading against informed flow (point 1, #425).** The flagged examples are event markets with a few people who know the answer: military strikes, product launches, celebrity news. Those are thin markets, and the informed bets come close to the news. A strategy here that sells to buyers in such markets, or rests orders that informed buyers hit, takes the other side. So a prediction-market strategy here should avoid event markets whose outcome a few insiders know, and markets close to their resolution.

**The screen and the permutation test (point 2).** A permutation test is a sound way to ask whether a hit rate beats chance. But the null must match what was selected. For the harness, a strategy's hit rate must be tested on trades chosen before their outcomes were known. It must never be tested on trades kept for having won. The harness's verdict already works on a strategy's full record, so this applies to any screen of trades a strategy adds. The critic the issue names, Harry Crane, isn't mentioned in either source read.

**What can be concluded (point 3).** That Polymarket has many large, well-timed winning bets, more than chance alone would give, but only on the screen's own terms. Not that any of them were insider trading: the authors say so themselves.

**Fills near news (point 4, #87).** Paper trading here assumes fills at quoted prices. In a thin event market near news, a resting order is most likely to fill when an informed trader takes it. That is when it loses. So a paper trade in such markets should assume worse fills than the quote: adverse selection as well as the fee. `kalshi-makers-takers.md` finds makers lose less than takers on average, but that average includes the markets without informed flow. A paper trade near news in a thin market can't be judged by its quoted fills alone.
