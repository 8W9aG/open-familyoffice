---
ticker: SP1
written: 2026-12-11T04:45:00Z
quarter: 2026Q4
data_through: 2026-05-24
driver: ""
summary: >-
  SP1 is the Spanish La Liga as football-data.co.uk records it: one row a match, with
  results and bookmakers' odds on the home team, the draw and the away team. It is not a
  price series, so there is no numbers block. Our copy runs from 1993/94 to the end of
  2025/26 and stops there: the 2026/27 season is not yet pulled (#2612). At Pinnacle's
  close, short-priced favourites won a little more often than their price said and
  longshots less often, but no rule tested on SP1 has beaten the odds.
sources:
  - https://www.football-data.co.uk/notes.txt
  - https://www.football-data.co.uk/data.php
  - Angelini, G. and De Angelis, L. (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), reviewed in docs/literature/football-betting-efficiency.md
---

## 1. What it is

`SP1` is the top division of Spanish men's football, La Liga (`registry/tickers/SP1.yaml`).
It is one of the divisions of the `football-data` dataset. The ticker is not a price. Each
row is one league match: its season, date, kickoff time (from 2019/20), the two teams and
the goals. It also gives the decimal odds of several bookmakers on the home win, the draw
and the away win. In our store, every season has 20 clubs and 380 matches, each club
playing the other 19 twice. The two exceptions are 1995/96 and 1996/97, with 22 clubs and
462 matches each. `football-relegation-sensitive-games` relegates three clubs a season in
SP1.

A strategy trades a bet on one of the three outcomes, at one bookmaker's price. The
project prices it at the best price among the individual bookmakers in the file, or at
Pinnacle's price. It does not use the file's Avg and Max summaries, which no one can bet
(`registry/strategies/football-favourites-southern-europe.yaml` and the other football
specs). The cost of a bet is the bookmaker's margin, which is in the price: there is no
commission and no spread to add. A bet settles on the match result after 90 minutes. The
ticker's currency in the registry is EUR.

Tax follows `open_familyoffice/costs/tax.py`. Betting winnings are income in the US regime.
Losses deduct only for a taxpayer who itemizes, at up to 90% of them and never more than
the winnings. The UK regime exempts bets and gives no relief for their losses. Australia
and New Zealand exempt a recreational bettor. The UAE regime has no tax on them.

## 2. Who runs it

Not applicable. `SP1` is a league, not a company, a fund or a price. The rows come from
football-data.co.uk, the publisher of section 1.

## 3. The data

The registered source is `football-data`, pulled by hand (`open-familyoffice football-data`).
The Modal Volume keeps it as a match table, not as bars. Its review is
[the football-data page](../literature/football-data.md). After keeping the latest pull of
each match, the store holds 12,704 SP1 matches, in 33 seasons from 5 September 1993 to
24 May 2026. Each season has all its matches. The raw file has two pulls of each season
from 2005/06 to 2018/19, so it has 18,024 rows. A rule that does not keep one row a match
counts those seasons twice.

Its faults, as the store shows them:

- **No current season.** The store stops at the last match of 2025/26. Issue #2612 asks for
  the pull of 2026/27. Every figure on this page stops at 24 May 2026.
- **Odds start late.** The first seven seasons (1993/94 to 1999/00) have results but no
  odds. The first bookmakers start on 9 September 2000, Bet365 in 2002, the Avg and Max
  summaries in 2005, and Pinnacle in August 2012. Pinnacle has closing odds from 2012/13.
  The other bookmakers have them from 2019/20. Sportingbet stops in 2012 and Gamebookers
  in 2013. Interwetten stops in January 2024, VC Bet in May 2024 and William Hill in
  March 2025. So the best price comes from fewer and different
  bookmakers in each era.
- **Pinnacle goes stale, then stops.** The review notes that football-data's Pinnacle odds
  are unreliable from 23 July 2025. In the store, Pinnacle's SP1 odds end on
  12 January 2026, and only 188 of 2025/26's 380 matches have a Pinnacle closing price.
  The strategies stop Pinnacle bets at the stale date
  (`PINNACLE_STALE_FROM`, `registry/strategies/football-line-move-momentum.md`).
- **The pre-closing time is coarse.** football-data collects the odds of a weekend match on
  Friday afternoon, and of a midweek match on Tuesday afternoon (its notes). The row
  gives no minute, so a rule cannot know which news the price had.
- **Exchange prices are short.** Betfair exchange closing odds on all three outcomes exist
  for 729 matches, from 15 August 2024 only.
- **Team names change.** Villarreal is `Villareal` in 1998/99 and `Villarreal` after. A
  rule that follows a team across seasons must map the two names.

What it can't show: line moves between the two stamps, the stakes or limits at each price,
lineups and injuries, and attendance. The football strategies' `wanted` blocks list these.
Examples are each match's attendance (`registry/strategies/football-midweek-away-top-flights.yaml`
and `football-ghost-games-away`) and each club's matches in every competition, for rest
(`football-midweek-away-top-flights`).

