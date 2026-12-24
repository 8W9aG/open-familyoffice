# High-yield bonds while inflation slows

Draw `draw-1211110926`: an explore draw for a quarterly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** High-yield bonds earn more for their risk while US inflation is slowing than while it speeds up.
- **Rule:** Each quarter, hold VWEHX while the CPI's three-month rise is below a quarter of its 12-month rise, else bills.
- **Result:** Sharpe +0.46 against VWEHX's +0.43 from 1980 to 2026, with a drawdown of 13% against 31%, and a DSR of 0.921 after 2020 under protocol version 9; rejected.

## The claim

At the start of each quarter, hold VWEHX (the Vanguard High-Yield Corporate Fund) when US consumer prices rose more slowly over the last three months than over the last twelve months, as a quarterly rate. Hold bills otherwise. From 1990 to now, this earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown, and the edge stays after 2020.

## The mechanism

When inflation speeds up, the market expects the Fed to raise its rate, and yields rise. A high-yield bond loses on its rate part when yields rise. Its issuers also pay more to refinance, and their real costs rise before their prices do, so their spreads widen. When inflation slows, the reverse happens. The CPI for a month is published about two weeks after the month ends, and the thesis is that high-yield prices take more than that to show its news. The holders who stay in high-yield bonds while inflation speeds up lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/CPIAUCSL -> yahoo-finance/VWEHX`: lag 3, sign −1, Granger, monthly, q 1.6e-55. A rise of the CPI predicts a lower VWEHX return three months later. The draw suggested this edge. This build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `docs/tickers/CPIAUCSL.md`, section 4: the latest build has no usable edge from CPIAUCSL. So the edge did not survive in the full sample, and this test asks whether it held after 2020 even so. The report also gives a monthly autocorrelation of 0.585, so a quarter of fast inflation tends to be followed by more.
- No ticker report covers VWEHX. No paper is the source: the step from the edge to a rule is this thesis's own, and no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: CPIAUCSL predicts VWEHX at a lag of three months with a negative sign. The thesis agrees with the sign. The rule reads the edge as a change in the speed of inflation, not as the level of the last month's rise, so that one month's noise does not move the book. The latest build has no usable edge from CPIAUCSL to any series, which is a reason to expect the edge to be weaker after 2020.

## The exact rule

- Ticker: VWEHX. Benchmark: VWEHX bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `return(series(fred.CPIAUCSL), quarter) < ratio(return(series(fred.CPIAUCSL), year), $four)`, with `quarter: 3`, `year: 12` and `four: 4`. The CPI rise over the last three monthly values is less than a quarter of its rise over the last twelve. Each value is read as it was public then.
- When the signal holds, hold VWEHX with the whole book. Else hold bills.
- No parameter was tuned. Three and twelve months are the usual windows for an inflation rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio above VWEHX's from 1990, with a smaller largest loss, because the rule steps out in quarters of fast inflation such as 2022.

Refuted if the net Sharpe ratio is not above VWEHX's, or if the mean excess over VWEHX after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py vwehx-cpi-easing`, on 2026-12-11. It ran on daily bars from 1980-04-02 to 2026-12-09 (11,767 bars), as the first trial of its family. The thesis said "from 1990", but the harness starts where VWEHX and the CPI both have values, in 1980. So the test covers ten more years than the thesis named. The tables below give 1990 on too.

## The result

