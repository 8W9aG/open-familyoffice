# Short the Australian and New Zealand dollars in Sydney trading hours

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
