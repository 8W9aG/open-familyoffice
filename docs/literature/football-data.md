# football-data.co.uk: Historical Football Results and Betting Odds

**Citation.** Joseph Buchdahl. *Football-Data*, [football-data.co.uk](https://www.football-data.co.uk/), historical results and betting odds for football leagues, as CSV files. A data source, not a paper. Read on 2026-11-29, when the site said it was "Updated: 27/11/26". The site also links commercial betting services and bookmakers. It credits its sources. Results come from XScores, and match statistics from the BBC, Flashscore, ESPN and league sites. Odds come from Betbrain, Oddsportal and the bookmakers themselves.

**Status.** **Used.** `registry/datasets/football-data.yaml` registers it (#726). `open_familyoffice/data/markets/football.py` parses its season files into match rows, which `football.save` keeps in the store. It holds the closing odds that RQ6 (#33) needs.

**Read.** Read on 2026-11-29 from the site's own pages, which I fetched myself:

- `notes.txt`, the key to every column, in full.
- the data index (`data.php`), for coverage and the notes on odds.
- the England page, for the seasons.

I didn't download the CSV files or read the site's betting articles.

## Summary

**What it holds.** One CSV per league and season, with the result, match statistics and odds from many bookmakers.

- **Leagues.** 22 European divisions, from 1993/94. They are England's top five, Scotland's four, and two each in Germany, Italy, Spain and France. The others are the top division of the Netherlands, Belgium, Portugal, Turkey and Greece. 16 other top divisions worldwide, from 2012/13, with results and closing odds only.
- **Results and statistics.** Full-time and half-time results from 1993/94. Shots, corners, fouls, cards and referees for the major leagues from 2000/01, and for all 22 divisions from 2017/18. Expected goals appear in the column key.
- **Odds.** Home, draw and away odds from up to 10 bookmakers from 2000/01, including Pinnacle, Bet365 and the Betfair exchange. Over/under 2.5 goals and Asian handicap odds, with the market's average and maximum from Betbrain from 2005/06, and from Oddsportal from 2019/20.

**When the odds were taken.** This is the point that matters most for a backtest:

- **The main odds** are taken "after market opening at times specified on my fixtures page". For upcoming games, they are "collected Friday afternoons for weekend fixtures, and on Tuesday afternoons for midweek games".
- **Closing odds**, marked with a C (for example, B365CH), exist "since 2019/20" for all bookmakers. For Pinnacle's home, draw and away odds only, they go back to 2012/13. "In earlier seasons, there are only the pre-closing odds."
- **Pinnacle since July 2025.** "Since 23/07/2025 Pinnacle's public API for odds delivery has become unreliable". So its odds are "systematically out of date", and are no longer in the market average or maximum.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| European divisions | count, results from | 22, 1993/94 |
| Other top divisions | count, from | 16, 2012/13 |
| Bookmakers with odds | number, from | up to 10, 2000/01 |
| Closing odds, all bookmakers | from | 2019/20 |
| Closing odds, Pinnacle home, draw and away | from | 2012/13 |
| Pinnacle odds | unreliable from | 23 July 2025 |

## Where the claims go beyond the evidence

**The pre-closing time isn't exact.** The odds are taken "after market opening", at times on the fixtures page, which for upcoming games means Friday or Tuesday afternoon. A historical file doesn't record the minute each price was taken. So a backtest can say only that the price was known by that afternoon.

**The averages change source.** The market average and maximum come from Betbrain until 2018/19 and from Oddsportal after. From July 2025 they also leave out Pinnacle. So the average isn't one consistent series.

**It is one person's compilation.** The files are put together by Buchdahl from several sources. The site asks users to report errors, which is honest. But it means the data have no independent check.

**Credit.** The column key is complete, and the notes say plainly when closing odds begin. The site also warns about Pinnacle's odds since 2025, rather than hiding the problem.

## Use in this repo

**Coverage and closing odds (point 1, #33).** For RQ6, closing line value needs the closing odds and an earlier price to compare. Those exist for all bookmakers from 2019/20, about six seasons, and for Pinnacle from 2012/13. Pinnacle's closing line is the usual benchmark, but its odds here are unreliable from 23 July 2025. So a test of closing line value here would use Pinnacle's closing odds from 2012/13 to mid-2025, or the market's closing average from 2019/20.

**Point in time (point 2).** Each row has three times:

- the pre-closing odds, by the Friday or Tuesday afternoon.
- the closing odds, at kick-off.
- the result, after the match.

A dataset entry would record each column's known time as that time. A backtest that bets at the closing price can use only what was known before kick-off. One that bets at the pre-closing price can use only what was known by that afternoon. The files give a date and a kick-off time, so the afternoon can be computed for each match.

**Storage (point 3).** Fetched data stays private on the Modal Volume, as for the other datasets, and the site shows only results derived from it (#330). So the data needs no new decision.

**Alternatives (point 4).** Betfair's historical exchange data and commercial odds APIs would add exchange prices and finer timing. I haven't read their pages, so I can't give their costs or coverage here. A dataset review of each would be the next step, if this source isn't enough.

**Buchdahl's books (point 5, #682).** His books, such as *Squares & Sharps, Suckers & Sharks* (2016), have no open copy. But he writes on the same subjects on this site, in articles on closing odds, the favourite–longshot bias and the wisdom of crowds. #682 reviews those articles in place of the books.
