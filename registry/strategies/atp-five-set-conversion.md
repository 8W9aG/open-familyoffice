# Back the better ATP player when his best-of-five price would suit a match of three sets

Draw `draw-1231133946`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on results. The rule's clock is the calendar quarter: it rates the players once, on the first match date of each quarter, and the ratings hold until the next.

## The claim

A best-of-five match gives the better player a higher chance than a best-of-three match does. Some closing prices leave out part of that. So a bet on the better player returns more than 0 per unit staked, when his price needs a chance that he has over five sets but not over three.

## The mechanism

Nearly all matches on the tour are best-of-three, and nearly every best-of-five match is at a Grand Slam. If each set is won with the same chance `s`, a player wins two sets of three with the chance s²(3 − 2s), and three of five with the chance s³(10 − 15s + 6s²). So a chance of 70% over three sets is about 74% over five. A bettor who carries a player's usual price from the weekly tour to a Grand Slam leaves this out. Grand Slams also draw many casual bettors, who may like the longer price on the underdog.

The bettors who lose to the rule are those who back the underdog at a price that a three-set match would give him.

The counter-claim is strong for four reasons:

- The arithmetic is simple and well known, and the closing price is the sharpest price of the match.
- Sets are not independent. A player can be hurt, or tire, over five sets, and more best-of-five matches end by retirement (3.9% against 2.9%, `docs/tickers/ATP.md`). At Pinnacle, most of those bets stand.
- The rule can't see an injury, or a surface that doesn't suit a player. Such a fact also makes his price longer than his rating does.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, takes up much of a gap of a few points.

## The sources

- `docs/tickers/ATP.md`, section 8 (`data_through: 2026-12-13`): the idea to fade the longshot over five sets. **This idea carries hindsight.** The report read the full history and found that Pinnacle's favourite returned +0.0% ± 0.6 in best-of-five matches, against −2.2% ± 0.4 in best-of-three. This rule bets on part of those same matches, so a return above the usual loss is no surprise. The spec gives the report as its `source`, with `sample_end: 2026-12-13`. No match after that date is in the store, so the backtest has no part that is out of sample.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): longshots are overpriced. The rule is mostly on favourites, so this bias can also explain a good result. The check on best-of-three matches below tells the two apart.
- `docs/literature/review-4323.md` (Forrest and McHale, 2007): favourites lose less than longshots in men's tennis, and no group of prices gave a clear profit.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds. The rule uses it to read each price.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): a betting return must be compared with random bets.
- The set formulas are standard probability. The conversion rule is this unit's own. The run was unattended, so no web search was made, and the statements on bettors are general knowledge, not cited findings.

**What was known before.** The open pull request #4817 (`atp-market-rating-reversion`) has a recorded result that I read. It rates players each week from earlier closing prices of all lengths, and backs a player whose price has dropped far below his rating. It lost 7.7% per unit staked, and its write-up says that the new price was right to leave the old level. That lowers the prior here, because this rule also compares a price with a rating. One of its nine splits after the test, on marked-down players who were still favourites, returned +1.7% ± 1.7. Those bets are near this rule's, so that is a second piece of hindsight. This rule makes another claim, on the length of the match, and it leaves out the prices that are far below the rating. So it starts its own family.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's. The prices and the length of each match are tennis-data.co.uk's.
- The view of a match: the log-odds of a player's chance in the closing price, after Shin's method. The price is Pinnacle's, or bet365's when Pinnacle has none.
- The ratings: on the first match date of each calendar quarter, a ridge regression of the views of the best-of-three matches in the 365 days before it (`window: 365`). The penalty on each squared rating is 1 (`shrink: 1`). A player is rated when he has at least 15 views in the window (`min_matches: 15`).
- The two chances: the difference of two ratings gives the better player's chance over three sets, `p3`. The two formulas above turn it into his chance over five sets, `p5`.
- Bet: in a best-of-five match between two rated players, one unit, 1% of the bankroll, on the better player, when `p3` ≤ 1 / price < `p5` (`unit_stake: 0.01`). When the price also pays over three sets, there is no bet, because the price then disagrees with the rating for another reason.
- tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on results.

**How the values were chosen.** They were set by hand, before any count. I then counted the bets that the rule selects, and read their prices. I read no result or return of those bets, and I changed no value.

## The result expected, and what refutes it

Expected: 579 bets from 2007 to 2026, or about 29 a year, at a median price of 1.25. The standard error of the return should be about 2 points, so only a true edge of 4% or more would show clearly. With 1% of the bankroll on each bet, the return a year is small whatever the edge.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the players win more often than their margin-free odds say, but the return is still negative, then the prices do leave out part of the length, by less than the margin.

**One check fixed now.** Whatever the result, the same band is run once more outside the harness on the best-of-three matches. The length is not longer there, so those bets must do no better than random bets at the same prices. If they do as well as the rule's own bets, then the length of the match doesn't explain the result.
