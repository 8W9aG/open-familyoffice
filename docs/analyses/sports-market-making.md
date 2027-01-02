# Posting offers in Kalshi's sports markets, the day before a game

**Status:** the rule was written on 2026-12-31, before any trade was matched with an outcome. It ran once on the same day, and fails.

## Idea

`sports-favourites.md` shows that a buyer who takes the posted price loses on favourites and on underdogs. Part of that loss goes to the trader who posted the price. Bürgi, Deng and Whelan (`docs/literature/kalshi-makers-takers.md`) also find that takers lose much more than makers. Kalshi settles thousands of games a month that have little to do with each other, so even a small gain on each could give a high ratio. Its public record shows each trade, and which side took the price.

## Rule MK1

- **Games:** all games in the Sports series with a date in 2026, whose hash ends in 4. No limit on volume, as the final volume isn't known before the game. `KS1` and `KS2` used the hashes 0 to 3. One market a game, picked by the hash of its symbol.
- **Window:** the day before the game, from midnight to midnight, New York time.
- **What the rule holds:** the maker's side of the trades at a price of 5c to 95c, held until the game settles.
- **Two ways to count a fill,** because an order waits in a queue:
  - **Upper bound:** 5% of each trade.
  - **Lower bound:** 5% of a trade, but only if a later trade in the window goes through its price, against the maker. Then every order at that price was surely filled. This picks the trades where the price moved against the maker.
- **Size:** at most USD 1,000 a game. All games of a day have at most USD 100,000, and are cut in proportion.
- **Fee:** 0.0175 × contracts × price × (1 − price).
- **Pass:** the lower bound has a monthly Sharpe ratio of +0.76 or more and a t-statistic of 2 or more, by day. It gains in both halves of 2026. If only the upper bound reaches this, the answer is open, and only small live orders could settle it.
- **Known now:** all of it is one year. The rule posts on both sides at every price that traded, and a real maker would do better or worse by choice.

## Result: fails on both counts

14,658 games were open the day before, and 5,767 of them had no trade that day. The rest gave fills in 8,724 games for the upper bound and 5,406 for the lower.

| | Lower bound (judged) | Upper bound |
| --- | --- | --- |
| Capital in use a day | USD 813 | USD 1,733 |
| Return on it before the fee | -0.42% | +0.74% |
| Return on it after the fee | -1.15% | +0.01% |
| t-statistic, by day | -0.3 | +0.0 |
| **Monthly Sharpe ratio** | **-0.33** | **+0.00** |

- **Even the kind count gives nothing.** A maker who shares in 5% of all trades earns 0.74% on the capital before the fee, and the fee takes it all.
- **The amounts are small.** The sample is a tenth of the games. All games would use about USD 17,000 a day.
- **What a buyer loses is therefore mostly the fee and the spread at the moment of the trade.** The price is about right for both sides, and Kalshi keeps the difference.

A maker who chooses the games and the prices with a model of the game could do better. That needs a better forecast than the market's, and the project has none for these sports.
