# Small-cap and emerging-market ETFs held overnight at the turn of the month

Draw `draw-1203132801`: a revise draw (`strategies`, `equities`, `hourly`) of `equity-etf-overnight`. This thesis is committed before any test. The unit is a new trial in the family `equity-etf-overnight`. The earlier unit's result stays published.

## In brief

- **Claim:** IWM and EEM earn their night premium mostly at the turn of the month, so holding them only on those nights beats bills after costs and tax.
- **Rule:** Hold IWM and EEM in equal shares from the 16:00 close to 10:30 New York time on the four nights at each month's turn, else bills.
- **Result:** Sharpe -0.32 and +1.7% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 12%; rejected.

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

## The result

The test: `scripts/backtest.py equity-etf-overnight-turn-of-month`, on Yahoo's hourly `IWM` and `EEM` bars from 2024-01-05 to 2026-12-02 (5,070 periods), with idle cash at the three-month bill rate, the quoted spreads and UK tax. The family now has two trials, so `equity-etf-overnight` was rerun with `--family`: its DSR is now 0.467 over 2 trials, and its verdict stays rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.199 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha. The mean excess over bills after costs and tax is -0.000013 a period, so that check fails too.

| Metric | Strategy, net | Bills (the benchmark) |
| --- | --- | --- |
| Total | +5.1% | +13.4% |
| A year | +1.7% | +4.4% |
| Volatility | 7.4% | 0.3% |
| Sharpe ratio | -0.32 | — |
| Max drawdown | -11.9% | 0.0% |

- **The turn-of-month nights earned less than the other nights.** From the 15:30 bar's close (16:00) to the 09:30 bar's close (10:30), the mean log return was:

  | Ticker | Turn-of-month nights | Other nights |
  | --- | --- | --- |
  | `IWM` | -12.4 bps (128 nights, t -1.14) | +8.0 bps (593 nights, t +1.92) |
  | `EEM` | +8.6 bps (128 nights, t +0.76) | +1.9 bps (593 nights, t +0.38) |

  The equal pair's mean is about -1.9 bps on the turn-of-month nights against about +5.0 bps on the others. `EEM`'s nights fit the thesis, but `IWM`'s turn the other way and are larger. Neither difference is significant on 128 nights.
- **Costs fell, as planned.** The rule holds the ETFs 2.5% of the time, against 14% for the unit that it revises. Costs came to 3.4% of starting capital, against 21%. But they still take 37% of the Sharpe ratio before costs, over Carver's limit of a third (`trading speed`), because the gross return is so small.
- **The competitor.** `SPY` bought and held beats it, by 0.000089 a period.
- **After the source.** Every period is after Lou, Polk and Skouras's sample end, 2013. The harness gives a mean excess of -0.001% a period there.
- **The thesis is refuted** on both of its tests: the mean excess over bills after costs and tax is below zero, and the turn-of-month nights earned no more than the others. Cutting the trades cut the costs, but it also cut out the nights that carried `IWM`'s premium in this sample. Two years of turn-of-month nights, about 128, are too few to tell whether the turn of the month adds anything to the night.

## What it had to do without

- **A long sample.** Yahoo keeps about two years of hourly bars, so there are only about 32 turns of the month, and none of the crisis windows.
- **Close-to-open.** The hold ends at 10:30, so it includes the first hour of trading, which is where the paper's day clientele trades against the open.
- **A holiday calendar.** The calendar operators count weekdays, so a month whose last weekday is a holiday shifts the window by one night.
- **Execution at the auctions.** The cost model charges half the quoted spread a fill. The closing and opening auctions have no such model here.

## Literature issues

None new. Lou, Polk and Skouras (2019) is in `docs/literature/overnight-intraday-tug-of-war.md`. McConnell and Xu (2008) is #1314 and Ogden (1990) is #1647, both open.
