---
ticker: SP2
written: 2026-12-31T19:36:00Z
quarter: 2026Q4
data_through: 2026-12-21
driver: ""
summary: >-
  SP2 is Spain's Segunda División, the second tier of Spanish football, as football-data.co.uk
  records it: one row a match, with results and bookmakers' odds on the home team, the draw
  and the away team. It is not a price series, so there is no numbers block. Our copy runs
  from 2000/01 to 21 December 2026. It has few goals and many draws. At Pinnacle's close,
  flat bets on the home team about broke even and flat bets on the away team lost about 10%.
  No rule was tested on SP2 alone.
sources:
  - https://www.football-data.co.uk/data.php
  - https://docs.kalshi.com/getting_started/historical_data
  - Angelini, G. and De Angelis, L. (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), reviewed in docs/literature/football-betting-efficiency.md
---

## 1. What it is

`SP2` is the Segunda División, the second tier of Spanish men's league football
(`registry/tickers/SP2.yaml`). It is one of the divisions of the `football-data` dataset
([the football-data review](../literature/football-data.md)). The ticker is not a price.
Each row is one league match: its season, date, kickoff time (from 2019/20), the two teams
and the goals. It also gives the decimal odds of several bookmakers on the home win, the
draw and the away win. In the store, every full season has 22 clubs and 462 matches, each
club playing the other 21 twice. `football-relegation-sensitive-games-second-divisions`
sets the places: the top two go up, places 3 to 6 meet in play-offs, and the bottom four go
down. No play-off match is in the store.

A strategy trades a bet on one of the three outcomes, at one bookmaker's price. The project
prices it at the best price among the individual bookmakers in the file, or at Pinnacle's
price. It does not use the file's Avg and Max summaries as prices, because no one can bet
them. The cost of a bet is the bookmaker's margin, which is in the price. A bet settles on
the result after 90 minutes. The second registered source, `kalshi-matches`, gives the bid
and ask of Kalshi's three contracts on each match. A buyer there pays the ask and Kalshi's
taker fee (`registry/datasets/kalshi-matches.yaml`).

Tax follows `open_familyoffice/costs/tax.py`. Betting winnings are income in the US regime.
Losses deduct only for a taxpayer who itemizes, at up to 90% of them and never more than
the winnings. The UK regime exempts bets and gives no relief for their losses. Australia
and New Zealand exempt a recreational bettor. The UAE regime has no tax on them.

## 2. Who runs it

Not applicable. `SP2` is a league, not a company, a fund or a price. The rows come from
football-data.co.uk, the publisher of section 1.

## 3. The data

The main source is `football-data`. The hourly tick pulls the current season once a day, and
older seasons were pulled by hand. The Modal Volume keeps it as a match table, not as bars
(`registry/datasets/football-data.yaml`). After keeping the latest pull of each match, the
store holds 12,221 matches from 2 September 2000 to 21 December 2026. The 26 full seasons
have all their matches. The current one has 209, which is 19 rounds of 11. The raw file has
18,658 rows, because it holds more than one pull of some matches. A rule that does not keep
one row a match counts those matches twice.

Its faults, as the store shows them:

- **It starts late.** The file starts in 2000/01. `D2` and `I1` start in 1993/94, but those
  extra seasons have no odds.
- **Bookmakers come and go.** Interwetten starts with the first match, on
  2 September 2000. William Hill starts in August 2001, Bet365 in August 2002 and Bet&Win
  in August 2004. The Avg and Max summaries start in August 2005, and Pinnacle on
  17 August 2012. Pinnacle has closing odds from 2012/13, and the other bookmakers from
  2019/20. Sportingbet stops in June 2012, Gamebookers and Blue Square in June 2013, and
  Stan James in September 2014. Interwetten stops in December 2023, VC Bet in June 2024 and
  William Hill in March 2025. So the best price comes from different bookmakers in each era.
- **Few named books are left.** In 2026/27, the only individual bookmakers with prices in
  the SP2 file are Bet365 and Bet&Win, beside the Betfair exchange and the two summaries. A
  rule that needs one bookmaker far above the consensus has few places to find it.
- **Pinnacle goes stale, then stops.** The review notes that football-data's Pinnacle odds
  are unreliable from 23 July 2025. In the store, Pinnacle's SP2 odds end on
  12 January 2026. The strategies stop Pinnacle bets at the stale date
  (`PINNACLE_STALE_FROM` in
  `open_familyoffice/strategies/football/pricing/football_favourites_pinnacle_value.py`).
