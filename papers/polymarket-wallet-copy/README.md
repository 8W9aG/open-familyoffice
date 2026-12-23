# Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?

On Polymarket, each trade shows the wallet of its taker as soon as it settles on-chain, so a follower can copy a trader within minutes, not weeks as with fund filings. We test whether a follower earns money by copying the wallets with the best record, in Polymarket's 643 daily Bitcoin up-or-down markets from March 2025 to December 2026. A wallet's skill at each time is the t-statistic of its return per dollar in markets that settled by then, so no ranking reads a later result. Skill persists in rank. Across 20 monthly cut-offs, the top decile of wallets lost 0.6% a market in the next 30 days, and the bottom decile lost 15.4%, a spread of 14.8 points (t = 2.1). But the best wallets only break even, and a follower cannot take their edge. Copying the top 20 wallets pays +0.2% a dollar at the next trade, −0.7% a minute later and −7.0% an hour later (t = −3.6), after the taker fee. Three pre-registered rules, replayed hourly with fees and tax, are all rejected. Following the top 20 wallets lost 20.9% a year. A rule that waits for three skilled wallets to agree made 7.9% a year against 4.0% for bills, but its deflated Sharpe ratio is 0.58 over three trials. A control that follows 20 wallets chosen by a hash lost 5.7% a year.

**Status:** Published 2026-12-17. Changes since are in the addenda at the end.

## Introduction

Copy trading rests on two claims. First, some traders have skill that lasts, so their past record picks them out. Second, a follower can act on their trades before the price moves, and still earn after costs. In equities, the second claim is hard to meet. Fund holdings on Form 13F are public up to 45 days after each quarter. The repository's test of trades by members of Congress found no gain after the filing ([Does Buying What Members of Congress Bought Beat the Market After the Filing?](../congress-trades/README.md)). Prediction markets on a public blockchain remove most of that lag. On Polymarket, each matched trade names the wallets on both sides when it settles, which takes seconds.

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) study all of Polymarket's trades from 2022 to April 2026. They find that skilled wallets persist out of sample, and that copying them at the original trade paid in early 2025. By late 2025 the gain had gone within a few seconds of delay, before any cost. Their copier pays no fees, and after a delay it fills at the next trade's price. Their simulated portfolios of copied trades were profitable about half the time in late 2025, also before costs. So their study leaves open what a follower earns at a realistic delay, after the taker fee, with a bankroll that compounds its losses.

This paper tests that follower on one series. The contributions are these:

- A point-in-time ranking of wallets, which reads only markets that settled by each decision, and a test of whether that ranking predicts the next 30 days.
- The return of a follower who buys the side of a followed wallet at its own price, at the next trade, a minute later and an hour later, after Polymarket's taker fee.
- A family of three pre-registered rules, replayed hourly by the repository's harness with fees and tax, beside a control that follows wallets chosen at random.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Reichenbach and Walther (2026) are the closest work. They call a wallet skilled when the t-statistic of its gain per contract, clustered by market, is above 3.0 over at least 25 settled markets. We take both thresholds from them. They class wallets over three months and test them over the next three. Between 61.1% and 85.3% of the skilled wallets kept a mean gain above zero. These shares count only the wallets that stayed active, and the source does not say how many left. Their copier chose the top 500 wallets each month, from markets resolved before that month only. Its return at the original trade fell from 12.1% to 35.5% in the first half of 2025 to 0.2% in January 2026. At one block of delay, about two seconds, the return was −1.0% in January 2026 and −1.7% in December 2025. Our design differs in three ways. We read one series, not the whole exchange. We see only the taker's wallet, not both sides of each fill. And we count the taker fee, which their study leaves out, and replay one bankroll through time.

