# Bitcoin on Mondays

## In brief

- **Claim:** Bitcoin's returns are higher on Mondays than on the other days, so holding it only on Mondays beats holding it all week.
- **Rule:** It holds BTC-USD from Sunday's close to Monday's close each week, UTC, and three-month bills on the other six days.
- **Result:** Sharpe -3.20 and -53.9% a year, against BTC-USD's +1.01 and +55.9% a year, from 2015 to 2026, with a drawdown of 100.0% against 83.8%; rejected.

## The claim

Bitcoin's returns on Mondays are higher than on the other days of the week. So holding BTC-USD on Coinbase only through each Monday's UTC day, and three-month bills on the other six days, earns more a year than bills, with a higher Sharpe ratio than BTC-USD held all week.

## The mechanism

Caporale and Plastun (2017) test the day-of-the-week effect in four crypto currencies. They find that "the only exception is BitCoin, for which returns on Mondays are significantly higher than those on the other days of the week", and that their trading simulation shows "exploitable profit opportunities". The source doesn't give a reason in its abstract. This run's own guess is that regulated and institutional flow, which stops for the weekend, comes back on Monday, after a weekend of thin, retail-only trade. Who loses to it: the sellers who meet that Monday demand at the weekend's prices.

`polymarket-btc-monday-up` tested the same claim through Polymarket's daily up-or-down markets and rejected it, but on 21 months only, and after a taker's fee. This unit tests the claim on the coin itself, on about six years of Mondays.

The contrary evidence, known before this test:

- The paper's sample is Bitcoin's early years, when its market was small and mostly retail.
- A calendar effect that is published is often traded away after its publication. The test here starts in February 2020, after the paper, so the whole test is after the source.
- The rule enters and leaves the coin each week, about 104 trades a year, so it pays the spread on each.

## The sources

- Caporale, G. M. and Plastun, A. (2017), "The Day of the Week Effect in the Crypto Currency Market", CESifo Working Paper 6716 (also DIW Berlin Discussion Paper 1694), published 2017. It was later published in *Finance Research Letters*, vol. 31, 2019 (doi:10.1016/j.frl.2018.11.012). Only its abstract on RePEc (`https://ideas.repec.org/p/ces/ceswps/_6716.html`) was read, by `polymarket-btc-monday-up`'s run. This run's fetch of the journal page and of RePEc's journal record failed (Elsevier gave no page, RePEc a 404). So its sample end isn't given here, and the spec's `source` has only `published: 2017`.

## The exact rule

- **Ticker:** BTC-USD, daily bars from Coinbase Exchange, each a UTC day.
- **When:** the position covers each Monday's UTC bar, from Sunday's close at 00:00 UTC Monday to Monday's close at 00:00 UTC Tuesday. On the other six days it holds three-month Treasury bills.
- **The day:** the grammar has no weekday operator. The rule reads the `weekly` field of Deribit's daily BTC option expiries (`macro-calendar`, `market.deribit_expiry`), which is 1 on a Friday's expiry at 08:00 UTC and 0 on the other days. A calendar known in advance, so it can't look ahead. The calendar starts on 3 February 2020, so the test starts then.
- **Size:** all the book in BTC-USD on Mondays. No parameter is tuned.
- **Benchmark:** BTC-USD bought and held.

## The result expected, and what refutes it

Expected: a mean Monday return above the mean of the other days, a return a year above bills', and a Sharpe ratio above BTC-USD held.

Refuted: a return a year at or below bills' after costs, or a Sharpe ratio at or below BTC-USD held. That would say that the Monday effect is gone since its publication, or that it is smaller than the spread paid twice a week.

## The test

`uv run python scripts/backtest.py btc-monday` ran the rule on Coinbase's daily BTC-USD bars from 22 July 2015 to 3 December 2026 (4,153 days). Deribit's calendar starts on 3 February 2020, so the rule holds bills before then, and it holds BTC-USD on 357 Mondays after it. The run charges Coinbase Advanced's taker fee for the Intro tier, 0.9% a trade, and a spread estimated from the daily ranges (#1175). Together they took about 1.56% of the position at each entry and each exit, so about 3.1% a week.

A check of the held days in the record's series: every return of the strategy that isn't bills falls on a Monday's bar, or is the exit's cost on Tuesday's bar. So the rule holds the day that the thesis names.

## The result

**Rejected.** The book lost 53.8% a year, and nearly all of it in total (a drawdown of 100.0%), against BTC-USD's +58.5% a year and a drawdown of 83.8%. Its Sharpe ratio is -3.40, against BTC-USD's +0.99. The deflated Sharpe ratio is 0.000, and StepM doesn't reject a zero alpha. Costs take 608% of its Sharpe ratio before costs.

The Monday effect itself, on BTC-USD's own bars from 3 February 2020 to 3 December 2026, before any cost:

| Day (UTC) | Days | Mean return | Standard error |
| --- | --- | --- | --- |
| Monday | 357 | +0.40% | 0.20% |
| Tuesday | 357 | +0.01% | 0.15% |
| Wednesday | 357 | +0.45% | 0.18% |
| Thursday | 357 | -0.22% | 0.21% |
| Friday | 356 | +0.06% | 0.18% |
| Saturday | 356 | +0.07% | 0.10% |
| Sunday | 356 | +0.07% | 0.13% |

Monday's mean is 0.33 points above the other days' mean, a t-statistic of 1.57, so it is not significant at 5%. Wednesday's mean is higher than Monday's. So the thesis didn't hold: the Monday premium is small and not distinct from noise, and the costs of a round trip each week are about nine times as large as it.

**After the source.** The source was published in 2017, and the rule holds bills until February 2020, so every Monday it held is after the source. The `after the source` check gives a Sharpe ratio of -3.75 against BTC-USD's +0.56 after 2017.

## What it did without

- **A weekday operator.** The grammar has none, so the rule finds Sunday's bar from Deribit's Friday option expiry. That calendar starts in February 2020, so the test has about seven years of Mondays and not eleven. A `weekday` operator would add the Mondays from 2015 to 2020.
- **Quoted spreads.** The spread is estimated from daily ranges, which a coin's large daily moves inflate. The quoted spread of BTC-USD on Coinbase is far smaller. This is recorded under `wanted`. With no spread at all, the taker fee alone, 1.8% a week, is still more than five times the gross Monday premium.
- **A lower fee tier.** The run pays the Intro tier's fee. A larger account pays a lower fee, which this run doesn't test.

## Literature

- Caporale and Plastun (2017): #1969, already open. A comment there gives this result.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 156 of 4,165 days change by more than 0.02 points, and the largest change is 0.06 points. The Sharpe ratio goes from −3.223 to −3.203, the return a year goes from −54.2% to −53.9%, and the largest drawdown stays 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
