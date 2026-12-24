# Testing Market Efficiency and Market Selection: Evidence from Prediction Markets

**Citation.** Felix Reichenbach (Technische Universität Berlin, Chair of Finance and Investment) and Martin Walther (German International University in Berlin, Chair of Financial Markets, Investment, and Banking). "Testing Market Efficiency and Market Selection: Evidence from Prediction Markets". Working paper on SSRN, abstract [7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681). The PDF has no version line or date. Its file metadata gives 24 November 2026, and the research digest (#2138) gives 4 December 2026 as the SSRN date. Preprint, no venue given. The paper extends the authors' earlier working paper, SSRN [5910522](https://dx.doi.org/10.2139/ssrn.5910522), which #983 reviews. The data come from Polymarket's on-chain event logs. The collection follows the authors' SSRN 7552098 and builds in part on Becker's [prediction-market-analysis](https://github.com/Jon-Becker/prediction-market-analysis) repository. The paper links no code or data of its own. It discloses no funding.

The paper confirms the digest's claims, with one correction. It says that copy-trading alpha "is negative by early 2026". The paper says that by early 2026 the returns are near zero at once and negative after a delay of a few seconds.

**Status.** **Used.** Since #2507, `open_familyoffice/costs/costs.py` gives each Polymarket cost model the date when its taker fee began. The paper pointed to these dates. The dates themselves come from Polymarket's changelog, and they agree with the paper. The 15-minute crypto markets began to pay on 2026-01-05, and new crypto markets on 2026-03-06. The other categories began with "Fee Structure V2" on 2026-03-30. It is also evidence on the rejected `kalshi-large-taker-follow`, but it changes no rule.

**Read.** Read on 10 December 2026 from the 47-page PDF (`ssrn-7745681.pdf`) that the maintainer supplied, because SSRN refused this machine. I extracted the text with `pdftotext` and read all of it in the source's own words. That covers the abstract, sections 1 to 7, the references, Appendices 1 to 3, and Tables 1, A1 and A2. I did not see Figures 1 to 7 or A1 to A5 as images. I have only their captions and the text that describes them, so no number here comes from a plot.

## Summary

**Claim.** Some Polymarket traders have prediction skill that persists out of sample, which is against strong-form efficiency. The share of skilled traders grows while unskilled traders leave, as market selection predicts. Copying the skilled traders' public trades paid in early 2025. By late 2025 the gain was gone within seconds. So for retail traders the market is in effect semi-strong-form efficient.

**Method.**

- **Data.** All of Polymarket's V1 exchange, 21 November 2022 to 28 April 2026, from on-chain event logs. The authors keep only settled two-outcome markets with at least one trade. They record each sale at price P as a purchase of the other outcome at 1 − P. Each trade appears once for each counterparty.
- **Skill.** A trader's unit gain is payoff less price, Y − P, for each trade. The test is the trader's mean unit gain against zero, with standard errors clustered by market. The test covers only traders in at least 25 resolved markets. A trader is "skilled" at t > 3.0 and "unskilled" at t < −3.0.
- **Existence of skill.** The distribution of one-sided p-values, against the uniform distribution under the null of no skill.
- **Market selection.** The false discovery rate method of Storey (2002) and Barras, Scaillet and Wermers (2010), with λ = 0.5. It runs at 16 monthly cut-offs, January 2025 to April 2026. Kaplan-Meier survival curves over 180 days for eight monthly cohorts, January to August 2025. An exit is 60 days with no trade.
- **Persistence.** The authors class traders on three months and test them on the next three, in five periods from February 2025 to April 2026.
- **Copy-trading.** At the start of each month, the copier chooses the top 500 traders by clustered t-statistic. Only markets resolved before that date count. The copier buys the same contract at the first trade by anyone else at least k blocks later. The delays run from the next trade (N = 1) and 1 block (about 2 seconds) to 1,000 blocks (about 33 minutes). An order with no trade within 1,000 blocks does not fill. The copier copies only prices from 0.01 to 0.99. The return is (Y − P) / P.
- **Contrarian.** The same test buys the other side of the bottom 500 traders.
- **Inference.** OLS standard errors clustered by market, by trader and both ways. The paper uses the largest of the three.
- **Portfolios.** 10,000 portfolios a month of 1,000 trades, drawn without replacement from the copied trades. A pool needs at least 5,000 trades.
- **Costs.** None. The spread, Polymarket's fees and gas are not counted.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| V1, settled markets | trades, markets, wallets | 1.455 billion, about 844,000, over 2.3 million |
| Copy-trading sample, prices 0.01 to 0.99 | trades | 1.339 billion |
| Traders in 25 or more markets, January 2025 to April 2026 | eligible traders | 63,200 to 636,200 |
| Same, with t > 3.0 (not corrected for false discoveries) | skilled traders | 900 to 24,300 |
| Same, with t < −3.0 | unskilled traders | 6,200 to 12,000 |
| False discovery rate, January 2025 to February 2026 | share skilled | 1.2% to 4.2% |
| False discovery rate, January 2025 to April 2026 | share unskilled | 9.7% to 1.7% |
| Unskilled traders, over 180 days | share still active | about 40% to 70% |
| Skilled out of sample, five 3-month periods | mean gain above 0 | 61.1% to 85.3% |
| Same | t > 1.96, t > 3.0 | 29.1% to 63.9%, 19.2% to 53.6% |
| Unskilled out of sample, periods 2 to 5 | mean gain below 0 | 65.9% to 76.3% |
| Unskilled out of sample, period 1 (February to April 2025) | mean gain below 0 | 34.4% |
| Copy top 500, at the original trade (k = 0), first half of 2025 | mean return | 10% to 35% (text), 12.1% to 35.5% (Table A2) |
| Copy, January 2026 (Table A2) | return at k = 0, +1 block, +1,000 blocks | 0.2% (t 0.28), −1.0% (t −1.60), −8.9% (t −2.06) |
| Copy, December 2025 (Table A2) | return at +1 block, +1,000 blocks | −1.7% (t −3.19), −12.2% (t −2.39) |
| Copy, February 2026 (Table A2) | return at +1 block, +150 blocks | −0.7% (t −0.73), −11.2% (t −7.39) |
| Copy, March 2026 (Table A2) | return at k = 0, +1 block | 2.7% (t 3.67), −0.3% (t −0.37) |
| Copy, quarterly robustness, 2025 | return at k = 0 | 4% to 10% |
| Portfolio simulation, late 2025 to early 2026 | share of profitable portfolios at k = 0 or +1 block | about 50% |

The mean unit gain at k = 0 falls too, from 3.93 cents a contract in January 2025 to 0.51 in January 2026 (Table A1). The contrarian strategy has "no consistent unit gains", and its returns are "often negative and highly volatile".

## Where the claims go beyond the evidence

**No costs, and the copier fills at a trade price.** The copier fills at the next trade's price, with no spread, fees or gas. The authors say that costs would only strengthen the late-sample result, and that is correct. But costs also cut the early-sample result, and the paper does not test it net of costs. The authors argue that early gains above 10% exceed "realistic gas and transaction costs", but they give no number for those costs.

**Skill share uses outcomes known after the cut-off.** Figure 1 and the market-selection tests class each trader with all trades before a cut-off, including markets that resolved later. The authors say so. So the skill shares in sections 5.1 and 5.2 are not what a trader could know at the cut-off. The copy-trading tests do not have this problem: they use only markets resolved before each cut-off.

**Persistence counts only traders who stay.** The out-of-sample shares count only skilled traders "who remain active". The paper does not report how many dropped out, or how the shares change if they count as failures.

**The null for persistence.** The paper compares its t > 1.96 shares with 2.5% "assuming a standard normal distribution". Each trader has at least 25 markets but may have few, so a Student's t would be more exact. The difference is small beside shares of 29% and more.

**No correction across delays and months.** Table A2 has 16 months and 13 delays. The paper marks |t| ≥ 1.96 as significant in each cell, with no correction for 208 tests. Single positive months, such as March and April 2026, should therefore carry little weight. The authors give April 2026 little weight themselves, because it is a part month at the V2 change.

**One venue, one period.** The copy test covers 16 months on Polymarket only. The authors say that they did not test Kalshi or other venues, and that confounding events may affect the result.

**Wallets are not traders.** The authors say that one trader can use many wallets, which could hide skill and dilute the copy pool. They also say that their copy rules are simple, so a better selection could still pay.

**A causal story for fees.** The rebound of skilled traders' gross returns in March 2026 reads, in the paper, as a response to the new fees. The authors call this "descriptive", and one month at the fee change does not separate it from other causes.

## Use in this repo

**It agrees with the rejected `kalshi-large-taker-follow`.** That strategy follows the side that a day's large takers bought on Kalshi's Fed, CPI and payrolls markets. The harness rejected it with a Sharpe ratio of −0.91. Its positions won 60.8% of the time, at a mean cost of 63.7c a contract. The strategy's write-up says that the price "had already moved up" before the follower could trade. This paper finds the same thing on Polymarket with a much larger sample. Copying skilled traders' trades lost its gain within one to three blocks by late 2025. The repo's fill rule, `fill` in `open_familyoffice/betting/contract_fills.py`, waits for a later taker trade on the same side within a day. That is slower than every delay that the paper tests. So a rule that follows another trader's public trade at a daily decision should not be expected to pay, on either venue.

**It does not test `polymarket-btc-monthly-taker-flow-fade`.** That rule fades a week of one-sided taker flow, and holds to resolution. Its paper gives a Sharpe ratio over bills of 1.24 and a DSR of 0.975 on 28 settled positions. This paper's contrarian test is the closest to it, and it buys against the 500 least skilled wallets. It found no consistent gain. But it selects by wallet, not by the size and direction of a week's flow, and it holds the same contracts across all categories. So it neither supports nor counts against the fade. It does say that faded flow is less often uninformed as unskilled traders leave, which a paper trade of the fade should watch.

**It gives the dates of Polymarket's fees, which the repo does not record.** The paper says that V1 was "fee-free" until January 2026. Then "price-dependent taker fees for selected short-duration cryptocurrency markets" began, with a "broader expansion announced in late March 2026". Before #2507, the repo's `costs.polymarket` charged today's rate on every fill, whatever the date. That overcharged a replay of 2024 and 2025 trades. The fade's paper already notes that Polymarket "charged no fee on most markets for much of the sample". #2507 dates each fee from Polymarket's own changelog, with this paper as a pointer. #2513 holds the rates that changed after each start date.

**It is a reference for the review of Jia and Sun (#2110).** Both papers find a small set of skilled Polymarket wallets. This paper adds that the market prices their public trades within seconds, so a slow follower does not earn their edge. A comment on #2110 records the comparison for that review.

**Wallet data.** The repo's Polymarket fetcher (`open_familyoffice/data/markets/polymarket.py`) stores trades for named series, not each wallet's history. A copy-trading unit would need the full on-chain history, as this paper uses. With the paper's own result, such a unit would need fills within seconds, which the repo's daily replay cannot model. So this review opens no issue for it.