Mitts and Ofir (2026, [review](../../docs/literature/informed-trading-prediction-markets.md)) screen Polymarket's on-chain trades for informed trading, by bet size, timing before an event and profit. They flag 210,718 wallet–market pairs that won 69.9% of the time. The repository's review read only the authors' own summaries, and it notes that one of the screens is the profit itself. Their screens look for large bets placed just before news. A daily Bitcoin market has little such news, because its outcome depends on Bitcoin's price, which trades on deeper exchanges. So in this series, skill more likely means speed or a better reading of Bitcoin's price than inside information.

The repository's evaluation uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), each over the trials of a family.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price reads as an implied probability. Polymarket has one book for both sides, so the no price is one less the yes price. A *taker* trade accepts an offer that rests on the book, and a *maker* posted that offer. A *wallet* is the address that holds a trader's contracts. The data give the taker's wallet on each trade, and not the maker's. The *return per dollar* of a wallet in one settled market is its profit over the dollars that it paid as a taker there:

$$
r_{w,m} = \frac{\sum_i q_i \, (Y_i - p_i)}{\sum_i q_i \, p_i}
$$

Here $i$ runs over the wallet's taker trades in market $m$, $q_i$ is the contracts bought, $p_i$ is the price of the side bought, and $Y_i$ is 1 when that side won and 0 when it lost. The wallet's *skill* at time $t$ is the t-statistic of its mean $r_{w,m}$ over the markets that settled by $t$: the mean over its standard error. Each market counts once for each wallet, so the statistic is clustered by market. A wallet is *eligible* at $t$ when it has at least 25 settled markets. A fixed cut of 3 on the t-statistic is a convention. Harvey and Liu (2020, [review](../../docs/literature/false-and-missed-discoveries.md)) argue that no one cut suits every data set, so we report every decile as well as the cut. A *decile of skill* is one tenth of the eligible wallets, ranked by skill. The *deflated Sharpe ratio* (DSR) is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance. A *trial* is one rule that the family tested.

**The data.** Polymarket's series `btc-up-or-down-daily` holds one market a day. Each asks whether Bitcoin's price at noon New York time is above its price at noon the day before. The repository's dataset `polymarket-wallets` holds each trade of the series from Polymarket's Data API: its time to the second, the yes price, the contracts, the side that the taker bought, and the taker's wallet. The wallet is kept as the first 52 bits of its address, which a 64-bit float holds exactly. Among 98,372 wallets, the chance that two share an identifier is about $10^{-6}$. The sample holds 643 markets and 1,693,880 trades from 15 March 2025 to 16 December 2026. Of the 643 markets, 641 had settled by the end of the run.

**Persistence.** At 20 cut-offs, 30 days apart from 14 May 2025 to 5 December 2026, we rank the eligible wallets into deciles of skill. The number of eligible wallets grows from 101 at the first cut-off to 1,283 at the last. For each wallet that traded in a market that settled in the next 30 days, we take its mean return per dollar over those markets. Each decile's value at a cut-off is the mean over its wallets that traded. Each cut-off is then one observation, and the standard error is over the 20 cut-offs. The windows do not overlap. These returns are before the wallets' own fees.

**The follower's gain at each delay.** We read every trade and every settlement in time order. At each trade, the follower sees the eligible wallets ranked by skill from the markets that settled by then. It follows a trade when the leader's side last traded from 5c to 95c. It then buys the same side at one of four prices: the leader's own price, the next trade after the leader's second, the first trade more than a minute later, or the first trade more than an hour later. The follower's gain per dollar is $(Y - p - f)/(p + f)$, where $p$ is the price that it pays and $f$ is Polymarket's taker fee on one contract at that time. We average the gains within each market first, and then over the markets, so that a busy market counts once. We report four groups of leaders: the top 20 wallets by skill, the wallets with skill of 3 or more, 20 eligible wallets chosen by a hash of their identifier, and every eligible wallet.

**The rules.** Three rules make one family, pre-registered before any run. Only the 25 settled markets and the cut of 3 for a skilled wallet come from Reichenbach and Walther (2026). The other settings are our own choices. Each decides once an hour, and each ranks wallets as above. Each buys one side of a market at most once, with 5% of the bankroll, and holds it to its payout.