## 4. How it behaves

`scripts/ticker_profile.py SP1` gives no numbers block: the profile reads daily bars, and
SP1 has none. The figures here are counts from the store's match rows, as of 24 May 2026.
They describe the history. They test nothing.

- **Outcomes.** Over all 33 seasons, the home team won 47.3% of matches and the away team
  26.9%. The draw came in 25.8%, with 2.66 goals a match. The home share was 48.3% from
  1993/94 to 2004/05 and 47.6% from 2005/06 to March 2020. From 2021/22 to 2025/26 it was
  45.7%. Goals stayed between 2.46 and 2.94 a match in every season.
- **The draw moves by era.** The draw came in 25% to 30% of matches in each season to
  2006/07, then in 20.8% to 25.0% from 2007/08 to 2017/18. It was back at 27.6% to 29.2%
  from 2018/19 to 2021/22, and 23.4% to 28.2% after.
- **The ghost-game window.** `football-ghost-games-away` uses 1 May 2020 to 30 June 2021 for
  the matches without spectators. In that window, the home team won 41.4% of 490 SP1
  matches and the away team 30.2%. The home share was 41.6% in 2020/21, 43.4% in 2021/22,
  47.9% in 2022/23, about 44% in 2023/24 and 2024/25, and 48.9% in 2025/26.
- **Midweek.** Matches on a Tuesday, a Wednesday or a Thursday were 1,158 of the 12,704.
  In them, the home team won 48.4%, against 47.2% on the other days. So in SP1 the home
  advantage was not smaller in midweek.
- **Two clubs.** Counting three points a win, Barcelona had the most points in 16 of 33
  seasons and Real Madrid in 11. Atlético Madrid led three seasons (1995/96, 2013/14 and
  2020/21), Valencia two, and Deportivo La Coruña one. In 2006/07, Real Madrid and Barcelona
  tied on 76 points.
- **The margin.** Pinnacle's median margin (the sum of the three inverse prices, less 1)
  was 2.06% from 2012/13 to 2018/19 and 2.67% from 2019/20 to July 2025. Bet365's
  pre-closing margin was 6.62% from 2005 to 2013 and 5.36% since.
- **Flat bets at Pinnacle's close.** The span is 4,939 matches from 18 August 2012 to
  25 May 2025. One unit on every home team at Pinnacle's closing price returned −2.0% a
  bet. On every draw it returned −3.2%, and on every away team −5.7%. One unit on the
  favourite of each match returned −0.5%, and one on the longer of the two teams −7.3%.
