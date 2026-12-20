# High-yield bonds unless banks tighten more and the fund is in a downtrend, from 1990

Draw `draw-1220011022`: a revise draw for a quarterly strategy in the bonds market, on `hyg-lending-standards`. This thesis was written before any test. It is the fifth trial of the family `hyg-lending-standards`.

## What failed in the units that this revises

The family holds a high-yield fund or bills by the Federal Reserve's Senior Loan Officer Opinion Survey (FRED `DRTSCILM`, the net share of banks that tightened standards on business loans). Its best member is `vwehx-lending-standards`: it holds VWEHX while net tightening is lower than in the survey before, and bills otherwise. Its Sharpe ratio was +0.94 against the fund's +0.67 from 1990 to 2026. Each trial failed the same test: with the bars from 2007-07 to 2009-12 left out, the rule's Sharpe ratio is equal to the fund's or below it (+0.74 against +0.74 for the change rule, +0.68 against +0.74 for `vwehx-lending-standards-level-or-easing`). The rule is out of the fund about half of the quarters. In most of those quarters, no credit loss follows, so the rule gives up the fund's carry for bills' lower yield. The level rule (`vwehx-lending-standards-level`) was out even longer and lost the rebounds. The join of the two (`vwehx-lending-standards-level-or-easing`) was in longer, but it kept the larger drawdown of each.

So the survey alone gives too many false exits. A rise in net tightening is a noisy signal: the series moves 11.6 points a quarter, with an autocorrelation of only 0.196 (`docs/tickers/DRTSCILM.md`). This revision keeps the change rule, and adds a confirmation from the market: it leaves the fund only when the fund's own trend also is down.

## The claim

At the start of each quarter, hold VWEHX unless two things are both true: banks tightened on net more than in the survey before, and the fund's total return over the last 12 months is below zero. Hold bills only then. The rule is out of the fund in fewer quarters than the change rule, so it keeps more of the fund's carry outside the crises. It still leaves the fund in a credit cycle that goes on, when banks keep tightening and the bonds already lose. So, from 1990 to 2026 and with the bars from 2007-07 to 2009-12 left out, its Sharpe ratio is above the fund's.

## The mechanism

Banks that tighten their standards make it harder for firms that depend on bank credit to refinance, and those are the firms that issue high-yield bonds (Lown and Morgan, 2006). That is the family's mechanism. But a quarter of more tightening is not always the start of a credit cycle: some are noise of a survey of about 80 banks, and some come when bond prices do not care. The bond market's own trend says which: when a credit cycle starts, the defaults and the wider spreads show in the fund's price. Moskowitz, Ooi and Pedersen (2012) find that the sign of a futures contract's past 12-month excess return predicts its next month, in each of 58 contracts, bond futures among them, and that the trend rule earns most in extreme markets. So two slow signals that agree are a better sign of a credit cycle than either one.

The investors who lose to the rule are the same as for the family: holders of high-yield bonds who stay in through a tightening that the market has started to price. The rule gives up the first part of a fall, because the 12-month return turns negative only after some loss. It needs that the fall goes on long enough to pay for the late exit, as in 2008 and 2022.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. The family's source, read from its abstract only (#1628). It states no sample end.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Read from `docs/literature/time-series-momentum.md`. Its sample runs from 1965 to 2009, so its sample end is 2009. It was published in 2012. These are the dates in the `source` of this spec, so the harness splits the test at 2009-12-31. The paper tests futures, not a high-yield mutual fund, and the sign of the excess return over bills, not of the total return. The step to VWEHX is this thesis's own.
- The family's own results, above. They were read before this thesis, so the rule carries their hindsight: the idea of a confirmation comes from where the earlier trials failed. That is why the trial counts in the family.

## What the dependency graph says

The DRTSCILM report (`docs/tickers/DRTSCILM.md`, section 4, `data_through` 2026-10-01) says the latest build has no usable edge for `DRTSCILM`. VWEHX has no report. So the thesis uses no edge of the graph, and the graph neither agrees with it nor disagrees.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars, as every member of the family.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys) or return(price(all, reinvested), window) > $zero`, with `surveys: 1`, `window: 252` and `zero: 0`. So hold the fund when the newest survey public at the bar shows less net tightening than the survey before, or when the fund's total return, with its distributions reinvested, over the last 252 bars (about 12 months) is above zero.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- The survey is read as it was public then, as in the earlier trials.
- The window of 252 bars is the main case of Moskowitz, Ooi and Pedersen (12 months). It was chosen before the test and not tuned. The one-survey change is the change rule's, unchanged.

## The result expected, and what refutes it

Expected: the rule is in VWEHX for more than the change rule's 52% of the time. Its Sharpe ratio from 1990 to 2026 is above the fund's +0.67. With the bars from 2007-07 to 2009-12 left out, its Sharpe ratio is above the fund's +0.74, which no earlier trial did. Its drawdown in 2008 is larger than the change rule's, because the exit is later, but much less than the fund's −31.4%.

Refuted: if the Sharpe ratio with 2007-07 to 2009-12 left out is not above the fund's, if the full-span Sharpe ratio is not above the fund's, or if the harness gives `rejected`. The after-the-source check (from 2010) should show a mean excess over the fund above 0. If not, the trend part has no edge out of its paper's sample.
