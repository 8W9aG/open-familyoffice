# Does a Polymarket Wallet's Whole Record Find Better Wallets to Copy in Its Daily Bitcoin Markets?

Copying a skilled trader needs a ranking that finds one. Two earlier papers ranked Polymarket wallets on their record in one series of daily Bitcoin markets, and then in six series. The wider record gave a larger gap between the best and the worst wallets, so the natural next step is the whole record. Here each wallet is ranked on every market that it traded, in every category, from sports to politics: 15.4 million results in 2.0 million markets. The outcome stays each wallet's next 30 days in the daily Bitcoin markets. The whole record does not help. For the same wallets, the top tenth of the ranking beats the bottom tenth by 10.8 points a market (t = 2.1), against 20.0 points (t = 5.2) for the ranking on six series. The difference between the two is within noise (t = −1.2). When each market is weighted by its stake, the spread is 14.1 points, and the six series still do no worse. Results outside crypto predict the Bitcoin markets less well than crypto results do: ranked on them alone, the spread is 5.1 points (t = 0.6), or 11.0 points (t = 2.2) by stake. The top tenth of the same wallets lost money under every ranking, and a follower of the top 20 wallets loses 1.4% a dollar at the next trade after the fee (t = −0.4). So a wallet's record elsewhere is not the missing part of the copying problem, and we run no new trial.

**Status:** Published 2026-12-19. Changes since are in the addenda at the end.

## Introduction

A copy-trading rule follows traders whose past results were good, so it depends on how well past results identify skill. A longer record has less noise. That argument says that a ranking should read everything that a trader has done. It has a limit, however: a record in other markets helps only if skill there is also skill here. A trader who judges elections well may have no view on Bitcoin's price at noon tomorrow.

Polymarket lets both sides of this trade-off be measured, because each wallet's positions are public in every market. Our first paper, [Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?](../polymarket-wallet-copy/README.md), ranked wallets on 643 daily Bitcoin markets. The second, [Does a Ranking Across Polymarket's Series Find Better Wallets to Copy in Its Daily Bitcoin Markets?](../polymarket-wallet-wide-ranking/README.md), added five more series: three of daily crypto markets, the monthly Bitcoin price targets, and the Federal Reserve's rate decisions. The spread between the best and the worst tenth of wallets rose from 14.8 to 20.0 points, although we find below that this rise is itself within noise. That paper named two limits. It did not see a wallet's record in sports, politics and the other categories. And it counted each market once, so that many small bets of one kind could carry a ranking. This paper removes both limits.

The contributions are these:

- A ranking of the wallets on their whole record in every category, read only as it stood at each date.
- A second measure of skill that weights each market by its stake.
- A split of the record into crypto and other markets, which tests whether skill carries over between them.
- A test of how often a skilled wallet stays skilled, which counts the wallets that stop trading.
- The return of a follower of the new rankings at four delays, after Polymarket's taker fee.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) rank on the widest record of any study reviewed here: every settled market of two outcomes on Polymarket from 2022 to April 2026. They call a wallet skilled when the t-statistic of its gain per contract is above 3.0 over at least 25 settled markets, and we take both thresholds from them. Between 61.1% and 85.3% of their skilled wallets kept a mean gain above zero in the next three months, counting only the wallets that stayed active. Between 19.2% and 53.6% had a second t-statistic above 3.0. Copying them did not pay: by early 2026 a copier's return was near zero at once and negative after a delay of a few seconds. They rank and test on all markets together. Our question is narrower, because a follower must trade in some particular market: does the whole record rank the wallets better in one series than a record in related series does?

Mitts and Ofir (2026, [review](../../docs/literature/informed-trading-prediction-markets.md)) take the opposite view of a record, in their own post on the paper, which is the part that we could read. They screen pairs of one wallet and one market, since a person can hold inside information about one event and none about others. If that is how wallets earn on events, a good result in one market says little about the next, and nothing about Bitcoin. Our split of the record into crypto and other markets speaks to this.

Akey et al. (2026) also find that monthly performance on Polymarket persists a little, but they warn that this may come from which wallets stay in the sample and not from skill. We could read only their abstract. Table 3 below therefore counts the wallets that drop out.

