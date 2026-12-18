# Does a Ranking Across Polymarket's Series Find Better Wallets to Copy in Its Daily Bitcoin Markets?

An earlier paper ranked Polymarket wallets on their trades in one series of daily Bitcoin markets, and found that skill persists in rank but that copying the best wallets does not pay. Here each wallet is ranked on every settled market that it traded in six series: four crypto series, monthly Bitcoin price targets and the Federal Reserve's rate decisions. The outcome stays each wallet's next 30 days in the daily Bitcoin markets. For the same wallets, the wider ranking raises the spread of the top decile over the bottom decile from 14.8 to 20.0 points a market, and its t-statistic from 2.1 to 5.2. Most of that gain is at the bottom: the wider ranking finds the wallets that lose. The top decile still lost 3.0% a market. A follower of the wider ranking's top 20 wallets earns +1.6% a dollar at the next trade (t = 0.6) and −2.3% an hour later (t = −0.8), after the taker fee. A ranking on both sides of each fill, with the maker's wallet from the same API, gives much the same result. The spread rises to 20.3 points (t = 4.9) for the same wallets, but the top decile still lost 4.6% a market. So the wider ranking orders the wallets better, but it still finds no edge that a follower can take, and we run no new trial.

**Status:** Published 2026-12-17. Changes since are in the addenda at the end.

## Introduction

A copy-trading rule needs a ranking that picks out traders with lasting skill. The more of a trader's record the ranking sees, the less noise it has. Our earlier paper, [Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?](../polymarket-wallet-copy/README.md), saw each wallet only in one series of 643 daily markets. Its persistence test was weak: the top decile beat the bottom decile by 14.8 points a market, with a t-statistic of 2.1. Its discussion named a ranking across Polymarket's markets as the next test, because a wallet needs 25 settled markets to have a skill, which is 25 days of trading in one daily series.

Reichenbach and Walther (2026) rank wallets on Polymarket's settled two-outcome markets, and they find that skill persists out of sample. Their copier of the top 500 wallets earned nothing by late 2025 once it waited a few seconds, before any cost. Their study leaves open whether a wallet's record in other markets helps to predict its record in one series, and whether the better ranking gives a follower an edge in that series after the fee. This paper tests both questions in the daily Bitcoin series, with the same outcome, cut-offs and follower as the earlier paper.

The contributions are these:

- A point-in-time ranking of wallets across six series, which reads only markets that settled by each cut-off.
- A test of the wider ranking against the ranking on one series, for the same wallets and for every wallet with enough markets anywhere.
- The return of a follower of the wider ranking's groups at four delays, after Polymarket's taker fee.
- The same tests with each wallet ranked on both sides of each fill, from the maker rows that Polymarket's Data API also gives.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) study all of Polymarket's trades from 2022 to April 2026. They call a wallet skilled when the t-statistic of its gain per contract, clustered by market, is above 3.0 over at least 25 settled markets, and we take both thresholds from them. Between 61.1% and 85.3% of the skilled wallets kept a mean gain above zero in the next three months. These shares count only the skilled wallets that stayed active. Their copier chose the top 500 wallets each month, and by late 2025 its gain was gone within a few seconds of delay, before costs. Their ranking reads both sides of each fill, in every settled two-outcome market with a trade. Ours reads six series, first on the taker's side and then on both sides, so it is between their ranking and the earlier paper's.

Mitts and Ofir (2026, [review](../../docs/literature/informed-trading-prediction-markets.md)) screen Polymarket's on-chain trades for informed trading, by bet size, timing before an event and profit. Their unit is a pair of one wallet and one market. The repository's review read only the authors' own summaries, and it gives no breakdown by kind of market. Our own view is that a scheduled rate decision leaves more room for such information than a daily crypto market. The outcome of a daily crypto market depends on a price that trades on larger exchanges, so its skill is more likely speed, which Reichenbach and Walther find is priced within seconds.

