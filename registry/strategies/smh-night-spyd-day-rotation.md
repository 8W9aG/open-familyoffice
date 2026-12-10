# Semiconductors by night, high dividends by day

Draw `draw-1210191731`: an explore draw (`strategies`, `equities`, `hourly`). The draw suggested `SMH` and `SPYD`, which have hourly bars from Alpha Vantage and which no strategy holds on its own. This thesis is committed before any test.

## The claim

Holding the VanEck Semiconductor ETF (`SMH`) from the 16:00 close to 10:30 New York time, and the SPDR Portfolio S&P 500 High Dividend ETF (`SPYD`) from 10:30 to 16:00, earns more than holding the two in equal shares at all times, after costs and tax.

## The mechanism

Lou, Polk and Skouras (2019) split each stock's return into its overnight part and its intraday part. The parts come from different clienteles, and different strategies earn in different parts:

- **Momentum earns overnight.** Momentum's CAPM alpha is 0.98% a month overnight (t = 3.84) and −0.02% intraday. Industry momentum earns 1.07% a month overnight (t = 6.47).
- **Value, size, beta and profitability earn intraday.** Value's intraday alpha is 0.48% a month (t = 2.21), against −0.10% overnight. The low-beta side of the beta sort earns intraday, so the high-beta side earns relatively more overnight.

The authors' reading is a tug of war: individuals and momentum-chasers trade at the open, so they push up high-beta, high-attention, trending stocks overnight. Institutions trade during the day and push the other way, towards value and low beta.

`SMH` is a high-beta, high-attention industry ETF with strong momentum over much of its life. `SPYD` holds the 80 highest-yield S&P 500 members, a value and low-beta tilt. So the rule holds each ETF in the part of the day where its kind of stock earns, and holds neither in the part where it loses. The one who loses is the clientele that trades each ETF in its weak half of the day: buyers of semiconductors at the open, and sellers of dull, high-yield stocks during the day.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in [`docs/literature/overnight-intraday-tug-of-war.md`](../../docs/literature/overnight-intraday-tug-of-war.md). Sample end: 2013 (US stocks, 1993 to 2013, as the review states it). Published: 2019. The span after 2013 is out of sample. `SPYD` started in October 2015, so the whole test is after the sample end.
- No other source. The run is unattended, so no web search was done.

## What the dependency graph says

Neither `SMH` nor `SPYD` is a member of the dependency graph (`registry/graphs/all.json`, build of 2026-12-08), and neither has a ticker report in `docs/tickers/`. The graph is built on daily data, and this rule is about the time of day. So the thesis uses no edge of the graph.

## The exact rule

- Tickers: `SMH` and `SPYD`, hourly bars from `alpha-vantage-intraday`. Horizon: `hourly`. No `family`: this is the first trial of its own family.
- Benchmark: the default, 1/N of `SMH` and `SPYD` bought and held. This is the fair comparison: the same two ETFs, with no timing.
- Parameters: `close_hour: 15.5` (the last bar's start, as in `equity-etf-overnight`), `one: 1`.
- `SMH` is held when `clock(America/New_York) >= $close_hour`. The order fills at the 16:00 close, and the position is held over the night and through the 09:30 to 10:30 bar.
- `SPYD` is held when `clock(America/New_York) < $close_hour`. The decision at the 09:30 bar fills at its 10:30 close, so `SPYD` is held from 10:30 to 16:00.
- Each `when` term picks out its ticker with `ratio(price, ticker(X))`, which is exactly 1 only on `X`'s own bars (as in `hyg-equity-lead-hourly`, #1411).
- Sizing: `weights: equal`, `side: long`. One ticker is held at a time, so it has the whole book.

The first hour of the day is held in `SMH` because Alpha Vantage's first bar ends at 10:30. The paper's overnight part ends at the first half-hour's average price, so the first hour here is closer to the paper's split than a pure close-to-open hold would be.

All parameters are fixed before any test and are not tuned.

## The result expected, and what refutes it

Expected: the rule switches twice a day, so it makes about four fills a day, about 1,000 a year. At a half-spread of about 1 bp on each fill, that is about 10% a year in costs. The gross gain from the split must beat that. The paper's split is about 1% a month at its largest, on decile spreads, not on ETFs that hold a whole industry or 80 stocks. So I expect the gross split to be positive, and the net result to lose to 1/N after costs.

Refuted if any of these holds:

- The mean return after costs and tax is not above 1/N of `SMH` and `SPYD` held at all times.
- Before costs, `SMH`'s overnight part does not earn more than its intraday part, or `SPYD`'s intraday part does not earn more than its overnight part.

The unit is not accepted unless the deflated Sharpe ratio is above 0.95 and StepM rejects zero alpha.