Takers do badly in earlier work, and the outcome here is a taker's return. Kampakis et al. (2026, [review](../../docs/literature/polymarket-efficiency.md)) find that every taker strategy that they test on Polymarket loses after fees and the half-spread. Their sample leaves out the automated "Up/Down" series, so it has none of the daily Bitcoin markets that this paper tests. On Kalshi, Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) find that takers lose much more than makers. Finally, Harvey and Liu (2020, [review](../../docs/literature/false-and-missed-discoveries.md)) argue that no one cut on a t-statistic suits every data set. So we report every tenth of the ranking as well as the cut of 3.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price reads as an implied probability. A *taker* trade accepts an offer that rests on the book. A *wallet* is the address that holds a trader's contracts. A *position* is a wallet's holding in one outcome of one market, over its whole life. A *cut-off* is a date at which the wallets are ranked, and a ranking reads only results that were known by then.

**The whole record.** Polymarket's Data API gives the positions of a wallet in every category, with its cost, its profit, the fees paid to enter and the time of its last event ([its documentation](https://docs.polymarket.com/api-reference/data-api/overview)). We read each wallet's closed positions, and the settled ones that the wallet has not redeemed. The second group matters, because most of it lost: a losing contract pays nothing, so its holder has no reason to redeem it. A position's result is known at its last event, which is the settlement, the redemption after it, or the last sale. A wallet that held both outcomes of a market has one result there, known at the later of the two. For wallet $w$ in market $m$, the *return per dollar* is

$$
r_{w,m} = \frac{P_{w,m}}{D_{w,m}}
$$

where $P_{w,m}$ is the profit before entry fees and $D_{w,m}$ is the dollars that the wallet paid for the contracts it bought. A market with less than \$1 paid is left out, because its return is mostly rounding.

**Two skills.** The earlier paper's skill is the t-statistic of the mean return per dollar over a wallet's $n$ markets. Each market counts once, whatever the stake:

$$
t_w^{\mathrm{equal}} = \frac{\bar{r}_w}{s_w / \sqrt{n}}
$$

Here $\bar{r}_w$ and $s_w$ are the mean and the standard deviation of $r_{w,m}$. The second skill weights each market by its stake. It is the t-statistic of the pooled return $R_w = \sum_m P_{w,m} / \sum_m D_{w,m}$, with the standard error of a ratio of two sums:

$$
t_w^{\mathrm{stake}} = \frac{R_w}{\frac{1}{\sum_m D_{w,m}} \sqrt{\frac{n}{n-1} \sum_m \left(P_{w,m} - R_w D_{w,m}\right)^2}}
$$

Both treat a market as one observation, so both are clustered by market. Under the second, many small bets of one kind cannot carry a ranking on their own.

**The wallets.** There were 98,409 wallets with a taker trade in the daily Bitcoin series when we pulled the data. We pulled the whole record of two groups. The first has 25 settled markets in the six series of the earlier paper. The second is one wallet in ten of all the traders, chosen by the remainder of the wallet's address, whatever its record. Together they are 14,206 wallets, after one was left out. Four *pools* of wallets are ranked:

- **The same wallets.** Those with 25 settled daily Bitcoin markets on the taker's side at the cut-off, as in the earlier papers. This is the primary test, because only the ranking changes.
- **The mixed wallets.** Those of them that also have 25 markets outside crypto.
- **The wider pool.** Those with 25 settled markets in the six series at the cut-off.
- **The sample.** Those of the one-in-ten group with 25 markets of any kind.

**Crypto and other markets.** The positions carry no category. We call a market a crypto market when its title names a crypto asset or a term such as "airdrop". By this rule, 36% of the results are outside crypto.

**Persistence.** The cut-offs are those of the earlier papers: every 30 days from the first Bitcoin settlement, 14 April 2025 to 5 December 2026. At each one, the wallets of a pool are put in ten *deciles* by skill. For each wallet that takes a trade in a daily Bitcoin market that settles in the next 30 days, we take its mean return per dollar over those markets, on its taker trades and before fees. A decile's value is the mean over its wallets, and the standard error is over the cut-offs. The *spread* is the top decile less the bottom one. Two rankings are compared by the difference of their spreads at the same cut-offs.

