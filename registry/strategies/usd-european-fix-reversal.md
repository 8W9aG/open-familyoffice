# The dollar before the ECB fix and after the London fix

## In brief

- **Claim:** The US dollar rises from the European open to the ECB fix and falls from the London 4 p.m. fix to the New York close.
- **Rule:** Each hour, hold USDCHF and USDCAD long from 08:00 to 14:00 Frankfurt time and short from 16:00 to 22:00 London time, else bills.
- **Result:** Sharpe -0.86 and -100.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 100%; rejected.

## The claim

The US dollar rises against the Swiss franc and the Canadian dollar from the European open to the ECB fix, and falls from the London 4 p.m. fix to the end of the New York day. A rule that holds USDCHF and USDCAD long in the first window, short in the second window, and bills at other times, earns a positive return before costs over Yahoo's hourly sample.

## The mechanism

Krohn, Mueller and Whelan (2021) find a W-shaped intraday pattern in the dollar. Dealers buy dollars before the main benchmark fixes to hedge the fixing orders that customers place, such as index funds and corporates that trade at the fix rate. That buying pushes the dollar up before the fix. After the fix, dealers unload the inventory, and the dollar reverts. The paper's order-flow results support inventory risk as the cause: a pre-fix order imbalance is followed by a post-fix reversal of about 2.5 to 3.5 basis points. Those who lose to the rule are the customers who trade at the fix and pay for the dealers' inventory risk.

It is an `explore` draw on hourly `fx`. No hourly strategy holds USDCHF or USDCAD yet. The earlier hourly FX units (`eurusd-us-hours`, `aud-nzd-sydney-hours-short`) test Breedon and Ranaldo's local-hours pattern, not the fixes.

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48, October 2021. <https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/>. Its PDF was read for the rule and the dates. It states: "we construct intraday returns for the G9 currencies for the sample period from January 1999 until December 2019", so its sample end is 2019-12-31. It also appears in the *Journal of Finance* (2024), but that page returned 403, so its date isn't given here. The spec gives the sample end, and the harness splits the backtest there. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- Its windows, in New York time: pre-ECB fix "2:00 a.m. to 8:15 a.m.", and post-London fix "11:00 a.m. to 5:00 p.m.". It states that "As European markets open, the dollar portfolio again depreciates by 4.2% per annum until the ECB fix, just to reverse its course again and to appreciate by around 4.6% from the London fix until the end of the trading day in New York" (the dollar portfolio holds the foreign currencies, so its fall is the dollar's rise). The yen "is the sole exception" after the London fix, and trading the yen around the European fixes lost about 6% over 1999–2019. So the rule leaves the yen out.

## The exact rule

- Tickers: `USDCHF` and `USDCAD`, Yahoo Finance's hourly bars. Both have the dollar as the base currency, so a long position is long the dollar. They are the draw's first two suggestions. The franc is a European currency, where the pre-ECB move is strongest. The Canadian dollar's pre-ECB move is "more muted" in the paper, and it is kept as the paper's G9 portfolio holds it, not chosen on the result.
- Horizon: hourly.
- Gate: `(clock(Europe/Berlin) >= $pre_start and clock(Europe/Berlin) < $pre_end) or (clock(Europe/London) >= $post_start and clock(Europe/London) < $post_end)`, with `pre_start: 7`, `pre_end: 13`, `post_start: 15`, `post_end: 21`. A rule acts at a bar's start and fills at its close (`registry/README.md`, *When a rule acts*). So the first window holds from 08:00 to 14:00 Frankfurt time, the European open to just before the ECB fix at 14:15. The second holds from 16:00 to 22:00 London time, the London fix to the New York close at 17:00 ET. Hourly bars can't hold to 14:15, so the first window ends at 14:00. On the few weeks a year when US and European daylight saving differ, 22:00 London is 16:00 or 18:00 ET. The hours come from the paper and were not tuned.
- Score: `difference($mid, clock(Europe/Berlin))`, with `mid: 14`. It is above 0 on the first window's bars (07:00 to 12:00 Berlin) and below 0 on the second window's bars (16:00 to 21:00 Berlin). With `side: sign`, each pair is held long in the first window and short in the second.
- Sizing: equal shares, half the book in each pair in the windows, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short the dollar in turn.
- Costs: the tickers' quoted spreads, 2 bp each (tastyfx, #1175), and the pairs' carry (`fxcarry`).

