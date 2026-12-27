# Five dollar pairs follow their morning move into the hour before the US close

## In brief

- **Claim:** A currency pair's move from the 17:00 New York close to 10:00 predicts its move from 15:00 to 16:00 New York time, in the same direction.
- **Rule:** Each weekday, hold USDCAD, USDCHF, GBPUSD, NZDUSD and USDJPY long or short from 15:00 to 16:00 New York time by the sign of that morning move, else bills.
- **Result:** Sharpe -1.04 and -100.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 100.0%; rejected.

## The claim

A currency pair's move over the FX day's first part, from the 17:00 New York close to 10:00 New York time, predicts its move in the last hour of the US equity session, 15:00 to 16:00 New York time, in the same direction. A rule that holds each of five dollar pairs long or short in that hour by the sign of its earlier move, and bills at other times, earns more than bills.

## The mechanism

Gao, Han, Li and Zhou (2018) find this pattern in SPY: the return from the previous close to 10:00 predicts the last half-hour. They give two causes. Traders who rebalance late, such as funds that trade near the close, carry the morning's information into the end of the day. Dealers who are short gamma hedge in the direction of the day's move, and they do most of it near the close. The pattern is stronger on volatile days, on days with macro news and on days of high volume (`docs/literature/market-intraday-momentum.md`).

In FX, the hour before the US equity close has both of these. Equity investors with foreign holdings hedge their currency exposure in the dollar, and US-listed funds and FX option dealers close their books in New York. The first part of the FX day holds the Asian and European sessions and the first US hour, which is the FX equivalent of the paper's overnight and first half-hour: the paper finds that its signal comes "largely" from the overnight part. Those who lose to the rule are the late traders who must trade in that hour whatever its price, and who pay a dealer to absorb it.