**The follower.** The follower buys the side that a followed wallet bought, when that side last traded from 5c to 95c. It buys at the leader's own price, at the next trade, at the first trade more than a minute later, or at the first trade more than an hour later. Its gain per dollar is after Polymarket's taker fee. The gains are averaged within each market first, and then over the markets. The groups are ranked once a day, at 00:00 UTC, in the wider pool. The earlier paper ranked again after each settlement, so its numbers for six series differ a little from those here.

**Replication and a bridge.** The study first computes the earlier paper's rankings on the Bitcoin series and on the six series. Every decile matches the published one exactly. The new record differs from the old in two ways other than its width. It counts a wallet's maker trades too, and its dollars are those paid for contracts bought, so that a sale is not counted as a purchase of the other side. To separate these from the width, a *bridge* ranking uses the new source but only the daily Bitcoin markets.

**What was decided when.** The primary test, the two skills, the wallets to pull and the rule for a new trial were posted on the study's issue before any result. The mixed wallets and the ranking on crypto alone were not in that plan. A new trial would follow only if a follower of the new top 20 earned a gain with a t-statistic of 2 or more at the next trade, after the fee. One check was added after the first results were seen, and the text marks it. No strategy was run.

## How much more does the whole record show?

The whole record is many times longer than the one ranked before. Table 1 gives the record of the 1,283 wallets that are ranked at the last cut-off. The median wallet has 39 results in the daily Bitcoin series, 73 in the six series and 776 in all. The mean is 3,684, because some wallets trade tens of thousands of markets, which suggests that programs run them.

**Table 1.** The record of the same wallets at the last cut-off, 5 December 2026, by what the ranking reads. A result is one wallet in one market.

| Record | Results | Median per wallet | Mean per wallet |
| --- | --- | --- | --- |
| Daily Bitcoin series | 68,374 | 39 | 53 |
| Six series | 132,617 | 73 | 103 |
| Every market | 4,726,411 | 776 | 3,684 |
| of these, crypto | 3,428,686 | 441 | 2,672 |
| of these, outside crypto | 1,297,725 | 104 | 1,183 |

