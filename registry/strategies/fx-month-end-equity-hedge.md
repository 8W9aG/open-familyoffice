# The dollar at the month-end fix, from equity hedgers

Draw `draw-1204013933`: an explore draw for a daily strategy in the fx market. The draw suggested `GBPUSD`, `USDCHF`, `USDCAD`, `NZDUSD` and `USDJPY` on `yahoo-finance`. No unit in the registry tests a month-end effect in currencies. This thesis was written before any test.

## In brief

- **Claim:** When US equities beat foreign equities over a month, the dollar falls on the month's last weekday, as equity hedgers rebalance at the 4pm fix.
- **Rule:** On each month's last weekday, hold EURUSD, GBPUSD, AUDUSD and NZDUSD long when SPY beat EFA over 20 days, short when it lagged, else bills.
- **Result:** Sharpe -0.91 and +0.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 19%; rejected.

## The claim

When US equities beat foreign equities over a month, the US dollar falls against the euro, the pound, the Australian dollar and the New Zealand dollar on the month's last weekday. So hold EURUSD, GBPUSD, AUDUSD and NZDUSD long over the last weekday of each month when the S&P 500 beat foreign developed equities over the last 20 trading days, and short when it lagged them. Hold bills on all other days.

## The mechanism

Fund managers who hold foreign equities hedge some of their currency exposure, and most of them adjust the hedge once a month, at the London 4pm fix on the month's last trading day. Their benchmarks (such as MSCI's indices) are valued at that fix, so they ask their banks to fill at the fix.

- A UK fund that holds US equities and hedges half of them is short dollars forward. When its US equities rise 5% over the month, it must sell 5% more dollars at the month-end fix to stay half hedged.
- A US fund that hedges its European equities must sell more euros when those equities rise.

So the month's relative equity return gives the direction of the hedgers' net order at the fix. When US equities outperform, the net order sells dollars, and the dollar falls into the fix. The hedgers lose to the rule: they trade at a known time, in a known direction, and pay for the market impact. The liquidity providers that take the other side earn that premium, and this rule tries to take a small part of it.

There are two reasons to expect less here than the source finds:

- **The move reverses.** The source finds that 72% of the move in the hour before the fix is reversed by noon the next day. Yahoo's daily close is the price at 00:00 UTC, eight hours after the fix. So part of the reversal falls inside the day that this rule holds.
- **The move is small.** The source's coefficient is 14 basis points of currency move for a 10% equity outperformance. A typical month's gap between US and foreign equities is a few percent, so the expected move is a few basis points, against a spread of about 1 basis point each way.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. <https://doi.org/10.1016/j.finmar.2014.11.001>. This is the main source. Its November 2013 draft (presented at the ECB's Third FX Workshop) was read. It says "Equity market appreciation over the month predicts currency depreciation before the end-of-month fix". It regresses the currency return from 15:00 to 16:00 London time on the last day of the month on the equity return "from the first to the second last day of the month", each relative to the cross-section of ten countries. Its intraday data run from 28 April 2004 to 31 December 2012. Its panel coefficient is −0.0142: "a 10% equity appreciation leads to 14 basis points of currency depreciation". On end-of-month days, "72% of the price movement in the hour leading up to the fix has been reversed before noon of the next day". The journal published it in volume 22, 2015.
- Evans, M. D. D. (2014). Forex trading and the WMR fix. Second draft, November 2014. <https://pages.stern.nyu.edu/~jh4/SternMicroMtg/Old/SternMicroMtg2015/Papers/4ExEvans.pdf>. This draft was read. It finds that rates move about ±15 basis points between 15:45 and 16:00 on month-end days, and that these moves reverse after the fix, in 21 currency pairs from 2004 to 2013. It cites Melvin and Prins for the hedging channel.

## The exact rule

- Tickers: `EURUSD`, `GBPUSD`, `AUDUSD` and `NZDUSD`, Yahoo Finance daily closes. Each is quoted in dollars, so a weaker dollar is a rise in each. The three pairs quoted the other way (`USDJPY`, `USDCHF`, `USDCAD`) need the opposite side, and the rule's one score can't give them that. So they are left out.
- The signal: `return(SPY, 20) − return(EFA, 20)`, the S&P 500 fund's return over its last 20 closes less the MSCI EAFE fund's return over its last 20 closes, both from Yahoo Finance. 20 trading days is about a month. Above 0, the rule expects a weaker dollar and holds the four pairs long. Below 0, it holds them short.
- The window: `month_end(weekdays) == 3` (as `ge` and `le` on 3). Under the harness's daily timing (`registry/README.md`, *When a rule acts*), the rule then reads the bars closed by the start of the second last weekday, fills at that day's close (00:00 UTC on the last weekday), and holds the return of the last weekday, to 00:00 UTC on the next day. So it holds the fix of the last weekday. The equity returns end at the close of the third last weekday, one day before the source's.
- Sizing: `side: sign`, equal weights, a quarter of the book in each pair. Bills (DTB3) on all other days.
- Parameters: `window: 20`, `days: 3`, `zero: 0`. One trial.
- Benchmark: `cash`, since the rule holds a pair on about one day in 21, long or short.

