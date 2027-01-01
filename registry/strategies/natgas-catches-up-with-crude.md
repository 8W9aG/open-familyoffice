# Natural gas futures catch up with crude oil

Draw `draw-0101132600`: a revise draw for a daily strategy in the futures market. It revises `natgas-follows-micro-gold`. This thesis was written before any test.

## The claim

When crude oil has gained much more than natural gas over the last three months, natural gas futures (`NG`) then rise, and when crude oil has gained much less, they then fall. A rule that holds `NG` on the side of that gap until it closes earns more than bills after costs.

## What failed before, and what this changes

`natgas-follows-micro-gold` held `NG` by the sign of micro gold's two-day return. It was rejected for three reasons, and each has one answer here:

- **The signal was a data fault.** The edge came from a break in the scale of Yahoo's `MGC=F`, and gold has no known link to gas. Crude oil takes gold's place, because a published study gives it a reason to lead gas.
- **Costs took everything.** The rule changed side on about 35% of days. This rule opens at one line and closes at another, so noise around one line doesn't trade.
- **The loss was the whole book.** It held `NG` at full size, at a volatility of about 60% a year. This rule scales the book to a volatility of 20% a year.

It stays a daily rule on `NG` alone that follows another commodity, so it is a new trial in the family of `natgas-follows-micro-gold`.

## The mechanism

Some users of energy can burn oil products or gas, and some gas is sold under contracts tied to oil. So a large gap between the two prices moves demand toward the cheaper one. Brown and Yücel find that crude oil and gas share a long-run balance, and that gas does the adjusting. Switching fuel and repricing contracts take weeks, so the adjustment could be slow enough to trade.

Who loses: gas traders who read a move in gas alone, and holders who sell gas after weather news has pushed it below its balance with oil.

Three things cut against the claim:

- US shale gas broke the old balance after about 2008. Ramberg and Parsons find that the tie shifts, and that it explains little of gas's short-run moves.
- US power plants rarely switch between oil and gas now.
- The rule reads prices that anyone can see.

## The sources

- **Main source:** Brown and Yücel (2008), "What Drives Natural Gas Prices?", *The Energy Journal* 29(2), April 2008, reviewed in `docs/literature/natural-gas-price-drivers.md`. That review read the abstract and summaries, not the full paper, and it gives no exact sample end. So the spec gives only the year of publication, 2008, which the harness reads as 31 December 2008.
- Ramberg and Parsons (2012), reviewed in `docs/literature/oil-natural-gas-weak-tie.md`: the evidence against a stable tie.

Neither source tests a trading rule. The rule's form and its numbers are this project's own.

## What the dependency graph says

Section 4 of `docs/tickers/NG.md` says that the latest build has no usable edge for `NG`. The same section of `docs/tickers/CL.md` says so for `CL`. So no edge supports the thesis, and the lack of one counts a little against it. The spec has no `edges`. I read the `NG` report, which covers the history to 2026-12-22, before I wrote this. It doesn't test oil against gas, but it does show that `NG` lost most of its value, so I knew that a short side would have gained on average.

## The exact rule

- **Ticker:** `NG`, Yahoo's continuous front month, back-adjusted by ratio at each roll.
- **Signal:** `yahoo-finance/CL=F`, the close of front-month crude oil, back-adjusted in the same way and never traded.
- **The gap:** the 63-bar return of crude's 5-bar median close, less the 63-bar return of `NG`. The median keeps the one negative close of crude, on 2020-04-20, out of the signal.
- **Position:** go long when the gap rises above 20%, and close when it is at or below 0. Go short when it falls below −20%, and close when it is at or above 0. A side also closes when the last gap past its line is 252 bars ago. Hold bills when no side is open.
- **Size:** the book scaled down to a volatility of 20% a year, measured on the last 63 bars, and never above the whole book. A held position stays while its target is within 25% of it.
- **Parameters:** a quarter, a week, 20%, 0, a year, 20% and 25%. I chose them before any run as round numbers, and no other value is run.
- **Benchmark:** bills (`cash`), because the rule is long or short.

**A known bias.** Both series are returns to a holder who rolls, not spot prices. Gas usually costs more to roll than oil, so the gap leans toward long, against gas's own losses. Spot prices would avoid this, but the registry has no spot gas series.

## The result expected, and what refutes it

I expect a rejection. The source's sample ends before shale gas, and nearly all of the test falls after it. The costs should be far lower than before.

The thesis is refuted if any of these holds:

- The net Sharpe ratio over bills isn't above 0 on the full sample.
- The mean excess over bills after 2008 isn't above 0.
- The rule fails the deflated Sharpe ratio, counted over its family.
