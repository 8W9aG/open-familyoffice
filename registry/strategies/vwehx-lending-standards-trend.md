# High-yield bonds unless banks tighten more and the fund is in a downtrend, from 1990

Draw `draw-1220011022`: a revise draw for a quarterly strategy in the bonds market, on `hyg-lending-standards`. This thesis was written before any test. It is the fifth trial of the family `hyg-lending-standards`.

## In brief

- **Claim:** Banks that tighten more than before mark a time to leave high-yield bonds only when the fund's own 12-month trend is down too.
- **Rule:** Each quarter, hold VWEHX unless the Fed survey's net tightening rose and the fund's 12-month total return is below zero, else bills.
- **Result:** Sharpe +0.61 against VWEHX's +0.49 from 1990 to 2026, with a drawdown of 20% against 31%; candidate.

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

## The test

`uv run python scripts/backtest.py vwehx-lending-standards-trend`, on 2026-12-20. It ran on daily bars from 1990-10-02 to 2026-12-18 (9,120 bars), as the fifth trial of the family `hyg-lending-standards`. The rule acts once a quarter. Then `--family` reran the four earlier members, so that each record counts 5 trials. That rerun first stopped on a bug of the harness: the capacity report failed for a fill on a run's end bar, which `hyg-lending-standards` had on 2026-12-18. #3716 fixed it. No earlier member's verdict changed.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio is 0.994 over 5 trials, above the level of 0.95, and the excess after costs and tax passes. But StepM does not reject a zero alpha at a family-wise error of 10%, so the verdict is `candidate`, not `paper trade`.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +5.8% | +5.8% |
| Volatility | 3.9% | 4.5% |
| Sharpe ratio (the record's) | +0.61 | +0.49 |
| Max drawdown | −19.7% | −31.4% |

The rule was in VWEHX for 90% of the time, against 52% for the change rule of `vwehx-lending-standards`, with a beta of 0.74 to the fund. It was out of the fund in 15 quarters: 1991Q1, 2000Q2, 2001Q1, 2008Q2 to 2009Q1, 2016Q1 to 2016Q2, 2019Q1, and 2022Q2 to 2023Q2.

The earlier write-ups gave the Sharpe ratio over bills by span, computed from the record's daily series and bill rates. These are the same computations, not harness checks, so they compare with those write-ups:

| Span | This rule | The change rule | VWEHX |
| --- | --- | --- | --- |
| 1990–2026 | +0.79 | +0.94 | +0.66 |
| 1990–2006 | +0.73 | +0.81 | +0.86 |
| 2010–2026 | +0.67 | +0.67 | +0.67 |
| 1990–2026 without 2007-07 to 2009-12 | +0.68 | +0.74 | +0.74 |

The drawdowns by cycle:

| Cycle | This rule | The change rule | VWEHX |
| --- | --- | --- | --- |
| 1990–1992 | −4.2% | −4.2% | −4.2% |
| 1998–2002 | −11.9% | −9.3% | −10.7% |
| 2007–2009 | −7.0% | −4.8% | −31.4% |
| 2020 | −19.7% | −2.8% | −19.7% |
| 2021-10 to 2023 | −6.2% | −2.0% | −14.3% |

**The confirmation came late.** A 12-month return turns negative only after the fund has lost for some months. So the rule left the fund near the bottom of several falls, and it missed the rebound: in 1991Q1 (the year's return +18.0% against the fund's +27.1%), in the first half of 2016, and in 2019Q1. In 2020, the fall and the rebound came within one quarter, and the fund's 12-month return was above zero at each decision, so the rule held the fund through the Covid crash and lost all of the fund's −19.7%. The change rule was out then. In 2008 and 2022, the falls went on long enough that the late exit still saved most of the loss.

**After the source.** The split is at 2009-12-31, the sample end of Moskowitz, Ooi and Pedersen. After it, 4,267 bars, the rule's Sharpe ratio on the harness's scale is +0.77 against the fund's +0.74, but its mean excess over the fund is −0.0016% a bar, below 0. The harness gives this as a warning. From 2010 on, the rule earned the fund's Sharpe ratio over bills, +0.67 against +0.67, as every earlier member did. So the trend part adds no edge out of its paper's sample.

**Did the thesis hold?** No. It held in one part: the rule was in the fund for more of the time than the change rule (90% against 52%), and its full-span Sharpe ratio is above the fund's. But its main test failed: with the bars from 2007-07 to 2009-12 left out, its Sharpe ratio is +0.68 against the fund's +0.74, below the fund, as for each earlier trial. The cut in exits did not keep the carry without cost. The exits that stayed were late, so they lost rebounds, and the rule lost the protection of 2020. Its drawdown in 2008, −7.0%, was larger than the change rule's, as expected, and far below the fund's. The family's finding stands, now over five trials: the survey's edge in high yield is in the crises of 2008, 2020 and 2022, and a filter on the fund's own trend does not move it into the calm years. The change rule of `vwehx-lending-standards` stays the family's best member.

## What it had to do without

- **The survey's release dates before 2010,** as in the earlier trials. Each survey before 2010-04-20 counts from an estimated release.
- **The excess return over bills for the trend.** Moskowitz, Ooi and Pedersen sign the excess return of a futures contract. This rule signs the fund's total return, not its return over bills, to keep the rule simple. With bill yields above zero, the excess would turn negative sooner, so the exits would come a little earlier.
- **Hindsight.** The idea of a confirmation came from the earlier trials' results, which were read before this thesis.
- **The paper's full text** of Lown and Morgan (2006), as in the earlier trials.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the Federal Reserve's own release dates of each survey since 1990, as in the earlier trials.

## Literature

The thesis cites Lown and Morgan (2006), which #1628 covers, and Moskowitz, Ooi and Pedersen (2012), which `docs/literature/time-series-momentum.md` covers. No new literature issue was opened.
