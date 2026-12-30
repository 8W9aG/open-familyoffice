# REITs for a week after a day of heavy falls, hourly

Draw `draw-1227232028`: a revise draw for an hourly strategy in the real estate market. It revises `etf-rod-intraday-momentum`, and it is trial 3 in that family. This thesis was written before any test.

## In brief

- **Claim:** Part of a large fall in REITs by the close is price pressure, and it comes back over the next week.
- **Rule:** When VNQ is down more than 2% on the day at 15:30 New York time, hold it from the close for five sessions, else bills.
- **Result:** Sharpe +0.16 against VNQ's +0.31 from 2004 to 2026, with a drawdown of 63% against 75%; rejected.

## What failed in `etf-rod-intraday-momentum`

`etf-rod-intraday-momentum` held `VNQ`, `SMH` and `SPYD` from 15:30 to 16:00 each day, long or short by the sign of the day's return so far. `etf-rod-intraday-momentum-timed` moved its window by one bar. Both are `rejected`. Three things failed:

- **They traded every day, however small the signal.** Each paid a full round trip for half an hour of exposure. Costs took far more than any gain.
- **The signal had almost no size.** In the first write-up, `VNQ` followed its day by 0.73 bp in the last half-hour, before costs. No realistic cost leaves a profit from that.
- **The rule could not read the whole day.** The return to 15:30 is not known when an order that fills at 15:30 is placed.

A better entry can't mend a move of 0.73 bp. So this revision keeps the signal, the day's return to 15:30, and changes what it trades. It trades only after a large fall, and it trades the days after the close, not the last half-hour.

## The claim

When `VNQ` has lost more than 2% from the previous close to 15:30, part of the fall by the close is price pressure from traders who must sell that day. That part comes back over the next week. So holding `VNQ` for the five sessions after such a close, and bills at other times, has a higher Sharpe ratio after costs than `VNQ` held always.

## The mechanism

- **Who sells.** The hedging that the family rests on is in proportion to the day's move. Daily-reset leveraged funds, such as `DRN` and `DRV` on real estate, must sell into the close after a fall. So must dealers who are short options. They trade for their hedge, not for value, and they pay for it.
- **Who buys.** Someone must hold what they sell overnight. That buyer asks for a lower price, and earns it back as the pressure passes. This rule is that buyer.
- **Why large falls only.** Forced selling grows with the move, and the cost of a trade doesn't grow as fast. A 2% fall is an arbitrary round number, larger than an ordinary day.
- **Why long only.** A short after a large rise would pay the premium of REITs and a borrow fee. The tax rules here don't cover shorts either.
- **Why it may fail.** A large fall can also be news about rates, credit or rents, and it can continue for weeks, as in 2008. Then the rule buys too early, and often.

## The sources

- **Main source:** Baltussen, Da, Lammers and Martens (2021), "Hedging demand and market intraday momentum", *Journal of Financial Economics* 142(1), 377–403, the family's source. Issue #1070 asks for its review. As I recall its abstract, the effect in the last half-hour reverts over the next days. This run was unattended and read no paper, so that sentence is from memory and needs the review to confirm it. The paper studies futures. It doesn't test this rule. The spec gives `published: 2021`, as the family does. I know no sample end, so I give none.
- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in single stocks as the price of liquidity.

**What was known before the test.** I knew these facts, so the idea carries hindsight:

- In the first write-up, `SMH` reversed in the last half-hour and `VNQ` did not.
- REITs fell far in 2008 and in March 2020, and recovered each time.
- `bond-etf-heavy-selling-rebound-hourly` buys bond funds for 35 bars after an extreme fall on heavy volume. It is `rejected`, with a small gain over bills. This rule has the same holding time. It differs in its asset, its fixed line, and its entry at the close only.

## What the dependency graph says

`VNQ` has no report in `docs/tickers/`. `registry/graphs/suggested-edges.json` holds no edge on it. The rule reads only `VNQ`'s own price, and uses no edge.

**Note (2026-12-28, after the test).** A report on `VNQ` (`docs/tickers/VNQ.md`) was merged while this test ran. It also finds no usable edge for `VNQ`. It gives a daily autocorrelation of −0.157 at a lag of one day, so `VNQ` often reverses from one day to the next. I did not know that figure when I wrote this thesis, and the rule did not change.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of its registered source, Alpha Vantage.
- **Signal:** the total return over 6 bars (`rod_bars: 6`), read at the 15:30 bar. The newest closed bar then ends at 15:30, and six bars before it is the previous 16:00 close. A dividend is added back, so an ex-date is not a fall. On a day after an early close, or with a missing bar, the window moves by the missing bars.
- **Entry:** when that return is below `fall: -0.02`, the order fills at that day's 16:00 close.
- **Hold:** 35 bars (`hold: 35`), five sessions, to the 16:00 close. A new signal in that time starts the count again.
- **Otherwise:** three-month Treasury bills.
- **Size:** the whole book.
- **Benchmark:** `VNQ` bought and held. The rule is long only, so against bills it could pass on the premium of REITs alone.
- No other value of the line, the holding time or the hour was tried.