- **The pre-closing time is coarse.** football-data collects the odds of a weekend match on
  Friday afternoon, and of a midweek match on Tuesday afternoon. The row gives no minute.
  SP2 plays about 40 Monday matches a season since 2021/22, so many "pre-closing" prices
  are three days old at kickoff.
- **Exchange and Kalshi prices are short.** Betfair exchange closing odds exist for
  1,107 matches, from 15 August 2024. Kalshi's quotes exist for 386 matches, from
  13 February to 14 December 2026. The candles give no size on offer.
- **Similar names, different clubs.** `Las Palmas` played in SP1 in the same season that
  `U.Las Palmas` played here (2000/01), so they are two clubs. So are `Murcia` and
  `Ciudad de Murcia`, which shared three seasons here. The store can't settle `Leonesa` (2017/18) and
  `Cultural Leonesa` (2025/26), `Extremadura` and `Extremadura UD`, or `Granada` and
  `Granada 74`. No pair of these shares a season. A rule that follows a club across seasons
  must map the names.
- **Many clubs change.** Seven clubs change in every season, and eight did in 2007/08. The
  store has 88 names. A rule finds a relegated club's last season only in `SP1`. It finds
  no row for a club that comes up from the third tier, which has no registered source.

What it can't show: line moves between the two stamps, the stakes or limits at each price,
lineups and injuries, attendance, point deductions, the play-offs and the third tier. The
football strategies' `wanted` blocks list several of these. Examples are official point
deductions (`football-relegation-zone-home-run-in`) and each bookmaker's quotes with their
times (`football-odds-dispersion-named-books`).

## 4. How it behaves

`scripts/ticker_profile.py SP2` gives no numbers block: the profile reads daily bars, and
SP2 has none. The figures here are counts from the store's match rows, as of
21 December 2026. They describe the history. They test nothing.

- **Outcomes.** Over all 27 seasons, the home team won 44.5% of matches and the away team
  25.5%. The draw came in 30.0%, with 2.35 goals a match. That is more draws and fewer
  goals than the reports on `D2` (27.6% and 2.76) and `I1` (27.4% and 2.65) give. Goals
  stayed between 2.02 (2022/23) and 2.64 (2010/11 and 2011/12) a match in every full season.
- **The draw share fell, then held.** It was 32.8% from 2000/01 to 2004/05, 29.5% from
  2005/06 to March 2020 and 29.2% from 2021/22 to 2025/26. A single season runs from 24.2%
  (2011/12) to 35.7% (2002/03 and 2003/04).
- **The home share did not fall.** It was 40.8%, 45.7% and 45.1% over the same three spans.
  In `D2` and `I1` it fell in each span. The away share was 26.4%, 24.9% and 25.7%.
- **The ghost-game window.** `football-ghost-games-away` uses 1 May 2020 to 30 June 2021
  for the matches without spectators. In that window, the home team won 43.5% of 584
  matches and the away team 27.7%, with 2.09 goals a match. The home share was about two
  points below the spans on each side.
- **The calendar spread out.** To 2004/05, two matches in three were on a Sunday. Monday
  matches were about 4 a season from 2005/06 to 2015/16, and 40 from 2021/22. Matches on a
  Tuesday, a Wednesday or a Thursday are 513 of the 12,221. In them, the home team won
  42.9%, against 44.6% on the other days.
- **No dominant club.** Counting three points a win, from the results alone, 23 clubs have
  led in the 26 full seasons, with goal difference to split ties. Levante led three times
  and Betis twice. The most points were La Coruna's 91 in
  2011/12. The clubs in the promotion places leave the division.
- **The margin.** The margin is the sum of the three inverse prices, less 1. Pinnacle's
  median closing margin was 2.55% from 2012/13 to 2018/19 and 3.23% from 2019/20 to
  July 2025. Bet365's pre-closing margin was 9.03% from 2005 to 2013 and 6.44% since. The
  Betfair exchange close, before commission, had a median margin of 0.80%.
- **Flat bets at Pinnacle's close.** The span is 5,973 matches from 17 August 2012 to
  1 June 2025. One unit on every home team returned −0.1% a bet, with a standard error of
  1.5%. On every draw it returned −1.6% (2.0%), and on every away team −9.9% (2.2%). One
  unit on the favourite of the two teams returned −1.2%, and one on the longer −8.7%.