The follower in this paper is a taker, and takers do badly in earlier work. Kampakis et al. (2026, [review](../../docs/literature/polymarket-efficiency.md)) find that every taker strategy that they test on Polymarket loses after fees and the half-spread. On Kalshi, Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) find that takers lose much more than makers. A ranking on taker trades may therefore see the weaker side of a skilled trader's record.

Harvey and Liu (2020, [review](../../docs/literature/false-and-missed-discoveries.md)) argue that no one cut on a t-statistic suits every data set. So, as in the earlier paper, we report every decile as well as the cut of 3.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price reads as an implied probability. A *taker* trade accepts an offer that rests on the book. A *wallet* is the address that holds a trader's contracts, and the data of the first sections give only the taker's wallet. The section on both sides of each fill adds the maker's wallet. The *return per dollar* of a wallet in one settled market is its profit over the dollars that it paid as a taker there:

$$
r_{w,m} = \frac{\sum_i q_i \, (Y_i - p_i)}{\sum_i q_i \, p_i}
$$

Here $i$ runs over the wallet's taker trades in market $m$, $q_i$ is the contracts bought, $p_i$ is the price of the side bought, and $Y_i$ is 1 when that side won and 0 when it lost. The wallet's *skill* at time $t$ is the t-statistic of its mean $r_{w,m}$ over the markets that settled by $t$. Each market counts once, so the statistic is clustered by market. A wallet is *eligible* at $t$ when it has at least 25 settled markets. A *decile of skill* is one tenth of the eligible wallets, ranked by skill.

**The data.** The repository's dataset `polymarket-wallets` holds each trade of a series from Polymarket's Data API, with the taker's wallet. The earlier paper used one series, the daily Bitcoin up-or-down markets: 643 markets and 1,693,880 trades from March 2025. Here we add five series, each pulled the same way. Table 1 gives their size. Each market's trades and its payout are known only up to 17 December 2026, the time of the earlier paper's recorded run, so both papers read the same Bitcoin markets.

**Table 1.** The other series that the wider ranking reads, up to 17 December 2026.

| Series | Markets | Settled | Trades | Wallets |
| --- | --- | --- | --- | --- |
| Daily Ethereum up or down | 634 | 632 | 860,249 | 51,455 |
| Daily Solana up or down | 588 | 586 | 255,607 | 26,611 |
| Daily XRP up or down | 581 | 579 | 186,228 | 18,851 |
| Bitcoin's monthly price targets | 671 | 615 | 3,483,437 | 454,581 |
| Federal Reserve rate decisions | 1,144 | 959 | 5,433,875 | 601,932 |

We chose the series before any test, for two reasons. The three daily crypto series settle every day, as the Bitcoin series does, so a wallet's record builds fast. The monthly targets and the rate decisions add markets of another length, and one category outside crypto. Polymarket's API is blocked from the maintainer's machine, so each series was pulled on the project's cloud workers.

**Three rankings.** At each cut-off, we rank wallets in three ways. The *series-only* ranking is the earlier paper's: eligibility and skill come from the Bitcoin markets alone. The *wider ranking for the same wallets* takes the same eligible wallets, and gives each its skill from every series. So a change in the result comes from the ranking, not from a change of the wallets. The *wider ranking for every wallet* takes every wallet with 25 settled markets in any series. A market counts in a ranking only once it has settled, so no ranking reads a later result.

**Persistence.** The cut-offs are those of the earlier paper: every 30 days from the first Bitcoin settlement, which gives 21 dates from 14 April 2025 to 5 December 2026. A cut-off needs at least ten eligible wallets. On the Bitcoin series alone, the first cut-off has only nine, so the series-only ranking has 20 cut-offs, and the wider ranking for every wallet has 21. For each wallet that traded in a Bitcoin market that settled in the next 30 days, we take its mean return per dollar over those markets. Each decile's value at a cut-off is the mean over its wallets that traded, and the standard error is over the cut-offs. These returns are before fees.

