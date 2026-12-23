# The credits that the tick's odds pulls need (#3598)

The Odds API's free plan gives 500 credits a month. Pulls every 3 hours would need about 4,100 a month for the 12 leagues of `football-odds-dispersion-named-books`, P1 and the AFL history. The maintainer chose to stay on the free plan. So the tick now pulls a league's odds only when a match needs a quote before its kick-off (`open_familyoffice/paper_trading/odds_schedule.py`). This page checks whether that fits.

## The schedule

Each hour, the tick reads each league's upcoming matches from the `/events` endpoint, which costs no credit. It pulls the league's odds when a match starts in the next 24 hours and has no quote from its last 48 hours. The pull quotes the whole league, and the strategy decides each match of the next 48 hours. So one pull covers the matches of about two days. The closing pull before a bet's kick-off, the daily scores and the AFL history stay as they were.

## Method

`scripts/odds_credits_study.py` ran on 2026-12-19. It runs the tick's own rule, hour by hour, on the kick-offs of the 13 leagues from 2019/20 to 2025/26 in football-data's files. The bets are those of the two strategies' backtests. It counts 1 credit for an odds pull and 2 for a scores pull. It also runs the rule with 48 hours in place of 24.

## Result

The credits of each use are means a month. The means and the median leave out June and July, when most of the leagues don't play. The dearest month and the count are over all 78 months.

| a match needs a quote within | quote | close | scores | history | median month | dearest month | months over 500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 hours | 102 | 11 | 25 | 122 | 263 | 344 (2021-04) | 0 of 78 |
| 48 hours | 254 | 10 | 25 | 122 | 423 | 571 (2021-04) | 5 of 78 |

The lines per month are in `odds-api-credits.jsonl`.

## What it shows

- **All 13 leagues fit on the free plan.** The dearest month needs 344 of the 500 credits. So the dispersion strategy can cover its 12 leagues on paper, as in its backtest. The issue's first estimate, about 1,000 credits a month, was too high.
- **24 hours costs less than half of 48 for the quotes.** With 48 hours, each new kick-off time that enters the window starts a pull. With 24, a pull also covers the matches of the day after.
- **The decisions stay near football-data's times.** A match is decided 24 to 48 hours before its kick-off in most cases. football-data takes the prices of a weekend match on Friday afternoon.

## ATP, decided at the start (#3982)

ATP's history has closing prices only. So a strategy on it decides in the last hour before a match starts, and each hour with a start needs its own pull. The Odds API has one sport for each big tournament, and each costs 1 credit a pull. `scripts/odds_credits_atp_study.py` ran on 2026-12-24. It counts the tick's pulls on the starts of ESPN's rows since 2022, with the qualifying rounds. It takes the Grand Slams, the Masters 1000 and the ATP 500 tournaments for those that The Odds API has. The daily standing pull of every active tournament is in the counts.

| credits a month | months | median | dearest month | months over 500 |
|---|---:|---:|---:|---:|
| ATP, the tournaments that start | 55 | 119 | 221 (2023-10) | 0 |
| ATP, every active tournament | 55 | 161 | 424 (2026-02) | 0 |
| the first row, with football and AFL | 46 | 407 | 475 (2023-10) | 0 |

- **A pull of only the tournaments that start fits on the free plan.** With football and AFL, the dearest month needs 475 of the 500 credits. The tick does this (`open_familyoffice/paper_trading/at_start.py`).
- **The plan has little room.** One more betting strategy on other leagues can pass the plan in the dearest months. Run both studies again before one goes live.
- **The results cost nothing.** They come from ESPN, so an ATP bet needs no scores pull and no closing pull.
- The lines per month are in `odds-api-credits-atp.jsonl`. ESPN's start times are not always The Odds API's, and a delayed match can cost one more pull.

## Limits

- The study takes each pull to pass, and each match to have a quote at the first pull. A match with no quote starts a pull every 3 hours in its last day, so it can cost up to 8 credits.
- The Odds API has fewer bookmakers than football-data, so a paper trade bets less often than these backtests. That makes the closing pulls and the scores cheaper.
- The store keeps fewer quotes of a league than it did with pulls every 3 hours.
- Another live betting strategy on other leagues adds its own pulls. Run the study again with it before it goes live.