- *Top 20 by skill* follows the 20 eligible wallets with the highest skill above zero. When they bought one side of an open market on net in the last hour, it buys that side.
- *Three skilled agree* follows every wallet with skill of 3 or more. It buys a side when at least three of them bought it on net in the last 24 hours, and none bought the other side.
- *20 by hash* is the control. It follows 20 eligible wallets chosen by a fixed hash of their identifier, by the first rule. If skill adds nothing, it does as well as the first rule.

Each rule buys only when the side last traded from 5c to 95c.

**Fills, costs and tax.** The repository's contract replay fills each order as a taker at the trades of the next hour in which a taker bought the same side, at each trade's price and up to its size. So an order never fills at the leader's own trade. Each trade's size is cut by Polymarket's on-chain revert haircut. Each fill pays the taker fee that the repository's cost model records for this series. That fee was zero for markets listed before 5 March 2026. Markets listed from 5 March to 28 March 2026 paid $0.25 \times C \times (p(1-p))^2$ for $C$ contracts at price $p$, and later markets pay $0.01 \times C \times p(1-p)$. Idle cash earns the three-month Treasury bill rate. The verdict is after tax under the United Kingdom's regime.

**Look-ahead.** A rule reads only the trades up to its decision, and the payouts of markets that settled by then. The replay gives each payout from its settlement time, and the harness plants an oracle that reads the future. Each of the three runs caught its oracle.

**Replication.** The script `scripts/wallet_copy_study.py` replays each rule with the harness's own replay, at its recorded run's time. Each replay matches its recorded backtest within $5 \times 10^{-8}$ in each of 642 days.

**The figures.** Figure 3 moves. It builds up each group's line one delay at a time, because its argument is the order of the delays. The other figures are still.

## Does skill at a cut-off predict the next 30 days?

Skill persists in rank, although even the best decile did not make money. Figure 2 shows each decile's mean return in the 30 days after each cut-off. Every decile lost on average, because the wallets paid the spread between the two sides each time that they took an offer. But the losses shrink toward the top. The bottom decile lost 15.4% a market, with a standard error of 6.6 points over the cut-offs. The top decile lost 0.6%, with a standard error of 1.4 points. The spread of the top over the bottom is 14.8 points, with a t-statistic of 2.1.

![Figure 2: ten bars, one per decile of skill, all below zero, from −15.4% for the bottom decile to −0.6% for the top.](media/persistence.svg)

**Figure 2.** Each decile's mean return per dollar in the markets that settled in the 30 days after each of 20 cut-offs, before fees. Each bar spans two standard errors over the cut-offs.

**Table 1.** Each decile of skill, over the 20 cut-offs. The mean is the mean over cut-offs of the decile's mean return per dollar in the next 30 days.

| Decile of skill | Mean | Standard error | t |
| --- | --- | --- | --- |
| 1 (lowest) | −15.4% | 6.6 | −2.3 |
| 2 | −15.5% | 2.0 | −7.6 |
| 3 | −12.9% | 3.1 | −4.2 |
| 4 | −14.0% | 3.5 | −3.9 |
| 5 | −5.5% | 3.7 | −1.5 |
| 6 | −12.1% | 2.6 | −4.7 |
| 7 | −13.2% | 2.5 | −5.2 |
| 8 | −10.4% | 2.7 | −3.9 |
| 9 | −4.5% | 2.0 | −2.2 |
| 10 (highest) | −0.6% | 1.4 | −0.4 |
| Top less bottom | +14.8 points | 7.0 | +2.1 |

