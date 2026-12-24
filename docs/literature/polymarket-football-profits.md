# Who Makes Money Trading Football on Polymarket?

**Citation.** Marko Seslija (no affiliation given, `marko.seslija@gmail.com`). "Who Makes Money Trading Football on Polymarket?" SSRN 7799798 ([doi.org/10.2139/ssrn.7799798](https://doi.org/10.2139/ssrn.7799798)). Working paper, not peer reviewed. The PDF cover date is 8 December 2026. Crossref and SSRN list a posting date of 18 December 2026. The author discloses that Claude (Anthropic) assisted with editing. Analysis code is at [github.com/marses/polymarket-football-replication](https://github.com/marses/polymarket-football-replication). Wallet-level trade records are available on request. The paper states no funding.

**Status.** **Planned.** #3722 compares Polymarket's football match prices with Kalshi's and tests the odds-dispersion rule on them. This paper documents Polymarket's football fee schedule, maker–taker split, pre-kickoff share and a March catalogue-volume quirk. It also backs up our wallet-copying papers' negative findings in a new category.

**Read.** Read on 2026-12-24 from the 26-page PDF dated 8 December 2026, supplied by the maintainer. SSRN refuses automated fetches. I read the full text verbatim, including Tables 1 to 5 and Appendices S1 to S12 (Tables S1 to S10). I viewed Figures 1 to 4 and S1 as charts. I verified the arithmetic of Tables 1, 2 and S1 and Figure 1.

## Summary

**Claim.** Across 1,817 football matches on Polymarket in 2026, wallets lost $33.78 million in aggregate, almost matching the $33.71 million paid in taker fees. Before fees, money moved from small accounts to large ones, and profits concentrated in very few wallets. More long-record wallets stayed profitable across spring and autumn than chance predicts, yet rules selecting past winners lost money in the autumn.

**Method.**

- **The data.** Public blockchain trade records for 438,021 wallets across 1,817 football matches and 10,129 conditions with kickoffs from 1 January to 31 October 2026. Competitions cover the Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Champions League, Europa League (with qualifiers) and the 2026 World Cup. The 104 World Cup matches account for $3.16 billion of $5.93 billion in total purchases. Each match keeps three result conditions, both-teams-to-score, and the most traded total-goals and spread conditions with at least $1,000 volume. A fuller World Cup archive adds exact scores, half-time results and all spread and total-goals lines for 190 of 191 large accounts.
- **Periods.** Spring runs from January to May (1,016 matches). June–July covers the World Cup and 84 European qualifiers (188 matches). Autumn runs from August to October (613 matches). Spring and autumn form the two club periods.
- **Fees and rebates.** Taker fee per fill is `q * r * p * (1 - p)`, using each condition's stored rate `r`. The rate is 0 in January–February and 257 of 265 March conditions, and 0.03 from April to June. July holds 367 conditions at 0.03 and 285 at 0.05, and August to October carry 0.05. Main profits exclude maker rebates because daily rebate payouts span all markets. Appendix S2 estimates football rebates by splitting each condition's rebate share (25% at `r <= 0.03`, 15% at `r = 0.05`) by fee-weighted maker volume.
- **Persistence and deletion test.** A wallet passes the deletion test if its profit stays strictly positive in spring and autumn after dropping its three best matches per period. The test runs across eleven activity thresholds from 10 to 500 matches per club period.
- **Ex-ante selections.** Three rules use prior data only. The spring rule picks deletion-test winners with at least 40 matches (3,034 wallets) or 100 matches (657). The end-of-July rule requires passing in spring and June–July with at least 50 matches each (64 wallets). Appendix S11 adds monthly rolling 40-match re-selection.
- **Simulated benchmarks.** A *no-edge* benchmark demeans each wallet's per-match club-period profit and resamples matches with replacement within each club period. All wallets trading a drawn match receive their demeaned results together, preserving cross-wallet match correlation. A *constant-edge* benchmark randomly reassigns each wallet's own match results between spring and autumn, independently across wallets. Two further simulations swap returns within the same match, or within the same token and five-cent price band.
- **Capital and World Cup payoff grid.** Outstanding acquisition cost closes a position at the later of four hours after kickoff or one hour after the last trade. Appendix S7 tests four alternative closing rules. For World Cup matches, the author computes each account's full-time payoff over all 441 final scores from 0–0 to 20–20.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| All 438,021 wallets ($5,931.3M purchases) | profit before fees / taker fees / after fees | −$0.07M / $33.71M / −$33.78M (−$0.57 per $100) |
| Wallets under $100 (277,676) vs. $1M+ (702) | profit after fees per $100 bought | −$18.32 vs. +$0.27 |
| Same size bands | maker share / longshot (<25c) share | 5% vs. 57% / 17% vs. 3% |
| Effective taker fees per $100 bought | Jan–Feb / Apr–May / Jun–Jul / Aug–Oct | $0 / $0.57–$0.61 / $0.61–$0.69 / $0.91–$0.93 |
| All wallets | share profitable / median profit / top 1% share of gains | 37.3% / −$2.56 / 90% |
| Top 20 profits / top 20 losses | wallets trading at most 20 matches | 14 of 20 ($81.1M) / 14 of 20 ($69.8M) |
| 191 large accounts ($1M+, >=10 matches/club period) | season profit after fees (before fees, fees) | +$8.77M (+$17.97M, $9.20M) |
| `P001` and `L001` vs. other 189 large accounts | season profit after fees (189 before fees) | +$12.75M vs. −$3.98M (+$3.04M) |
| 191 large accounts in autumn | profit after fees / before fees | −$9.16M / −$6.92M |
| Estimated maker rebate pool (Appendix S2) | total / to 191 / other 189 after rebate | $7.35M / $3.20M / −$1.18M |
| Deletion test at >=100 matches/period (321 eligible) | passing wallets after fees / before fees | 28 ($3.19M club profit) / 39 |
| No-edge benchmark (20,000 seasons, 11 levels) | seasons matching observed statistic (18.79) | 18 of 20,000 (57 without `P001`) |
| Same, 100-match level | simulated mean / 95% range / P(>=28) | 17.01 / 8 to 28 / 3.1% |
| Constant-edge benchmark at 100 matches | mean (95% range) after fees / before fees | 34.67 (29–40) vs. 28 / 40.53 (35–47) vs. 39 |
| Spring >=40-match selection (2,120 active in autumn) | autumn profit after fees / before fees / with rebate | −$4.61M / −$3.41M / −$4.30M |
| End-of-July >=50-match selection (59 active) | autumn profit all / without `P001` (before fees) | +$0.04M (95% CI −1.89% to +1.20%) / −$0.38M (−$0.20M) |
| 2,217 wallets (>=20 matches/period) | spring–autumn rank correlation / top decile autumn loss | −0.05 / −$10.59M |
| 12 persistent makers (>=90c on World Cup, $36.40M) | gross-of-sales margin ($0.3M pre, $21.8M live, $14.3M post-whistle) | $104,000 (0.29c per dollar) |
| All 1,911 wallets (>=$10k, >50% at >=90c, $682M) | share profitable / total profit before and after fees | 62% / −$2.75M and −$3.28M |
| World Cup 441-score grid (190 accounts) | rank correlation of two-sided share with worst loss / profit | 0.75 / 0.01 |

The sums in Tables 1, 2 and S1 and Figure 1 match to rounding.

## Where the claims go beyond the evidence

**Combined losses equal fees by accounting identity.** Every share purchase matches another wallet's sale or opposite-side minting, so aggregate pre-fee profits must sum to zero. Here the −$70,680 residual comes from unrecorded April transfers. The paper states this identity clearly. Its real value lies in the distribution: flows from small takers to large makers, extreme skew, and the failure of ex-ante selection.

**The deletion test favors negatively skewed strategies.** Removing each wallet's three best matches hurts a directional bettor far more than a high-win-rate buyer of 90c+ outcomes. The author notes this directly: 14 of the 26 repeat winners other than `P001` and `P002` spent over half their purchases at 90c or more. So the 28-wallet count mixes market-making skill with short-volatility payoff shapes that survive top-match trimming until a rare upset hits.

**The no-edge benchmark runs after fees only.** Appendix S5 reports the constant-edge benchmark before and after fees. That shows the 10 July fee hike explains most of the after-fee shortfall against constant edge. Yet the author runs the no-edge benchmark after fees only. Because fees rose in the autumn, demeaning after-fee returns across periods shifts spring means down and autumn means up inside the simulation.

**Missing March domestic matches distort spring counts.** Polymarket's catalogue reported zero volume for 23 of 32 March Premier League fixtures (and similar shares in other domestic leagues) even when millions traded. The $1,000 volume filter drops them, leaving 98 March matches against 225 in February and 202 in April. That affects spring match counts and deletion-test eligibility, though not fee totals.

**No order book, wallet clustering or external hedges.** A wallet is an address, not a trader. One firm can split flow across wallets or hedge on Betfair or bookmakers. The paper also notes that Sirolly et al. (2025) flag 45% of earlier Polymarket sports volume as likely wash trading, and this study does not filter wash trades. Without order-book snapshots, the data cannot show whether a new entrant could fill at the makers' prices.

**Ten months on one platform.** Persistence rests on two halves of one calendar year around a World Cup and a mid-year fee increase. That cannot separate durable skill from a one-season regime.

**Credit.** The author states every major limit: the zero-sum identity, single-season window, wallet ambiguity, unmeasured wash trading and missing March volume. The paper also covers excess-share sensitivity (S4) and the deletion test's tilt toward 90c+ buyers. It releases replication code, reports exact seeds (`20261105`, `20261106`, `20261111`), clusters the no-edge resample by match, and reports pre-fee and estimated-rebate results.

## Use in this repo

**Direct support for our three Polymarket wallet-copying papers.** Our papers (`papers/polymarket-wallet-copy`, `papers/polymarket-wallet-wide-ranking`, `papers/polymarket-wallet-every-category`) find that wallet-copying rules lose money on daily Bitcoin markets. Over 80% of skilled wallets are not skilled again, and a maker-bid revision (`polymarket-btc-daily-wallet-copy-top-maker`) lost 52.9% a year to adverse selection. Seslija reaches the same result in football across 438,021 wallets. Spring-to-autumn rank correlation is −0.05, and every ex-ante selection loses money in autumn without `P001` (−$5.00M for spring >=40 matches, −$0.38M for end-of-July). Together, they close the case against copying past-profit wallets on Polymarket.

**The July 2026 fee hike does not explain the autumn losses.** Our cost model (`open_familyoffice/costs/costs.py`, `polymarket-sports`) already encodes the exact schedule Seslija documents: 0.03 from 30 March 2026 and 0.05 for markets listed from 10 July 2026. Appendix S2 matches that split (367 July conditions at 0.03, 285 at 0.05). It also shows February Serie A stored rates were zero despite Polymarket's 11 February changelog. Crucially, the autumn losses of the 191 large accounts (−$6.92M before fees) and the spring selection (−$3.41M before fees) occur even before fees. Higher fees hurt persistent makers against the constant-edge benchmark, but they did not create the autumn reversal.

**Maker rebates do not rescue losing rules.** `open_familyoffice/costs/costs.py` leaves out Polymarket maker rebates. Appendix S2 shows rebates dropped from 25% to 15% of taker fees on 10 July 2026. Adding estimated rebates never flips the sign of any group's result. Leaving rebates out of `costs.py` remains the right conservative default.

**Buying near-certain outcomes does not pay for a slow trader.** Even the 12 persistent makers posting bids at 90c+ during play and after the whistle earned only 0.29c per dollar gross of later sales. Across all 1,911 wallets active there ($682M bought), the group lost $2.75M before fees and $3.28M after fees. At `r = 0.05`, a taker buying at 95c pays 0.25c per dollar in fees alone, erasing the makers' entire margin before counting the spread or queue priority. This aligns with the rejection of `polymarket-btc-daily-final-hours-favourites` (−17.5% a year) and argues against adding a late-match near-certainty rule.

**Concrete inputs for #3722 and our football strategies.** Our bookmaker football strategies (`papers/football-flb-margin-free-equal`) bet pre-match favourites on European leagues at zero extra commission. By contrast, Polymarket football takers now pay 0.91% to 0.93% of purchases in taker fees (`r = 0.05`). The dominant profitable accounts also trade live during play rather than pre-kickoff. `P001` spends only 11% pre-kickoff, and the 26 other repeat winners spend about 2%. Like Bürgi et al. (`docs/literature/kalshi-makers-takers.md`), the fill side decides the return. Small accounts fill 5% as makers and lose 18.3% per dollar, while $1M+ accounts fill 57% as makers and earn 0.27%. For #3722, pulling Polymarket football history must guard against the March zero-volume catalogue bug so a volume filter does not drop active markets.
