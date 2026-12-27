# The Australian and New Zealand dollars while US banks ease their lending standards

## In brief

- **Claim:** The carry currencies AUD and NZD earn more for their risk while US banks tighten their business-loan standards less than before.
- **Rule:** Each quarter, hold AUDUSD and NZDUSD in equal shares while the Fed survey's net tightening fell, else bills.
- **Result:** Sharpe +0.25 against the two pairs' +0.13 from 2004 to 2026, with a drawdown of 14% against 34%; rejected.

## The claim

At the start of each quarter, hold the Australian dollar and the New Zealand dollar against the US dollar, in equal shares, when the net share of US banks that tighten their standards on commercial and industrial loans is lower than in the survey before. Hold bills otherwise. These two currencies have had the highest short rates of the registered G10 pairs for most of the sample, so they are the long side of the carry trade. The carry trade loses in the quarters when credit gets harder to find. So the rule earns more per unit of risk than holding the two pairs, and it has a smaller drawdown.

## The mechanism

The Federal Reserve's Senior Loan Officer Opinion Survey asks banks each quarter whether they tightened or eased their standards for business loans. FRED's `DRTSCILM` is the net percentage that tightened. Lown and Morgan (2006) find that these standards lead bank loans and real output. A rise in the tightening is a sign that funding becomes scarce and that the economy will slow.

Menkhoff, Sarno, Schmeling and Schrimpf (2012) find that high-interest currencies lose when global FX volatility rises, and that this risk explains the carry trade's excess return. Volatility rises, and carry trades unwind, when funding becomes scarce and investors cut risk. The Australian and New Zealand dollars are high-interest currencies, and they are also linked to commodities and to global growth. So they should fall in the quarters when US banks tighten more than before, and they should earn their carry and more in the quarters when the tightening falls.

The survey is published some weeks after the quarter that it covers, so currency prices may show part of the change by then. The thesis is that they do not show all of it. The investors who lose to the rule are carry traders who stay in through a tightening cycle, because they look at the rate gap that they earn now and not at the credit conditions that come next.

The rule reads the change in the survey, not its level, as `hyg-lending-standards` does. The level is high just after a crisis, when risk currencies are cheap. The change turns down as soon as banks stop tightening more, which is near the bottom of the cycle.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Its review is open as #1628, and no page in `docs/literature/` covers it yet. Sample end: not stated in what this repo has read, so none is given. Published: the September 2006 issue. The `source` field gives the year, 2006, because no day is stated. The paper is about loans and output, not currencies. The step from its result to the carry currencies is this thesis's own.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718 ([review](../../docs/literature/carry-fx-volatility.md)). Sample end: August 2009. It gives the channel: high-interest currencies lose when FX volatility rises.
- The carry review ([review](../../docs/literature/carry.md)) for the carry that the harness adds to an FX pair.

**Hindsight.** The same signal, on high-yield bonds, is already in the registry: `hyg-lending-standards`, `vwehx-lending-standards` and `vwehx-lending-standards-level-or-easing`, whose verdicts were `paper trade`. This thesis was written knowing those results. It moves the signal to a different market, so it is a new family, and its result is not evidence for those units. But the choice of the signal is not blind, and the reader should discount a good result for that.

## What the dependency graph says

