# Buy the settled favourite of Polymarket's daily Bitcoin market in hours of a surge in Bitcoin's own trading

Draw `draw-1229134641`: a revise draw for an hourly strategy in the prediction markets market, on `polymarket-btc-daily-news-surge-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec, the module and the write-up of `polymarket-btc-daily-news-surge-favourites`. It filled 31 orders and lost 4.9% a year.
- The spec and the write-up of `polymarket-btc-daily-settled-favourites`. Its 491 positions made +0.7% a position and +2.8% a dollar staked, with a t-statistic of 1.13. Those decided from Monday to Friday made -0.5% a dollar, and those at the weekend +14.1%.
- The one-line results of the family's other members and of the other daily Bitcoin units. Each was rejected.
- Coinbase's hourly volume of Bitcoin, to choose the size of a surge. I counted hours only. I read no price or payout of a market in a surge.

## The claim

In an hour when Bitcoin trades at least twice its usual volume for that hour of the week, the side of Polymarket's daily Bitcoin market that was already the favourite three hours before is too cheap. Buying it at 70c to 95c, as a taker, and holding it to resolution earns more than bills after Polymarket's fee.

## What failed, and what this revision changes

The earlier unit read the world's news. Its write-up names two faults, and its thesis named a third:

- **The attention was not Bitcoin's.** Most surges in the world's news are about war, elections or disasters. This revision reads Bitcoin's own volume on Coinbase, which rises when traders look at Bitcoin.
- **A surge was rare.** Only 0.9% of hours were surges, and 31 orders filled. Bitcoin's volume was at least twice its usual level in 16% of the hours from 16 March 2025 to 27 December 2026, on 484 different days.
- **A surge can move Bitcoin itself.** Then the favourite is less sure than its price says. This revision also asks that the side was the favourite three hours before, so the surge didn't make it the favourite. It is the condition of `polymarket-btc-daily-settled-favourites`, with the same 3 hours.

The last decision is also 4 hours before the market's second noon, as in the settled units, in place of 1 hour. The family's third trial lost money in the last three hours.

## The mechanism

Da, Engelberg and Gao (2011) find that abnormal attention brings retail buyers, whose orders push prices from value for a time. Heavy trading in Bitcoin is a sign that many people look at it. Some of them open Polymarket's daily market and buy the cheap side, because a bettor overpays for a long shot (Snowberg and Wolfers, 2010). Their orders push the favourite below its chance. The buyer of the long shot loses, and the buyer of the favourite wins.

It may fail for four reasons, known before this test:

- Volume and volatility rise together. In a surge, Bitcoin may move more in the hours that are left, so the favourite deserves a lower price. Then the cheap price is fair.
- Volume is not attention. A surge can come from professional traders, who also trade Polymarket and price it well.
- The settled favourites that this rule chooses from made nothing on weekdays, when most of the volume trades. The rule needs a surge to change that.
- Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes.

## The sources

- Da, Z., Engelberg, J. and Gao, P. (2011), "In Search of Attention", *The Journal of Finance* 66(5), `docs/literature/in-search-of-attention.md`. The form of the abnormal measure is theirs: the log of the value now less the log of the median of the last eight weeks. Their data are weekly Google searches for stocks, from January 2004 to June 2008. The spec gives no `source`, because their rule is not on Bitcoin's volume or on a prediction market. A split at their date tests nothing of theirs.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`.

## What the dependency graph says

The graph has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- **Markets:** each market of Polymarket's daily Bitcoin up-or-down series (`POLYMARKET-BTC-DAILY`). Yes is "Up". A market compares Bitcoin's price at noon New York time with its price at noon the day before.
- **Signal:** Coinbase's hourly bars of Bitcoin (`coinbase-exchange`, `BTC-USD`). The last bar known at a decision is the one that started an hour before.
- **Abnormal volume:** the log of the last hour's volume less the log of the median volume of the same hour 1 to `weeks` = 8 weeks before. Weeks with no bar or no volume are left out of the median. With fewer than `min_weeks` = 4 such weeks, or no volume in the last hour, the rule buys nothing.
- **Surge:** a volume of at least `surge` = 2 times that median.
- **When:** each hour on the hour in a surge, on each day of the week (`from_weekday` = 0), from 1 hour after the market's first noon to `before` = 4 hours before its second.
- **Side:** the side that costs `low` = 70c to `high` = 95c at the last traded price, from a trade in the last hour (`fresh` = 1). The last trade at or before `settled` = 3 hours before must choose the same side in the same band.
- **Size:** `stake` = 5% of the bankroll for each market, and at most one purchase in a market.
- **Fill:** as a taker, at the prices of trades in the next hour in which a taker bought the same side, with Polymarket's taker fee. The position is held to resolution.
- **Benchmark:** cash. Idle cash earns the bill rate.

No other value of these parameters will be tried.

## The result expected, and what refutes it

- **Expected:** 100 to 350 positions, a return on each dollar staked above 0 after the fee, and above the +2.8% of `polymarket-btc-daily-settled-favourites`, which buys the same kind of favourite with no surge.
- **Refuted:** a return on each dollar staked at or below 0 after the fee. If it is above 0 but at or below +2.8%, the surge adds nothing to the settled favourite, and the claim about attention fails too.
- **Not shown:** a return above +2.8% with a t-statistic under 2.
