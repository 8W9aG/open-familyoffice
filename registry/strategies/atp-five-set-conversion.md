# Back the better ATP player when his best-of-five price would suit a match of three sets

Draw `draw-1231133946`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on results. The rule's clock is the calendar quarter: it rates the players once, on the first match date of each quarter, and the ratings hold until the next.

## In brief

- **Claim:** Some closing prices of best-of-five matches leave out part of the help that the extra sets give the better player.
- **Rule:** Each quarter, rate the players from best-of-three prices, then back the better one at a best-of-five price that pays at his chance over five sets but not over three.
- **Result:** Sharpe +0.04 and +1.7% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 7.8%; rejected.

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

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 579 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +0.3%, standard error 2.2 points | Harness's random bets: -4.0%, p = 0.059; the favourite: -3.8% |
| Bankroll Sharpe ratio | +0.04 | — |
| Return a year | +1.7% | Bills: +1.7% |
| Max drawdown | -7.8% | Cap: 50% |
| Deflated Sharpe ratio | 0.56 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | +0.01, p = 0.43 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is above 0, but by far less than one standard error. The deflated Sharpe ratio is below the level.
- **The bankroll made nothing from the bets.** Its return a year is the return on idle cash.
- **The harness's random bets flatter the rule.** They come from every price between the rule's lowest and highest (1.01 to 1.97), so they hold more long prices than the rule does. Against random bets at the rule's own prices (below), p is 0.21.
- **A small edge can't be ruled out.** The players won 1.5 points more often than their margin-free odds said, with a standard error of 1.6 points. With 29 bets a year, this rule can't settle a gap of that size.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.
- **There is no part after the source.** The report on ATP read the matches up to 2026-12-13, which is the store's last day. So the whole test is on data that the idea had seen.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on best-of-three matches.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from about 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| The band, in | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| Best-of-five matches (the rule) | 579 | +0.3% ± 2.2 | -1.5%, p = 0.21 | +1.5 ± 1.6 points |
| Best-of-three matches | 3,179 | -2.0% ± 1.0 | -1.8%, p = 0.56 | +0.2 ± 0.7 points |

The best-of-three bets did no better than chance, as the thesis said that they must. The rule's bets returned 2.3 points more than they did, with a standard error of about 2.4. So the order fits the thesis, but the gap is inside chance.

**Do the prices hold the extra length?** On average, yes. This was read after the test. It uses every match between two rated players, with a price and with no band. The mean chances of the player with the higher rating are:

| Matches | Number | His chance over three sets | Over five sets | Margin-free price | Won |
| --- | --- | --- | --- | --- | --- |
| Best-of-five | 5,412 | 69.2% | 72.6% | 72.3% | 73.5% |
| Best-of-three | 23,670 | 65.8% | 68.8% | 64.8% | 64.6% |

In best-of-five matches the price is close to the chance over five sets, not to the chance over three. In best-of-three matches it is near the chance over three. So the market makes the conversion that the thesis said it leaves out. This also explains the few bets: only one rated best-of-five match in nine had a price in the band.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| 2007 to 2016 | 320 | -1.0% ± 2.9 | -1.5% |
| 2017 to 2026 | 259 | +2.0% ± 3.4 | -1.5% |
| At Pinnacle | 524 | -0.2% ± 2.3 | -1.1% |
| At bet365 | 55 | +5.0% ± 7.5 | -4.5% |
| At odds below 1.25 | 287 | +0.3% ± 2.1 | -1.0% |
| At odds of 1.25 or more | 292 | +0.4% ± 3.9 | -1.9% |

No split is more than one standard error above 0. At Pinnacle, where nine in ten of the bets are, the rule lost a little. The thesis did not hold.

## What it did without

- **Women's Grand Slams.** Women play best-of-three at the same events, so their matches would separate the length from the event. The project has no women's matches yet (#3983). The check above changes the length and the event together.
- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. If a price is carried over from the weekly tour, it is more likely in the first quotes. Timed quotes are under `wanted` in the spec.
- **More rated players.** A player needs 15 priced best-of-three matches in a year. That left 5,412 of the 9,949 priced best-of-five matches with two rated players. So the rule can't judge many first-round matches, where an unknown player meets a strong one.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 55 bets are at bet365's price, with a wider margin.
- **A live fixture's length.** The paper trade's fixtures don't say if a match is best-of-five. The strategy would need that before it could be promoted.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
