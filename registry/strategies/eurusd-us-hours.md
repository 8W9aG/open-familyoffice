# Long the euro against the dollar in US trading hours

Draw `draw-1202024813`: an explore draw for an hourly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** A currency weakens in its own country's hours, so the dollar falls against the euro in US hours.
- **Rule:** Hold EURUSD long from 12:00 to 20:00 London time, else bills.
- **Result:** Sharpe -0.67 against EURUSD's -0.11 from 2003 to 2026, with a drawdown of 59% against 43%; rejected.

## The claim

A currency tends to weaken during its own country's trading hours. So the euro falls against the dollar in European hours, and the dollar falls against the euro in US hours. Hold EURUSD long in the US afternoon, from 12:00 to 20:00 London time, and hold bills the rest of the day. This earns more than holding EURUSD, after costs.

## The mechanism

Local investors and firms are net buyers of foreign currency in their own hours, when they trade abroad: European importers and investors buy dollars in the European morning, and US ones buy euros in the US afternoon. That order flow pushes the local currency down while its market is open, and the move isn't fully reversed overnight. The ones who lose to the rule are those who trade currency at the time of day their own market is open, without regard to the hour.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. <https://doi.org/10.1111/jmcb.12032>. Its working paper is SNB Working Paper 2011-04: <https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04>. Only its indexed summaries were read: currencies weaken in their local trading hours, across currencies and time zones, the order flow shows the same pattern, and for EUR/USD the pattern gives a simple profitable strategy.
- `docs/literature/intraday-periodicity.md` and `fx-liquidity.md`, on intraday patterns and FX costs.

## The exact rule

- Ticker: `EURUSD`, Yahoo Finance's `EURUSD=X`, hourly bars.
- Horizon: hourly.
- Signal: hold while `clock(Europe/London) >= $us_start and clock(Europe/London) < $us_end`, with `us_start: 12` and `us_end: 20`. The hours are this thesis's choice, the US session after New York opens until near its close, chosen before the test and not tuned.
- Sizing: the whole book long EURUSD in those hours, else bills.
- Benchmark: the default, EURUSD bought and held.

Yahoo keeps hourly FX bars for about two years, so the sample is short.

## The result expected, and what refutes it

Expected: a small positive mean return in the held hours before costs, and a Sharpe ratio above EURUSD's after costs.

Refuted if its mean excess over EURUSD after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a day, so costs of even half a basis point a trade may take the whole edge. That would refute it as a strategy here.

## The result

The test: `scripts/backtest.py eurusd-us-hours`, on Yahoo's hourly `EURUSD=X` bars from 2024-02-15 to 2026-12-02 (17,242 periods), with idle cash at the three-month bill rate, FX carry from FRED (#1081), and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over EURUSD is −0.000304 a period.

| Metric | Strategy, net | EURUSD bought and held |
| --- | --- | --- |
| Total | −99.4% | +8.4% |
| A year | −84.3% | +2.9% |
| Volatility | 9.9% | 6.6% |
| Sharpe ratio | −18.54 | +0.47 |
| Max drawdown | −99.4% | −8.0% |

Mean gross exposure was 26.7%, and turnover 6.7% an hour. Costs came to 103.2% of capital.

**The thesis did not hold, even before costs.** The harness reports that the rule's return before costs isn't positive, so the euro didn't rise in US hours over this sample, and the refutation applies whatever the costs.

**The costs are too high to read.** They come to about 7 basis points of capital a fill, over about 1,500 fills. EURUSD's interbank spread is well under 1 basis point. The harness estimates an FX pair's spread from its bars' ranges, which overstates it on hourly bars (#1175). So the size of the loss says more about the cost model than the rule. The sign before costs is what refutes the thesis.

## What it did without

- **A long sample.** Yahoo keeps about two years of hourly FX bars. The paper's sample is longer.
- **A quoted spread.** EURUSD has no quoted spread in the registry, so its spread is estimated (#1175).
- **The paper's hours.** The 12:00 to 20:00 window is this thesis's choice. Only summaries of the paper were read (#1176).

## Literature issues opened

- Issue #1176: Breedon & Ranaldo (2013), *Journal of Money, Credit and Banking*.
- Issue #1175, not literature: FX spreads from the range estimator.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The gate (12:00 to 20:00 London time) now holds each bar two hours later: from 14:00 to 22:00 London time.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio -18.46, net total -99.4%, before costs +3.8% (net total plus costs), DSR 0.00 |
| At the close (now) | `rejected`, net Sharpe ratio -21.66, net total -99.9%, before costs +2.8% (net total plus costs), DSR 0.00 |

Both runs used the same store and the same day's data, 2024-02-15 to 2026-12-02. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate (12:00 to 20:00 London time) now acts on the bars from 12:00 to 19:00, and holds from 13:00 to 21:00 London time. This write-up names 12:00 to 20:00, which needs the gate from 11:00 to 19:00. #1260 revises it as a new trial.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -21.66, net total -99.9%, before costs +2.8%, DSR 0.00 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -21.19, net total -99.8%, before costs +3.5%, DSR 0.00 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,540 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.9% | -100.0% |
| Sharpe ratio, net | -1.51 | -0.64 |
| Maximum drawdown | -11.2% | -100.0% |
| Costs, of capital | 20.5% | 119.9% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,540 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.64 | -0.97 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 119.9% | 127.5% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -2.8% |
| Sharpe ratio, net | -0.97 | -0.67 |
| Maximum drawdown | -100.0% | -59.5% |
| Costs, of capital | 127.5% | 174.7% |
| Mean gross exposure | 18.0% | 33.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule no longer loses all its capital. The verdict does not change.