**The follower.** At each Bitcoin trade, the follower sees the eligible wallets ranked by skill from the markets that settled by then. It follows a trade when the leader's side last traded from 5c to 95c. It then buys the same side at the leader's own price, at the next trade, at the first trade more than a minute later, or at the first trade more than an hour later. Its gain per dollar is $(Y - p - f)/(p + f)$, where $p$ is the price that it pays and $f$ is Polymarket's taker fee on one contract at that time. We average the gains within each market first, and then over the markets. The groups of leaders are those of the earlier paper: the top 20 wallets by skill, the wallets with skill of 3 or more, 20 wallets chosen by a fixed hash of their identifier, and every eligible wallet.

**Trials.** This study runs no new strategy. Each measure is a diagnostic of the earlier paper's family of three rules. The issue that set the study said that a new trial would follow only if the wider ranking changed the persistence result, and the Discussion says why it does not.

**Replication.** The script `scripts/wallet_rank_wide_study.py` computes the series-only ranking again from the same stored trades. It stops unless each decile's mean matches the earlier paper's within $10^{-6}$, and it matched.

**The figures.** Figure 1 moves: it builds up the deciles one ranking at a time, because its argument is the change from one ranking to the next. The other figures are still.

## Do the other series add to a wallet's record?

Most of the wallets that the earlier paper ranked also trade in the other series. Figure 2 shows the eligible wallets at each cut-off. On average over the cut-offs, 91% of the wallets that were eligible on the Bitcoin series alone had at least one settled market in another series. At the median, the other series raised such a wallet's count of settled markets by 1.4 to 1.8 times. Many more wallets reach 25 settled markets: by the last cut-off, 7,470 wallets are eligible on every series, against 1,283 on the Bitcoin series alone.

![Figure 2: two lines of eligible wallets over 21 cut-offs. Wallets eligible on every series grow to 7,470, and wallets eligible on the Bitcoin series alone to 1,283.](media/coverage.svg)

**Figure 2.** The wallets with at least 25 settled markets at each cut-off, in the daily Bitcoin series alone and in every series.

So the wider ranking sees a larger part of each wallet's record, as the earlier paper hoped. The record here is still taker trades only, and it is still six series of Polymarket's many. A later section adds the maker's side.

## Does the wider ranking predict the next 30 days better?

The wider ranking separates the deciles more clearly, mostly because it finds the losers. Table 2 gives each decile under the three rankings, and Figure 1 draws them. For the same wallets, the spread of the top decile over the bottom rises from 14.8 to 20.0 points a market, and its t-statistic from 2.1 to 5.2. For every wallet, the spread is 21.4 points, with a t-statistic of 4.0.

![Figure 1, animated: ten groups of three bars, one bar per ranking, built up one ranking at a time. The bottom decile falls from −15.4% to −22.9% and −24.4% under the wider rankings.](media/deciles.svg)

**Figure 1.** Each decile's mean return per dollar in the Bitcoin markets that settled in the 30 days after each cut-off, before fees, under each ranking. The bars build up one ranking at a time, and the last frame shows all three.

**Table 2.** Each decile of skill under each ranking. The value is the mean over cut-offs of the decile's mean return per dollar in the next 30 days, with its standard error in points. The series-only column repeats Table 1 of the earlier paper.

| Decile of skill | Series only | Wider, same wallets | Wider, every wallet |
| --- | --- | --- | --- |
| 1 (lowest) | −15.4% (6.6) | −22.9% (3.6) | −24.4% (3.8) |
| 2 | −15.5% (2.0) | −2.4% (11.8) | −8.3% (7.0) |
| 3 | −12.9% (3.1) | −11.5% (1.6) | −7.7% (3.3) |
| 4 | −14.0% (3.5) | −12.2% (2.9) | −10.2% (3.0) |
| 5 | −5.5% (3.7) | −10.5% (3.4) | −11.6% (2.0) |
| 6 | −12.1% (2.6) | −14.4% (2.3) | −6.2% (3.3) |
| 7 | −13.2% (2.5) | −5.0% (2.8) | −12.1% (1.8) |
| 8 | −10.4% (2.7) | −5.8% (3.0) | +11.4% (15.3) |
| 9 | −4.5% (2.0) | −7.1% (2.1) | −6.6% (3.4) |
| 10 (highest) | −0.6% (1.4) | −3.0% (1.7) | −3.0% (4.4) |
| Top less bottom | +14.8 points (t 2.1) | +20.0 points (t 5.2) | +21.4 points (t 4.0) |
| Cut-offs | 20 | 20 | 21 |

