# Closed-end property funds, cheap against dear for themselves

Draw `draw-1229190751`: an explore draw for a monthly strategy in real estate. This thesis was written before any test. No strategy in real estate reads a fund's net asset value before this one.

## In brief

- **Claim:** Closed-end property funds own much the same shares, so one that is cheap for itself beats one that is dear for itself.
- **Rule:** Each month, buy the two of five funds whose discount is widest against its own last year, and sell short the two whose discount is narrowest.
- **Result:** A return of +1.8% a year against bills' +1.8% from 2004 to 2026, with a drawdown of 30%; rejected.

## The claim

Five US closed-end funds own listed property shares: `RQI`, `RFI`, `RNP`, `NRO` and `IGR`. Each one's price moves around the value of the shares that it owns, and the gap tends to return to its own normal level. So each month, buy the two funds that are cheapest for themselves, and sell short the two that are dearest for themselves. The book earns more than Treasury bills, with little exposure to property prices.

## The mechanism

A closed-end fund has a fixed number of shares, and nobody can hand them back for their net asset value. So a holder who must sell takes the price that a buyer offers. Private investors hold most of these funds for their payouts, and they sell in a hurry when a payout is cut or property falls. The buyer who waits for the gap to close is paid by them. On the other side, investors who chase a high payout pay too much for a fund.

The five funds own much the same shares. So a long position in two and a short position in two others cancels most of the move in property prices, and leaves the move in the gaps. Few professionals trade it, because the funds are small and cost money to short.

**The reasons for doubt.**

- **Few funds.** With two funds on each side, one fund's own news is a quarter of the book.
- **The funds are not the same.** `RNP` holds preferred shares too, `IGR` holds property shares outside the US, and `RFI` borrows little. In a crash, the funds with more debt fall more.
- **Costs.** The measured spreads are 13 to 31 basis points, and the shorts pay 0.7% to 2.7% a year to borrow.
- **Half the capital is on each side,** so a gap that closes by 5 points on both sides pays only about 5% on the book.

## The sources

- [Patro, Piccotti and Wu (2017)](../../docs/literature/exploiting-closed-end-fund-discounts.md) sort US closed-end funds each month on their premium, and find that the cheap fifth beats the dear fifth by 14.9% a year before costs. The page read the draft of 2 October 2014. Its data end in December 2011. The article came out in June 2017.
- [`closed-end-fund-discounts-within-type`](closed-end-fund-discounts-within-type.md) is this repository's weekly rule on 220 funds, and it is a paper trade. It leaves out each type with fewer than 8 funds, so it should seldom hold a property fund. Its score is used here.

**What is known already.** The score comes from a rule that was chosen on data to December 2026, after four others. So the years after 2011 are new to the paper, but not to this idea. I read that unit's result before this thesis. I have not seen a return of any rule on these five funds. I did check their prices and net asset values for faults, and I saw the size of their gaps in some years.

## What the dependency graph says

None of the five funds has a research report. The report on [`VNQ`](../../docs/tickers/VNQ.md) says that the latest graph has no usable edge for it. The draw suggests no edge. The rule uses none, so it names no `edges`.

## The exact rule

- **Tickers:** `RQI`, `RFI`, `RNP`, `NRO` and `IGR`: the property funds in the basket [`closed-end-funds`](../baskets/closed-end-funds.yaml).
- **Horizon:** monthly, on daily bars.
- **Score:** the log of the price over the net asset value, less its mean over the last 252 bars, over its standard deviation in those bars. The sign is turned, so a high score is a cheap fund.
- **Book:** the two highest scores long and the two lowest short, with equal shares. Each side has half of the capital.
- **Buffer:** a position is traded only when its target is more than half of its size away from it, as in the weekly unit.
- **Benchmark:** Treasury bills, because the book holds as much short as long.

The parameters are 252 bars, two funds a side and a buffer of 0.5. No other value is tried.

## The result expected, and what refutes it

Expected: 2% to 4% a year over bills, a volatility near 6%, a Sharpe ratio near +0.4 over bills, and a drawdown under 20%, with the best years in 2008 and 2009.

The thesis is refuted if one of these is true:

- The mean return over bills is not above 0 by two standard errors.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- The mean return over bills is not above 0 after 2011, when the paper's data end.
- Without 2008 and 2009, the return over bills is not above 0.

## The result

The harness says **rejected**. It ran on 2004-07-02 to 2026-12-28, 5,658 daily periods, as the first trial of its family. The figures are net of costs and before UK tax, because the tax rules here don't cover short positions. Dividends are net of the tax withheld at source.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| A year | +2.6% | +1.8% |
| Volatility | 7.6% | 0.2% |
| Sharpe ratio over bills, monthly | +0.16 | |
| Max drawdown | -27.6% | 0.0% |

The checks that failed:

- **Deflated Sharpe ratio:** 0.755 over 1 trial, against the level of 0.95.
- **StepM:** it does not reject zero alpha. The alpha over the five Fama-French factors and momentum is +0.5% a year, with a standard error of 1.3%.
- **Excess after costs and tax:** the one-sided p-value is 0.24, and the level is 0.10.

