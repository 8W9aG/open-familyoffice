---
ticker: ATP
written: 2026-12-25T19:18:26Z
quarter: 2026Q4
data_through: 2026-12-13
driver: ""
summary: >-
  ATP is the men's singles tennis tour: one row a match, with ESPN's result and the closing
  odds on each player from tennis-data.co.uk. It is not a price series, so there is no
  numbers block. At Pinnacle's close the odds were close to calibrated, and a flat bet on
  every favourite or on every longshot lost money. The history has closing prices only, so
  our data can't show whether an earlier price was softer.
sources:
  - https://www.espn.com/tennis/scoreboard
  - https://tennis-data.co.uk/data.php
  - https://the-odds-api.com/liveapi/guides/v4/
  - Baker, R. D. and McHale, I. G. (2013), "Optimal Betting Under Parameter Uncertainty", Decision Analysis 10(3), reviewed in docs/literature/kelly-parameter-uncertainty.md
  - Snowberg, E. and Wolfers, J. (2010), "Explaining the Favorite-Long Shot Bias", Journal of Political Economy 118(4), reviewed in docs/literature/favourite-longshot-bias.md
---

## 1. What it is

`ATP` is the men's singles of the ATP Tour (`registry/tickers/ATP.yaml`). The ticker is not a
price. Each row is one finished match. It has the UTC date, the two players, the winner, the
games of each set, the round and the tournament. It also says how the match ended. Most rows also have each
bookmaker's closing decimal odds on the two players. They then have each player's rank and
points at the start of the tournament, and the tournament's series, surface, court and best-of.

A match has no draw, so the market has two outcomes. A strategy bets on one player at one
bookmaker's closing price, and decides at the start of the match (#3982). The project uses
Pinnacle's price, or bet365's where Pinnacle has none. The cost of a bet is the bookmaker's
margin, which is in the price: there is no commission and no spread to add. The Betfair
Exchange's prices in the rows are before its commission.

A bet can be void, and then the stake comes back. No bet stands on a walkover. When a player
retires, bet365 voids the bet, and Pinnacle voids it only when no set was finished
(`open_familyoffice/sports/matches.py`). So the same bet can win at one bookmaker and be void at
the other.

Tax follows `open_familyoffice/costs/tax.py`. Betting winnings are income in the US regime.
Losses deduct only for a taxpayer who itemizes, at up to 90% of them and never more than the
winnings. The UK regime exempts bets and gives no relief for their losses. Australia and New
Zealand exempt a recreational bettor. The UAE regime has no tax on them.

## 2. Who runs it

Not applicable. `ATP` is a tour, not a company, a fund or a price. ESPN publishes the results,
and tennis-data.co.uk publishes the odds.

## 3. The data

There are two registered sources. `espn-tennis` gives the results, and `tennis-data` adds the
odds, the ranks and the surface to the same rows. Both are pulled by hand, and the rows stay
private on the Modal Volume. The last pull was on 23 December 2026. The store holds 58,709
matches, from 31 December 2006 to 13 December 2026. Of these, 51,156 have a tennis-data row,
and 50,912 have a price from Pinnacle or bet365. The last priced match is on 22 November 2026.

Its faults, as the store and the two dataset files show them:

- **Closing prices only.** tennis-data's odds are the last ones before play. So no rule can bet
  at an earlier price, and no bet has a closing line value. That measure needs far fewer bets
  than the return does to tell an edge from noise.
- **Pinnacle stops.** Its prices cover 45,503 matches. There are none in 2009 and only 71 in
  2026, the last on 13 January 2026. From then, bet365 has the full record, at about twice the
  margin. The Betfair Exchange starts on 17 August 2025, with 3,141 matches.
- **Qualifying rounds start in 2022.** The seasons 2022 to 2026 have 6,371 qualifying matches,
  and none has a price. They raise the matches a season from about 2,650 to about 4,000. So a
  count of a player's matches means something else before 2022 than after it.
- **Start times are poor before 2019.** 12,705 rows have no start time. Many of the other early
  times are the start of the day's session.
- **Some prices are wrong.** In 14 of Pinnacle's matches, the two inverse prices sum to less
  than 1, so a bet on both players would always win. The worst is Moya against Granollers on
  24 April 2007, at 1.90 and 4.15. bet365 has one such match. Section 4 leaves these out.
  A price above Odds Portal's highest is another sign. bet365 has 70 of them in 83,766, and
  Pinnacle 853 in 78,558. In the largest gaps, Odds Portal's price is more often the wrong one
  ([the review that counts them](../literature/not-feeling-the-buzz.md)).
- **The average and the highest price aren't bets.** `Avg` and `Max` come from Odds Portal. In
  17,838 of 42,074 matches, the two highest prices sum to less than 1 in inverse. Some are plain
  errors, such as 5.05 and 17.0 for one match on 20 September 2020. A test at `Max` would find
  a profit that no one could take.