The pattern is not smooth. Deciles 2 to 8 lose about the same, from 10% to 16% with one exception at decile 5. The gain sits in the top two deciles. On average over the cut-offs, 60% of the decile-10 wallets that traded made money in the next 30 days, against 31% in decile 1. So the ranking finds a thin top group that at least avoids the losses of the rest. This agrees with Reichenbach and Walther (2026) in direction. It is weaker than their result, which suggests that one series gives too few markets to separate skill from chance.

## What does a follower earn at each delay?

A follower of the top wallets earns nothing at a short delay and loses at a long one. Table 2 gives each group's gain at each delay, and Figure 3 draws it. At the leaders' own price, a follower of the top 20 wallets would have earned 0.0% a dollar after the fee, across 56,675 trades in 541 markets. This is the leaders' own result, out of sample. It shows that the top wallets break even after the fee, while the eligible wallets as a whole lose 5.6% a dollar. At the next trade, the follower earns +0.2%, and a minute later −0.7%. Neither is far from zero. An hour later the follower loses 7.0%, with a t-statistic of −3.6.

![Figure 3, animated: each group's mean return per dollar at four delays, built up one delay at a time.](media/latency.svg)

**Figure 3.** The mean return per dollar of a follower who buys the leader's side, after the taker fee, by the follower's delay. Each market's trades are averaged first. Each bar spans two standard errors over the markets. The figure builds up one delay at a time, and its last frame shows all four.

**Table 2.** The follower's mean return per dollar, after the taker fee, by group of leaders and delay. The t-statistic is over markets. The trades are those of the leaders that the follower copied. At an hour's delay a few trades find no later trade before the market closes.

| Leaders | Leader's price | Next trade | 1 minute | 1 hour | Markets | Trades |
| --- | --- | --- | --- | --- | --- | --- |
| Top 20 by skill | 0.0% (t 0.0) | +0.2% (t 0.1) | −0.7% (t −0.3) | −7.0% (t −3.6) | 541 | 56,675 |
| Skill of 3 or more | +0.8% (t 0.4) | +0.2% (t 0.1) | −0.7% (t −0.4) | +20.3% (t 0.8) | 375 | 16,675 |
| 20 by hash | −13.2% (t −3.5) | −11.6% (t −3.0) | −11.9% (t −3.1) | −7.8% (t −1.0) | 481 | 12,895 |
| Every eligible wallet | −5.6% (t −4.2) | −5.4% (t −4.0) | −5.2% (t −3.2) | −4.0% (t −0.7) | 614 | 633,528 |

The leaders' own price impact is small. For the top 20 wallets, the gain moves from 0.0% at their price to +0.2% at the next trade. So the next trade is not at a worse price for the follower, on average. The loss comes later. Over an hour, the price of a daily market moves with Bitcoin, and a follower who buys after that move pays for news that the leader traded on. The hourly rules buy in the hour after their decision, so they face the hour's delay, not the minute's.

The other groups confirm that the ranking selects. A follower of 20 wallets chosen by a hash loses 11.6% to 13.2% a dollar at the first three delays. A follower of every eligible wallet loses about 5%. The wallets with skill of 3 or more show a gain of 20.3% at an hour's delay, but its standard error is 24 points. A few cheap contracts that won carry that mean, so we do not read it as an effect.

## Do the three rules beat bills?

No rule passes, and only the rule that waits for agreement beat bills. Table 3 gives the recorded runs, and Figure 1 draws each bankroll. Following the top 20 wallets lost 20.9% a year, with a drawdown of 47.0%. It filled 503 of its 4,628 orders. Its 502 settled positions won 53% of the time, and lost 2.7% a dollar on average, with a t-statistic of −0.6. The control that follows 20 wallets by hash lost 5.7% a year, with a drawdown of 72.3%, and its positions earned 0.1% a dollar. So the skill ranking did not help the hourly follower. The two rules differ by less than their noise.

![Figure 1: three lines of wealth from March 2025 to December 2026, beside bills. Only the rule that waits for three skilled wallets ends above bills.](media/wealth.svg)

**Figure 1.** Each member's bankroll from 1 at 16 March 2025, after fees and tax, beside bills. The grey vertical line marks 28 April 2026, the end of Reichenbach and Walther's sample.

**Table 3.** The recorded runs, from 16 March 2025 to 17 December 2026, 642 days. Returns are after fees and tax. Fees are a share of the starting capital of \$100,000. The position return is the mean return per dollar over settled positions, with its t-statistic.

| Rule | Return a year | Sharpe | Max drawdown | DSR | Orders filled | Won | Position return | Fees |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Top 20 by skill | −20.9% | −0.40 | 47.0% | 0.14 | 503 of 4,628 | 268 of 502 | −2.7% (t −0.6) | 1.45% |
| Three skilled agree | +7.9% | +0.61 | 6.3% | 0.58 | 49 of 348 | 38 of 49 | +2.6% (t 0.3) | 0.22% |
| 20 by hash (control) | −5.7% | +0.16 | 72.3% | 0.35 | 488 of 2,550 | 233 of 487 | +0.1% (t 0.0) | 1.61% |
| Bills | +4.0% | | | | | | | |

The rule that waits for three skilled wallets to agree made 7.9% a year, against 4.0% for bills, with a drawdown of 6.3%. Its 49 positions won 38 times. It bought mostly favourites, so a high share of wins came with a small gain on each: 2.6% a dollar, with a t-statistic of 0.3. Its DSR is 0.58 over the family's three trials, far below the level of 0.95, and StepM does not reject a zero alpha. So the harness rejects it. Its first position came on 30 May 2026, after the source's sample ended, because before then too few wallets had skill of 3 or more to agree. So the whole run is out of sample for the source, but it is short: about 200 days, with 3.5% of the time in the market.

Each rule fills only a fraction of its orders. An order fills only at later trades in which a taker bought the same side within the hour, so the replay cannot fill more than the market traded. At 5% of a \$100,000 bankroll, the top-20 rule filled about one order in nine. So these rules have little room for more capital in this series.

## Discussion

The results separate the two claims of copy trading. The first claim holds in part: past skill ranks wallets, and the top decile does better than the rest out of sample. But the top wallets only break even after the fee, so there is little edge to copy. The second claim fails at the delays that a follower can reach. At the next trade or a minute later the follower earns about zero, and at an hour it loses 7.0% a dollar. The hourly rules face the hour's loss, and they are rejected.

This agrees with Reichenbach and Walther (2026), who find that by late 2025 the copier's gain was gone within seconds, at one block of delay. Our sample is mostly later than their best months, and it pays the taker fee. A daily Bitcoin market may also be a hard place to find copyable skill. Its outcome depends on a price that trades on larger exchanges, so a fast trader who reads that price wins mostly on speed. A follower who copies that trader buys after the speed has paid.

Two other readings fit the data. First, the top wallets may be market makers who take liquidity at times, so their taker trades alone show a poor picture of their skill. The data hold no maker wallets, so we cannot test this. Second, a skill ranking over one series may be too noisy, because a wallet needs 25 settled markets, which is 25 days of trading in this series. A ranking across all of Polymarket's markets, as Reichenbach and Walther use, would see more of each wallet's record. Issue #3386 holds that test.

The same framework applies to equities, where public positions arrive with a lag of days to months. Our result suggests that the lag is not the only problem: even with a lag of seconds, the follower must find leaders whose edge is larger than the cost of the delay. Issue #3385 holds a test on Form 13F and Form 4 filings, with the same point-in-time ranking and a hashed control.

## Limitations

- **One series.** The ranking reads only the wallets' trades in the daily Bitcoin markets. A wallet's record in other markets is not seen.
- **Taker trades only.** The Data API gives the taker's wallet, not the maker's. A wallet that mostly makes has a record built from its few taker trades.
- **Before fees, in Table 1.** The persistence test uses the wallets' returns before their own fees. The fee was zero for most of the sample, and small after, so this does not change the ranking much.
- **The next trade.** A leader's order can fill in several trades at different seconds. Then the next trade can be the leader's own, and the gain at the next trade is closer to the leader's own price than a follower could reach.
- **The last hour.** A rule sees a market's trades only while the market is open, so a leader's trades in its last hour before close are not in the hourly rules' window. This loses information, but it leaks none.
- **Many wallets per trader.** One trader can use many wallets, as Reichenbach and Walther note. That splits a skilled trader's record, and it can hide skill from the ranking.
- **A short sample.** The family has 642 days, and the consensus rule traded in about 200 of them. Twenty cut-offs give the persistence test 20 observations for each decile.
- **Price impact of the follower.** The replay fills at the trades' own prices and up to their size, with no impact of its own beyond that cap.

## Conclusion

In Polymarket's daily Bitcoin markets, a wallet's past record does rank its next 30 days, and the top wallets avoid the losses of the rest. But they only break even after the fee, and a follower cannot reach them in time. At the next trade the follower earns about zero, and an hour later it loses 7.0% a dollar. The three pre-registered copy rules are all rejected, and the rule that follows the top 20 wallets does no better than a control that follows 20 wallets at random. For this series, copying skilled wallets does not pay.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Harvey, C. R., & Liu, Y. (2020). *False (and missed) discoveries in financial economics*. Journal of Finance, 75(5), 2503–2553. [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951).
- Mitts, J., & Ofir, M. (2026). *From Iran to Taylor Swift: Informed trading in prediction markets*. SSRN working paper. [doi.org/10.2139/ssrn.6426778](https://doi.org/10.2139/ssrn.6426778).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The series is on the project's Modal Volume, under `observations/polymarket-wallets/`. Modal's task `pull-polymarket-wallets` pulled it, because Polymarket's API is blocked from the maintainer's machine. Copy it into the staging folder of `scripts/pull_series.py`, then run the backtests, the study and the figures:

```bash
cd ~/.cache/open-familyoffice/volume-staging/prediction-markets/observations
modal volume get open-familyoffice-data observations/polymarket-wallets .
cd -
uv run python scripts/backtest.py polymarket-btc-daily-wallet-copy-top --family   # the three runs
uv run python scripts/wallet_copy_study.py      # results.jsonl
uv run python scripts/paper_figures.py          # the figures
```

The study stops if a replay differs from its recorded backtest by more than $10^{-6}$ in any period. No step draws at random. The control's wallets come from a fixed hash: the fractional part of the identifier times the golden ratio.

### The units

The three rules are [`polymarket-btc-daily-wallet-copy-top`](https://open-familyoffice.com/strategies/polymarket-btc-daily-wallet-copy-top.html), [`polymarket-btc-daily-wallet-copy-consensus`](https://open-familyoffice.com/strategies/polymarket-btc-daily-wallet-copy-consensus.html) and [`polymarket-btc-daily-wallet-copy-random`](https://open-familyoffice.com/strategies/polymarket-btc-daily-wallet-copy-random.html). Their code is in `open_familyoffice/strategies/polymarket/`, with the shared ranking in `wallet_book.py`. The measures of Tables 1 and 2 are in `scripts/wallet_copy_measures.py`.

### The models

Claude Opus 5.5, an Anthropic model, wrote the plan, the code, the study and this paper, as an agent of the repository. The maintainer chose to pull the data on Modal. No person read the paper before it was published.

## Addenda

### 2026-12-23

**The returns are after fees and before tax (#3964).** The abstract, the contributions, the caption of Figure 1 and the caption of Table 3 say that the rules' returns are after fees and tax. That is wrong. The contract replay charges Polymarket's fees and no tax. The harness applies UK tax only to the excess over bills that the verdict reads, as the Method (*Fills, costs and tax*) says of the verdict.

No number in this paper changes. The three rules, the random control and bills are all before tax. All three rules are still rejected.
