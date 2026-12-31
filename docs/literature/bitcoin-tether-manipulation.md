# Is Bitcoin Really Untethered?

**Citation.** John M. Griffin (University of Texas at Austin) and Amin Shams (Ohio State University, then University of Texas at Austin). "Is Bitcoin Really Untethered?" *Journal of Finance* 75(4), August 2020, pp. 1913–1964. [doi.org/10.1111/jofi.12903](https://doi.org/10.1111/jofi.12903). An earlier working paper circulated in June 2018. The authors analyze Bitcoin and Omni-layer Tether blockchain ledgers plus hourly exchange prices. They release no replication code and report no external funding conflict.

**Status.** **Not applicable** as a direct trading signal, because the repo holds no live stablecoin issuance or on-chain wallet dataset. The paper serves as a structural risk caveat for `BTC-USD` in [docs/tickers/BTC-USD.md](../tickers/BTC-USD.md).

**Read.** Read on 2026-12-31 from the published abstract, journal metadata, and secondary bibliographic summaries. I did not read the paywalled *Journal of Finance* PDF verbatim. Headline figures below reflect the published abstract and secondary summaries.

**Summary.**

- **Claim.** Tether (USDT) issuance during the 2017–2018 crypto boom followed a supply-driven pattern rather than organic dollar demand. Concentrated flows from one large Bitfinex entity coincided with roughly half of Bitcoin's 2017 price surge.
- **Method.** The authors reconstruct wallet-to-wallet flows on the Bitcoin and Omni-layer Tether blockchains from March 2017 to March 2018. They match hourly Tether flows leaving Bitfinex to hourly Bitcoin returns on Tether-enabled and USD-only exchanges. They compare a demand-pull hypothesis against a supply-push hypothesis by testing whether Tether purchases follow negative Bitcoin returns and round-number price thresholds.
- **Findings, as the source reports them.**

| Finding | Setting | Reported figure |
| --- | --- | --- |
| Sample window | Omni-layer USDT and BTC blockchain | March 2017 to March 2018 |
| Concentration of return impact | Hours with largest lagged USDT flows | Under 1% of hours explain roughly 50% of 2017 BTC rise |
| Timing relative to drawdowns | Hourly BTC returns before USDT flows | Flows follow market downturns and price drops |
| Entity concentration | Wallet clustering on Bitfinex | Flows trace mainly to one large Bitfinex player |
| Cross-coin spillover | Other major cryptocurrencies, 2017–2018 | Similar return concentration in non-BTC coins |

**Where the claims go beyond the evidence.**

- **Single historical bubble.** The March 2017 to March 2018 sample covers one retail-driven cycle when Tether ran on the Omni layer. It does not test post-2020 multi-chain stablecoins or regulated US spot Bitcoin ETF flows.
- **Identification debate.** Follow-up academic work (such as Lyons and Viswanath-Natraj) argues that institutional OTC desks and arbitrageurs mint stablecoins in discrete batches during dips. That behavior can produce similar flow-return timing without unbacked manipulation.
- **Incomplete off-chain ledger.** Blockchain clustering cannot observe off-chain dollar wire transfers into Tether's bank accounts, so reserve backing remains inferred rather than directly observed.
- **No trading-rule evaluation.** The paper tests market integrity rather than an out-of-sample, cost-adjusted trading strategy.

**Use in this repo.**

- **Structural tail-risk caveat.** Even though `BTC-USD` trades for real US dollars on Coinbase Exchange, offshore stablecoin liquidity still affects global Bitcoin price discovery. A stablecoin de-peg or regulatory enforcement shock can trigger sharp drawdowns on Coinbase.
- **No on-chain signal yet.** Our registry holds no stablecoin supply or on-chain wallet dataset. Any strategy that trades stablecoin issuance flows must first add a point-in-time stablecoin supply dataset under `wanted`.
- **Motivation for drawdown control.** Because single-entity or liquidity-regime shocks can move Bitcoin violently, our `BTC-USD` strategies prioritize volatility targeting, macro-regime filters, and pairing with uncorrelated reserves (`GLD`, `VGSH`, `VGIT`).
- **Open question.** None for the protocol.
