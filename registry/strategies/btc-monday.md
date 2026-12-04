# Bitcoin on Mondays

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