The hedge worked: the loading on the stock market is 0.04. The drawdown came from the gaps, not from property prices.

The figures from here on are my own, from a scratch script on the record's daily series and the store's prices. They are not harness checks, and no other rule was run.

### Before and after the paper's data end

These are monthly returns over bills, net, from the record. The error is one standard error.

| Span | A year | Sharpe |
| --- | --- | --- |
| All, 270 months | +0.8% ± 1.1% | +0.16 |
| To December 2011 | -4.3% ± 2.5% | -0.62 |
| From January 2012 | +3.4% ± 1.1% | +0.83 |
| Without 2008 and 2009 | +1.5% ± 1.0% | +0.34 |

To 2011 the rule gained only in 2007, and 2009 was flat. It lost 11.3 points in 2008 and 10.0 in 2006. From 2012 it lost only in 2015, 2017 and 2026, and its best year was 2022, at +11.6 points.

This is the reverse of the paper, whose data end where this rule starts to work. **It is not a clean out-of-sample pass.** The score was chosen on data to December 2026, and the split is one of several that I could look at.

### Whether the gaps closed

The script replays the book before costs, and splits each month's return into the move of the gaps and the return of the net asset values.

| Before costs, a year | All | To 2011 | From 2012 |
| --- | --- | --- | --- |
| The book | +4.5% ± 1.2% | +1.0% ± 2.8% | +6.2% ± 1.1% |
| from the gaps | +5.0% ± 1.1% | +2.8% ± 2.6% | +6.1% ± 1.0% |
| from the net asset values | -0.5% ± 0.8% | -1.8% ± 2.2% | +0.1% ± 0.6% |

So the mechanism is there: a fund's gap does return towards its own normal level, and all of the profit comes from that. Two things take the profit away:

- **Costs.** About 3.7 points a year lie between the two tables, and the harness says that costs take 56% of the Sharpe ratio before costs. The book turns over 8.6 times its capital a year. The parts are the spreads, the commission and price impact, the fee to borrow (0.7 points) and the tax withheld on the long funds' large payouts.
- **The years to 2011.** Before costs, the book earned nothing that is clear of its error. The harness estimates the spreads before December 2011, and its costs are higher there, at about 5 points a year against 3.

### Where it failed

- **2008.** Before costs, the book lost in September, October and November, and gained in December. The gaps of these funds moved by up to 37 points in a day, so a fund that was cheap for itself became much cheaper. I expected 2008 and 2009 to be the best years. They were not.
- **December 2006.** This was the worst month, at -8.4% before costs. The book was short `IGR`, which had gone from a discount of 2% to a premium. `IGR` then paid a special distribution of about 6% of its price, and buyers took it to a premium of 8%. The net asset value fell by about the size of the payout in those days, so the payout is real and not a data fault.

### Whether the thesis held

**The thesis is refuted**, by the first two of its four conditions:

- The mean return over bills is +0.8% a year with an error of 1.1%, so it is not above 0 by two standard errors.
- The deflated Sharpe ratio and StepM both fail.
- The return after 2011 is above 0, so the third condition did not refute it.
- The return without 2008 and 2009 is above 0, so the fourth did not either.

The expectations were mostly wrong. The return is under the 2% to 4% expected, the drawdown of 28% is over the 20% expected, and 2008 was the worst year, not one of the best.

### What this says about the weekly unit

[`closed-end-fund-discounts-within-type`](closed-end-fund-discounts-within-type.md) uses the same score on 220 funds, and its largest drawdown is 5.4%. The two have a monthly correlation of only +0.02. Five funds are too few to spread the risk that one gap widens. The unit's rule to leave out a type with fewer than 8 funds looks right.

A revision that starts in 2012, or that trades only a wide gap, would be fitted to these tables. I tried neither. The months with a wide difference between the scores of the two sides earned no more than the others (+4.0% against +5.1% a year, before costs).

## What it had to do without

- **The property funds that closed.** Several merged after 2008. The five here are the survivors, and the size and sign of that bias are not known.
- **A history of the fees to borrow.** One day's fees in December 2026 stand in for every year.
- **Measured spreads before December 2011.** The harness estimates them.

## The rerun of 2027-01-01

On 2027-01-01 the harness ran the rule again after undoing Yahoo's 2025-01-23 ex-rights close division (`1.048`) for `NRO` in `nav(gap)` (#5028). The verdict is still **rejected**. The return a year went from +2.6% to +2.5%, the daily Sharpe ratio over bills went from +0.146 to +0.132, the monthly ratio over all 270 months went from +0.160 to +0.141, and the deflated Sharpe ratio went from 0.755 to 0.734. The tables above are from the first run.

## Literature issues

None was opened. The paper has a [page](../../docs/literature/exploiting-closed-end-fund-discounts.md). This was an unattended run with no web search.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +2.47% to +1.78%, and the daily Sharpe ratio over bills went from +0.132 to +0.033. The figures above, other than those in the summary, are from earlier runs.
