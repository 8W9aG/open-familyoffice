# The Impact of Volatility Targeting

**Citation.** Campbell R. Harvey (Duke University, an advisor to Man Group), with Edward Hoyle, Russell Korgaonkar, Sandy Rattray, Matthew Sargaison and Otto Van Hemert (Man Group). "The Impact of Volatility Targeting". *The Journal of Portfolio Management* 45(1), Fall 2018, pp. 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014). The issue's citation is correct. The futures data are Man AHL's. The article has no conflict statement. Five of the six authors work for Man, which runs volatility-targeted funds.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this is one of the reviews it rests on. The rule grammar already has a `target_volatility` sizing (#612). This paper says where to use it. No code in the repo depends on the paper yet.

**Read.** Read on 2026-11-29 from the published article, 21 pages, which Harvey hosts on [his Duke page](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf). A subagent read the whole text. The exhibits' tables are printed in a shifted font, and the subagent decoded them by adding 29 to each character. I repeated the decode on Exhibit 5 and got the same row. So the table numbers below come from that decode, not from plain text. I checked 7 quotes in the prose. The scatter plots, and the online supplement with kurtosis, drawdowns and risk parity, are not in the text.

## Summary

**Claim.** Scaling a position to a constant volatility raises the Sharpe ratio of risk assets, equities and credit, but not of bonds, currencies or commodities. In all of them it cuts the volatility of volatility and the left tail. The gain for risk assets comes from the leverage effect: volatility rises after losses, so the scaled position falls, which works like momentum.

**Method.**

- **Data:**
  - US equities from July 1926, daily, from Kenneth French's website.
  - US 10-year bonds from 1962, from Federal Reserve yields.
  - 50 futures and forwards from 1988: commodities, currencies, equity indexes and bonds, from Man AHL.
  - US credit.
- **The scaling:** the authors scale each day's return by a 10% target over a volatility estimate. The estimate "is known a full 24 hours ahead of time, using returns up to t – 2." The estimate is an exponentially weighted standard deviation of daily returns, with a half-life of 10 to 90 days, 20 by default. A constant near 1, set on the whole sample, makes the realised volatility hit the target. No leverage cap is stated.
- **Measures:** the Sharpe ratio before and after costs, turnover, the volatility of volatility, and the mean of returns beyond the 1% and 5% tails. All are on overlapping monthly returns.
- **Costs:** 1 bp per unit traded for equities, 0.5 bp for bonds and credit, and 1 to 3.5 bps for commodities. The authors say these reflect costs after 2008.

**Findings, as the source reports them.** Sharpe ratios after costs. Exhibits are decoded, as the Read note says.

| Setting | Measure | Unscaled | Scaled, 20-day half-life |
| --- | --- | --- | --- |
| US equities 1927–2017 (Exhibit 5) | Sharpe ratio | 0.40 | 0.49 |
| The same | volatility of volatility | 4.6% | 1.8% |
| The same | mean of the worst 1% of months | −11.4% | −9.0% |
| The same | turnover a year | 0 | 2.39 |
| S&P 500 futures 1988–2017 (Exhibit 8) | Sharpe ratio | 0.50 | 0.59 |
| US bonds 1963–2017 (Exhibit 11) | Sharpe ratio | 0.25 | 0.06 |
| 10-year Treasury futures 1988–2017 (Exhibit 13) | Sharpe ratio | 0.64 | 0.63 |
| 60/40, 1988–2017 (Exhibit 16) | Sharpe ratio, unscaled / assets scaled / assets and portfolio scaled | 0.80 / 0.87 | 0.90 |
| The same | volatility of volatility | 3.4% | 1.3% (both levels scaled) |

The prose gives the equity result: "The Sharpe ratio improves from 0.40 (unscaled) to between 0.48 and 0.51 (volatility scaled)". For bonds, "volatility scaling decreases the Sharpe ratio over this period", and the authors trace this to the years before 1980. Their conclusion: "Our research shows it is a mistake to extrapolate this effect to other assets". The equity gain's only formal test is a daily regression intercept of 0.64 bp, t = 3.05, with Newey–West errors.

## Where the claims go beyond the evidence

**One test, for one asset.** Only the US equity result has a test statistic. No Sharpe ratio, and no difference between two, has a standard error. Gains of 0.09 in the Sharpe ratio over 30 years, as for S&P futures, are within noise.

**A constant set on the whole sample.** The constant that makes the realised volatility hit 10% uses every year. It doesn't change the Sharpe ratio, but it is a look-ahead in the level of risk.

**The US is a winner.** The authors state that "the United States is an ex post winner". The long equity result is one country's century.

**The supplement holds key evidence.** Kurtosis, drawdowns and the risk parity results are only described in words. Their numbers are in an online supplement that isn't in this text.

**Costs are modern.** The authors state that their cost estimates "are not necessarily representative of trading costs further back in time." So the net results for 1927 to 1987 use costs from after 2008.

**A conflict.** Five authors work at Man, which sells volatility-targeted products. The article has no disclosure statement.

## Use in this repo

**Where volatility targeting raises the Sharpe ratio (point 1).** For equities and credit, by about 0.1, through the leverage effect. For bonds, currencies and commodities, not at all, and for US bonds it fell. In every class, it cuts the volatility of volatility and the left tail. So the reason to target volatility differs by asset:

- **Equity strategies:** for the return, and for the tail.
- **Others:** for the tail only. The Sharpe ratio isn't a reason.

**Compared with the two pages on volatility-managed portfolios.** All three scale by recent volatility, but they ask different questions:

- **Moreira and Muir (`volatility-managed-portfolios.md`)** scale by variance, on monthly data, and report the alpha on the unscaled factor.
- **Cederburg et al. (`volatility-managed-portfolios-reply.md`, #604)** show that the gain mostly fails in real time, across 103 strategies. For the market it vanishes, and its in-sample gain sits around the Great Depression.
- **This paper** scales by volatility, daily, with a one-day lag. It finds a gain for US equities over 1927–2017, and over 1988–2017 for S&P futures, a period that Cederburg et al.'s Depression explanation doesn't cover.

The papers don't contradict each other as much as they seem to. This paper's gain is the Sharpe ratio of the scaled asset alone, which Cederburg et al. found was positive for the market (0.51 against 0.42). Their negative result is about a mix of scaled and unscaled built in real time. For #605's test on SPY, the honest prior is a small gain, about 0.1 in the Sharpe ratio. No test in the paper is strong enough to rely on.

**At the pool, at each strategy, or both (point 2).** The 60/40 test answers this. Scaling each asset raised the Sharpe ratio from 0.80 to 0.87, and scaling the portfolio too raised it to 0.90. The volatility of volatility fell from 3.4% to 1.3%. The portfolio step, in the authors' words, "essentially adjusts for time variation in the correlation between different assets." In the repo:

- **At each strategy:** a rule's sizing can set `target_volatility` (#612). The interpreter scales the book down to the target on its trailing volatility, but never up, because shares can't sum to more than 1. So a strategy here can only cut risk, which is the tail benefit, not the leverage the paper uses.
- **At the pool:** the pool score scales the pool to a risk target σ* and a leverage cap L (`docs/soundness.md` S2, #596). That is the portfolio step. With L near 1 (`leverage-aversion-risk-parity.md`), the pool can scale down in turbulent times but can't lever up in calm ones.

So the paper supports both levels. But the repo's caps on leverage mean it gets the tail benefit at both levels, and only part of the Sharpe benefit.

**Turnover and costs.** Scaling with a 20-day half-life turns the position over about 2.4 times a year. At the paper's costs, that is less than 0.01 off the Sharpe ratio. The repo's costs for ETFs are similar. Slower half-lives trade less with about the same Sharpe ratio, so a 60- or 90-day half-life is a sensible default here.

**Trials to count (#7):** the half-life, the target, daily or intraday data, and whether to scale the assets, the pool or both.