**Protocol version 9 (#2745): `rejected`.** From 2026-12-12, the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). On the same 1,745 days after the build, $\hat\rho_1$ is 0.206, and the Ljung–Box p-value at 10 lags is below $10^{-17}$. The DSR over 1 trial falls from 0.963 to 0.921, below the level of 0.95, so the verdict is `rejected`. The old formula on the same returns gives 0.963, so the formula alone moves the verdict. The yearly Sharpe ratios now use Lo's $\eta(252) = 12.9$, not $\sqrt{252} = 15.9$. The paragraphs below are the earlier records.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,745 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.963 over 1 trial, above the level of 0.95. StepM rejects a zero alpha. The mean excess after costs and tax is +0.0080% a day. The verdict is `paper trade`. It includes the UK offshore-fund tax (#2746). It replaces the two verdicts below, which read the whole span. The numbers below are for the whole span, as a report.

**Update 2026-12-12 (#2746): `candidate`.** UK tax now treats a gain on a fund that was not an HMRC reporting fund for the whole holding as income. VWEHX was never a reporting fund. StepM also no longer rejects a zero alpha on the rerun, which has one more day of data. On the rerun, the mean excess after costs and tax is -0.000022 a period, not above 0, so the verdict is `candidate`. The paragraph below is the earlier record.

**Verdict: `paper trade`.** The deflated Sharpe ratio is 0.999 over 1 trial, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over VWEHX after costs and tax is above 0. Every gating check passed. The pool-candidate check did not pass: the null p-value of its exposure is 0.166, above 0.05. That check is a warning.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Return a year | +5.8% | +6.4% |
| Volatility | 3.5% | 5.4% |
| Sharpe ratio | +0.46 | +0.43 |
| Max drawdown | −12.7% | −31.4% |

The rule was in VWEHX for 48% of the time, with a beta of 0.43 to it. Its costs took 3% of its Sharpe ratio before costs.

**The edge is from 2008 and from 2020 on.** These are my own computations from the record's daily series and bill rates, not harness checks. The Sharpe ratio over bills:

| Span | The rule | VWEHX |
| --- | --- | --- |
| 1980–2026 | +0.46 | +0.43 |
| 1980–1989 | +0.06 | +0.17 |
| 1990–2026 | +0.66 | +0.56 |
| 1990–2019 | +0.65 | +0.74 |
| 2020–2026 | +0.67 | +0.00 |
| 1980–2026 without 2007-07 to 2009-12 | +0.40 | +0.45 |

The largest loss in each credit cycle:

| Cycle | The rule | VWEHX |
| --- | --- | --- |
| 1989–1991 | −12.7% | −15.4% |
| 1998–2002 | −8.0% | −10.7% |
| 2007–2009 | −8.1% | −31.4% |
| 2020 | −2.8% | −19.7% |
| 2022–2023 | −4.5% | −14.3% |

Before 2020, the span that the graph's build saw, the rule earned less per unit of risk than the fund, in the 1980s and from 1990 to 2019. It beat the fund over 1990 to 2026 only through 2008 and the years from 2020. From 2020, the rule was out of VWEHX for all of 2021 and most of 2022, as inflation rose fast. In 2022 the rule's Sharpe ratio was +0.79 and the fund's −1.61.

**After the source.** The split is at 2020-01-01, the build's date. Before it (10,023 bars), the harness gives the rule a Sharpe ratio of +1.61 against the fund's +1.30 on its split scale, with a mean excess of −0.005% a bar, below 0. After it (1,744 bars), +1.59 against +0.51, with a mean excess of +0.009% a bar, above 0. So the edge held after the build, but it was not there in the build's own span.

**Did the thesis hold?** By its own tests, yes: the net Sharpe ratio is above VWEHX's, the largest loss is less than half, and the mean excess after 2020-01-01 is above 0. But this is weak evidence. The graph's edge was found on data up to 2020, and on that span the rule was worse than the fund, except in 2008. Most of the excess is from one episode, the inflation of 2021 and 2022, which nearly the whole out-of-sample span holds. The latest build of the graph has no usable edge from CPIAUCSL either. So the rule is a way to hold high yield with half the exposure that stepped aside in 2008 and 2022. It is not yet evidence that inflation's speed times high yield in general. A second inflation cycle after 2026 would test it.

## What it had to do without

- **A dated graph name in the spec.** The spec names the edge with `graph: all`, the only name for the full graph that the registry takes. The build's date, 2020-01-01, is in `source` as `published`, so the split is at that date.

- **Release dates of the CPI before 1994.** ALFRED's vintages of `CPIAUCSL` hold the observations before 1994 in their first vintage. Each of them counts from an estimated release, its own date plus the series' median lag (`open_familyoffice/store/vintages.py`). That is a model of when it was public, not a record. The values are also the latest ones, with seasonal factors revised since.
- **Clean early prices.** The data-quality check warns of 363 runs of five or more equal closes and many moves over 4σ, mostly before 1990. Some later ones are real, such as −4.9% on 2001-09-17.
- **A fund with a price during the day.** VWEHX is an open-end mutual fund, priced once a day. Vanguard limits round trips, but a quarterly rule trades at most four times a year.
- **A forward-looking inflation measure.** The rule reads past inflation, which a market already knows. An expected inflation measure could step out sooner.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the Cleveland Fed's expected inflation, from 1982.

## Literature

No literature issue was opened. The rule rests on the graph's edge, not on a paper, and this interactive run searched no source for it.
