## The claim

Bitcoin's returns on Mondays are higher than on the other days of the week. Polymarket's daily Bitcoin up-or-down markets price each day's move near an even chance. So buying "Up" at 00:00 UTC each Monday, in the market that resolves at noon New York time that Monday, as a taker, and holding it to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Caporale and Plastun (2017) test the day-of-the-week effect in four crypto currencies. They find that "the only exception is BitCoin, for which returns on Mondays are significantly higher than those on the other days of the week", and that their trading simulation shows "exploitable profit opportunities". A proposed reason for a Monday effect in a market that trades all week is that the regulated, institutional flow comes back on Monday after a weekend of retail-only trade. If the effect continues, a market that prices each day's move as an even chance underprices "Up" on Monday. The takers and makers who sell "Up" on Monday lose to it.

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
