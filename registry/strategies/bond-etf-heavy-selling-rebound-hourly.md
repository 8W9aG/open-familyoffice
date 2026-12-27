# Credit and aggregate bond ETFs for a week after heavy selling, hourly

Draw `draw-1227002138`: an explore draw for an hourly strategy in the bonds market. `AGG` and `HYG` are two of its suggested tickers. I wrote this thesis before any test.

## In brief

- **Claim:** AGG and HYG recover part of an extreme fall on heavy volume over the next week.
- **Rule:** For five sessions after a fund's 7-bar fall past about three standard deviations on heavy volume, hold it at half of the book, else bills.
- **Result:** Sharpe +0.13 and +2.1% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 9%; rejected.

## The claim

When AGG or HYG falls by an extreme amount within a session's worth of hours, on heavy volume, part of the fall is the price of selling in a hurry. The fund recovers that part over the next week. So holding each fund only for the week after such a fall, and bills otherwise, earns more than bills after costs.

## Why this test

The hourly bond units so far trade an event, an hour of the day, the fund's volatility or a move in stocks. None buys a bond fund after heavy selling of the fund itself.

I knew these results before I wrote this thesis, and most make success unlikely:

- `bond-etf-weekly-reversal` buys the bond fund that fell most in the week. It reads no volume, and trades on ordinary falls. It is rejected.
- `xbi-high-volume-reversal` buys a stock fund after any falling day with volume above its mean. It is rejected.
- `commodity-etf-hourly-shock-reversal` trades against each hourly move past two standard deviations. It is rejected, and costs were a large part of the loss.

This unit differs in three ways. It acts only on extreme falls, so it trades seldom. It asks for heavy volume. And it holds funds whose own bonds trade over the counter, where a fast sale costs most. It revises none of those units, so it names no `family`.

**Hindsight.** I knew that both funds fell far below their net asset values in March 2020 and then recovered. That episode is one reason for the idea, so its gain is not independent evidence.

## The mechanism

- **Who sells.** Funds that meet redemptions, and holders who cut risk, sell the ETF because it is the fastest part of the bond market to sell. They pay for speed, and they are the ones who lose.
- **Who buys.** Market makers take the other side only below value. An authorized participant can redeem the fund's shares for its bonds, but must then sell bonds that trade over the counter. In stress that is slow and dear, so the gap can last for days.
- **Why volume.** In the model of Campbell, Grossman and Wang (1993), a fall from news needs little trade, but a fall from selling pressure comes with heavy volume, and it reverses.
- **Why it may fail.** Falls in credit also carry news, and they can continue for weeks, as in 2008. Then the rule buys too early.

## The sources

- **Campbell, Grossman and Wang (1993)**, "Trading Volume and Serial Correlation in Stock Returns", *Quarterly Journal of Economics* 108(4), pp. 905–939. As `xbi-high-volume-reversal` records it, its longest sample ends on 1988-12-30, and it was published in November 1993. I did not read the paper in this run. Issue #4118 asks for its review. It studies stocks, day to day, so bond funds over a week are my extension.
- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in stocks as the price of liquidity.

Both funds started after 1993, so every bar is after the main source's sample.

## What the dependency graph says

AGG and HYG have no research report in `docs/tickers/`. The rule reads only each fund's own price and volume. It uses no edge.

## The exact rule

- **Tickers:** AGG and HYG, on hourly bars from `alpha-vantage-intraday`, seven bars a session.
- **The fall:** the fund's total return over its last 7 bars, over the standard deviation of its last 140 one-bar total returns (20 sessions), is below −8. Seven independent bars have a standard deviation of √7 ≈ 2.65 bars, so −8 is about three standard deviations of a session. Total returns keep an ex-dividend date from counting as a fall.
- **The volume:** the fund's mean volume over the same 7 bars is above 1.5 times its mean over the 140 bars.
- **The hold:** a bar that meets both conditions is a shock. The rule holds the fund while any of the last 35 bars (five sessions) is a shock.
- **The book:** each held fund gets half of the book. The rest is in three-month Treasury bills.
- **Parameters:** `session: 7`, `window: 140`, `fall: -8`, `heavy: 1.5`, `hold: 35`, `cap: 0.5`. They are a session, a month, a week and round numbers. None is fitted, and no other value was tried.
- **Benchmark:** cash, because the rule is in bills for most of the time.