- **Look-ahead near midnight.** The replay gives a rule every match of an earlier UTC date. A
  match that starts late in one UTC day can still be in play when the next one starts. The rule
  then sees a result that nobody knew. That can touch about 4.4% of the matches from 2019 (#4009).
- **The pandemic gap.** The store has no match between 1 March and 22 August 2020, and no
  Wimbledon that year.

Our copy can't show a price before the close, the time of any quote or the stake limits. It has
no odds of sets and games, and no serve statistics, injuries or time on court. The best addition is
the one that `atp-deep-run-fade` lists under `wanted`: The Odds API's paid history of ATP prices,
with the time of each quote. The tick already pulls that provider's current odds for the big
tournaments once a day (`the-odds-api`), so a short history of timed quotes is building up.

## 4. How it behaves

`scripts/ticker_profile.py ATP` gives no numbers block: the profile reads daily bars, and `ATP`
has none. The figures here are counts from the store's match rows, as of 13 December 2026. They
describe the history. They test nothing. A return is for one unit on each match, with a void
bet at 0, before tax. The ± is one standard error.

**The better-ranked player** won 65.2% of 50,741 matches. The share was 71.8% in
best-of-five matches and 63.6% in best-of-three. It was 66.5% from 2007 to 2011, 67.2% from 2012
to 2016, 63.2% from 2017 to 2021 and 63.8% since. By surface, it was 65.7% on hard courts, 65.3%
on grass and 64.5% on clay. Pinnacle's favourite fell with it, from 71.3% of the bets that stood
up to 2016 to 68.4% from 2017 to 2021 and 67.8% since. The prices followed: they gave the
favourite 71.0% from 2012 to 2016 and 68.3% since 2022.

**The end of a match.** 1,779 of the 58,709 matches ended by retirement (3.0%), 333 were
walkovers and 3 ended in a disqualification. In the rows with a surface, 3.9% of best-of-five
matches ended by retirement, against 2.9% of best-of-three. At Pinnacle, 1,147 of the 1,393
priced retirements stand as bets. In all 1,393, the favourite returned −12.8% a bet and the
longshot +33.6%, because the player who retires loses the match. At bet365 they all returned 0.

**The margin** is the sum of the two inverse prices, less 1. These are medians.

| Seasons | Pinnacle | bet365 |
| --- | ---: | ---: |
| 2007 to 2011 | 1.9% | 7.3% |
| 2012 to 2016 | 2.5% | 6.7% |
| 2017 to 2021 | 2.5% | 5.9% |
| 2022 to 2026 | 2.6% | 5.3% |

The Betfair Exchange's median is 0.6% since August 2025, before commission.

**Flat bets at the close.** Pinnacle's favourite won 69.7% of the bets that stood.

| Bet on every match | Pinnacle, 2007 to January 2026 | bet365, 2007 to 2026 |
| --- | ---: | ---: |
| The favourite | −1.8% ± 0.3 | −4.8% ± 0.3 |
| The longshot | −5.7% ± 0.8 | −11.5% ± 0.7 |
| The better-ranked player | −3.0% ± 0.4 | −5.6% ± 0.3 |
| The worse-ranked player | −4.5% ± 0.8 | −10.5% ± 0.7 |

On the Betfair Exchange, the favourite returned −2.1% ± 1.3 and the longshot +1.4% ± 3.2. Those
errors are too wide to say which side was better.

**Calibration at Pinnacle's close.** We take the margin out with
[Shin's method](../literature/shin-betting-odds.md), and group the two sides of each match by
the probability that is left.

| Probability | Bets that stood | Mean priced | Won | Return a bet |
| --- | ---: | ---: | ---: | ---: |
| Under 10% | 3,378 | 6.0% | 5.4% | −24.4% ± 5.9 |
| 10% to 20% | 6,768 | 15.4% | 15.4% | −7.6% ± 2.7 |
| 20% to 30% | 10,069 | 25.3% | 24.8% | −6.3% ± 1.6 |
| 30% to 40% | 12,609 | 35.1% | 35.3% | −3.2% ± 1.2 |
| 40% to 50% | 11,993 | 44.6% | 44.9% | −1.8% ± 1.0 |
| 50% to 60% | 12,329 | 55.3% | 54.9% | −2.8% ± 0.8 |
| 60% to 70% | 12,609 | 64.9% | 64.7% | −2.2% ± 0.7 |
| 70% to 80% | 10,069 | 74.7% | 75.2% | −1.0% ± 0.6 |
| 80% to 90% | 6,768 | 84.6% | 84.6% | −1.3% ± 0.5 |
| 90% and over | 3,378 | 94.0% | 94.6% | −0.6% ± 0.4 |

So the wins were within 0.6 points of the price in each group. No group made money. The
longest prices lost the most, which is the favourite–longshot bias, and the margin takes more
from them. The two halves of the table hold the same matches, so they are not separate evidence.

**The length of the match.** This is the widest split in the data. In best-of-five matches,
Pinnacle's favourite returned +0.0% ± 0.6 a bet over 8,894 matches: +0.9% ± 0.9 from 2007 to
2015, and −0.7% ± 0.9 since. In best-of-three it returned −2.2% ± 0.4 over 36,398. The longshot
in best-of-five returned −18.3% ± 3.3 in the first span and −12.3% ± 2.8 in the second. Nearly
every best-of-five match is at a Grand Slam, so the data can't tell the length from the event.
Favourites are also shorter there: 75% priced on average, against 68%. At bet365 the favourite
in best-of-five returned −2.1% ± 0.6.

**Hindsight.** We chose these splits after we saw the whole history. A gap between two of them
is a description, not a rule to bet.

**Surfaces.** Pinnacle's favourite returned −2.2% on hard courts, −1.3% on clay and −1.3% on
grass. The three are within about one and a half standard errors of each other.

**The players.** Since 2007, Djokovic has the most wins in the store, with 1,075. Then come
Nadal (863), Federer (734) and Murray (648). Wins before 2007 are not in the store.

**The dependency graph.** `registry/graphs/all.json` has no edge into or out of `ATP`. The graph
reads price series and macro series, and a match table is neither.

## 5. What drives it

The price of a match is the market's estimate of who wins, plus the margin. A bettor earns only
where that estimate is wrong by more than the margin. Four things in the rows bear on it: the
players' ranks, the surface, the length of the match, and the load of the days before.

- **A simple rating doesn't beat the price.** Baker and McHale fit a model of ATP matches on
  ranking points for 2005 to 2008 and bet on 2009. Its Brier score was 0.2271, against the
  bookmaker's 0.1886, and every staking rule had a negative mean utility
  ([review](../literature/kelly-parameter-uncertainty.md)). Section 4 agrees: the better-ranked
  player lost more than the favourite.
- **Longshots are overpriced.** Snowberg and Wolfers find this in horse races, and trace it to
  bettors who misjudge small chances ([review](../literature/favourite-longshot-bias.md)).
  Section 4 shows the same sign here.
- **The way to take out the margin matters most for longshots.** Shin's method takes more of it
  from the long price ([review](../literature/shin-betting-odds.md)). Under 10%, it gives 6.0%
  where a plain scaling gives 6.9%, and 5.4% won. So a model that is compared with the plain
  scaling could find an edge on longshots that is only margin.
- **Returns are noisy.** Wunderlich and Memmert show that random bets can't be excluded at 5%
  for a return of 10% over 100 tennis bets ([review](../literature/betting-returns-accuracy.md)).
- **Calibration first.** Walsh and Joshi argue that a betting model must be chosen by
  calibration, not accuracy ([review](../literature/calibration-sports-betting.md)).

Three papers on tennis are not yet reviewed. Yushkov (2026) tests models against Polymarket's
tennis prices (#2214). This report opened issues for Forrest and McHale (2007) on betting on
tennis (#4323), and for Kovalchik (2016) on models that forecast tennis matches (#4324).

## 6. What the project knows

One strategy bets on `ATP`, and no portfolio holds it.

- `atp-deep-run-fade` has the verdict "rejected". It backs the rested opponent of a player who
  won at least four matches the week before. It placed 1,086 bets from 2007 to 2026 and returned
  +1.3% a unit, with a standard error of 7.2 points. The Sharpe ratio was +0.04, the drawdown
  42%, and the deflated Sharpe ratio 0.58 against the level of 0.95. Three bets at prices of 22.7
  to 36 carry the return: without them it is −6.1%. The tired players' second matches of the week
  returned −16.4%, the order that tiredness predicts, but the gap was only 1.9 standard errors.

Two lessons from it apply to any rule here. Its bets had a median price of 3.5, so the standard
error was almost twice what the thesis expected. And the harness's random bets come from every
price between the rule's lowest and highest, which is nearly every price on the tour (#744).

The earlier draws on this market:

- `draw-1225151943` suggested `ATP` and built `atp-deep-run-fade`.
- `draw-1223194243` suggested `ATP` first, and its strategy bets on the AFL. No ATP rule could be
  backtested then: the decision at the start of a match came with #3982.
- `draw-1225191455` is this report, the first research draw on `ATP`.

The paper trade is ready for ATP, with a limit. The Odds API has a sport for each big tournament
only. With football and the AFL, the dearest month would need 475 of the free plan's 500 credits
(`docs/analyses/odds-api-credits.md`). So one more live betting strategy could pass the plan.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so the news here is the results in the store. A
result is known when its match ends. The closing odds came before it, so no session takes the
news later. The store has 532 matches from 1 October to 13 December 2026, and 387 have a price.

The finals, by UTC date:

| Date | Tournament | Winner | Beat |
| --- | --- | --- | --- |
| 6 October | Japan Open | Carlos Alcaraz | Jiri Lehecka |
| 6 October | China Open | Novak Djokovic | Alex de Minaur, who retired |
| 18 October | Shanghai Masters | Alejandro Davidovich Fokina | Rafael Jodar |
| 25 October | European Open | Tallon Griekspoor | Jan-Lennard Struff |
| 25 October | Almaty Open | Daniil Medvedev | Nikoloz Basilashvili |
| 25 October | Grand Prix Auvergne-Rhône-Alpes | Lorenzo Musetti | Taylor Fritz |
| 1 November | Erste Bank Open | Carlos Alcaraz | Alex de Minaur |
| 1 November | Swiss Indoors Basel | Valentin Vacherot | Jiri Lehecka |
| 8 November | Paris Masters | Carlos Alcaraz | Ben Shelton |
| 14 November | Stockholm Open | Taylor Fritz | Thiago Agustin Tirante |
| 22 November | ATP Finals | Carlos Alcaraz | Alexander Zverev |
| 13 December | Next Gen ATP Finals | Martin Landaluce | Darwin Blanch |

- **One player.** Alcaraz won 21 of his 22 matches in the quarter and four titles. His loss was
  in the third round in Shanghai on 12 October.
- **The favourites.** bet365's favourite won 66.2% of the 346 bets that stood. In the fourth
  quarters from 2019 to 2025 that share was 65.0% to 71.4%, so this quarter was inside the range.
  Backing each one returned −7.3% ± 3.5, and backing each longshot −4.3% ± 7.3.
- **Early ends.** 16 matches ended by retirement and 7 were walkovers.

`gdelt` has no ATP series, because it follows equities. So the sentiment is not applicable.

For the project, the quarter's news is the ticker itself. ATP was registered on 23 December 2026
(#3930), and its first strategy was tested on 25 December.

### Ahead

The store has finished matches only, so it gives no date for 2027. The last two seasons show the
usual order. Brisbane and Hong Kong had matches in the first days of January in both years. The
Australian Open's rows, with qualifying, ran from 6 to 26 January in 2025 and from 11 January to
1 February in 2026. Indian Wells and Miami filled March in both. The first quarter holds one
Grand Slam, so it holds the year's first best-of-five matches.

Three events matter for the project:

- **A new season's file.** tennis-data keeps one workbook for each season. The 2027 prices need a
  pull by hand.
- **Pinnacle.** If it stays absent, each new bet is priced at bet365, at a margin of about 5%.
  Most of a backtest's bets are at Pinnacle's 2% to 3%, so the backtest flatters the rule.
- **The women's tour.** #3983 would add it from the same two sources. It would give a second
  sample for each idea below.

## 8. Ideas

These come from the history up to 13 December 2026, so they are not edges. Each one is a trial in
its family when built.

- **Fade the longshot over five sets.** A longer match gives the better player more time, and
  bettors may price a Grand Slam like any other event. Back the favourite at the close in
  best-of-five matches. Pinnacle's favourite came out at +0.0% there and −2.2% in best-of-three,
  so the split must grow to pay any margin. Source: section 4, and
  [the favourite–longshot review](../literature/favourite-longshot-bias.md). Refuted if, after
  `data_through`, the favourites return 0 or less at the price that the rule could take. Also
  refuted if they do no better than favourites at the same prices in best-of-three. The replay's match does not
  carry the best-of yet. `data_through: 2026-12-13`.
- **The women's Grand Slams as the control.** The first idea can't tell the length of the match
  from the event. Women play best-of-three at the same tournaments. So compare the favourites'
  return there with the men's, at the same prices, once #3983 lands. Source: section 4. Refuted
  as an effect of length if the women's favourites at Grand Slams beat their other events by as
  much as the men's do. `data_through: 2026-12-13`.
- **A surface rating against the close.** Rate each player on each surface from past results
  only, and bet where the rating and the close, with Shin's margin out, are far apart. Baker and
  McHale's model used ranking points and no surface. Source:
  [their review](../literature/kelly-parameter-uncertainty.md) and #4324, which should be read
  first. Refuted if the rating adds nothing to the closing price in a regression of the result on
  both. Also refuted if the bets return 0 or less. `data_through: 2026-12-13`.
- **The rested opponent at an early price.** `atp-deep-run-fade` bets at the sharpest price of the
  match. Run the same rule, with no new parameter, at the first price quoted after the draw. It
  needs the timed quotes of section 3, and it is a trial in that strategy's family. Source: that
  strategy's write-up. Refuted if the bets' closing line value is 0 or less.
  `data_through: 2026-12-13`.