The build as of 2020-01-01 has no edge from `fred/DRTSCILM` to `AUDUSD=X` or `NZDUSD=X`. Its only edges from the survey go to two stocks, CTSH and WMT. No report in `docs/tickers/` covers AUDUSD or NZDUSD. So the thesis uses no edge from the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: AUDUSD and NZDUSD, in equal shares. Benchmark: the two pairs bought and held in equal shares (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`. So the newest survey that is public at the bar shows less net tightening than the survey before it.
- When the signal holds, hold both pairs long. Else hold bills.
- Each survey is read as it was public then, from FRED's vintages. Each pair earns its carry: the Australian or New Zealand three-month rate less the US one.
- The one-survey change is the one that `hyg-lending-standards` used. It was not tuned here. This is the family's only trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above that of the two pairs held, with a smaller drawdown, over the sample of the Yahoo pairs (from about 2003). The rule should be out of the pairs from late 2007 to early 2009, in 2020Q1 and in 2022–2023, when banks tightened more each quarter.

Refuted: if the Sharpe ratio is not above that of the two pairs held, or if the mean excess over the pairs after 2006 is not above 0. A `rejected` verdict from the harness also refutes it.

## The test

`uv run python scripts/backtest.py fx-carry-lending-standards`, on 2026-12-19. It ran on daily bars from 2004-01-05 to 2026-12-18 (5,964 bars), as the first trial of a new family. The rule acts once a quarter.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.885 over 1 trial, below the level of 0.95, and StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the two pairs after costs and tax is above 0, and the drawdown is under the cap.

| | The rule, net | AUDUSD and NZDUSD held |
| --- | --- | --- |
| Return a year | +3.5% | +2.9% |
| Volatility | 8.0% | 15.7% |
| Sharpe ratio | +0.25 | +0.15 |
| Max drawdown | −14.0% | −45.4% |

The rule was in the pairs for 51% of the bars, in 18 spells, with a beta of 0.33 to the two pairs. Costs took about 2% of its Sharpe ratio before costs. It was out from 2007Q4 to 2009Q1 and from 2022Q1 to 2023Q4, as the thesis expected, and it missed most of the fall of 2008. But it was in for 2020Q2, after the Covid crash, and out for most of 2014–2015, when the two currencies fell with commodities.

**The timing added nothing on the bars it held.** On its in-market bars, the rule's mean return was below that of the pairs on the same bars by 0.0045% a bar, and the exposure-matched null puts it at the 66th percentile of random entries with the same time in the market (p = 0.35). So the higher Sharpe ratio and the much smaller drawdown come from holding the pairs half the time, in a sample where the pairs earned little, and from being out in 2008. They do not show that the survey picks the better quarters.

**After the source.** The split is at Lown and Morgan's publication, 2006 (read as 2006-12-31). Before it, 768 bars: Sharpe ratio +0.61 against the pairs' +0.86, on the harness's split scale. After it, 5,196 bars: +0.46 against +0.20, with a mean excess of +0.001% a bar, above 0. The edge after the source is mostly 2008.

**Did the thesis hold?** No. Two of its tests of refutation pass: the Sharpe ratio is above that of the pairs held, and the excess after 2006 is above 0. The third fails: the verdict is `rejected`. The claim that the survey times the carry currencies is not shown, because the rule's in-market bars were no better than random ones. What held is the smaller drawdown, which comes from the crisis of 2008 and from half the exposure.

## What it had to do without

- **A long sample.** The Yahoo pairs start in 2004 for this test, so the test has about 92 quarterly decisions and about three credit cycles (2008, 2020 and 2022). The survey goes back to 1990 in its current form, and FRED's H.10 rates for the two pairs (`DEXUSAL`, `DEXUSNZ`) go back further, but they are not registered as tradable tickers.
- **A direct measure of the channel.** The thesis's channel is global FX volatility, as Menkhoff and co-authors measure it. The rule reads bank lending standards in its place, which is two steps from the currency.
- **The full text of Lown and Morgan (2006).** Its review is open as #1628.
- **Hindsight.** The signal was chosen knowing that it worked on high-yield bonds. A `rejected` result on currencies is not weakened by that, but it does mean that the survey's success on credit does not carry to the carry trade in this sample.

## Literature

No new issue: Lown and Morgan (2006) is open as #1628, and Menkhoff, Sarno, Schmeling and Schrimpf (2012) has a review in `docs/literature/carry-fx-volatility.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.51% | +3.50% |
| Sharpe ratio, net | +0.250 | +0.249 |
| Maximum drawdown | -14.0% | -14.0% |
| Costs, of capital | 2.2% | 2.7% |
| Deflated Sharpe ratio | 0.885 | 0.883 |

The verdict does not change.