## The result expected, and what refutes it

Expected: few trades, a return a little above bills, and a Sharpe ratio between 0 and +0.3. Most of the gain should come from 2008 and 2020.

The thesis is refuted if the unit's net return is at or below that of bills. A `rejected` verdict with a return above bills means that the evidence is too weak to use.

## The result

The verdict is **rejected** (`backtests/bond-etf-heavy-selling-rebound-hourly.json`). The run covers 40,652 hourly bars, from 2003-11-03 to 2026-12-24. The returns are net of costs and before UK tax.

| Measure | Value |
| --- | --- |
| Return a year | +2.1% |
| Bills, a year | +1.8% |
| Sharpe ratio over bills | +0.13 |
| Volatility | 2.3% |
| Maximum drawdown | 8.7%, from 10 to 18 March 2020 |
| Time with a position | 7.4% of bars, in 72 spells |
| Costs, as a share of the Sharpe ratio before costs | 7% |
| Deflated Sharpe ratio | 0.74, against 0.95 |
| Exposure null p-value | 0.11 |

**The thesis's own test did not refute it, but the evidence does not support it.** The net return is above that of bills, by about 0.3 points a year. That is too small to tell from zero. After UK tax, the mean excess over bills is slightly below zero.

**The gain is old.** I took these figures from the recorded hourly series. I chose the spans after I saw the result.

| Span | Sharpe ratio over bills | Sum of the excess over bills |
| --- | ---: | ---: |
| November 2003 to 2012 | +0.51 | +12.4% |
| 2013 to 2019 | +0.01 | +0.1% |
| 2020 to 2026 | −0.37 | −6.1% |

**One spell made most of the net gain.** The whole run earned 6.3% of capital over bills. The spell from 10 October 2008 made 3.9 points of that. AGG fell from 94.90 to 90.00 in the first hour of that day, and was back at 93.27 one session later. Without October 2008, the Sharpe ratio is +0.05.

**The episode that gave me the idea lost the most.** The spell from 9 March 2020 lost 6.5% of capital. The rule bought both funds after the first heavy falls, and the worst selling came in the week after. The recovery that I had in mind came after the five sessions ended. So the expected gain in 2020 did not come, though the one in 2008 did.

**HYG did a little better than AGG.** I rebuilt the rule from the raw bars, outside the harness and before costs. This is the mean total return of each spell, with one standard error in brackets.

| Fund | Spells | Mean return of a spell | Spells that gained | Mean return of any 35 bars |
| --- | ---: | ---: | ---: | ---: |
| AGG | 19 | +0.04% (0.56) | 6 | +0.06% |
| HYG | 63 | +0.34% (0.22) | 42 | +0.10% |

Neither mean is two standard errors above what the fund earns in any week.

**After the source.** Every bar is after the source's sample, so there is no split to compare.

## What it had to do without

- **The gap to net asset value.** The rule infers selling pressure from volume. News also brings volume. The discount of each fund to its net asset value would measure the pressure itself. The spec's `wanted` entry asks for it.
- **HYG before 2007.** Until then the rule could hold only AGG, and it found no shock in it. So the first years are all bills.
- **More crises.** Two crises, 2008 and 2020, decide the result, and they disagree.

## If it is revised

A longer hold would have kept the funds through the recovery of 2020. I saw that in this result, so it is hindsight. A revision counts as a new trial in this unit's family. The discount data is the better reason to try again.

## The literature

No new issue was opened. #4118 already asks for the review of Campbell, Grossman and Wang (1993), and Lehmann (1990) has its page.
