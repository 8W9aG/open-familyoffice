# The Australian and New Zealand dollars while US banks ease their lending standards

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