It is an `explore` draw on hourly `fx`. No hourly strategy in the repo tests intraday momentum on a currency. The earlier hourly FX units test the local-hours pattern (`eurusd-us-hours`, `aud-nzd-sydney-hours-short`), the fixes (`usd-european-fix-reversal`, `usdjpy-gotobi-tokyo-fix`) and FOMC days (`fomc-eurusd-dollar-short`). Each was rejected.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Its sample is SPY from 1 February 1993 to 31 December 2013, so its sample end is 2013-12-31 (as `docs/literature/market-intraday-momentum.md` gives it). It was published in 2018. Its own test is on US ETFs, not currencies, so this unit is an extension of the paper to a new market, not a replication.
- No page in `docs/literature/` reviews an FX test of intraday momentum. This run is unattended (#1528), so no web source was read.

## The exact rule

- Tickers: `USDCAD`, `USDCHF`, `GBPUSD`, `NZDUSD` and `USDJPY`, Yahoo Finance's hourly bars, the draw's five suggestions. Each pair is traded on its own sign, so the base currency doesn't matter.
- Horizon: hourly.
- Signal: `lag(return(price, day_bars), wait)`, with `day_bars: 17` and `wait: 4`. At the decision at 14:00 New York time, the rule reads the bars closed by 14:00. Its `price` is the 14:00 close, so the price 4 bars before is the 10:00 close, and the return over 17 bars before that runs from the 17:00 close of the previous day to 10:00. On a Monday, the window starts at Sunday's 17:00 open. A missing bar shifts the window by one hour.
- Gate: `clock(America/New_York) >= $start and clock(America/New_York) < $end`, with `start: 14` and `end: 15`. A rule acts at a bar's start and fills at that bar's close (`registry/README.md`, *When a rule acts*). So the rule enters at 15:00 and holds to 16:00 New York time.
- Sizing: equal shares, a fifth of the book in each pair, `side: sign`: long when the signal is above 0, short when it is below 0.
- Benchmark: cash (three-month bills), because the rule is long and short in turn.
- Costs: the tickers' quoted spreads, 1 to 3 bp each, and the pairs' carry (`fxcarry`).

The paper's choices were kept, not tuned: its signal ends one window after the open, and its trade is the last part of the US session. The hour from 16:00 to 17:00 New York time is the FX day's real end. It was not used, because FX volume is near its daily low in that hour, and the paper finds the pattern in high volume. This choice was made before the test.

## The result expected, and what refutes it

Expected: a small positive return before costs. Hourly FX moves in that hour are of the order of 5 bp, and an edge of the paper's size, a hit rate of about 54%, gives under 1 bp a day. The rule makes two fills a day at half of a 1 to 3 bp spread each, so costs take about 2 bp a day. So the net return is likely below bills, and two years of data can't tell a small edge from noise.

Refuted: a return before costs that is not positive, which says the morning's move didn't carry into the hour before the US close over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py fx-intraday-momentum-us-close`, on Yahoo's hourly bars of the five pairs from 2024-02-19 to 2026-12-09 (17,461 periods, 732 of them in the market). Idle cash earned the three-month bill rate, a held pair earned or paid its carry (#1081), and costs came from the IBKR FX fee and the tickers' quoted spreads of 1 to 3 bp (#1175).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000017 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −16.6% | +12.8% |
| A year | −6.3% | +4.4% |
| Volatility | 0.9% | 0.2% |
| Sharpe ratio | −11.76 | n/a |
| Max drawdown | −16.6% | 0.0% |

The book was in the market 4.2% of the periods, one hour each weekday. Costs came to 26.7% of capital, about 3.6 bp a trade day. That is more than the 2 bp that the thesis expected from the spreads alone. The record doesn't split the costs into fee and spread.

**The thesis is refuted, before costs too.** The sum of the net excess over bills is −30.2% of capital. With the costs added back, it is −3.5%, about −0.5 bp a trade day. That remainder also holds the bills given up in the held hours and the pairs' carry, which are each well under 1% over the sample. So the morning's move didn't carry into the hour before the US close in 2024–2026: the sign of the pattern is wrong or zero, not only too small to pay the costs. The harness's trading-speed check reports that costs take 265% of the Sharpe ratio before costs. That Sharpe ratio is of the raw return, which holds the bills on the idle 96% of the book's time, so it is positive although the trades lost before costs.

**After the source.** The source's sample ends on 2013-12-31, so all 17,461 periods are after it. The harness's out-of-sample report gives a Sharpe ratio of −6.91 after the date, and the mean excess over cash after the date isn't above 0. The edge didn't hold after the source. The paper tests US ETFs, not currencies, so this is a test of the paper's mechanism in a new market, not of its own result.

## What it had to do without

- **A long sample.** Yahoo keeps about 730 days of hourly FX bars, so the test covers 2024–2026 only: 732 trades, with no crisis in them. The paper finds the pattern strongest in the 2007–2009 crisis.
- **An FX source.** No page in `docs/literature/` tests intraday momentum on currencies. Elaut, Frömmel and Lampaert (2018) do, and #1832 asks for its review. That review should say whether the FX pattern has this rule's sign and window.
- **The paper's half-hour.** Hourly bars can't hold the last half-hour of the US session alone, so the rule holds the last whole hour. The signal also ends at 10:00, not at the paper's 10:00 after a 09:30 open, because FX has no open in New York.

## Literature

No new literature issue was opened. The thesis cites only Gao, Han, Li and Zhou (2018), which `docs/literature/market-intraday-momentum.md` reviews. The FX source that would bear on it, Elaut, Frömmel and Lampaert (2018), already has an open review issue, #1832, and this unit was added to it.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-05 to 2026-12-18, 147,528 hourly periods. Yahoo's history started on 2024-02-19.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -6.2% | -100.0% |
| Sharpe ratio, net | -10.50 | -0.91 |
| Maximum drawdown | -16.6% | -100.0% |
| Costs, of capital | 26.9% | 113.0% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-05 to 2026-12-18, 147,528 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.91 | -0.83 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 113.0% | 114.5% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.83 | -1.03 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 114.5% | 113.1% |
| Mean gross exposure | 1.3% | 2.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital. The verdict does not change.

## Rerun with a spread in every month (2026-12-27, #1358)

The quoted spreads of the currency pairs now hold from 2010-09-01, not from 2024 (`registry/README.md`, `spread`). A fill still pays its bar's own quote. Only a fill at an hour when a pair has no bar pays the month's spread, and before 2024 that was an estimate. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.00% | -100.00% |
| Sharpe ratio, net | -1.029 | -1.036 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 113.1% | 113.1% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