The gain in the t-statistic comes from both ends of the spread. The bottom decile loses more under the wider ranking, 22.9% against 15.4%, and its standard error falls from 6.6 to 3.6 points. So a wallet that loses in the other series also loses in the Bitcoin markets, and the wider record picks it out more surely. The top decile does not improve. It lost 3.0% a market under the wider ranking, against 0.6% under the series-only ranking, and neither is far from zero.

The middle deciles are noisy, and two values stand out. Decile 2 of the wider ranking for the same wallets is at −2.4%, with a standard error of 11.8 points. Decile 8 of the wider ranking for every wallet is at +11.4%, with a standard error of 15.3 points. In each, one cut-off carries the mean: its decile mean is +213% in the first and +315% in the second. Only wallets that bought cheap contracts that won can give such a return, so we do not read either value as an effect.

## Does a follower of the wider ranking earn more?

A follower of the wider ranking earns about zero, as before. Table 3 gives each group's gain at each delay, and Figure 3 draws the top 20 under both rankings. The wider ranking's top 20 wallets give the follower +1.4% a dollar at their own price, +1.6% at the next trade and +1.1% a minute later, after the fee. None of these is far from zero: the largest t-statistic is 0.6. An hour later the follower loses 2.3% (t = −0.8), against 7.0% (t = −3.6) for the series-only top 20.

![Figure 3: two lines over four delays. The top 20 of every series go from +1.4% to −2.3%, and the top 20 of the Bitcoin series from 0.0% to −7.0%.](media/latency.svg)

**Figure 3.** The mean return per dollar of a follower who buys the leader's side in the daily Bitcoin markets, after the taker fee, by the follower's delay, for the top 20 wallets of each ranking. Each market's trades are averaged first. Each bar spans two standard errors over the markets.

**Table 3.** The follower's mean return per dollar, after the taker fee, by group of leaders and delay, under the wider ranking for every wallet. The t-statistic is over markets.

| Leaders | Leader's price | Next trade | 1 minute | 1 hour | Markets | Trades |
| --- | --- | --- | --- | --- | --- | --- |
| Top 20 by skill | +1.4% (t 0.5) | +1.6% (t 0.6) | +1.1% (t 0.4) | −2.3% (t −0.8) | 232 | 29,073 |
| Skill of 3 or more | −1.5% (t −0.9) | −1.3% (t −0.8) | −2.0% (t −1.1) | +11.0% (t 0.7) | 522 | 37,913 |
| 20 by hash | −15.3% (t −4.2) | −14.4% (t −3.9) | −14.5% (t −3.9) | −18.9% (t −5.2) | 318 | 4,761 |
| Every eligible wallet | −5.5% (t −4.3) | −5.1% (t −3.9) | −4.3% (t −2.0) | −5.3% (t −1.1) | 640 | 858,141 |

The wider ranking's top 20 trade less in the Bitcoin markets than the series-only top 20: 29,073 trades in 232 markets, against 56,675 trades in 541 markets. Many of them earned their rank in other series. The smaller loss at an hour's delay may come from this. A wallet that trades the Bitcoin markets less often may trade on slower information, which a follower can still reach an hour later. But the difference between the two rankings at an hour is not far from its noise, and neither ranking gives a follower a gain that is far from zero at any delay.

