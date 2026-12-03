# Small-cap and emerging-market ETFs held overnight at the turn of the month

Draw `draw-1203132801`: a revise draw (`strategies`, `equities`, `hourly`) of `equity-etf-overnight`. This thesis is committed before any test. The unit is a new trial in the family `equity-etf-overnight`. The earlier unit's result stays published.

## What failed, and what this changes

`equity-etf-overnight` held `IWM` and `EEM` every night, from the 16:00 close to 10:30. The night carried the return (81% of `IWM`'s and 57% of `EEM`'s in one bar of seven), but the round trip each day cost about as much as the night earned: 21% of starting capital over two years, 55% of the Sharpe ratio before costs. Its verdict was rejected, with a Sharpe ratio of +0.11 and +4.9% a year against bills' +4.4%.

This revision keeps the night hold, but trades it only on the four nights at the turn of each month. That is about 48 round trips a year in place of about 250, so costs fall by about four fifths. It keeps the nights only where a second, separate reason says that buyers arrive.

## The claim

Holding `IWM` and `EEM` in equal shares only across the nights at the turn of the month, from the 16:00 close to 10:30 New York time, and holding three-month bills at all other times, earns more than bills after costs and tax.

## The mechanism

Two flows meet on these nights.

- **The night premium.** Lou, Polk and Skouras (2019) find that the US market's return comes mostly overnight, and explain it with clienteles: individuals buy at the open and push prices up then, and institutions trade against that during the day. A holder who carries the night's risk earns a premium for it.
- **The turn of the month.** Salaries, pension contributions and fund inflows arrive at the month's end and are invested in the first days of the next month (Ogden 1990; McConnell and Xu 2008). McConnell and Xu find that the US market's whole excess return, 1926 to 2005, came in the four days from the month's last trading day to the third of the next. Orders from that money are placed outside market hours and fill at the open, which is where the night premium is paid.

If both hold, a night at the turn of the month earns more than an average night, and the cost of each round trip is the same. Who loses: the day's traders who sell to the open's buyers, and the investors whose cash arrives and buys at the open on those days whatever the price.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. Sample end: 2013. Published: 2019. This is the family's source, and the spec's `source`.
- McConnell, J. J. and Xu, W. (2008). Equity returns at the turn of the month. *Financial Analysts Journal* 64(2). Sample: 1926 to 2005, as `equity-turn-of-month` gives it. Its literature issue is #1314, open.
- Ogden, J. P. (1990). Turn-of-month evaluations of liquid profits and stock returns. *Journal of Finance* 45(4). The flow explanation, as `crypto-turn-of-month` cites it.
- The repo's own `equity-turn-of-month` (SPY, daily, the same four days) was rejected, with a Sharpe ratio of +0.28 from 1993 to 2026.

## The exact rule

- Tickers: `IWM`, `EEM`. Horizon: `hourly`. Benchmark: `cash` (three-month bills). `family: equity-etf-overnight`.
- Parameters: `close_hour: 15.5`, `end_days: 2`, `start_days: 2`.
- Score: `price`. When: `clock(America/New_York) >= $close_hour and (month_end(weekdays) <= $end_days or month_start(weekdays) <= $start_days)`.
- The rule acts on the 15:30 bar, fills at the 16:00 close, and holds over the night and the 09:30–10:30 bar. Acting on the month's last two weekdays and its first two, it holds the nights that end on the turn-of-month days t = −1, +1, +2 and +3 of McConnell and Xu.
- Sizing: `weights: equal`, `side: long`.

The calendar operators count Monday to Friday with no holiday calendar, and read the bar's date in UTC. The 15:30 New York bar is 20:30 or 19:30 UTC, the same date. Yahoo's first hourly bar ends at 10:30, so each hold includes the first hour of trading, as in the unit that this revises.

## The result expected, and what refutes it

Expected: a mean night return on the turn-of-month nights above the 3 to 4 bps of an average night, and costs near a fifth of the earlier unit's. With two years of data, that is about 140 nights, so I expect a positive excess over bills that is not significant, and the verdict rejected for lack of power.

Refuted if the mean excess over bills after costs and tax is at or below zero, or if the mean return on the turn-of-month nights is no larger than on the other nights. Not accepted unless the family's deflated Sharpe ratio passes 0.95.