- **The away team was too short.** Away teams won 24.7% of the time against 26.4% priced,
  with the margin scaled out in proportion. They lost 10.5% a bet to 2018/19 and 9.3% after
  it. They lost in 12 of the 13 seasons. The loss is largest for away teams priced from 0.2 to 0.3:
  −13.3% over 2,848 bets, with a standard error of 3.1%. Home teams at the same prices
  returned −0.2% over 466 bets (7.7%), and draws −3.8% over 2,926 (2.9%).
- **Calibration at Pinnacle's close.** Over all three outcomes, those under 0.2 won 15.5%
  of the time against 16.3% priced, and returned −8.4% a bet (standard error 5.7%). Those
  from 0.2 to 0.4 won 29.4% against 29.8% (−4.6%). Those from 0.4 to 0.6 won 49.4%
  against 48.0% (−0.3%). Those over 0.6 won 67.2% against 65.1%, over only 363 bets (0.0%).
- **Draws.** Draws priced from 0.3 to 0.4 returned +0.6% over 2,981 bets, with a standard
  error of 2.6%. The figure was +4.1% to 2018/19 and −2.0% after it.
- **Clubs by origin.** At Pinnacle's close, clubs that stayed in SP2 returned −5.9% a bet
  over 8,140 bets (standard error 1.6%). Clubs just relegated from `SP1` returned −3.8%
  over 1,629 (3.0%). Clubs new from the third tier returned −2.4% over 2,177 (3.5%). So the
  new clubs did not lose more than the rest, as they did in `D2`.
- **Reserve teams.** In 20 of the 27 seasons, one or two of the clubs are the reserve team
  of a bigger club, such as `Barcelona B`. At Pinnacle's close to July 2025, bets on them
  against other clubs returned −11.3% over 491 bets (standard error 7.1%). Bets on their
  opponents returned +16.0% (6.2%). That was +21.3% to July 2016 and +10.8% (8.2%) after it.
  At the market-average pre-closing price from 2005/06, the opponents returned +4.9% over
  978 bets (4.1%).
- **The exchange close.** Over 1,107 matches and before commission, one unit on every home
  team returned −0.3% (standard error 3.5%). On every draw it returned −8.2% (4.7%), and on
  every away team −0.2% (5.2%). So the away team's loss does not show at the exchange since
  August 2024, but two and a half seasons are too short to say that it ended.
- **Kalshi.** The three asks sum to a median of 1.03 at the decision time and 1.02 at
  kickoff, before the fee. The median spread is 3 cents and then 1 cent. The
  median match had 16 contracts traded at the decision time, and 4,118 at kickoff.
- **The dependency graph.** `registry/graphs/all.json` and
  `registry/graphs/suggested-edges.json` have no edge into or out of SP2. The graph reads
  daily series, and a match table is not one.

## 5. What drives it

The price of a match is the bookmakers' estimate of the three outcomes plus their margin.
A bettor earns only where that estimate is wrong by more than the margin. The literature in
`docs/literature/` says the close is hard to beat. Angelini and De Angelis find the mean
odds efficient in all 11 European leagues they test. Spain is one of three leagues that they call
inefficient at the best odds, but the review finds that no mean return there is
significant ([review](../literature/football-betting-efficiency.md)). Štrumbelj shows how
to take a probability out of odds with a margin
([review](../literature/shin-betting-odds.md)). Walsh and Joshi argue that a betting model
must be chosen by calibration, not accuracy
([review](../literature/calibration-sports-betting.md)). Dixon and Coles model the goals of
each team, and low scores are where draws come from
([review](../literature/dixon-coles-football.md)).
[The survey of betting strategies](../literature/sports-betting-strategies.md) covers the
rest.

A second division has its own drivers. Clubs come down from `SP1` and up from a tier with
no registered source, so the market has more to learn at each season's start. The reserve
teams are a third kind of club.

