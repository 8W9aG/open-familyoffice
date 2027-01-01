# Natural gas futures catch up with crude oil

Draw `draw-0101132600`: a revise draw for a daily strategy in the futures market. It revises `natgas-follows-micro-gold`. This thesis was written before any test.

## In brief

- **Claim:** Natural gas futures catch up with crude oil after one has gained much more than the other over a quarter.
- **Rule:** Hold NG long after crude leads by 20% over 63 days, short after it lags by 20%, until the gap closes, else bills.
- **Result:** Return −4.1% a year against bills' +1.9% from 2000 to 2026, Sharpe −0.23, with a drawdown of 75%; rejected.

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

## The result

`uv run python scripts/backtest.py natgas-catches-up-with-crude` ran from 2000-12-06 to 2026-12-30, 6,547 daily periods (`backtests/natgas-catches-up-with-crude.json`). The verdict is **rejected**. The figures are net of costs and before UK tax.

| | The rule | Bills (DTB3) |
| --- | ---: | ---: |
| Return a year | −4.1% | +1.9% |
| Volatility | 18.6% | 0.2% |
| Sharpe ratio over bills | −0.23 | n/a |
| Largest drawdown | −75.4% | 0.0% |

- **Checks failed:** the deflated Sharpe ratio (0.000 against 0.95, over two trials in the family), StepM on alpha, the excess over bills after costs and tax, and the drawdown cap of 50%. The look-ahead oracle and the position check passed.
- **Exposure:** the rule held `NG` on 70% of days, in 102 spells, at a mean gross exposure of 28%.
- **After the source:** in the 4,527 periods after 2008, the mean excess over bills is −0.004% a period. Before that it is −0.045%. So the result was worse in the years nearer to the source's own data.
- **The family:** the rerun of `natgas-follows-micro-gold` now counts two trials. Its verdict is still rejected, and no other figure changed.

**The thesis is refuted,** by all three of the tests set before the run.

**What the revision fixed, and what it didn't.** Turnover fell from 0.70 of the book a day to 0.014, and the volatility from about 61% to 19%. So the loss is no longer the whole book. But there is still almost no edge to pay the costs that remain. The harness's trading-speed check says that costs take 164% of the Sharpe ratio before costs.

**The two sides, before costs.** I worked this out outside the harness, from the same stored bars, with a fill one bar after each decision. The first row is the rule at its own size. The other rows are the mean return of `NG` itself on those days, so on short days a fall is a gain for the rule.

| | Full sample | To 2008 | After 2008 |
| --- | ---: | ---: | ---: |
| The rule, Sharpe ratio before costs | +0.11 | −0.25 | +0.28 |
| `NG` on long days, mean a day | −0.001% ± 0.065% | −0.036% ± 0.110% | +0.016% ± 0.081% |
| `NG` on short days, mean a day | −0.112% ± 0.098% | +0.050% ± 0.208% | −0.168% ± 0.110% |

- **No side is two standard errors from zero** in any of the three columns.
- **Gas did not catch up.** After crude led by 20%, gas then earned about nothing. That is the half of the claim that the source supports best.
- **The short side is not evidence for oil.** Always being short of `NG` at the same size gives a Sharpe ratio before costs of +0.10, as good as the rule's +0.11. So crude oil adds nothing that a plain short position doesn't have.
- **The costs don't decide the verdict.** Over 26 years, a Sharpe ratio of +0.11 is about half a standard error above zero. It would fail the deflated Sharpe ratio with no cost at all.

This agrees with Ramberg and Parsons, who find that oil explains little of gas's short-run moves.

**For the next revision:** two rules in this family have now followed another commodity into gas, and neither found an edge before costs. A third leader isn't worth a trial without a new reason.

## What it did without

- **Spot prices.** The gap compares returns with rolls in them, so the cost of rolling gas is part of the signal and pushes it toward long. The registry has a spot price for crude but none for gas.
- **A quoted spread for `NG`.** The costs rest on an estimate from daily ranges, which is probably far too high (#1659).
- **The full text of the source.** The review read its abstract and summaries, so the speed of the adjustment that it measures is unknown here. The window of a quarter is a guess.

The datasets that would help are under `wanted` in the spec.

## Literature issues opened

None. `docs/literature/` already reviews both papers.
