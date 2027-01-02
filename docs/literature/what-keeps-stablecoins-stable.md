# What Keeps Stablecoins Stable?

**Citation.** Richard K. Lyons (Haas School of Business, UC Berkeley) and Ganesh Viswanath-Natraj (Warwick Business School). "What Keeps Stablecoins Stable?". *Journal of International Money and Finance* 131, 102777, March 2023 (earlier NBER Working Paper 27136, May 2020). [doi.org/10.1016/j.jimonfin.2022.102777](https://doi.org/10.1016/j.jimonfin.2022.102777).

**Status.** **used**. The paper establishes how primary-market mint-and-redeem arbitrage sustains dollar pegs and explains why stablecoin premiums rise during crypto crashes. Its findings inform the risk drivers and crypto-hedge strategies evaluated in `docs/tickers/CRCL.md`.

**Read.** Read on 1 January 2027 via web search of NBER Working Paper 27136, RePEc, eScholarship, and *Journal of International Money and Finance* records. The paywalled journal tables were not read verbatim. Numbers below come only from verified abstracts and working-paper summaries.

**Summary.**

- **Claim.** Decentralized arbitrage between primary-market mint/redemption facilities and secondary exchanges—not discretionary treasury issuance—keeps dollar stablecoins pegged to \$1.00.
- **Method.** Exchange-rate microstructure analysis of secondary-market prices, primary treasury issuance, and arbitrage spreads. The study covers Tether's 2019 Ethereum migration and the March 2020 crypto crash.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Arbitrage spread before reform | Pre-2019 Omni-layer issuance | ~70 bps |
| Arbitrage spread after reform | Post-2019 Ethereum migration | ~30 bps |
| Absolute peg deviation | Post-reform vs pre-reform | Cut roughly in half |
| Safe-haven crisis premium | March 2020 COVID-19 crypto crash | >100 bps above \$1.00 |

**Where the claims go beyond the evidence.**

- **Tether-centric sample.** The core natural experiment studies `USDT`'s 2019 migration to Ethereum, before `USDC` reached institutional scale or Circle listed on the NYSE.
- **Pre-SVB banking regime.** The sample ends before the March 2023 Silicon Valley Bank failure. That weekend freeze halted primary redemptions and pushed `USDC` to a steep discount.
- **No issuer equity pricing.** Stablecoin peg stability does not guarantee stable issuer equity returns, because `CRCL` prices growth expectations, distribution fees, and interest-rate cycles.
- **Full tables unread.** Exact regression standard errors and `USDC`-specific sub-sample estimates were not verified from the paywalled PDF.

**Use in this repo.**

- **Explains crypto-crash asymmetry.** During crypto selloffs, flight to dollar stablecoins can boost on-chain stablecoin demand even as speculative crypto equities (`CRCL`, `COIN`) sell off sharply.
- **Supports relative-value pairs.** Separating `CRCL`'s high crypto-equity beta from spot Bitcoin (`IBIT`) or futures (`BITO`) tests whether stablecoin-issuer risk differs from directional Bitcoin exposure.
- **No peg-arbitrage implementation.** Our daily backtester trades regulated NYSE equities and ETFs and does not execute intraday stablecoin mint-and-redeem arbitrage.