Four unreviewed papers bear on SP2. Forrest and Simmons (2008) study fans' sentiment in the
odds on Spanish football (#1691). Elaad, Kantor and Krumer study the last match of the
season in second divisions, Spain's among them (#1499). Winkelmann, Ötting and Deutscher
(2020) study biases in European pre-game markets (#1516). Krumer and Lechner study the
midweek effect (#1475). Each has its literature issue, so this report opens no new one.

## 6. What the project knows

No unit bets SP2 alone. Each reads it as one of several divisions, so only the write-ups
that split by division show SP2's own share. Those splits were made after the tests, so
they are descriptions too.

One strategy that bets SP2 has the verdict "paper trade":
`football-odds-dispersion-named-books`. It backs a named bookmaker's price that is far above
the consensus. SP2 gave 110 of its bets, at +26.7% a unit with a t of 1.82
([the paper](../../papers/football-odds-dispersion-named-books/README.md), Table 7). The
hourly tick paper trades it. Its ledger names no SP2 bet, in the Volume's copy of
31 December 2026.

Every other strategy that bets SP2 has the verdict "rejected":

- **Above zero in SP2:** `football-goal-difference-table` (+20.5% over 210 bets, and most of
  the rule's gain), `football-relegation-zone-home-run-in` (+6.5% over 375, standard error
  6.7%), `football-relegation-sensitive-games-second-divisions` and
  `football-relegation-desired-result` (+7.9% over 25, standard error about 20%), and
  `football-cod-overreaction-contrast` (+4.9% over 1,151, standard error 5.1%).
- **Below zero in SP2:** `football-head-to-head-dominance` (−25.5% over 181 bets),
  `football-away-favourites` (−7.2% over 1,646), `football-relegated-clubs-opponents`
  (−5.8%), `football-strong-favourites-other-divisions` (−4.5%),
  `football-relegated-clubs` (−3.9%), `football-promoted-club-fade` (−3.9%),
  `football-close-match-draws` (−2.6%) and `football-outcome-bias-persistence` (−2.1%).
- **The price:** `football-odds-dispersion-all-divisions`,
  `football-odds-dispersion-22-divisions`, `football-odds-dispersion-kalshi`,
  `football-pinnacle-value-all-outcomes`, `football-favourites-beat-pinnacle-price`,
  `football-favourites-pinnacle-value-all-divisions`,
  `football-favourites-pinnacle-value-kelly`, `football-flb-calibration-quadratic-pooled`,
  `football-line-move-fade`, `football-line-move-momentum`, `football-line-move-reversal`,
  `football-odds-beaters`, `football-mid-priced-fade`, `football-home-longshot-lay` and
  `football-outcome-bias-lower-edge`.
- **Draws:** `football-draws-other-divisions`, `football-draws-pinnacle-value`,
  `football-draw-return-persistence`, `football-draw-excess-over-price`,
  `football-draw-prone-teams`, `football-draw-prone-teams-long-window`,
  `football-draw-prone-teams-market-blend`, `football-draw-prone-teams-pinnacle-value`,
  `football-winter-draw` and `football-mutual-draw-last-day`.
- **Ratings and form:** `football-elo-disagreement`, `football-elo-in-season`,
  `football-elo-fade`, `football-market-rating-momentum`, `football-massey-rating-table`,
  `football-shrunk-goal-difference-table`, `football-heavy-defeat-rebound`,
  `football-winning-streak-fade`, `football-big-club-favourites` and the other
  `football-cod-overreaction-*` units.
- **The calendar, clubs and venues:** the `football-season-start-*` units,
  `football-winter-break-form`, `football-winter-break-form-pinnacle-value`,
  `football-winter-home`, `football-leader-back-run-in-other-divisions`,
  `football-clinched-champion-fade`, `football-clinched-champion-lay`,
  `football-promoted-club-fade-pinnacle-value`, `football-lucky-promoted-club-fade`,
  `football-team-home-advantage`, `football-low-home-share-away` and
  `football-ghost-games-away`.

**Portfolios.** The members that read SP2 are sleeves of these:

- **Paper trade:** `football-price-beats-reference-equal`,
  `commodities-daily-four-drawn-rules-shared-pool`, `fourteen-sources-past-risk`,
  `fourteen-sources-serve-first` and `fifteen-sources-new-listings`.
- **Candidate:** `football-daily-price-above-consensus-equal`, `eight-sources-equal-risk`,
  `eight-sources-past-risk`, `eight-sources-monthly-risk`, `eight-sources-futures-trend`,
  `eight-sources-three-releases` and `eight-sources-traded-bonds`.
- **Rejected:** `football-quarterly-unheld-rules-invvol`, `football-slow-rules-all-hrp`,
  `football-slow-rules-family-equal`, `football-three-families-broad-invvol`,
  `football-weekly-rules-minvar`, `football-weekly-unheld-rules-minvar`,
  `bonds-weekly-six-rules-invvol` and `commodities-daily-four-drawn-rules-minvar`.

These verdicts belong to the whole mixes. They say nothing of SP2 alone.

The draws suggested SP2 to 21 explore draws. The first, `draw-1203032848`, gave
`football-ghost-games-away`, and later ones gave many of the units above. This is the first
research draw on SP2. The reports on `D1`, `D2`, `SP1`, `I1` and `E3` claim no edge.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so the news here is what the store shows from
1 October to 21 December 2026. `gdelt` has no SP2 series
(`registry/datasets/gdelt.yaml`), so the sentiment is not applicable. A match has no trading
session, so no event has a session's return.

- **The matches.** The quarter had 132 matches, rounds 8 to 19. The home team won 47.7%, the
  draw came in 28.0% and the away team won 24.2%, with 2.77 goals a match. In the 77
  matches before October, the away team won 36.4% and the draw came in only 20.8%.
- **The prices.** At Bet365's close, one unit on every home team in the quarter returned
  −5.8% (standard error 9.1%). On every draw it returned −3.6% (13.7%), and on every away
  team −28.3% (11.7%). Before October, the away team had returned +18.1% (19.4%). At the
  Betfair exchange close, before commission, the quarter's away teams returned −22.8%
  (12.6%). Twelve rounds are too few to read these.
- **The table.** From the results alone, Castellon led on 30 September with 19 points
  from 7 matches, and led on 21 December with 46 from 19. Almeria had 39 and Burgos 33.
  Five more clubs were within three points of Burgos. In the last four places were
  Sociedad B (17), Celta B (16), Cadiz (15) and Ceuta (7).
- **The clubs.** Girona, Mallorca and Oviedo came down from `SP1` for this season. Sabadell,
  Tenerife, Eldense and Celta B are new from the third tier. Two reserve teams, Sociedad B
  and Celta B, play here at once for the first time since 2017/18.
- **The data.** The 2026/27 season came into the store in this quarter (#2612). The tick now
  pulls it each day. Kalshi's order books are recorded from 20 December 2026 (#3725), but
  the Volume has no SP2 book yet.

### Ahead

- **The second half.** The other 253 matches of the season's 462 are still to play. The last
  three seasons ended between 31 May and 2 June, and had played about 33 rounds by the end
  of March. So about 14 more rounds should be in the store by then. The store has no fixture list.
- **The run-in.** `football-relegation-zone-home-run-in` starts at 75% of the rounds, which
  is about round 32 of 42.
- **The sharp price.** The store has no Pinnacle price for SP2 after 12 January 2026. A rule
  that needs a sharp price must use the Betfair exchange close or Kalshi's quotes.

## 8. Ideas

These are descriptions of the history up to 21 December 2026, not edges. Each one is a trial
in its family when built.

- **Back the opponent of a reserve team.** At Pinnacle's close from 2012 to July 2025, the
  opponents of SP2's reserve teams returned +16.0% a bet over 491 bets. A guess at the
  reason is that a reserve team is weaker than its record when the first team takes its
  players. The market average paid only +4.9% over
  978 bets, 1.2 standard errors from zero, and the split was found after looking at several.
  A test can back each opponent at the best individual pre-match price. Only the matches
  after 21 December 2026 are out of sample. Source: section 4. Refuted if those bets return 0 or less
  per unit staked over the full history, or over the matches after that date. `data_through: 2026-12-21`.
- **The short away price.** Away teams priced from 0.2 to 0.3 at Pinnacle's close lost 13.3%
  a bet in SP2, in both halves of 2012 to 2025. A bet against them is the home team or the
  draw, and the home team alone only broke even. A lay on the Betfair exchange pays one small
  margin and the commission. `football-home-longshot-lay` tested the home side of this, and
  the project rejected it. So a test counts as a trial of its family. Source: section 4 and
  [Angelini and De Angelis](../literature/football-betting-efficiency.md). Refuted if away
  teams at these prices lose no more than draws at these prices in the other eleven
  divisions of `football-divisions`, over 2012 to July 2025. The exchange close since 2024
  already points against it: +3.3% over 490 bets. `data_through: 2026-12-21`.
- **Goal difference against the table, on new matches only.** SP2 gave most of the gain of
  `football-goal-difference-table`, whose replay ended on 31 May 2026. The 2026/27 season is
  new to that rule. A test can run it unchanged on 2026/27 in its six divisions, and compare
  SP2 with the other five. It is a trial of the same family. Source:
  `registry/strategies/football-goal-difference-table.md`. Refuted if SP2's bets of 2026/27
  return no more per unit staked than the other five divisions' bets.
  `data_through: 2026-12-21`.