- **Calibration at Pinnacle's close.** We group outcomes by the probability that the price
  gives, with the margin scaled out
  ([Štrumbelj's methods](../literature/shin-betting-odds.md)). Outcomes under 0.2 won
  12.3% of the time against 13.2% priced, and returned −8.1% a bet. Those from 0.2 to 0.4
  won 28.2% against 28.7% (−3.9%). Those from 0.4 to 0.6 won 49.5% against 48.9% (−0.7%).
  Those over 0.6 won 75.1% against 72.0%, and returned +1.9% a bet over 1,439 bets, with a
  standard error of 1.6%. That figure was +1.4% from 2012/13 to 2018/19 (887 bets) and +2.7%
  from 2019/20 to July 2025 (552 bets). Barcelona, Real Madrid and Atlético Madrid were 941
  of the 1,439, at +2.4% a bet, and the other clubs' 498 returned +1.0%. So the close shows
  a small favourite–longshot bias, inside two standard errors.
- **The dependency graph.** `registry/graphs/all.json` has no edge into or out of SP1. The
  graph reads daily series, and a match table is not one.

## 5. What drives it

The price of a match is the bookmakers' estimate of the three outcomes plus their margin.
A bettor earns only where that estimate is wrong by more than the margin. The literature
in `docs/literature/` says the close is hard to beat. Angelini and De Angelis find the
mean odds efficient in all 11 European leagues they test. Spain's mean-odds margin is the
lowest, at 2.19%. With the best odds of 41 bookmakers, they find a favourite–longshot bias
large enough to exploit in three leagues. Spain is one, in odds of 1.09 to 3.12. But
Spain's best-odds slope is not significant (p = 0.14), and its range rests on a pointwise
band. Its in-sample mean return has a t-statistic of 1.39
([review](../literature/football-betting-efficiency.md)). Štrumbelj shows how to take a
probability out of odds with a margin, which the calibration figures above need
([review](../literature/shin-betting-odds.md)). Walsh and Joshi argue that a betting model
must be chosen by calibration, not accuracy
([review](../literature/calibration-sports-betting.md)).
[The survey of betting strategies](../literature/sports-betting-strategies.md) and
[the football-data review](../literature/football-data.md) cover the rest.

Spanish football has its own paper, not yet reviewed: Forrest and Simmons (2008) on
sentiment in the betting market on Spanish football (#1691). Two more bear on SP1.
Winkelmann, Ötting and Deutscher (2020) study short- and long-term biases in European
pre-game markets (#1516). Elaad, Kantor and Krumer study sensitive games at the end of a
season (#1499). Krumer and Lechner on the midweek effect is #1475. Each has its literature issue, so
this report opens no new one.

## 6. What the project knows

Every strategy and portfolio that bets on SP1 has the verdict "rejected". The units that
bet SP1 with few other divisions are:

- `football-favourites-southern-europe` (I1, SP1, G1): the paper's best-odds ranges. Spain
  took 11,561 of its 17,618 bets and lost 2.1% a unit (t = −2.11), while Italy and Greece
  were near zero (`registry/strategies/football-favourites-shin-consensus.md`).
- `football-favourites-pinnacle-value` and `football-favourites-beat-pinnacle-price`: the
  same ranges, kept only above Pinnacle's fair odds. Spain took 815 of 1,152 bets and lost
  2.6%. `football-favourites-shin-consensus` then dropped Spain.
- The favourite–longshot calibration family: `football-flb-calibration-southern-europe`,
  `football-flb-calibration-margin-free` and `football-flb-calibration-rolling` (I1, SP1,
  G1). The margin-free trial lost 5.7% a unit in Spain. The rolling trial found Spain's
  slope flat before 2017 and positive after it. Its Spanish bets started in November 2024,
  and its 82 bets from then returned +8.6% a unit (t = +1.46).
- `football-midweek-away-top-flights` (D1, I1, SP1): in SP1, midweek away bets lost more
  than weekend ones (−8.1% against −5.8%), against the source's claim.
- `football-relegation-sensitive-games` (SP1, I1, E1, E2): the team in danger on the last
  day.
- `football-away-favourites` (D1, I2, SP2, G1, SP1): SP1's away favourites lost 2.4% a unit
  over 2,521 bets, and its home favourites made +0.2% over 7,351.
- `football-close-match-draws` (D1, SP1, SP2, I2, G1): SP1's close-match draws lost 0.1%
  over 2,112 bets.

SP1 is also one of many divisions in `football-ghost-games-away`,
`football-elo-disagreement`, `football-elo-in-season`, `football-goal-difference-table`,
`football-massey-rating-table`, `football-team-home-advantage`,
`football-low-home-share-away`, `football-draws-other-divisions`,
`football-favourites-pinnacle-value-all-divisions`,
`football-favourites-pinnacle-value-kelly`, `football-line-move-momentum`,
`football-odds-beaters`, `football-odds-dispersion-all-divisions`, the five
`football-cod-overreaction-*` revisions, `football-relegated-clubs`,
`football-relegated-clubs-opponents`, the `football-season-start-*` units and
`football-winter-break-form`. In `football-draws-other-divisions`, SP1's draws at the best
price lost 7.01% a unit, the most of the eleven divisions. In three of the COD revisions, SP1 was
above zero each time (+5.1%, +2.4% and +6.8% a unit), but never two standard errors from
it. The portfolios `football-three-rules-hrp` and `football-weekly-rules-minvar` hold
members that bet SP1.

Five explore draws in December 2026 suggested SP1 (`draw-1203001952`, `draw-1203010111`,
`draw-1203032848`, `draw-1203035849` and `draw-1203055910`). Their units are
`football-relegation-sensitive-games`, `football-close-match-draws`,
`football-away-favourites`, `football-ghost-games-away` and
`football-promoted-away-start`. The revise draws on `football-favourites-southern-europe`
and `football-flb-calibration-southern-europe` each kept Spain in the rule, and each
revision also got the verdict "rejected". This is the second research draw on a sports-betting ticker,
after `D1`.

## 7. This quarter

### The quarter's news

The store has no SP1 match after 24 May 2026, so it has no news of this quarter. This
unattended run read no external page, so this page gives no fixture, result or other event
of 2026/27. `gdelt` has no SP1 series (`registry/datasets/gdelt.yaml`), so the sentiment is
not applicable.

For the project, the news that matters is that the 2026/27 season is not in the store
(#2612). Until someone pulls it, no rule can test 2026/27, and no prelive strategy can see its
matches.

### Ahead

The pull of 2026/27 (#2612) is the next event for SP1 here. Pinnacle's odds stay
unreliable, and in the store they end on 12 January 2026. So a rule that needs Pinnacle's
close has no price from July 2025 on. A rule that needs a sharp price must use the
Betfair exchange close, which starts in August 2024, or the best soft price.

## 8. Ideas

These are descriptions of the history up to 24 May 2026, not edges. Each one is a trial in
its family when built.

- **Strong favourites at the close, out of league.** At Pinnacle's close, SP1 outcomes
  priced over 0.6 won 75.1% against 72.0% priced, and returned +1.9% a bet, in both halves
  of 2012 to 2025. A test can bet each outcome over 0.6 at Pinnacle's close in the other
  eleven divisions. It would say whether this is more than noise in one league. Source:
  section 4, [Angelini and De Angelis](../literature/football-betting-efficiency.md) and
  `football-flb-calibration-rolling`. Refuted if those bets return 0 or less a unit over
  2012 to July 2025. `data_through: 2026-05-24`.
- **Lay the longshot on the exchange.** Outcomes priced under 0.2 at Pinnacle's close won
  12.3% against 13.2% priced and lost 8.1% a bet. A lay on the Betfair exchange is the
  other side of that bet. A rule could lay outcomes under 0.2 at the exchange close, after
  the exchange's commission. It needs a lay in the harness, and SP1 has only 729 matches
  with exchange prices. Source: section 4. Refuted if the lays return 0 or less after commission
  over 2024 to 2026 in all divisions with exchange prices. `data_through: 2026-05-24`.
- **Big clubs or all favourites.** Of the strong favourites above, the three Madrid and
  Barcelona clubs returned +2.4% a bet and the others +1.0%. A test can split the strong
  favourites of every division in two: each league's three clubs with the most points last
  season, and the rest. It would say whether the bias follows the big clubs or the price.
  Source: section 4 and Forrest and Simmons (2008) on sentiment in Spanish football
  (#1691). Refuted if the two groups' returns at Pinnacle's close differ by less than one
  standard error. `data_through: 2026-05-24`.
