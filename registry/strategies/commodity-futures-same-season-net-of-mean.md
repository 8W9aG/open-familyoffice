# Commodity futures: the same season in past years, less the contract's own mean

Draw `draw-1217164033`: a revise draw for a monthly strategy in the futures market, on `commodity-futures-same-month`. That unit's family has four members, and all four were rejected. This is the fifth trial in the family. This thesis was written before any test.

## What failed in the earlier units

- `commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years. It held the two highest long and the two lowest short. Rejected. Costs took 260% of its Sharpe ratio before costs.
- `commodity-futures-same-season` used the next three months in place of one, so that the ranking changed more slowly. Rejected: costs took 97% of the Sharpe ratio before costs.
- `commodity-futures-same-season-broad` ranked sixteen contracts on the same three-month signal, and held the four highest long and the four lowest short in equal shares. Rejected, but the best of the four: +0.8% a year, Sharpe −0.01, with a Sharpe ratio of +0.70 before the source's sample end (July 2011) and −0.10 after it.
- `commodity-futures-same-season-inverse-vol` held all sixteen at equal risk. Its volatility fell to 7.9% a year, but it earned about what bills did before costs. Rejected.

Each of the four changed how often the book trades, how wide it is, or how it holds the signal. None of them changed what the signal measures. All four score a contract by the sum of its returns in one season over five years. That sum has two parts: the contract's seasonal return, which the thesis is about, and the contract's mean return over the five years, which is not seasonal at all. A contract that fell 60% over five years, such as natural gas in contango or platinum after 2008, has a low sum in every season. So the earlier books were in part a five-year return sort: they held long the contracts that rose most over five years and short the ones that fell most, in each month. That is a bet on five-year momentum, and in commodities the long-horizon return tends to reverse, not to go on. The signal's seasonal part may have been there, and the drift part could hide it.

## The claim

A commodity future's return in a season of past years, less its own mean return over the same years, ranks its return in that season this year. So a book long the contracts whose next three months were best compared with their own average over the past five years, and short the ones whose next three months were worst compared with their own average, earns more than bills after costs.

## The mechanism

The mechanism is the family's: commodities have calendars that do not move from year to year (planting and harvest, the driving season, the heating season, the feedlot cycle). Hedgers trade on that calendar and pay the speculators who take the other side, so a contract's expected return depends on the season, and it repeats each year. The traders who lose to the rule are the seasonal hedgers, who pay for insurance that they need, and the speculators who trade without reference to the season.

The revision adds one point. The seasonal premium is a deviation from a contract's normal return, not the normal return itself. Keloharju, Linnainmaa and Nyberg's title, *Return seasonalities*, and Heston and Sadka's signal both describe a return in a calendar month that differs from the asset's return in other months. When one contract's mean is far below the others' for five years, a raw sum ranks it last in every season, and the book shorts it all year: that position carries no seasonal information. Taking the contract's own mean out of its score leaves only the part of the score that changes with the season.

There are reasons to expect little. The four earlier trials found no edge after 2011. Yahoo's continuous series rolls on an unstated rule (#464), and a roll gap in the same months each year is a seasonal return in this signal too: subtracting the mean does not remove it. And the drift may have been a part of what earned the small positive return before 2011.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source, as for the earlier units. The family's later members give its sample end as 2011-07-31 and its publication as 2014, and this unit keeps those dates. The paper's own text, and so its exact commodity signal, was not read for this family (the journal's page refused the fetch). This unit's rule is its own.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks. Not read; open as #1652.

No literature page in `docs/literature/` covers seasonality. This run is unattended, so no source outside the repo was read.

## What the dependency graph says

The reports in `docs/tickers/` for `CL`, `HO`, `PL`, `ZC` and `SB` each say that the latest build has no usable edge for the contract. The other eleven contracts have no report. So the thesis uses no edge, and no edge disagrees with it. The reports' month-of-the-year tables read the full history to their `data_through`. This rule does not use them: it reads only each contract's own past five years at each bar.

## The exact rule

- Tickers: the sixteen of `commodity-futures-same-season-broad`: `CL`, `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT`, `CC`, Yahoo Finance's continuous front-month series, on weekday bars.
- Daily return: `r = return(price(weekdays), day)` with `day: 1`.
- Seasonal part: for each year k from 1 to 5, the sum of the daily returns over the 63 bars that started 252·k bars ago, `lag(sum(r, season), 252·k − 63)`, with `season: 63`. The five are added up, as in the earlier units, but from sums of daily returns in place of 63-bar returns, so that both parts below are in the same units.
- Mean part: the sum of the daily returns over the past 1,260 bars, `sum(r, years)` with `years: 1260`, over 4. With 252 bars a year, that is the mean sum of daily returns in a 63-bar season over the five years, times five: the value that the seasonal part would have if the contract had no seasonality. The five seasons lie inside the 1,260 bars.
- Score: the seasonal part less the mean part. The grammar has no sum of two nodes or product, so a + b is written `difference(a, difference(0, b))`, and the mean part is `ratio(sum(r, years), value(quarters))` with `quarters: 4`.
- Sizing: `long_short`, top 4, equal weights, as in the broad unit, so that this unit changes only the signal. The book holds 12.5% long in each of the four highest scores and 12.5% short in each of the four lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month (the harness's monthly horizon).
- Parameters: `day: 1`, `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `years: 1260`, `quarters: 4`, `holdings: 4`, `zero: 0`. These are the calendar's values and the broad unit's, not tuned. One trial, the fifth in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a mean return a little above bills after costs, with a Sharpe ratio between 0 and 0.3, and a smaller gap between the Sharpe ratio before July 2011 and the one after it than the broad unit's (+0.70 against −0.10). Turnover near the broad unit's: the mean part changes slowly, so it should add little.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the source's sample end, 2011-07-31, that isn't above 0 (the harness's `after the source` check). If the result is close to the broad unit's, the drift was not what hid the seasonal part, and the mechanism of the revision is refuted too.