The control confirms that the ranking selects. A follower of 20 wallets chosen by a hash loses 14.4% a dollar at the next trade, and a follower of every eligible wallet loses 5.1%. The wallets with skill of 3 or more lose about 1% to 2% at the first three delays. Their gain of 11.0% at an hour has a standard error of 17 points, so we do not read it as an effect.

## Does a ranking on both sides of each fill change the result?

A ranking on both sides of each fill separates the deciles a little more than the taker side alone, but the top decile still loses. The data so far gave only the taker's side of each fill. Polymarket's Data API also gives each fill's maker rows, when it is asked with `taker_only=false` ([its documentation](https://docs.polymarket.com/api-reference/feeds/list-trades.md)). Each row gives the wallet that it belongs to, and the side from that wallet's view, so a maker row gives the maker's wallet and side. The repository's dataset `polymarket-wallet-makers` keeps these rows: the full set of rows less the taker rows. It holds 17,222,375 maker rows from 302,170 wallets in the six series, up to 17 December 2026.

The maker rows are complete. Each share that a taker trades, some maker trades, so if the maker rows are complete, a market's maker shares equal its taker shares. Table 4 gives the ratio of the two over each series' markets. In every series, each market with taker rows also has maker rows, and the ratio is 1.00 at the median and at the 5th percentile. At the 95th percentile, it is at most 1.008.

**Table 4.** The markets of each series with maker rows, and the ratio of each market's maker shares to its taker shares, at three percentiles over the markets.

| Series | Markets with trades | With maker rows | 5th | Median | 95th |
| --- | --- | --- | --- | --- | --- |
| Daily Bitcoin up or down | 642 | 642 | 1.000 | 1.000 | 1.005 |
| Daily Ethereum up or down | 633 | 633 | 1.000 | 1.000 | 1.007 |
| Daily Solana up or down | 587 | 587 | 1.000 | 1.000 | 1.008 |
| Daily XRP up or down | 580 | 580 | 1.000 | 1.000 | 1.008 |
| Bitcoin's monthly price targets | 657 | 657 | 1.000 | 1.000 | 1.000 |
| Federal Reserve rate decisions | 1,066 | 1,066 | 1.000 | 1.000 | 1.000 |

**Method.** A wallet's return per dollar in a market now counts both its taker rows and its maker rows. A maker who sells one side at $p$ buys the other side at $1 - p$, as Reichenbach and Walther (2026) also count it, so the formula of the Method is unchanged. The cut-offs, the eligibility rule and the outcome are as before. The outcome stays each wallet's return on its taker rows in the next 30 days of the Bitcoin series, so that the rankings are compared on one outcome. The last ranking of Table 5 also measures the outcome on both sides. The follower still copies only the leader's taker trades. The book shows resting orders but not their owners, so a follower cannot copy a leader's make before it fills. The script `scripts/wallet_both_sides_study.py` runs these tests. It computes the taker-side ranking again first, and it stops unless each decile matches the earlier paper's within $10^{-6}$. They matched.

**Table 5.** Each decile of skill in the Bitcoin series, ranked on the taker side and on both sides. The value is the mean over cut-offs of the decile's mean return per dollar in the next 30 days, before fees, with its standard error in points. The first column repeats the first column of Table 2.

