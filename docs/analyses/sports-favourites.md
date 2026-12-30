# Favourites in Kalshi's single-game sports markets

**Status:** rule `KS1` was written on 2026-12-30, before any outcome was read. It ran once and fails. Rule `KS2` was written after that result, and uses other games. It ran once on 2026-12-31, and fails too.

## Idea

Bürgi, Deng and Whelan (`docs/literature/kalshi-makers-takers.md`) find that cheap contracts on Kalshi win too rarely, and dear ones slightly too often. `political-favourites.md` found no gain from this in politics. Sport has far more events, and most of its buyers bet for fun, so the habit may be stronger there. The games have no link to markets.

## Data

- **Markets:** all settled markets in the 453 series that Kalshi puts under Sports and whose symbol ends in GAME, MATCH or FIGHT.
- **Quotes:** the bid and the ask at the end of each day, US Eastern time, from Kalshi's daily candles.
- **Game day:** the date in the event's symbol. Kalshi's close time comes after the result, so it isn't used.

## Rule KS1

- **Signal and entry:** at the end of the day before the game. One side, "yes" or "no", has an ask of 70c to 95c. The spread is 2c or less, and the market has traded 5,000 contracts or more to date. Buy at that ask.
- **One bet an event:** the market with the most contracts to date.
- **Size:** 1% of the capital of USD 100,000. A bet is at most 10% of the contracts traded to date. All bets of a day together have at most 100%, and are cut in proportion.
- **Exit:** hold to settlement.
- **Costs:** Kalshi's taker fee, 0.07 × contracts × price × (1 − price), rounded up to a cent.
- **Pass, all needed:** a monthly Sharpe ratio of +0.76 or more, from the first month with ten bets. For bets on games in 2026, a mean net return above 0 with a t-statistic of 2 or more. A mean net return above 0 for the games before 2026.
- **Also reported, without a decision:** results by price, by "yes" and "no", and by sport.
- **Limit known now:** the entry is at the same quote as the signal, not at a later one.

## The sample, fixed before any price or outcome was read

Kalshi has 486,412 of these markets, on 215,316 games. All their prices would take many hours to pull, so a sample is used:

- **Games with 50,000 contracts or more in total:** 10,685 from 2025, and about 95,800 from 2026. All those of 2025 are used, and a tenth of those of 2026. A hash of the event's symbol picks them.
- **One market a game,** picked by the hash of its symbol, in place of the one with the most contracts. In a game between two sides, each market is the mirror of the other, and the rule can buy "yes" or "no".
- **Effect on the ratio:** the whole of 2026 would have ten times the bets. So the figures for 2026 are given for each bet too.
- One series, `KXESOCCERGAME`, couldn't be listed.

## Result of KS1: fails

20,118 markets gave 1,494 bets. Most of the others had a wide spread or little trading the day before (12,444), or no quote that day (4,341). The monthly Sharpe ratio is **-1.21** over 20 months.

| Games | Bets | Won | Price paid | Net return a bet | t |
| --- | --- | --- | --- | --- | --- |
| 2025 | 1,074 | 80.4% | 80.8% | -2.0% | -1.2 |
| 2026 | 420 | 75.7% | 81.0% | -7.9% | -2.8 |
| All | 1,494 | 79.1% | 80.9% | -3.7% | -2.5 |

Favourites in sport are too dear, not too cheap. The habit that Bürgi, Deng and Whelan find isn't there at the day before the game.

## Rule KS2, the underdog, on games not used so far

The result above suggests the other side of the bet in 2026. That is a view formed after the result, so the same games can't test it. Nine tenths of the games of 2026 haven't been read.

- **Sample:** games of 2026 whose hash ends in 1, 2 or 3. `KS1` used those that end in 0. All else about the sample is the same.
- **Signal and entry:** one side has an ask of 5c to 30c at the end of the day before. The spread is 2c or less, and the market has traded 5,000 contracts or more. Buy at that ask.
- **Size, exit and costs:** as in `KS1`.
- **Pass, all needed:** a monthly Sharpe ratio of +0.76 or more, and a mean net return above 0 with a t-statistic of 2 or more.
- **Known now:** in 2025 the favourites were priced about right, so underdogs lost after fees that year. A pass would rest on 2026 alone. One run.

## Result of KS2: fails

28,788 markets on games of 2026 gave 1,311 bets. The monthly Sharpe ratio is **-1.62** over 12 months.

| | Bets | Won | Price paid | Before fees | After fees | t |
| --- | --- | --- | --- | --- | --- | --- |
| All | 1,311 | 18.8% | 19.1% | -5.6% | -11.2% | -1.7 |
| 5c to 10c | 230 | 4.3% | 7.5% | -43.9% | -50.4% | -2.8 |
| 10c to 30c | 1,081 | 21.9% | 21.5% | +2.6% | -2.9% | not computed |

- **The result of `KS1` for 2026 was luck.** On new games, underdogs win about as often as their price says.
- **The cheapest contracts are too dear,** as Bürgi, Deng and Whelan say.
- **A buyer who takes the offer loses on both sides.** The fee and the spread are the whole loss.

## A fault in the sample of both rules

The sample holds games with 50,000 contracts or more in total, and that count includes the trades during the game. A close game or an upset draws more trades. So the sample may hold too many upsets, which hurts favourites and helps underdogs. `KS2` loses in spite of that help. The loss of `KS1` may be overstated, so "favourites are too dear" isn't shown. Neither rule has a gain to defend.
