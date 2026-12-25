# Hedge stocks with Treasuries while the two move apart, and with puts while they move together

Draw `draw-1225180942`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Treasuries should hedge stocks while the two move apart, and bought puts while they move together.
- **Rule:** Each month, hold half `SPY` and half `IEF` while their one-year correlation is below zero, else half `CBOE-PPUT` and half bills.
- **Result:** Sharpe +0.66 against SPY's +0.60 from 2003 to 2026, with a drawdown of 26% against 55%; candidate.

## The claim

Keep half the book in the S&P 500 at all times, and choose only its hedge. While 7-10 year Treasuries have moved against stocks over the last year, the hedge is Treasuries: half in `SPY` and half in `IEF`. While the two have moved together, the hedge is a bought put: half in `CBOE-PPUT`, the S&P 500 with a one-month 95% put bought each month, and half in three-month bills. This earns a higher net Sharpe ratio than `SPY`, with a smaller drawdown. It also earns a higher one than each of its two books held all the time, so the switch itself adds value.

## The mechanism

A hedge pays when stocks fall. Two hedges are easy to hold, and they fail at different times.

- **Treasuries hedge growth news.** When weak growth is what stocks fear, yields fall as stocks fall, and the hedge also pays a coupon. When inflation or the central bank is what they fear, yields rise as stocks fall. Treasuries then add to the loss.
- **A put pays whatever the news is.** Its payoff depends only on the size of the month's fall. It costs its premium every month, and on average that is more than the put pays back: the variance risk premium. So it is the hedge to buy only when the free one is broken.
- **The sign lasts.** The kind of news in charge changes slowly. So the sign of last year's correlation should say which hedge will work next month.
- **Who is on the other side.** Investors with a fixed mix of stocks and bonds keep the bonds when these stop hedging. The put's seller prices one month of stock volatility, and need not price what bonds do for the buyer. This is a gain in risk for the buyer, not a mispriced put.

Against it: a positive correlation can also mean a higher term premium, so the rule may leave bonds just as they start to pay more. The put bears the first 5% of each month's fall, so a slow fall never reaches it. And a one-year window turns late.

## The sources

- Campbell, J. Y., Sunderam, A. and Viceira, L. M. (2017). Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds. *Critical Finance Review* 6(2). Its review is `docs/literature/campbell-sunderam-viceira-bonds.md`. It finds that the covariance of Treasuries with stocks changes sign over time: positive in the early 1980s, negative in the 2000s. Its sample ends in 2014Q4, and it was published on 2017-09-05. It tests no trading rule and no option.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the cost of holding index options on the S&P 500.

Neither tests this switch. That step is this draw's own.

**Related units.** `ief-stock-bond-hedge` uses the same sign to hold `IEF` or bills each quarter, and was rejected: `IEF` returned about the same in both states. This rule doesn't claim that `IEF` earns less in one state. It claims that `IEF` hedges less, and it replaces the hedge. `sell-calls-uptrend-buy-puts-downtrend` found that puts chosen by the stock trend paid in one quarter of 29.

**Hindsight.** I know that Treasuries fell with stocks in 2022, and that the correlation was also positive in a part of 2005 to 2007. I know that the fall of 2022 was slow, which is bad for a 5% put. So no span is fully out of sample, and there are few spells with a positive correlation. I haven't read the return of `CBOE-PPUT` in those spells.

## What the dependency graph says

