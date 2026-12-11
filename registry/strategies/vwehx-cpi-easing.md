# High-yield bonds while inflation slows

Draw `draw-1211110926`: an explore draw for a quarterly strategy in the bonds market. This thesis was written before any test.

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