## The result expected, and what refutes it

Expected: `VNQ` held on 10% to 25% of the hours, in clusters in 2008 to 2009, 2020 and 2022. A return in those hours above the mean return of `VNQ`, and costs below a third of the Sharpe ratio before costs.

Refuted if the Sharpe ratio after costs is at or below that of `VNQ`, or if the mean return in the held hours is no higher than that of random hours with the same exposure (the harness's exposure null). A gain that disappears without 2008 to 2009 and 2020 is weak evidence, so the write-up reports the result without them.

## The result

The test: `scripts/backtest.py vnq-late-selloff-rebound-hourly --family`, on 38,982 hourly bars of `VNQ` from 2004-10-11 to 2026-12-24. Idle cash earned FRED's three-month bill rate. The first try of this command stopped on a segmentation fault before it had counted the family's trials. The full rerun ended without an error, and every figure here comes from it. The rule and its parameters did not change between the two.

**Verdict label: rejected.** Four checks failed:

- The deflated Sharpe ratio is 0.000 against the level 0.95, over 3 trials. The first try, which counted this trial alone, gave 0.677, so the rule fails with or without its family.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over the bills is 0.106 below that of `VNQ` (one-sided p = 0.96).
- The largest drawdown is 63.0%, over the cap of 50%.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +51.8% | +327.9% |
| A year | +1.9% | +6.8% |
| Volatility | 19.2% | 24.5% |
| Sharpe ratio | +0.10 | +0.31 |
| Max drawdown | −63.0% | −74.8% |

- **Time in REITs:** 21.0% of the hours, inside the 10% to 25% expected, in 152 spells.
- **Costs:** they summed to 54% of capital over the run, and took 34% of the Sharpe ratio before costs. That is just over Carver's limit of a third. `etf-rod-intraday-momentum` lost 99.1% a year on the same run. So trading seldom removed most of the cost, which was the first failure.
- **Chance:** random holdings with the same exposure did as well or better 43% of the time (p = 0.43).
- **Factors:** the alpha against the five factors and momentum is −4.1% a year, with a standard error of 3.3%.

## What the held hours earned

I computed this section from the record's series after the test. The returns are those of `VNQ`, in basis points an hour, before the rule's costs.

| Period | Held hours | Other hours |
| --- | ---: | ---: |
| All | 1.10 | 0.40 |
| To 2021 | 1.59 | 0.42 |
| From 2022 | −0.91 | 0.32 |
| Without 2008, 2009 and 2020 | 1.25 | 0.48 |

`VNQ` did earn more in the hours after a large fall, and the crises are not the reason. But the gap could be chance. I moved the pattern of held hours to 4,000 random start points, and 15% of them gave a gap as large. From 2022 the gap has the opposite sign.

The next table gives Sharpe ratios over the bills, so they differ a little from the record's.

| Years | Strategy | VNQ |
| --- | ---: | ---: |
| All | 0.10 | 0.32 |
| Without 2008 and 2009 | 0.12 | 0.43 |
| Without 2020 | 0.12 | 0.34 |
| Without 2008, 2009 and 2020 | 0.18 | 0.48 |

New falls restart the count, so a slow crash becomes one long spell. The rule held `VNQ` from 2008-09-05 to 2008-10-31 and lost 31%. It lost 25% from 2020-02-26 to 2020-03-30, and 12% from 2022-09-14 to 2022-10-26. It gained 31% from 2009-03-17 to 2009-05-22.

## Did the thesis hold?

**No.** Both refutations that the thesis stated came true. The Sharpe ratio after costs is below that of `VNQ`, and the held hours are no better than random hours with the same exposure.

The rule is a bet on REITs at their most volatile. It took most of the volatility of `VNQ` in a fifth of the hours, and the extra return was too small to pay for it. The test can't separate price pressure from a normal reward for that risk.

**After the source.** From 2022, the Sharpe ratio is −0.08 against +0.09 for `VNQ`. So the span after the paper's publication gives no support either.

**For the family.** Three trials now cover the day's return to 15:30, traded with the move for half an hour and against it for a week. None passes. A fourth trial needs a direct measure of the forced selling, such as the assets of the leveraged funds, and not another line or holding time.

## What it did without

- **The spread of VNQ.** The harness estimates it from hourly ranges. That estimate is mostly volatility, and this rule trades on volatile days, so the cost is probably too high. A smaller cost can't change the verdict: before costs, the Sharpe ratio is still about half of that of `VNQ`.
- **The forced flow itself.** The rule reads the price, not what `DRN`, `DRV` or the option dealers must trade.
- **The paper.** The claim that the effect reverts over the next days is still from memory. Issue #1070 asks for the review.

## Literature issues

None opened. The main source has an open issue, #1070, and Lehmann (1990) has its page.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.90% | +3.18% |
| Sharpe ratio, net | +0.097 | +0.161 |
| Maximum drawdown | -63.0% | -62.7% |
| Costs, of capital | 54.3% | 20.9% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
