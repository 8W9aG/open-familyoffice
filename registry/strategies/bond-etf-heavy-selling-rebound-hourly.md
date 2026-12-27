# Credit and aggregate bond ETFs for a week after heavy selling, hourly

Draw `draw-1227002138`: an explore draw for an hourly strategy in the bonds market. `AGG` and `HYG` are two of its suggested tickers. I wrote this thesis before any test.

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