| Decile of skill | Taker side | Both sides, same wallets | Both sides, every wallet | Both sides, every series | Both sides, outcome on both sides |
| --- | --- | --- | --- | --- | --- |
| 1 (lowest) | −15.4% (6.6) | −24.9% (3.7) | −27.6% (2.7) | −25.3% (3.2) | −26.3% (3.6) |
| 2 | −15.5% (2.0) | −18.0% (3.2) | −16.8% (3.5) | −13.2% (3.7) | −14.0% (3.3) |
| 3 | −12.9% (3.1) | −16.4% (3.3) | −15.8% (2.6) | −10.7% (3.8) | −14.6% (2.8) |
| 4 | −14.0% (3.5) | −1.3% (7.0) | −4.5% (6.2) | +9.9% (21.7) | −14.1% (2.1) |
| 5 | −5.5% (3.7) | −12.7% (2.9) | −9.5% (2.6) | −7.4% (3.8) | −9.5% (1.9) |
| 6 | −12.1% (2.6) | −12.5% (3.2) | −10.4% (3.3) | −11.3% (2.0) | −12.1% (1.9) |
| 7 | −13.2% (2.5) | −7.7% (2.4) | −1.5% (5.0) | −7.5% (2.4) | −8.9% (2.0) |
| 8 | −10.4% (2.7) | −7.4% (1.9) | −7.3% (4.5) | −3.9% (3.7) | −7.3% (2.2) |
| 9 | −4.5% (2.0) | +2.5% (2.1) | +0.0% (3.7) | −3.8% (2.0) | −0.9% (2.9) |
| 10 (highest) | −0.6% (1.4) | −4.6% (1.7) | −4.4% (1.6) | −3.2% (2.5) | +0.7% (1.7) |
| Top less bottom | +14.8 points (t 2.1) | +20.3 points (t 4.9) | +23.2 points (t 6.7) | +22.1 points (t 5.6) | +26.9 points (t 5.9) |
| Cut-offs | 20 | 20 | 21 | 21 | 21 |

In the third and fifth columns, decile 2 has 20 cut-offs, because at one cut-off none of its wallets traded in the next 30 days.

The columns of Table 5 rank in these ways. *Same wallets* takes the wallets with 25 settled Bitcoin markets on the taker side, and ranks them on both sides in the Bitcoin series. *Every wallet* takes each wallet with 25 settled Bitcoin markets on either side. *Every series* ranks every wallet on both sides in all six series. The last column ranks as *every wallet* does, and measures the outcome on both sides too.

For the same wallets, the spread of the top decile over the bottom rises from 14.8 to 20.3 points a market, and its t-statistic from 2.1 to 4.9. Figure 4 draws the first three columns. As with the wider ranking of Table 2, most of the gain is at the bottom: the lowest decile loses 24.9% a market, against 15.4%. The top decile does not improve. It lost 4.6% a market on both sides, against 0.6% on the taker side. The ranking on every series adds little to the ranking on both sides in the Bitcoin series: its spread is 22.1 points, against 23.2 points for every wallet in that series. Decile 4 of that ranking is +9.9% with a standard error of 21.7 points, so one cut-off carries it, as in Table 2. For every wallet, the top decile lost 4.4% a market on its taker rows. When the outcome counts its maker rows too, it is at +0.7%, with a standard error of 1.7 points. So the wallets that rank highest on both sides do no better than break even on their next 30 days, even when their makes count.

![Figure 4: ten groups of three bars, one group per decile. Ranked on both sides, the bottom decile falls from −15.4% to −24.9% and −27.6%, and the top decile is at −4.6% and −4.4%.](media/sides.svg)

**Figure 4.** Each decile's mean return per dollar in the Bitcoin markets that settled in the 30 days after each cut-off, before fees, ranked on the taker side and on both sides of each fill.

A follower of the ranking on both sides earns about zero or loses, as before. Table 6 gives each group's gain at each delay. The top 20 wallets on both sides of the Bitcoin series give the follower −2.7% a dollar at the next trade (t = −1.3). The top 20 on both sides of every series give +0.7% (t = 0.3). The wallets with skill of 3 or more on both sides now lose: −4.4% at the next trade (t = −2.9) in the Bitcoin series, and −4.3% (t = −2.9) in every series. A follower can copy only a leader's taker trades, and a wallet's skill on both sides may come from its makes.

**Table 6.** The follower's mean return per dollar in the Bitcoin markets, after the taker fee, by group of leaders and delay, with the groups ranked on both sides of each fill. The t-statistic is over markets. The markets and trades are those at the leader's price. At an hour's delay a few have no later trade, so the count there is a little smaller.

