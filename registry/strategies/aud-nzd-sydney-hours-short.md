# Short the Australian and New Zealand dollars in Sydney trading hours

## In brief

- **Claim:** The Australian and New Zealand dollars fall against the US dollar in Sydney trading hours.
- **Rule:** Each hour, hold AUDUSD and NZDUSD short from 09:00 to 17:00 Sydney time in equal shares, else bills.
- **Result:** Sharpe -0.76 and -100.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 100%; rejected.

## The claim

The Australian and New Zealand dollars fall against the US dollar in Sydney trading hours, 09:00 to 17:00 Australia/Sydney time. A rule that holds AUDUSD and NZDUSD short in those hours, and bills at other times, earns a positive return after costs.

## The mechanism

Breedon and Ranaldo (2013) find that a currency tends to weaken in its own trading hours. In local hours, local importers, fund managers and other customers buy foreign currency, so the order flow sells the local currency. Dealers who take the other side of that flow ask for a small price concession. The price then recovers when the trading day moves to other time zones. The people who lose to the rule are the local customers who buy US dollars in their own hours and pay the concession.

`eurusd-us-hours` and its revision tested the US-hours side of this claim on EURUSD: the US dollar weakens in US hours. This unit tests the other side, the foreign currency's own hours, on the two currencies whose local session is furthest from London and New York. This puts the gap between the hours that each currency trades in as large as possible. It is an `explore` draw on hourly `fx`, and no strategy holds AUDUSD or NZDUSD by the hour yet.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965, August 2013. <https://doi.org/10.1111/jmcb.12032>. Working papers: SNB Working Paper 2011-04, and Queen Mary University of London Working Paper 694 (2012). Only the RePEc abstract was read, through `web-fetch`. Wiley returned 403. The abstract states "a significant tendency for currencies to depreciate during local trading hours. We confirm this pattern across a range of currencies and time zones." It names no currency and no session, and it doesn't state its sample end. So the spec gives only the publication year, 2013, and the harness splits the backtest there. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- `eurusd-us-hours.md` and `eurusd-us-hours-timed.md`, the earlier tests of the same paper on EURUSD.

## The exact rule

- Tickers: `AUDUSD` and `NZDUSD`, Yahoo Finance's `AUDUSD=X` and `NZDUSD=X`, hourly bars.
- Horizon: hourly.
- Gate: `clock(Australia/Sydney) >= $open and clock(Australia/Sydney) < $close`, with `open: 8` and `close: 16`. A rule acts at a bar's start and fills at its close, so acting on the bars from 08:00 to 15:00 holds the position from 09:00 to 17:00 Sydney time (`registry/README.md`, *When a rule acts*). These are Sydney's business hours. They were chosen before the test and not tuned. Wellington is two hours ahead of Sydney, so for NZD the hours are 11:00 to 19:00 local time, which covers most of its day.
- Score: `difference($zero, price)`, which is below 0 for each pair, so with `side: sign` each pair is held short.
- Sizing: equal shares, half the book short each pair in those hours, else bills.
- Benchmark: cash (three-month bills), because the rule holds no long position.
- Costs: the tickers' quoted spreads, 2 bp for AUDUSD and 3 bp for NZDUSD (tastyfx, #1175). Carry: a short pair pays the base rate less the quote rate (`fxcarry`). AUD and NZD rates have been below or near US rates in 2024–2026, so the carry is small.

Yahoo keeps hourly FX bars for about two to three years, so the sample is short.

## The result expected, and what refutes it

Expected: a positive return before costs, from about 1 to 2 basis points a day for each pair, and a positive net return if the move pays for two fills a day. Over about 700 trading days at 2 to 3 bp a fill, the costs come to about 30% of capital, so the rule needs a mean move of more than about 2.5 bp a day to make money.

Refuted: a return before costs that is not positive, which says the pairs didn't fall in Sydney hours over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py aud-nzd-sydney-hours-short`, on Yahoo's hourly `AUDUSD=X` and `NZDUSD=X` bars from 2024-02-16 to 2026-12-03 (17,311 periods). Idle cash earned the three-month bill rate, a short pair paid its carry (#1081), and costs came from the quoted spreads of 2 bp and 3 bp (#1175).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.001 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000021 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −22.1% | +12.8% |
| A year | −8.6% | +4.4% |
| Volatility | 4.8% | 0.2% |
| Sharpe ratio | −2.75 | n/a |
| Max drawdown | −22.6% | 0.0% |

Mean gross exposure was 32.8%: the book is in the market 8 hours of each 24-hour weekday. Turnover was 8.5% an hour, and costs came to 42.2% of capital.

**The pattern held before costs, but not as a trade.** The return before costs, which is the net total plus the costs, is about +20% of capital over the 2.8 years. So AUD and NZD did fall against the dollar in Sydney hours over this sample, as Breedon and Ranaldo's local-hours depreciation predicts. The harness's trading-speed check reports that costs take 241% of the Sharpe ratio before costs. The thesis said that a positive return before costs that the costs remove refutes the rule as a trade but not the pattern, and that is the result here. Over about 720 sessions, the pattern earned about 2.8 bp of capital a session, and the costs took about 5.9 bp a session: an entry and an exit at 2 to 3 bp each, plus the carry that a short pays. The thesis's break-even of about 2.5 bp a session was too low, because the costs came to 42% of capital, not the 30% that it estimated.

**After the source.** The spec gives only the publication year, 2013, so all 17,311 periods are after the source. The harness's out-of-sample report gives a Sharpe ratio of −1.84 after the date, and the mean excess over cash after the date is not above 0. The net edge didn't hold after the source. The pattern before costs did.

**Compared with `eurusd-us-hours`.** That unit's return before costs on the US-hours side of EURUSD was small, about +3%, with a Sharpe ratio of −21 after the old cost estimate. The Sydney side of AUD and NZD gives a larger pattern before costs, so the own-hours side of the paper's claim looks stronger in these data than the US-hours side.

## What it did without

- **A long sample.** Yahoo keeps hourly FX bars from 2024 only, so the test has about 720 Sydney sessions and no crisis. A 1 bp a session pattern needs more data than this to pass the deflated Sharpe ratio. Dukascopy's free tick data would give hourly bars from 2003 (`wanted`).
- **The paper's own text.** Only the abstract was read. It doesn't name AUD, NZD or the Sydney session, and doesn't state its sample end. The hours are this thesis's choice.
- **One session for two currencies.** Wellington is two hours ahead of Sydney, so NZD is held from 11:00 to 19:00 Wellington time, not over its own business day.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

A revision that trades less often could pay for its costs. For example, it could hold the pairs short only on the sessions after a large move in the US session. That would be a new trial in this family.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/intraday-periodicity.md` and `fx-liquidity.md` cover the intraday patterns and FX costs.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-08-03 to 2026-12-18, 145,979 hourly periods. Yahoo's history started on 2024-02-16.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -8.2% | -100.0% |
| Sharpe ratio, net | -2.67 | -0.65 |
| Maximum drawdown | -22.4% | -100.0% |
| Costs, of capital | 42.9% | 100.3% |
| Deflated Sharpe ratio | 0.00 | 0.01 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-08-03 to 2026-12-18, 145,979 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.65 | -1.02 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 100.3% | 100.3% |
| Deflated Sharpe ratio | 0.01 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -1.02 | -0.76 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 100.3% | 95.2% |
| Mean gross exposure | 4.8% | 9.5% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital. The verdict does not change.
