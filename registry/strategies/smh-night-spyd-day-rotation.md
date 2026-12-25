# Semiconductors by night, high dividends by day

Draw `draw-1210191731`: an explore draw (`strategies`, `equities`, `hourly`). The draw suggested `SMH` and `SPYD`, which have hourly bars from Alpha Vantage and which no strategy holds on its own. This thesis is committed before any test.

## In brief

- **Claim:** Semiconductors earn overnight and high-dividend stocks earn by day, so holding SMH by night and SPYD by day beats holding both.
- **Rule:** Hold SMH from the 16:00 close to 10:30 New York time, and SPYD from 10:30 to 16:00, switching twice each trading day.
- **Result:** Sharpe −9.13 and −98.5% a year, against buy and hold's +0.81 and +22.2% a year, from 2015 to 2026, with a drawdown of 100% against 39%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py smh-night-spyd-day-rotation`, on Alpha Vantage's hourly bars of `SMH` and `SPYD`, from 2015-10-22 to 2026-12-09 (19,568 hourly periods, 11.1 years). All of the span is after the source's sample end of 2013.

**Verdict label: rejected.** The figures come from `backtests/smh-night-spyd-day-rotation.json`.

| Metric | Strategy, net | Buy and hold (the benchmark) | 1/N |
| --- | --- | --- | --- |
| Return a year | −97.3% | +22.9% | +18.0% |
| Sharpe ratio | −9.60 | +0.82 | +0.76 |
| Maximum drawdown | −100% | −38.7% | −40.3% |

- The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM does not reject zero alpha.
- The mean excess over the benchmark after costs and tax is −0.21% a period.
- The `after the source` check: every period is after 2013, and the mean excess there is −0.21% a period. So the edge did not hold after the source's date, net of costs.
- The trading-speed check: costs take 1,334% of the Sharpe ratio before costs. Turnover is 0.53 of the book a period, about four fills a day.

**The split before costs held.** I measured it from the same cached hourly closes, with a script outside the harness. It sums the log returns of each part from 2015-10-22, with no costs and no dividends:

| Part of the day | `SMH`, log return a year | `SPYD`, log return a year |
| --- | --- | --- |
| Night: 16:00 close to 10:30 | +21.5% | +1.7% |
| Day: 10:30 to 16:00 | +3.4% | +2.4% |

- The rule's two parts sum to about +23.9% a year before costs. Holding each ETF in its other part sums to about +5.0%. Half of each ETF's whole day sums to about +14.5%.
- `SMH` earns most of its return overnight, as the thesis expects.
- `SPYD`'s day part is larger than its night part only on closes. The closes leave out the dividend, which falls overnight on the ex-date. `SPYD` yields about 4% to 5% a year, so with the dividend its night part is likely the larger. That half of the thesis is not shown.

**The thesis is refuted after costs.** The gross gain over 1/N is about 9.4% a year in log terms. The rule makes about 1,000 fills a year, so the gain is under 1 bp a fill. The IBKR fee alone is USD 0.005 a share, which is about 1.2 bp of a `SPYD` share near USD 40. So the rule loses to 1/N at any plausible spread, and not only at the harness's spread.

## What the unit had to do without

- **A quoted spread for `SMH`.** `registry/tickers/SMH.yaml` has no `spread`, so the harness estimates it from the hourly bars' ranges (`spreads.py`). That estimate is mostly volatility on hourly bars (#1175, #1659). `SPYD`'s quoted 2 bp holds only from 2024. So the harness's cost of about 38 bp a fill is far above the true cost, and the net loss of 97% a year is mostly that estimate. #1871 tracks the same cause for `etf-rod-intraday-momentum`, which holds `SMH` and `SPYD`. The run was unattended, with no web access, so I could not read and register `SMH`'s quoted spread. The verdict does not depend on it: the gross gain is under the fee (above).
- **The official open.** Alpha Vantage's first bar ends at 10:30, so the night part includes the first hour of trading.
- **Dividends in the split.** The diagnostic split above uses closes, so `SPYD`'s dividends are not in it.

## Datasets that would make it better

Recorded under `wanted` in the YAML: `SMH`'s quoted spread from VanEck, and intraday quotes with the 09:30 opening auction for `SMH` and `SPYD`.

## Literature issues

None opened. The one source, Lou, Polk and Skouras (2019), is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −9.61 to −9.13, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
