# High-yield bonds while banks ease their lending standards, from 1990

Draw `draw-1203224943`: a revise draw for a quarterly strategy in the bonds market, on `hyg-lending-standards`. This thesis was written before any test.

## In brief

- **Claim:** Banks that tighten their business-loan standards less than before mark a better time to hold high-yield bonds, over five credit cycles.
- **Rule:** Each quarter, hold VWEHX while the Fed survey's net tightening fell, else bills.
- **Result:** Sharpe +0.94 against VWEHX's +0.67 from 1990 to 2026, with a drawdown of 9% against 31%; candidate.

## What failed in the unit that this revises

`hyg-lending-standards` holds HYG when the Federal Reserve's survey shows less net tightening of business-loan standards than the survey before, and bills otherwise. Its verdict was `paper trade`, but its write-up found that most of its edge is from 2008. From 2010 on, its Sharpe ratio over bills and HYG's were the same, +0.35. HYG starts in 2007, so its test held about three credit cycles (2008, 2020 and 2022), and one of them carried the excess. Its write-up asked for a high-yield total return from before 2007, to test the rule over the 1990–1991 and 2001–2002 cycles too.

This revision addresses that. It keeps the rule exactly, and trades a high-yield fund with a much longer history: the Vanguard High-Yield Corporate Fund (VWEHX), whose daily prices, with distributions, start in 1980 on Yahoo Finance. The survey in its current form starts in 1990Q2. So the test runs from 1990 and holds five credit cycles: 1990–1991, 2001–2002, 2008, 2020 and 2022. The question is whether the rule's edge is a property of the credit cycle, or of 2008 alone.

## The claim

At the start of each quarter, hold VWEHX when the net share of US banks that tighten their standards on commercial and industrial loans to large and middle-market firms is lower than in the survey before. Hold bills otherwise. Over 1990 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown, and its edge does not come from one cycle.

## The mechanism

The same as `hyg-lending-standards`. The Senior Loan Officer Opinion Survey (FRED `DRTSCILM`) gives the net percentage of banks that tightened their standards for business loans. Lown and Morgan (2006) find that shocks to these standards go with changes in business loans and in real output. Firms that issue high-yield bonds depend on credit that they can refinance. When banks tighten more, those firms' defaults rise and their bonds' spreads widen. When the tightening falls, the reverse happens. The survey is published some weeks after the quarter it covers. The thesis is that high-yield prices do not show all of its news by then. The holders of high-yield bonds who stay in through a tightening cycle lose to the rule.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. As in `hyg-lending-standards`, it was read in its abstract only (<https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>). Sample end: not stated in the abstract, so none is given. Published: the September 2006 issue, given as the year 2006. It is about loans and output, not bond returns. The step to high-yield bonds is this thesis's own. A literature issue already covers it: #1628.
- `hyg-lending-standards`, the unit that this revises.

With the split at 2006, this test has 16 years before the source and 20 after it. So unlike the first trial, this one has a span before the publication to compare.

## The exact rule

- Ticker: VWEHX, the Vanguard High-Yield Corporate Fund's Investor Shares. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`, as in `hyg-lending-standards`. Not changed, not tuned.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- Each survey is read as it was public then. ALFRED's vintages of `DRTSCILM` start on 2010-04-20. Each survey from before then counts from its estimated first release: its own date plus the series' median lag from 2010 on (`open_familyoffice/store/vintages.py`, #1102).
- Family: `hyg-lending-standards`. This is the family's second trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's own, with a smaller drawdown, from 1990 to now. The rule should be out of VWEHX through most of 1990, 2000–2001, 2007–2008 and 2022–2023, and in through the easing of 1992–1997, 2003–2006 and 2010–2014.

Refuted: if the Sharpe ratio is not above VWEHX bought and held, if the excess over VWEHX after the publication is not above 0, or if the harness gives a `rejected` verdict. And the claim that the edge is not from one cycle is refuted if the rule's Sharpe ratio, with the 2007–2009 bars left out, is not above VWEHX's on the same bars.

## The test

`uv run python scripts/backtest.py vwehx-lending-standards`, on 2026-12-03, then `--family` to rerun both members. It ran on daily bars from 1990-10-02 to 2026-12-02 (9,108 bars), as the second trial of the family `hyg-lending-standards`. The first decision is 1990Q4: the rule needs two surveys, and the second, of 1990Q3, counts from its estimated release. The fund needed a new ticker, `VWEHX`, from Yahoo Finance.

## The result