`SPY`, `IEF` and `CBOE-PPUT` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold none onto them, and the draw suggested none. The report on `TLT` says that long Treasuries mostly moved against stocks, but not in 2022, which agrees with the thesis. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-PPUT`, `SPY` and `IEF`. Benchmark: `SPY` bought and held.
- Rebalance: monthly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: the sign of the correlation of the daily price changes of `SPY` and `IEF` over 252 trading days. The grammar has no correlation operator. The changes of `SPY` ÷ `IEF` vary more than those of `SPY` × `IEF` when the correlation is below zero, and less when it is above. So the rule compares their volatilities, as `ief-stock-bond-hedge` does.
- When the correlation is below zero: 50% `SPY` and 50% `IEF`. Otherwise: 50% `CBOE-PPUT` and 50% bills.
- Parameters: `window: 252`, the usual one-year window and that of the earlier unit. `half: 0.5`, an equal split. `one: 1` tells the tickers apart in the grammar. None is tuned, and this draw will try no other value.
- Costs: the registry's spread and roll cost of the index, and each fund's spread and fee.

## The result expected, and what refutes it

Expected: the puts are held for 20% to 30% of the months, in two or three spells. Volatility is about half of `SPY`'s, so the return is lower too, and the check on the mean excess return over `SPY` should fail even if the thesis holds. The Sharpe ratio gains over `SPY` mostly because half the book is a diversifier, so that alone proves nothing about the switch.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The net Sharpe ratio is at or below that of 50% `SPY` and 50% `IEF`, rebalanced monthly on the same days.
- The net Sharpe ratio is at or below that of 50% `CBOE-PPUT` and 50% bills on the same days.
- In the months after a positive correlation, the put book's maximum drawdown is not smaller than that of the `SPY` and `IEF` book.

## The result

The test: `scripts/backtest.py stock-hedge-bonds-or-puts`, on Cboe's daily index values and Yahoo Finance's daily bars, from 2003-08-04 to 2026-12-24 (5,887 periods). `IEF` starts in 2002, and the signal needs 252 changes. It is one trial, in a family of its own.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over one trial. That tests the return against bills, and most books that hold stocks for 23 years would pass it. The check against the benchmark fails: after costs and tax, the monthly Sharpe ratio over the bills is 0.053 below `SPY`'s (one-sided p 0.92).

The table is net of costs and before UK tax, on the same days. The first two columns are the harness's record. The others are fixed books that trade back to their weights each month, in the harness's own simulator with the same costs. They are comparisons, and no choice was made from them.

| Metric | This rule | `SPY` | Half `SPY`, half `IEF` | Half `CBOE-PPUT`, half bills | Half `SPY`, half bills |
| --- | --- | --- | --- | --- | --- |
| Total | +375.2% | +977.7% | +401.8% | +216.2% | +337.3% |
| A year | +6.9% | +10.7% | +7.1% | +5.0% | +6.5% |
| Volatility | 8.3% | 18.5% | 8.7% | 6.6% | 9.1% |
| Sharpe ratio | +0.663 | +0.602 | +0.667 | +0.529 | +0.597 |
| Max drawdown | −26.2% | −55.4% | −26.2% | −22.1% | −31.3% |

**Did the thesis hold? No.** One of its four refutations came true, and it is the one that tests the switch:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `SPY`'s | Yes, +0.663 against +0.602 |
| Sharpe ratio above half `SPY` and half `IEF` | **No**, +0.663 against +0.667 |
| Sharpe ratio above half `CBOE-PPUT` and half bills | Yes, +0.663 against +0.529 |
| After a positive correlation, a smaller drawdown for the put book than for the `SPY` and `IEF` book | Yes, 6.3% against 8.8% |

**The switch adds nothing that this sample can show.** The gap to the fixed half `SPY` and half `IEF` has a 95% interval of −0.07 to +0.07. The gap to `SPY` has one of −0.06 to +0.23. Both come from a circular block bootstrap with blocks of 21 days, on Sharpe ratios with no adjustment for autocorrelation. The gain over `SPY` is the gain of holding Treasuries beside stocks all the time.

**The put cut the risk and cost more than it saved.** The rule held the put book on 1,102 days, 19% of the sample, in six spells over 58 calendar months. On those days joined end to end, with no adjustment for autocorrelation:

| Book on the put days | A year | Volatility | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| Half `CBOE-PPUT`, half bills | +8.6% | 6.2% | +0.62 | −6.3% |
| Half `SPY`, half `IEF` | +9.8% | 8.7% | +0.59 | −8.8% |
| Half `SPY`, half bills | +10.6% | 7.8% | +0.74 | −9.4% |

The put book beat the `SPY` and `IEF` book in 22 of the 58 months. The mean gap was −0.15 percentage points a month, with a standard error of 0.14. Plain bills in place of the put gave more return for each unit of risk. That comparison was made after the test, so it is a remark and not a rule to adopt.

**Why the hedge did not pay:**

- **The signal was about nine months late.** The correlation stayed below zero until the start of October 2022. From the end of 2021 to that switch, the rule lost 18.2% with `IEF`, the same as the fixed book. The put book lost 9.9% over those days. So the thesis was right about which hedge would fail, and the rule did not see it in time.
- **It then paid for insurance in a rise.** `SPY` gained 57.0% in the longest put spell, from October 2022 to the start of May 2025. The put book gained 26.1%, and half `SPY` with half bills gained 34.2%.
- **No crash came in a put spell.** The financial crisis and the Covid crash both came with a negative correlation, so the rule held `IEF` in both. In the Covid crash, from 2020-02-21 to 2020-03-23, the put book lost 5.8% and the rule 14.7%.

**After the source.** By the harness's split at the end of 2014, which does not subtract the bills, the Sharpe ratio after it was +0.91 against `SPY`'s +0.87. The mean excess was −0.027% a period, so the harness warns that the edge was absent. Over the bills, `SPY` had the higher Sharpe ratio in that span: +0.73 against +0.63. The fixed `SPY` and `IEF` book had +0.60 there, so the switch was ahead by a little after the source and behind before it (+0.70 against +0.74).

**What I expected and what came.** The time in puts (19%) was just under the 20% to 30% that I expected, in six spells and not two or three. The three short ones lasted one month each, which is the noise of a correlation near zero. The volatility and the failed excess check were as expected.

## What it did without

- **More spells.** Three spells of more than a month are too few to judge a switch. The positive correlation of the 1970s to the 1990s is before `IEF` starts. The `wanted` entry would add a part of it, because `CBOE-PPUT` starts in 1986.
- **Dividends in the signal.** The rule reads price changes. A monthly coupon moves `IEF` by a small part of a day's usual change, so I expect few months to differ.
- **Costs by year.** The roll cost of `CBOE-PPUT` is a mean of 2008 to 2026, so it is too low for a crisis.

## Literature issues opened

None. Each source has a review in `docs/literature/`. No new source was read: this was an unattended run.