Most of the added results are still in crypto. The daily series settle once a day, whereas Polymarket also lists Bitcoin markets that settle [every five minutes](https://gamma-api.polymarket.com/series?slug=btc-up-or-down-5m) or [every hour](https://gamma-api.polymarket.com/series?slug=btc-up-or-down-hourly). Such markets may supply most of the crypto results, but the positions do not record a market's length, so we did not measure it. Yet 1,097 of the 1,283 wallets also have results outside crypto.

## Does the whole record predict the next 30 days better?

The whole record predicts the next 30 days in the Bitcoin markets no better than six series do, and the point estimate is worse. Table 2 and Figure 1 give each decile for the same wallets. The spread falls from 20.0 points on six series to 10.8 points on every market. The paired difference is −9.1 points (t = −1.2). So the data do not show that the whole record is worse, but they give no support to the idea that it is better.

![Figure 1, animated: ten groups of three bars, one group per decile of skill, built up one ranking at a time. The bottom decile loses 15.4% ranked on the Bitcoin series, 22.9% on six series and 14.8% on every market. The top decile loses 0.6%, 3.0% and 4.0%.](media/deciles.svg)

**Figure 1.** Each decile's mean return per dollar in the daily Bitcoin markets that settled in the 30 days after each cut-off, before fees, for the same wallets. The bars build up one ranking at a time, and the last frame shows all three.

**Table 2.** Each decile of skill for the same wallets, with each market counted once. The value is the mean over 20 cut-offs, with its standard error in points. The first two columns repeat the earlier paper's Table 2.

| Decile of skill | Daily Bitcoin series | Six series | Every market | Bitcoin markets, new source |
| --- | --- | --- | --- | --- |
| 1 (lowest) | −15.4% (6.6) | −22.9% (3.6) | −14.8% (2.6) | −16.1% (3.0) |
| 2 | −15.5% (2.0) | −2.4% (11.8) | −16.5% (2.3) | −16.5% (2.4) |
| 3 | −12.9% (3.1) | −11.5% (1.6) | −15.4% (3.1) | −11.0% (3.6) |
| 4 | −14.0% (3.5) | −12.2% (2.9) | −11.8% (2.3) | −10.8% (3.4) |
| 5 | −5.5% (3.7) | −10.5% (3.4) | −7.1% (2.5) | −11.1% (2.9) |
| 6 | −12.1% (2.6) | −14.4% (2.3) | −8.0% (3.4) | −1.7% (7.7) |
| 7 | −13.2% (2.5) | −5.0% (2.8) | −2.2% (7.8) | −12.0% (3.4) |
| 8 | −10.4% (2.7) | −5.8% (3.0) | −11.6% (2.1) | −12.3% (2.6) |
| 9 | −4.5% (2.0) | −7.1% (2.1) | −12.0% (2.4) | −7.9% (2.2) |
| 10 (highest) | −0.6% (1.4) | −3.0% (1.7) | −4.0% (4.6) | −4.0% (2.4) |
| Top less bottom | +14.8 points (t 2.1) | +20.0 points (t 5.2) | +10.8 points (t 2.1) | +12.1 points (t 3.2) |

The gain that the earlier paper reported needs the same care. Its paired difference, six series less the Bitcoin series, is +5.2 points (t = 0.8), which that paper did not test. So none of the three rankings is clearly better than another. The point estimates differ mostly at the bottom, where the six series found the losers: the bottom decile lost 22.9% a market, against 15.4%. Ranked on every market, the bottom decile loses 14.8%. The top decile lost money under every ranking, 4.0% a market under this one. The change of source explains little of the result. The bridge ranking, on the Bitcoin markets alone from the new source, has a spread of 12.1 points (t = 3.2). Widening it to every market lowers the spread by 1.3 points (t = −0.2). So a record about 70 times longer for the mean wallet shows no gain over the Bitcoin markets alone.

## Does the stake matter?

Weighting each market by its stake does not change the answer. Figure 2 gives the spread under both skills for every ranking. For the same wallets on every market, the stake-weighted spread is 14.1 points (t = 3.5), against 10.8 points with each market counted once. The paired difference of 3.3 points is within noise (t = 0.7). On six series the stake-weighted spread is 16.7 points (t = 4.7), so the whole record does no better than six series under this skill either: the paired difference is −2.6 points (t = −0.5).

![Figure 2: pairs of dots with error bars, one pair per ranking. For the same wallets, every market gives a spread of 10.8 points with each market counted once and 14.1 points weighted by stake. Outside crypto only, the spreads are 5.1 and 11.0 points.](media/spreads.svg)

**Figure 2.** The top decile's mean return per dollar less the bottom decile's, in points, under each ranking and each skill. Each line spans two standard errors on each side of the mean.

The wider pool shows why a single spread should be read with care. Ranked on every market, its top decile is at +7.6%, but with a standard error of 16.9 points. A few wallets that bought cheap contracts that won carry that mean at one or two cut-offs. The earlier paper found the same in its middle deciles, and did not read them as effects. The one-in-ten sample, which holds wallets of every kind, has a spread of 13.1 points (t = 2.8) with each market counted once, and 5.0 points (t = 1.1) by stake. Its top decile lost 6.2% and 10.2%.

## Does skill outside crypto carry over?

A record outside crypto says less about the Bitcoin markets than a record in crypto does. The mixed wallets allow a clean comparison, because each has a record of both kinds. Ranked on their crypto markets alone, the spread is 18.5 points (t = 2.4). Ranked on their other markets alone, it is 5.1 points (t = 0.6). The paired difference is −13.4 points (t = −2.0). By stake, the two spreads are 34.9 points (t = 2.6) and 11.0 points (t = 2.2), with a paired difference of −23.9 points (t = −1.8). The first rests on a top decile with a standard error of 13.3 points. So results outside crypto hold some information by this skill, and the evidence is mixed.

Does adding those results to the crypto ones then dilute the ranking? The data do not show it. For the mixed wallets, every market gives 16.4 points, against 18.5 points on crypto alone, and the paired difference is −2.0 points (t = −0.5). By stake it is −21.4 points (t = −1.6). Both point towards dilution, but neither is far from noise. These comparisons were not in the plan, and they are several among many in this paper, so a t-statistic near −2 could come from chance.

## Does a skilled wallet stay skilled?

Few skilled wallets stay skilled. The persistence test above cannot show this, because it sees only wallets that trade in the next 30 days. Of the same wallets, between 21% and 29% of each decile did. The share is highest in the top decile, at 29%, and 26% in the bottom one, so wallets do not drop out of the test evenly. A spread could then come partly from who stays.

Table 3 splits the sample's whole record at 8 February 2026, the middle cut-off, and asks how many wallets with a skill of 3 or more before it have one after it. A wallet needs 25 markets on each side to be ranked there. The sample is used because it was not chosen by its record.

**Table 3.** The wallets of the one-in-ten sample that are skilled (a t-statistic of 3 or more) before and after 8 February 2026, over their whole record.

| Skill | Ranked before | Skilled before | Of these, ranked after | Of these, skilled after | Every ranked wallet, skilled after |
| --- | --- | --- | --- | --- | --- |
| Each market once | 3,712 | 152 | 124 | 16 (10.5%) | 68 (1.8%) |
| By stake | 3,712 | 172 | 131 | 21 (12.2%) | 80 (2.2%) |

Skill does persist, but weakly. Of the wallets that were skilled, 10.5% are skilled again, against 1.8% of every ranked wallet. Part of that gap is only that skilled wallets keep trading: 124 of the 152 have 25 later markets, against 1,488 of all 3,712. Among the wallets ranked in both halves, the shares are 12.9% and 4.6%, so a skilled wallet is then about three times as likely to be skilled later. By stake, they are 16.0% and 5.4%. Either way, more than eight in ten skilled wallets are not skilled again.

This is lower than in Reichenbach and Walther (2026), where between 19.2% and 53.6% of the skilled wallets that stayed active had a t-statistic above 3.0 in the next three months. The two tests differ in their wallets, their periods and their measure of gain, so we cannot say which difference matters.

## Does a follower earn more?

A follower of the new rankings earns nothing. Table 4 and Figure 3 give the gains. The top 20 wallets on every market give the follower −1.4% a dollar at the next trade after the fee (t = −0.4), against +1.8% (t = 0.7) for the top 20 on six series. Ranked by stake, the top 20 give −3.1% (t = −1.2), and −9.5% an hour later (t = −3.4). The rule for a new trial asked for a t-statistic of at least 2 at the next trade, so no new trial follows.

![Figure 3: three lines over four delays. At the next trade the follower's mean gain is +1.8% for the top 20 of six series, −1.4% for every market and −3.1% for every market by stake. All three are negative after an hour.](media/latency.svg)

**Figure 3.** The mean return per dollar of a follower of the top 20 wallets in the daily Bitcoin markets, after the taker fee, by delay. Each bar spans two standard errors on each side of the mean, over the markets.

**Table 4.** The follower's mean return per dollar in the daily Bitcoin markets, after the taker fee, by ranking, group of leaders and delay. The t-statistic is over markets. The markets and trades are those at the leader's price.

| Ranking | Leaders | Leader's price | Next trade | 1 minute | 1 hour | Markets | Trades |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Six series | Top 20 by skill | +1.5% (t 0.6) | +1.8% (t 0.7) | +1.3% (t 0.5) | −2.3% (t −0.8) | 233 | 28,776 |
| Six series | Skill of 3 or more | −1.5% (t −0.9) | −1.3% (t −0.8) | −1.9% (t −1.1) | +12.9% (t 0.7) | 522 | 37,783 |
| Six series | 20 by hash | −15.7% (t −4.3) | −14.9% (t −4.0) | −14.9% (t −4.0) | −19.4% (t −5.3) | 317 | 4,729 |
| Six series | Every eligible wallet | −5.5% (t −4.3) | −5.2% (t −4.0) | −4.4% (t −2.0) | −5.3% (t −1.1) | 640 | 854,729 |
| Every market | Top 20 by skill | −2.3% (t −0.7) | −1.4% (t −0.4) | −1.3% (t −0.4) | −3.9% (t −1.0) | 386 | 10,775 |
| Every market | Skill of 3 or more | −2.5% (t −1.4) | −2.0% (t −1.0) | −0.2% (t −0.1) | +3.5% (t 0.3) | 640 | 135,035 |
| Every market | 20 by hash | −10.1% (t −2.0) | −9.2% (t −1.8) | −9.4% (t −1.8) | −14.2% (t −2.7) | 268 | 1,517 |
| Every market | Every eligible wallet | −5.2% (t −3.8) | −4.8% (t −3.4) | −4.1% (t −2.1) | −5.5% (t −1.4) | 640 | 1,129,858 |
| Every market, by stake | Top 20 by skill | −3.5% (t −1.4) | −3.1% (t −1.2) | −4.0% (t −1.6) | −9.5% (t −3.4) | 445 | 39,434 |
| Every market, by stake | Skill of 3 or more | −3.1% (t −2.0) | −3.3% (t −2.2) | −4.2% (t −2.7) | −9.0% (t −5.5) | 638 | 369,170 |

The top 20 on every market trade less in the Bitcoin markets, with 10,775 trades against 28,776 for the top 20 on six series, although they reach more of the markets. Ranked by stake, the top 20 trade more, with 39,434. We did not test the difference between two groups' gains, and the standard errors are wide. The wallets with a skill of 3 or more are a larger group, and following them also loses, by 2.0% at the next trade (t = −1.0). The gain of 12.9% at an hour's delay for that group on six series has a t-statistic of 0.7, and we do not read it as an effect. As a control, 20 wallets chosen by a hash lose 9.2% (t = −1.8), which is worse than every ranked group at the next trade.

## Are the results an artefact of bad rows?

A few rows of the source cannot be right, and leaving them out does not change the conclusion. This check was added after the first results were seen. One result has \$374 billion paid in one market. In 0.19% of the results, the loss is more than 105% of the dollars paid, although a contract that was bought cannot lose more than its price. Some of these may be positions that came from splitting or converting contracts, not only from buying them. Without these 28,871 rows, the spread for the same wallets on every market is 11.5 points (t = 2.4) with each market counted once, and 13.9 points (t = 3.5) by stake. The first is −8.5 points against the six series (t = −1.2). For the sample, the two spreads are 14.3 points (t = 3.2) and 5.7 points (t = 1.2). A follower of the top 20 gets −3.8% at the next trade (t = −1.2).

## Discussion

A longer record need not be a better one. The whole record is about 36 times longer than the six series for the mean wallet, and the ranking did not improve. One reading is that skill on Polymarket belongs to a kind of market, so that results elsewhere add little. The split by category points that way, but weakly. It is also consistent with Mitts and Ofir (2026), for whom an insider may know about one event and not about others.

Other explanations remain. A whole record mixes periods as well as markets, and a wallet's method may have changed since its early bets. A t-statistic over thousands of markets also grows with the number of markets, so a program with a tiny steady gain in many short markets can outrank a person with a large gain in few. Saguillo et al. (2025, [review](../../docs/literature/prediction-market-arbitrage.md)) find such accounts elsewhere on Polymarket: a few, with "bot-like behaviour", took most of the profit from arbitrage. The top decile of the whole record may therefore hold a different kind of trader, one whose edge is speed and whose taker trades in the daily series have no edge. We did not test this.

For a follower the papers now agree. Three rankings, each on a wider record than the last, have left the top decile's taker trades at a loss, and no group of leaders gives a follower a gain that is far from zero. What separates the rankings most is the losing wallets that they find, and avoiding those wallets is of no use to a follower. Betting against them was tried in this repository as the strategy [`polymarket-btc-daily-wallet-fade-bottom`](../../registry/strategies/polymarket-btc-daily-wallet-fade-bottom.md), and the harness rejected it.

Two recent studies of who wins on Polymarket are in line for review in the repository: Akey et al. (2026) in #3536, and another in #3535. We could not read their full text, so we do not compare our numbers with theirs.

## Limitations

- **One outcome.** Every test asks about the daily Bitcoin markets. The whole record may rank wallets better for a follower in every market at once, or in a series outside crypto. For the first, Reichenbach and Walther (2026) already find no gain by early 2026.
- **Dollars paid.** A wallet's dollars are its purchases. The earlier papers also counted a sale as a purchase of the other side. The bridge ranking measures this change and that of the source together.
- **Known at the last event.** A result counts from a position's last event. A wallet that redeems late therefore has its gain known late. This is safe for a follower, but it can leave recent gains out of a ranking while recent losses are in it.
- **Not every position.** The source serves positions that combine several markets on a separate route, which we did not read.
- **Crypto by title.** A market's kind comes from words in its title, so some markets are in the wrong group.
- **Wallets are not traders.** One person can hold many wallets, and the source may move a person's trades from one wallet to another.
- **The wallets pulled.** The wider pool was chosen by its settled markets in the six series, so it leaves out wallets that earned 25 markets only elsewhere. The sample stands in for them, at a tenth of the size. One wallet of the sample, with about 343,000 markets, is left out, because the source could not serve its record.
- **A short sample.** Twenty or 21 cut-offs give each decile that many observations, and the paper makes many comparisons without a correction for their number.

## Conclusion

Ranking Polymarket wallets on their whole record does not find better wallets to copy in the daily Bitcoin markets. For the same wallets, the spread of the top decile over the bottom is 10.8 points (t = 2.1), against 20.0 points (t = 5.2) for a ranking on six related series. Weighting each market by its stake does not change this. The rise that the earlier paper reported, from 14.8 points on the Bitcoin series alone, is also within noise. Results outside crypto predict the Bitcoin markets less well than crypto results do, and about nine in ten skilled wallets are not skilled again. The top decile lost money under every ranking of the same wallets, and a follower of the top 20 earns nothing after the fee.

## References

- Akey, P., Grégoire, V., Harvie, N., & Martineau, C. (2026). *Who wins and who loses in prediction markets? Evidence from Polymarket*. CEPR Discussion Paper 21615. [ideas.repec.org/p/cpr/ceprdp/21615.html](https://ideas.repec.org/p/cpr/ceprdp/21615.html).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie/economics/t4media/WP2025_19.pdf](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Harvey, C. R., & Liu, Y. (2020). *False (and missed) discoveries in financial economics*. Journal of Finance, 75(5), 2503–2553. [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951).
- Kampakis, S., Sun, J., & Firoozye, N. (2026). *How efficient are prediction markets? Evidence from 766 million Polymarket trades*. arXiv preprint. [arXiv:2612.15568](https://arxiv.org/abs/2612.15568).
- Mitts, J., & Ofir, M. (2026). *From Iran to Taylor Swift: Informed trading in prediction markets*. SSRN working paper. [doi.org/10.2139/ssrn.6426778](https://doi.org/10.2139/ssrn.6426778).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Saguillo, O., Ghafouri, V., Kiffer, L., & Suarez-Tangil, G. (2025). *Unravelling the probabilistic forest: Arbitrage in prediction markets*. arXiv preprint. [arXiv:2508.03474](https://arxiv.org/abs/2508.03474).

## Appendices

### Reproduce

The wallets' positions are on the project's Modal Volume, under `observations/polymarket-wallet-positions/`, and the six series under `observations/polymarket-wallets/`. Copy both into a store, then run the study and the figures:

```bash
mkdir -p ~/store/observations && cd ~/store/observations
modal volume get open-familyoffice-data observations/polymarket-wallets .
modal volume get open-familyoffice-data observations/polymarket-wallet-positions .
cd -
uv run python scripts/pull_wallet_positions.py --root ~/store         # the addresses, and any missing wallet
uv run python scripts/wallet_every_category_study.py --root ~/store   # results.jsonl
uv run python scripts/paper_figures.py                                # the figures
```

The study reads only results known by 17 December 2026, the end of the earlier paper's run. A position that changed after the pull of 19 December 2026 has a later event, so a new pull can differ a little. No step draws at random. The measures are in `scripts/wallet_record_measures.py`, and the figures in `scripts/wallet_every_figures.py`.

### The models

Claude Opus 5.5, an Anthropic model, chose the tests, wrote the code, ran the study and wrote this paper, as an agent of the repository. No person read the paper before it was posted.