**Update 2026-12-12 (#2746): `candidate`.** UK tax now treats a gain on a fund that was not an HMRC reporting fund for the whole holding as income. VWEHX was never a reporting fund. On the rerun, the mean excess after costs and tax is -0.000010 a period, not above 0, so the verdict is `candidate`. The paragraph below is the earlier record.

**Verdict: `paper trade`.** The deflated Sharpe ratio is 1.000 over 2 trials, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over VWEHX after costs and tax is above 0. Every gating check passed.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +5.5% | +5.8% |
| Volatility | 2.9% | 4.5% |
| Sharpe ratio | +0.94 | +0.67 |
| Max drawdown | −9.3% | −31.4% |

The rule was in VWEHX for 52% of the time, with a beta of 0.40 to it. Its costs took 8% of its Sharpe ratio before costs. It earned 0.3 points a year less than the fund, with two thirds of its volatility.

**Most of the edge is still from 2008.** These are my own computations from the record's daily series and bill rates, not harness checks. The Sharpe ratio over bills, the rule's against the fund's:

| Span | The rule | VWEHX |
| --- | --- | --- |
| 1990–2026 | +0.94 | +0.67 |
| 1990–2006 | +0.81 | +0.86 |
| 2010–2026 | +0.68 | +0.68 |
| 1990–2026 without 2007-07 to 2009-12 | +0.74 | +0.74 |

So outside the financial crisis, the rule earned the same return per unit of risk as the fund, with about half the exposure. Before 2007 it earned a little less. The drawdowns tell the same story by cycle:

| Cycle | The rule | VWEHX |
| --- | --- | --- |
| 1990–1992 | −4.2% | −4.2% |
| 1998–2002 | −9.3% | −10.7% |
| 2007–2009 | −4.8% | −31.4% |
| 2020 | −2.8% | −19.7% |
| 2022–2023 | −0.1% | −14.3% |

The rule cut the drawdown deeply in 2008, 2020 and 2022, and hardly at all in 1990–1991 and 1998–2002. This test doesn't show why the two earlier cycles differ.

**After the source.** The split is at 2006-12-31, the paper's publication year. Before it (4,097 bars), the harness gives the rule a Sharpe ratio of +2.17 against the fund's +1.92 on its split scale, with a mean excess of −0.003% a bar, below 0. After it (5,011 bars), +1.63 against +0.87, with a mean excess of +0.001% a bar, above 0. So the edge held after the source, but the span after it holds 2008.

**Did the thesis hold?** In part. The Sharpe ratio is above the fund's, the excess after the publication is above 0, and the verdict is not `rejected`. But the thesis set one more test: with the bars from 2007-07 to 2009-12 left out, the rule's Sharpe ratio must be above the fund's. It is equal (+0.74 against +0.74). So that part is refuted. Over five cycles, the rule is a way to hold high yield at half the exposure and the same Sharpe ratio, with one large escape, 2008, and two smaller ones, 2020 and 2022. It is not evidence that the survey times the credit cycle in general. The first trial's finding stands, now over 36 years in place of 19.

## What it had to do without

- **The survey's release dates before 2010.** ALFRED's vintages of `DRTSCILM` start on 2010-04-20. Each survey from before then counts from an estimated release, its date plus the median lag from 2010 on. That is a model of when it was public, not a record.
- **An exchange-traded fund before 2007.** VWEHX is an open-end mutual fund. It trades once a day at its net asset value, so it has no bid/ask spread, but Vanguard limits round trips in a fund to stop frequent trading. A quarterly rule trades at most four times a year, but a fill on the day of the signal is not certain. The harness charges no redemption fee.
- **Clean early prices.** The data-quality check warns of 362 runs of five or more equal closes and many moves over 4σ, mostly before 1990, the span that the test doesn't use. Some later ones are real, such as −4.9% on 2001-09-17, when the market opened again after 11 September.
- **The paper's full text,** as in the first trial.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- The Federal Reserve's own release dates of each survey since 1990, from its Senior Loan Officer Opinion Survey archive. They would replace the estimated releases before 2010 with the real ones.

## Literature

The thesis cites only Lown and Morgan (2006), which #1628 already covers. No new literature issue was opened.

## Note, 2026-12-10

The family has a third trial, `vwehx-lending-standards-level` (`draw-1210235313`), which reads the level of net tightening in place of its change. It was rejected. This record now counts 3 trials. Its deflated Sharpe ratio is still 1.000, so the verdict is still `paper trade`.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0020 a period, and its mean excess is -0.000010 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