The proxies differ from the source's data. The source uses each country's total-market index in its own currency, and demeans across ten countries. This rule uses one signal for the dollar: the S&P 500 fund against EAFE, a fund of Europe's, Japan's and Australasia's equities, priced in dollars. EAFE's dollar return includes the currencies' own move over the month.

## The result expected, and what refutes it

- **Expected:** a small positive mean return on the days held, and a Sharpe ratio a little above bills', since the move is a few basis points and the rule is in the market on about 5% of days. It most probably doesn't clear the deflated Sharpe ratio, because the source's effect is small and partly reverses before the daily close.
- **Refuted:** a mean return on the days held at or below 0 after costs, so a Sharpe ratio at or below bills', or a mean excess after the source's sample end (2012-12-31) that isn't above 0 (the harness's `after the source` check).

## The test

`uv run python scripts/backtest.py fx-month-end-equity-hedge`, on Yahoo Finance daily closes for the four pairs and for SPY and EFA, from 2003-12-03 to 2026-12-03 (5,986 bars). Idle cash earns FRED's three-month bill rate (`DTB3`). A held pair earns or pays its carry. Fills pay half a spread: the quoted 1 basis point from 2024-01-01, and before that an estimate from each bar's range. The benchmark is cash. One trial.

`EFA` is a new ticker, read only for the signal. Its history (6,355 daily bars from 2001-08-27) was uploaded to the Volume at `observations/yahoo-finance/EFA.jsonl` on 2026-12-04 at 01:44 UTC.

## The result

**Rejected.** The record is `backtests/fx-month-end-equity-hedge.json`.

| | Strategy, net | Bills |
|---|---|---|
| Return a year | -3.2% | +1.8% |
| Sharpe ratio | -2.40 | |
| Max drawdown | -59.0% | |

- The rule was in the market on 4.6% of bars, about one day a month, as planned. Its deflated Sharpe ratio is 0.000 over 1 trial, against the level 0.95. StepM doesn't reject a zero alpha. Its mean excess over bills is -0.019% a bar.
- **After the source.** Its Sharpe ratio is -1.29 to the source's sample end (2012-12-31) and -1.80 after it. The mean excess is negative on both sides, so the `after the source` check fails too.
- **The thesis didn't hold, before costs as well.** The harness's `trading speed` check says its return before costs isn't positive. A separate check on the same closes, outside the harness, finds the same. On the 274 month ends from 2004 to November 2026, the mean signed return of the four pairs on the last weekday is -1.1 basis points (t = -0.38). It is -9.6 basis points (t = -1.73) to the end of 2012, and +4.3 basis points (t = 1.29) after it. The slope of the pairs' last-day return on the signal is -0.017. The thesis expects a positive slope: an outperformance of US equities should lift the pairs.
- **Costs made a loss of no edge much larger.** Each month end paid about 11 basis points to enter and 11 to leave before 2024, the range estimate of the spread. The quoted spread is about 1 basis point. This is most of the -3.2% a year. Issue #1358 asks for quoted spreads for every pair before 2024. With them, the rule would lose about 1 basis point a month, not 22, and still be rejected.

## What the unit had to do without

- **The fix hour.** The source measures the move from 15:00 to 16:00 London time. This rule holds the whole day to 00:00 UTC, and the source finds that 72% of the move reverses by noon the next day, so much of it reverses within the day held. An hourly rule could hold only the hour before the fix, but the draw was daily.
- **Each country's own equity index.** The source compares each country's total-market index, in its own currency, with the cross-section of ten. This rule has one dollar signal, SPY against EFA, and EFA's return in dollars includes the currencies' own move over the month. So it can't trade a pair on its own country's equities, nor the three pairs quoted in other currencies.
- **The source's last day.** The source's equity return runs to the close of the second last day. This rule's runs to the close of the third last weekday, one day earlier, from the harness's timing.

## Wanted

The spec's `wanted` lists two datasets: hourly FX bars through the 4pm fix over the source's sample, and country total-market indices in local currency.

## Literature

- Issue #1857: Melvin and Prins (2015).
- Issue #1858: Evans (2014).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.13% | +0.02% |
| Sharpe ratio, net | -0.849 | -0.901 |
| Maximum drawdown | -17.5% | -19.3% |
| Costs, of capital | 24.5% | 26.5% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.

## Rerun with the right days (2026-12-29, #4811)

Yahoo's daily currency bars have no Friday since August 2010. The bar dated Sunday holds Friday's session (#933), but `month_end(weekdays)` counted it as no weekday of its own. So from October 2010, this rule missed its day in the months that end on a Tuesday, and held a day too early as well as the right one in those that end on a Wednesday. Now the bar counts as its Friday. From October 2010 to November 2026, the rule holds the month's last weekday once in 192 of 194 months, against 164 before. The other two are December 2024 and December 2025. Yahoo has no bar for 31 December there, so the bar held is the one dated 1 January. Its spec didn't change, and both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Bars held | 272 | 276 |
| Return a year, net | +0.02% | +0.04% |
| Sharpe ratio, net | -0.901 | -0.912 |
| Maximum drawdown | -19.3% | -19.3% |
| Costs, of capital | 26.5% | 27.5% |
| Mean a bar held, over bills, net | -15.0 bp | -14.6 bp |
| Deflated Sharpe ratio, over 3 trials | 0.000 | 0.000 |

The verdict does not change. The bars that the rule missed were not where its loss came from: costs are still almost all of it.
