# Risks and Returns of Cryptocurrency

**Citation.** Yukun Liu (University of Rochester) and Aleh Tsyvinski (Yale University). "Risks and Returns of Cryptocurrency." *Review of Financial Studies* 34(6), June 2021, pp. 2689–2727. [doi.org/10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113). An earlier working paper circulates as [NBER w24877](https://www.nber.org/papers/w24877), August 2018. The authors use CoinMarketCap prices, Kenneth French stock factors, Google Trends, and Twitter post counts. They release no code or replication data and report no external funding conflict.

**Status.** **Used.** Several registered `BTC-USD` strategies, including `bitcoin-attention`, `crypto-momentum-30d`, and the `btc-*` deep-dive strategies, build directly on its time-series momentum, attention, and low-factor-exposure results.

**Read.** Read on 2026-12-31 from the published abstract, NBER working paper summary, and secondary bibliographic records. I did not read the paywalled *Review of Financial Studies* PDF verbatim. Headline figures below come from the NBER working paper tables and published abstract.

**Summary.**

- **Claim.** Cryptocurrency returns exhibit no significant exposure to traditional equity, currency, commodity, or macroeconomic factors. Instead, time-series momentum and investor attention strongly predict future Bitcoin, Ethereum, and Ripple returns.
- **Method.** The authors analyze daily and weekly returns for Bitcoin (2011–2018), Ripple (2012–2018), and Ethereum (2015–2018) from CoinMarketCap. They regress coin returns on CAPM, Fama-French three-factor and five-factor equity models, currency factors, gold, and macro series. They test network adoption proxies (wallet users, active addresses, transaction counts) and mining production proxies (electricity and hardware costs). They also test 1- to 4-week time-series momentum and Google and Twitter attention indices.
- **Findings, as the source reports them.**

| Finding | Setting | Reported figure |
| --- | --- | --- |
| Equity, FX, and gold betas | BTC, ETH, XRP, 2011–2018 | Statistically indistinguishable from zero |
| Top momentum quintile (1-week) | Weekly BTC returns, 2011–2018 | 11.22% mean weekly return, Sharpe 0.45 |
| Bottom momentum quintile (1-week) | Weekly BTC returns, 2011–2018 | 2.60% mean weekly return, Sharpe 0.19 |
| Daily time-series momentum | Daily BTC returns, 2011–2018 | Positive continuation over next 1 to 7 days |
| Investor attention predictability | Google search and Twitter proxies | High attention predicts positive 1- to 2-week returns |
| Production factor exposure | Electricity and hardware indices | No statistically significant return exposure |

**Where the claims go beyond the evidence.**

- **Pre-institutional sample.** The 2011–2018 sample ends before regulated US spot Bitcoin ETFs, CME futures maturation, and 2022–2026 Federal Reserve tightening cycles. Bitcoin's correlation with `SPY` rose sharply after 2020.
- **No trading costs or spreads.** The paper reports gross returns on CoinMarketCap composite prices. Retail crypto exchanges charge 50 to 90 bps per side, which erodes short-horizon daily and weekly momentum signals.
- **Composite price noise.** CoinMarketCap averages prices across unregulated offshore exchanges that suffered heavy wash trading during 2017–2018 ([crypto-wash-trading](crypto-wash-trading.md)).
- **Multiple testing across horizons.** The authors test many daily, weekly, attention, and industry-exposure specifications without a formal deflated Sharpe ratio or stepwise multiple-testing correction.

**Use in this repo.**

- **Cross-asset diversification.** Our `BTC-USD` profile (`scripts/ticker_profile.py BTC-USD`) confirms a modest full-sample `SPY` correlation of 0.253 and `GLD` correlation of 0.116 from 2015 to 2026. This low correlation still motivates cross-asset risk-parity and crisis-barbell strategies combining `BTC-USD` with `GLD`, `VGSH`, and `VGIT`.
- **Cost-filtered trend instead of weekly churn.** Because `coinbase-advanced-us` charges 90 bps taker fees per side, weekly momentum churn fails net of costs in this repo. Slower trend, volatility-managed, and macro-regime filters capture the paper's persistence effect with far lower turnover.
- **Attention and Wikipedia series.** Our registry already pairs `BTC-USD` with `wikipedia: "Bitcoin"` (`registry/tickers/BTC-USD.yaml`), supporting the candidate strategy `bitcoin-attention`.
- **Open question.** No decision-rule change applies. Future work can test whether post-2024 spot ETF flows change Bitcoin's equity beta permanently.