| Ranking | Leaders | Leader's price | Next trade | 1 minute | 1 hour | Markets | Trades |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bitcoin series | Top 20 by skill | −2.4% (t −1.2) | −2.7% (t −1.3) | −0.0% (t −0.0) | +7.0% (t 0.5) | 497 | 77,060 |
| Bitcoin series | Skill of 3 or more | −3.8% (t −2.5) | −4.4% (t −2.9) | −2.9% (t −0.9) | +6.9% (t 0.5) | 530 | 80,535 |
| Bitcoin series | 20 by hash | −16.5% (t −4.1) | −15.3% (t −3.7) | −15.6% (t −3.8) | −19.1% (t −4.9) | 450 | 7,110 |
| Bitcoin series | Every eligible wallet | −5.8% (t −4.4) | −5.6% (t −4.2) | −4.9% (t −2.5) | −4.4% (t −0.8) | 614 | 643,512 |
| Every series | Top 20 by skill | +0.5% (t 0.2) | +0.7% (t 0.3) | +0.2% (t 0.1) | −4.7% (t −1.9) | 199 | 25,095 |
| Every series | Skill of 3 or more | −4.0% (t −2.6) | −4.3% (t −2.9) | −5.2% (t −3.4) | +8.1% (t 0.5) | 620 | 99,062 |
| Every series | 20 by hash | −10.6% (t −2.3) | −9.6% (t −2.0) | −9.6% (t −2.0) | −14.0% (t −3.0) | 285 | 4,119 |
| Every series | Every eligible wallet | −5.5% (t −4.3) | −5.2% (t −4.0) | −4.4% (t −2.0) | −5.3% (t −1.1) | 640 | 870,420 |

The gains at an hour's delay of 7.0% and 6.9% in the Bitcoin series, and of 8.1% in every series, each have a standard error of more than 13 points. As in Table 3, we do not read them as an effect.

## Discussion

The wider ranking answers the first question of the earlier paper more clearly. A wallet's record in other series does predict its next 30 days in the daily Bitcoin markets, and the spread of the top decile over the bottom is now far from noise. This agrees with Reichenbach and Walther (2026), who rank on all of Polymarket's settled two-outcome markets and find that skill persists out of sample.

The second question has the same answer as before. The better ranking finds the losers, not winners: the top decile still lost money, and a follower of the top 20 wallets earns about zero at every delay. The issue that set this study asked for a new trial only if the wider ranking changed the persistence result. The rank result is stronger, but the result that matters to a follower is the same: no decile and no group of leaders earned a gain that is far from zero. So we run no new trial, and the earlier paper's three rejected rules stand.

Two other readings fit the data. First, the skilled wallets may make markets more than they take. Takers lose more than makers on Kalshi (Bürgi et al., 2025), and taker strategies lose on Polymarket's event markets (Kampakis et al., 2026), a sample that leaves out the up-or-down series. A ranking on taker trades then sees the part of a skilled wallet's record that loses, and Reichenbach and Walther's ranking on both sides of each fill would see more. Our test of this does not support it. Ranked on both sides, the top decile of every wallet lost 4.4% a market on its taker rows, and broke even, at +0.7%, on both sides together. So with its makes, the top decile does no better than break even. This fits the earlier work: on Kalshi, makers lose too, if less than takers (Bürgi et al., 2025), and Kampakis et al. (2026) find a maker edge on Polymarket only at small sizes, which they say is not scalable. Second, the skill that the wider ranking finds may be a skill at other markets, such as the rate decisions, that does not carry over to the daily Bitcoin markets. A test of the follower in each series would separate these, and it needs the same fills and fees for each series.

## Limitations

