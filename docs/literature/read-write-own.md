# Read Write Own

**Citation.** Chris Dixon. *Read Write Own: Building the Next Era of the Internet*. Random House, New York, 2024. ISBN 9780593731383, ebook ISBN 9780593731406. A book of 14 chapters in five parts. Dixon leads a16z crypto, the crypto funds of the venture firm Andreessen Horowitz. His author note gives them "more than $7 billion of committed capital dedicated to investing in crypto". The back matter discloses that "a16z and its affiliates maintain investments in several of the companies, tokens, or blockchains discussed in this book". The chapters read name no holding where they make a claim.

**Status.** **Not applicable.** The book is an argument for a market, not a source of tests or data. It gives no unlock calendars, no fee schedules by venue and no check on volume. The repo's checks on crypto come from other reviews: wash trading (`crypto-wash-trading.md`), survivorship (`crypto-survivorship-bias.md`) and Coinbase's fees (`costs.py`).

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer. A subagent read:

- chapter 8 (take rates).
- chapter 10 (tokenomics).
- chapter 12 (the computer against the casino).
- chapter 14's section on financial infrastructure.

It also read the author note. I checked the quotes below against the text. Three tables didn't come through in the text: the take rates of blockchain networks, and the lists of faucets and sinks. Not read: chapters 1–7, 9, 11 and 13, the rest of 14, and the notes, which may hold the sources of the figures.

## Summary

**Claim.** Corporate networks attract users and then extract value from them. Blockchains allow networks that their users own through tokens, with low take rates fixed in code.

**Method.** Argument from history and design: protocol networks such as email, corporate networks such as Facebook, and the blockchains that the author's firm invests in. The figures are round and given without dates or sources in the text.

**Findings, as the book reports them.**

| Claim | The book's figure | Where |
| --- | --- | --- |
| Corporate take rates | YouTube takes 45%. Social networks take "about 99 percent" of ad revenue. Apple takes "as high as 30 percent". Card networks take 2–3%. Marketplaces take 6–13% | Ch. 8 |
| Blockchain take rates | "ranging from below 1 percent to 2.5 percent" | Ch. 8 |
| Competition lowers take rates | after Blur took market share, "OpenSea lowered its take rates" | Ch. 8 |
| Supply and price | "Faucets that are too strong can lead to more supply than demand—and therefore downward price pressure" | Ch. 10 |
| Valuation | tokens can be valued "using traditional financial metrics such as price-to-earnings ratios" | Ch. 10 |
| Cycles | "multiple boom-and-bust cycles, each one bigger than the last" | Ch. 10 |
| The casino | offshore exchanges with leveraged derivatives. "At worst, they're outright Ponzi schemes" | Ch. 12 |
| Fees | stablecoin payments' "transaction fees are still too high to handle smaller, everyday payments" | Ch. 14 |

## Where the claims go beyond the evidence

**The author has a stake, disclosed only at the back.** The disclosure is one sentence after the author note, with a link to a16z's list. The chapters that praise Ethereum, Uniswap and others don't say which of them the firm holds. A reader can't weigh a claim by the author's interest in it (`skin-in-the-game.md`).

**The take rates have no method.** The book doesn't say how a blockchain's take rate is measured: fees against value moved, or against something else. The table that compares them is lost from the text, and the figures in the chapters read carry no dates.

**Valuation is asserted, not shown.** P/E ratios for tokens are proposed with no earnings figure, no example and no discount rate. The author concedes the key unknown: "Will the network be popular? It's impossible to know."

**The winners are survivors.** "Some networks will succeed, and some won't." The examples are all survivors: Bitcoin, Ethereum, Uniswap, Aave, Compound and Curve. The book gives no failure rate and no count of the tokens that died.

**The casino critique leaves out the data.** The author criticises speculation, FTX and memecoins. But he says nothing on wash trading or fake volume, or on which venues' prices and volumes to trust. Manipulation appears only as something the law forbids.

**Credit.** The author states limits. He calls a critique of recentralisation "an insightful critique". He admits DeFi is self-referential, and that fees remain too high for small payments. He also says "Paying excessive attention to prices is a bad sign—a hallmark of casino culture".

## Use in this repo

**The crypto checks come from elsewhere, and the registry has them.** A dataset's entry states its `survivorship`, and a venue states whether it is `regulated` (`registry/README.md`). The regulated field cites the finding that about 70% of unregulated exchanges' volume in 2019 was wash trading (`crypto-wash-trading.md`, #84). Delisted coins and their returns are the subject of `crypto-survivorship-bias.md` (#85). The book adds nothing to either check.

**Costs are by venue, not by protocol.** `costs.py` has Coinbase Advanced's fees for the US and the UK. The book's take rates are what a network charges its users, not what a trader pays. A strategy on decentralised exchanges would need gas and slippage, and the book gives no figures for either. No registry entry trades crypto yet, so that cost model waits for one.

**Token schedules could be events, but the book has none.** Unlocks, vesting and issuance are dated in a token's own documents, so they could be point-in-time events for a strategy. The book only proposes lockups as a policy. A test would need a dataset of schedules, each recorded as known at its date. No open issue asks for one, and it would come after a crypto market is in use.

**Its criteria for winners can't be tested without hindsight.** "Useful services that attract users to the network" are known only after the fact. A rule stated in advance would need on-chain usage at each date, and the dead networks with it (#85). The thesis on take rates is the same argument as *Chokepoint Capitalism* from the investor's side (`chokepoint-capitalism.md`, #119). Neither gives a test.