Yahoo keeps hourly FX bars for about two to three years, so the sample is short.

## The result expected, and what refutes it

Expected: a positive return before costs, of the order of the paper's 2.5 bp a window, so about 5 bp a day for the dollar basket over both windows, smaller in 2024–2026 if the pattern has decayed. The rule makes four fills a day, at 2 bp of spread each, so costs take several basis points a day, and the net return is likely near zero or below.

Refuted: a return before costs that is not positive, which says the dollar didn't rise before the ECB fix and fall after the London fix over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py usd-european-fix-reversal`, on Yahoo's hourly `USDCHF=X` and `USDCAD=X` bars from 2024-02-16 to 2026-12-03 (17,335 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry (#1081), and costs came from the quoted spreads of 2 bp each (#1175).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000037 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −40.4% | +12.8% |
| A year | −16.9% | +4.4% |
| Volatility | 4.0% | 0.2% |
| Sharpe ratio | −5.72 | n/a |
| Max drawdown | −40.5% | 0.0% |

Mean gross exposure was 50.4%: the book is in the market 12 hours of each 24-hour weekday. Turnover was 16.8% an hour, which is four fills a day, and costs came to 64.4% of capital.

**The pattern held weakly before costs, but not as a trade.** The harness's trading-speed check reports that costs take 499% of the Sharpe ratio before costs, so the Sharpe ratio before costs is positive. An estimate from the record: the net log return is about −52% of capital, the costs add back about 64%, and the bills on the idle half of the book about 6%. That leaves roughly +7% over the 2.8 years from the pattern and the carry, about 1 bp a day. This is less than half the paper's 1999–2019 average of about 2.5 bp a window, or 5 bp a day over two windows. The costs took about 9 bp a day. The thesis said that a positive return before costs that the costs remove refutes the rule as a trade but not the pattern, and that is the result. But the move before costs is small, and with one short sample the harness can't tell it from noise.

**After the source.** The source's sample ends on 2019-12-31, so all 17,335 periods are after it. The harness's out-of-sample report gives a Sharpe ratio of −4.63 after the date, and the mean excess over cash after the date isn't above 0. The net edge didn't hold after the source.

## What it had to do without

- **A long sample.** Yahoo keeps about 730 days of hourly FX bars, so the test covers 2024–2026 only. It can't check the pattern in the paper's own sample, and it covers no crisis.
- **The exact fix times.** Hourly bars can't hold to the ECB fix at 14:15 Frankfurt time, so the first window ends at 14:00. The second window ends at 22:00 London time, which is 17:00 New York time only when both use or don't use daylight saving.
- **Execution at the fix.** A trade at the fix rate itself, through a bank's fixing service, would pay a fixing fee in place of the spread. No source here prices that.
- **The rest of the dollar basket.** The paper's dollar portfolio holds nine currencies. The rule holds two of them, the draw's suggestions that have the dollar as the base currency.

## Datasets wanted

Recorded under `wanted` in the YAML: Dukascopy's hourly FX bars from 2003, which would give a test of about twenty years that overlaps the paper's sample.

## Literature issues opened

Issue #1740 asks for a review of Krohn, Mueller and Whelan (2021).

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,541 hourly periods. Yahoo's history started on 2024-02-16.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -16.7% | -100.0% |
| Sharpe ratio, net | -5.87 | -0.72 |
| Maximum drawdown | -40.6% | -100.0% |
| Costs, of capital | 65.2% | 99.2% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,548 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.72 | -1.21 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 99.2% | 100.9% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -1.21 | -0.92 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 100.9% | 169.9% |
| Mean gross exposure | 8.0% | 16.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital. The verdict does not change.

## Rerun with a spread in every month (2026-12-27, #1358)

The quoted spreads of the currency pairs now hold from 2010-09-01, not from 2024 (`registry/README.md`, `spread`). A fill still pays its bar's own quote. Only a fill at an hour when a pair has no bar pays the month's spread, and before 2024 that was an estimate. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.00% | -100.00% |
| Sharpe ratio, net | -0.916 | -0.920 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 169.9% | 169.9% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