- **Six series.** The wider ranking reads six of Polymarket's series, not all of its markets. A wallet's record in sports, politics and the other categories is not seen.
- **The maker rows are a second read.** The maker rows are the Data API's full set of rows less its taker rows, matched on the transaction, the wallet, the token, the side, the shares and the price. Table 4 shows that they match the taker shares in each market, but the API gives no field that marks a row as the maker's.
- **A follower copies taker trades only.** A wallet ranked on both sides may earn its skill on its makes, which a follower cannot copy before they fill.
- **Markets of different kinds.** Each settled market counts once in a wallet's skill, whether it is a daily Bitcoin market or a rate decision. A wallet with many small bets in one kind of market can carry a skill that the outcome's series does not reward.
- **Before fees, in Table 2.** The persistence test uses the wallets' returns before their own fees, as in the earlier paper.
- **The series were chosen by us.** We chose the five series before the test, by their length and category. Another choice could give another result, and we report the one choice that we made.
- **A short sample.** Twenty or 21 cut-offs give the persistence test 20 or 21 observations for each decile.

## Conclusion

A ranking of Polymarket wallets across six series predicts their next 30 days in the daily Bitcoin markets better than a ranking on that series alone. The spread of the top decile over the bottom rises from 14.8 to 20.0 points a market, with a t-statistic of 5.2. But the gain is in finding the wallets that lose. The top decile still lost money, and a follower of the top 20 wallets earns about zero at every delay after the taker fee. A ranking on both sides of each fill gives the same picture, with a spread of 20.3 points (t = 4.9) for the same wallets and a top decile that still lost 4.6%. For this series, a wider record of each wallet does not make copying pay.

## References

- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie/economics/t4media/WP2025_19.pdf](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Harvey, C. R., & Liu, Y. (2020). *False (and missed) discoveries in financial economics*. Journal of Finance, 75(5), 2503–2553. [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951).
- Kampakis, S., Sun, J., & Firoozye, N. (2026). *How efficient are prediction markets? Evidence from 766 million Polymarket trades*. arXiv preprint. [arXiv:2612.15568](https://arxiv.org/abs/2612.15568).
- Mitts, J., & Ofir, M. (2026). *From Iran to Taylor Swift: Informed trading in prediction markets*. SSRN working paper. [doi.org/10.2139/ssrn.6426778](https://doi.org/10.2139/ssrn.6426778).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).

## Appendices

### Reproduce

Each series is on the project's Modal Volume, under `observations/polymarket-wallets/`. Modal's task `pull-polymarket-wallets` pulled each one, because Polymarket's API is blocked from the maintainer's machine:

```bash
for s in series:eth-up-or-down-daily series:solana-up-or-down-daily series:xrp-up-or-down-daily \
         series:bitcoin-hit-price-monthly tag:fed-rates; do
  uv run --frozen --only-group modal python scripts/modal_task.py pull-polymarket-wallets --arg "$s" --detach
done
```

Modal's task `pull-polymarket-wallet-makers` pulled the maker rows of all six series in the same way, into `observations/polymarket-wallet-makers/`:

```bash
for s in series:btc-up-or-down-daily series:eth-up-or-down-daily series:solana-up-or-down-daily \
         series:xrp-up-or-down-daily series:bitcoin-hit-price-monthly tag:fed-rates; do
  uv run --frozen --only-group modal python scripts/modal_task.py pull-polymarket-wallet-makers --arg "$s" --detach
done
```

Copy both datasets into the staging folder of `scripts/pull_series.py`, then run the studies and the figures:

```bash
cd ~/.cache/open-familyoffice/volume-staging/prediction-markets/observations
modal volume get open-familyoffice-data observations/polymarket-wallets .
modal volume get open-familyoffice-data observations/polymarket-wallet-makers .
cd -
uv run python scripts/wallet_rank_wide_study.py   # results.jsonl
uv run python scripts/wallet_both_sides_study.py  # results-both-sides.jsonl
uv run python scripts/paper_figures.py            # the figures
```

The study reads only trades up to the earlier paper's recorded run, on 17 December 2026, so later pulls do not change it. No step draws at random. The measures are in `scripts/wallet_copy_measures.py`, and the figures in `scripts/wallet_wide_figures.py`.

### The models

Claude Opus 5.5, an Anthropic model, chose the series, wrote the code, ran the study and wrote this paper, as an agent of the repository. No person read the paper before it was posted.
