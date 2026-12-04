## In brief

- **Claim:** Bitcoin's returns are higher on Mondays, so Up in Polymarket's daily Bitcoin up-or-down market that closes on a Monday is too cheap.
- **Rule:** At 00:00 UTC each Monday, buy Up in the market that closes that day, when its price is 35c to 65c, with 10% of the bankroll, as a taker, and hold it to resolution.
- **Result:** Sharpe +0.09 and -3.3% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 32.6%; rejected.

## The claim

Bitcoin's returns on Mondays are higher than on the other days of the week. Polymarket's daily Bitcoin up-or-down markets price each day's move near an even chance. So buying "Up" at 00:00 UTC each Monday, in the market that resolves at noon New York time that Monday, as a taker, and holding it to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Caporale and Plastun (2017) test the day-of-the-week effect in four crypto currencies. They find that "the only exception is BitCoin, for which returns on Mondays are significantly higher than those on the other days of the week", and that their trading simulation shows "exploitable profit opportunities". This run's own guess at a reason, which the source doesn't give in its abstract, is that the regulated, institutional flow comes back on Monday after a weekend of retail-only trade. If the effect continues, a market that prices each day's move as an even chance underprices "Up" on Monday. The takers and makers who sell "Up" on Monday lose to it.

The contrary evidence, known before this test:

- The paper's sample is Bitcoin's early years, when its market was small and mostly retail. This run didn't read the journal version's text, so whether its conclusion changed isn't checked here.
- A calendar effect that is published is often traded away after its publication. The data here start in March 2025, more than seven years after the paper, so the whole test is after the source.
- `polymarket-btc-weekly-momentum` and the other Polymarket Bitcoin units found no edge that pays a taker's fee in these markets.

## The sources

- Caporale, G. M. and Plastun, A. (2017), "The Day of the Week Effect in the Crypto Currency Market", CESifo Working Paper 6716 (also DIW Berlin Discussion Paper 1694), published 2017. It was later published in *Finance Research Letters*, vol. 31, 2019 (doi:10.1016/j.frl.2018.11.012). This run read only its abstract on RePEc (`https://ideas.repec.org/p/ces/ceswps/_6716.html`): the hosts of its full text refused the connection. So its sample end isn't given here, and the spec's `source` has only `published: 2017`.

## The exact rule

- **Markets:** each market of Polymarket's daily Bitcoin up-or-down series (`POLYMARKET-BTC-DAILY`, series `btc-up-or-down-daily`). Each market asks whether Bitcoin's price at noon New York time on its day is above its price at noon the day before. Its first outcome, which this repo reads as yes, is "Up".
- **When:** at 00:00 UTC on each Monday (`weekday: 0`, Python's count from Monday). On every other day, the rule buys nothing.
- **Which market:** each open market that closes on the same UTC day as the decision. So the bet holds the move from 00:00 UTC to noon New York time (16:00 or 17:00 UTC) on Monday, which is two thirds of Monday's UTC day.
- **Signal:** when the last traded Up price is from 35c to 65c (`low: 0.35`, `high: 0.65`), buy Up. Outside that band, the Sunday part of the move already decided much of the outcome, so the rule buys nothing.
- **Size:** each order spends 10% of the bankroll (`stake: 0.10`), because the rule makes at most one bet a week. The replay fills it as a taker, at the prices of later trades in which a taker bought Up, within a day, and pays Polymarket's taker fee (`polymarket-economics`). It holds the position to resolution.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: Up settles on more than half of the Mondays bought, a positive return on each dollar staked after fees, and a return a year above bills'.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. That would say that the Monday effect is gone since its publication, or that it is smaller than a taker's fee and spread.

## The test

`uv run python scripts/backtest.py polymarket-btc-monday-up` replayed the rule on the series' 630 markets from 16 March 2025 to 4 December 2026 (629 days), with the replay's taker fills and Polymarket's fee. All the data are after the source's publication in 2017.

## The result

**Rejected.** The bankroll lost 3.3% a year (5.6% in all), against bills' 4.0% a year (7.0% in all). Its Sharpe ratio is +0.09, its drawdown 32.6%, and its deflated Sharpe ratio 0.55, under the level of 0.95. StepM doesn't reject a zero alpha. The "after the source" check covers all 629 days: Sharpe +0.17, and a mean excess over bills of +0.011% a day.

- **Orders:** 49 of the 88 Mondays in the span had a market in the band at 00:00 UTC, and all 49 orders filled. The rule paid 443,201 for contracts on a bankroll of 100,000, with 2,017 of fees (2.07% of the starting capital).
- **The bets:** 27 of the 49 won (55%), but the mean position lost 2.3% of its cost. A quick check that filled each order at its first later Up trade, with no fee, found a gain of 6.6% a dollar. The replay fills an order of 10% of the bankroll through each later Up trade for up to a day. On a day when Up wins, its price rises through the day, so the later fills cost more. The edge that the first trade shows is too small for this size.
- **Is Monday different?** Up settled on 47 of the 89 Mondays (52.8%). On the other days it settled on 45.1% (Tuesday), 48.9% (Wednesday and Thursday), 48.3% (Friday), 55.6% (Saturday) and 58.4% (Sunday). A rate of 52.8% on 89 markets is less than one standard error (5.3 points) from 50%, and Monday is not the best day. These markets' Monday covers Sunday 16:00 or 17:00 UTC to the same time on Monday, not a calendar day. The source's day convention wasn't read.

**The thesis didn't hold.** The return on each dollar staked is below zero after fees, and the return a year is below bills'. That is the refutation that the thesis gave. Monday's Up rate in these 21 months doesn't differ from the other days' by more than chance.

## What it had to do without

- **A short sample.** 21 months, so 88 Mondays and 49 bets. A Monday effect of a few points of win rate needs many hundreds of Mondays to show.
- **No order book.** The replay fills at later trades only. A taker who bought at the ask at 00:00 UTC would pay one price, not the day's later trades. The size of 10% of the bankroll was set before the test, and a smaller one is a new trial.
- **The source's full text.** Its hosts refused the connection, so only its abstract was read. Its sample end, its day convention and its trading rule are not checked.

## Datasets that would make it better

Listed under `wanted` in the spec: Bitcoin's minute bars from Binance, the markets' resolution source, back to 2017, to test the Monday effect on the same noon-to-noon window over nine years before a bet is placed; and a historical order book of these markets, for fills at the quoted ask.

## Literature issues opened

- Caporale and Plastun (2017), the day-of-the-week effect in crypto currencies: #1969.
