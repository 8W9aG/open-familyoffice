# Commodity ETFs calm against their own past over those turbulent against it, held a quarter

Draw `draw-1213142142`: revise, commodities, quarterly. A revision of [`commodity-etf-low-volatility`](commodity-etf-low-volatility.md), a new trial in its family.

## In brief

- **Claim:** Commodity funds that are calm against their own past earn more than those that are turbulent against it.
- **Rule:** At the start of each quarter, hold long the two of DBA, DBB, DBE, USO, SLV and GLD with the highest 504-day over 63-day volatility, and hold short the two with the lowest.
- **Result:** Sharpe −0.26 against the six funds' +0.11 from 2008 to 2026, with a drawdown of 59.1% against 57.0%; rejected.

## Thesis

**What failed in the unit revised.** `commodity-etf-low-volatility` ranked DBA, DBB, DBE, USO, SLV and GLD on their raw 252-day volatility. It held the two calmest long and the two most volatile short, and it was rejected: Sharpe ratio +0.03, and +0.05 after the source's sample end. Its write-up gave a probable cause. The level of volatility is mostly a fixed trait of each fund: gold and agriculture are usually calm, oil and silver usually volatile. So the book was close to a fixed bet long the one pair against the other, with a beta of −0.33 to the six funds held long, and not a rotation on a signal.

**The claim.** Rank each fund on its recent volatility against its own longer-run volatility, not on the level. The two funds whose last quarter is calmest against their own past two years then earn more over the next quarter than the two funds whose last quarter is most turbulent against their own past. A book long the first two and short the last two earns a positive excess return.

**The mechanism.** Two reasons, both in the sources below. First, the low-volatility effect of Fuertes, Miffre and Fernandez-Perez (2015): investors who like lottery-like payoffs, or who cannot borrow, overpay for volatile contracts. A ratio to the fund's own past keeps that comparison but removes the fixed trait. Each fund can then be on either side, as its risk moves. Second, Moreira and Muir (2017) find that last month's volatility predicts next month's volatility well and next month's return barely. So when a fund's volatility rises, its expected return does not rise with it, and its return per unit of risk falls. A holder who is forced to cut risk when volatility jumps sells at that time, such as a fund with a volatility budget or a margined speculator, and loses to this rule. Holders who buy the calm fund are paid for the risk they take.

**The sources.**

- Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297. This is the main source, as in the unit revised. Its abstract gives a sample from 1985 to 2011, so the sample end is 2011 and the publication 2015. Its full text was not read (issue 1544).
- Moreira, A. and Muir, T. (2017), "Volatility-Managed Portfolios", *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). Its sample ends in 2015. It scales one factor through time and does not rank assets against each other, so it supports the mechanism only. The reply of Cederburg, O'Doherty, Wang and Yan (2020, `docs/literature/volatility-managed-portfolios-reply.md`) finds that the time-series rule helps about as often as it hurts, which is a reason to expect little.

**What the dependency graph says.** Of the six funds, only GLD has a report (`docs/tickers/GLD.md`), and its section 4 says that the latest build has no usable edge into GLD. The thesis uses no graph edge.

**The exact rule.** At the start of each quarter, score each fund as the standard deviation of its daily returns over the last `long` = 504 trading days, divided by the standard deviation over the last `short` = 63 trading days. A high score means that the last quarter was calm against the fund's own past two years. Hold the `holdings` = 2 highest scores long and the 2 lowest short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long. Only the score changes from the unit revised: the funds, the quarter, the two of six on each side and the equal shares are the same.

**The result expected.** A long-short Sharpe ratio above 0 over the full sample, and a mean excess over the benchmark above 0 after 2011. The ranking should change from quarter to quarter, and the beta to the benchmark should be nearer 0 than the −0.33 of the unit revised.

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011.

## The test

`uv run python scripts/backtest.py commodity-etf-relative-volatility`, on Yahoo's daily bars from 2008-07-02 to 2026-12-11 (4,641 periods), rebalanced at the start of each quarter. The 504-day window starts the book a year later than the unit revised. The family now has 2 trials. `--family` reran `commodity-etf-low-volatility` to count both. Its verdict stays rejected (Sharpe +0.04).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.067 against the level 0.95, over 2 trials. StepM does not reject a zero alpha at a family-wise error of 10%.

| Metric | The strategy, net | Buy and hold of the six | 1/N of the six |
| --- | --- | --- | --- |
| A year | −3.3% | +1.9% | −0.7% |
| Volatility | 15.1% | 18.7% | — |
| Sharpe ratio | −0.25 | +0.12 | −0.02 |
| Max drawdown | −58.5% | −57.0% | −72.6% |
| Beta to the benchmark | −0.15 | 1 | — |
| Mean gross exposure | 101.6% | 100% | 100% |

Its return before costs is not positive, so the costs take all of its Sharpe ratio. The FF5 and momentum alpha is −4.0% a year, with a standard error of 3.4%.

**The `after the source` check.** Split at the source's sample end, 2011-12-31:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2008-07 to 2011-12 | 883 | −0.54 | +0.01 | −0.000336 |
| 2012-01 to 2026-12 | 3,758 | −0.06 | +0.26 | −0.000209 |

The edge did not hold before or after the source's date.

**The thesis did not hold.** Both of its refutations happened: the full-sample Sharpe ratio is −0.25, and the mean excess after 2011 is −0.000209 a period. The change did what it was made for, in its mechanics only. The turnover a period is 0.0174, against 0.0049 for the unit revised on the same data, so the ranking now changes from quarter to quarter. The beta to the benchmark is −0.15, against −0.47 for the unit revised after its rerun. But the rotation earned nothing. So the fixed bet was not what hid a low-volatility premium in these six funds: with the fixed bet removed, the signal that is left loses money.

A reading, not tested here: a fund whose last quarter was turbulent against its own past has often just fallen hard, as oil did in 2014, 2020 and 2022. Commodity returns over a quarter have some time-series momentum (`docs/literature/time-series-momentum.md`), but a sharp fall can also be followed by a rebound. When the rebound comes, the short leg loses. Moreira and Muir's result is about the timing of one factor's risk. It says nothing about which of six funds earns more, and this test gives no support to such a use.

## What it did without

- **Idiosyncratic volatility.** Total volatility stands in for it, as in the unit revised. The grammar has no regression of a fund's returns on a commodity factor.
- **A broad cross-section.** Six funds, not the paper's 27 futures, so each leg has two funds, and one fund's shock moves half a leg.
- **The paper's own rule.** Its full text was not read. The windows of 504 and 63 days are my choice, and were not tuned: this is the only setting run.
- **History.** The DB funds start in 2007, and the 504-day window uses two of those years, so only three and a half years come before the source's sample end.

## Datasets wanted

The unit revised already records the one dataset that would help most: continuous commodity futures with stated rolls (Norgate Data, paid). A cross-section of about 27 contracts from 1985 would give legs of five or more contracts, and would let a ranking on volatility against its own past be tested over the paper's own years. It is not repeated in this unit's YAML.

## Literature issues opened

None. Fuertes, Miffre and Fernandez-Perez (2015) has [issue 1544](https://github.com/8W9aG/open-familyoffice/issues/1544). Moreira and Muir (2017) and the reply of Cederburg et al. (2020) already have pages in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.54% | -3.43% |
| Sharpe ratio, net | -0.264 | -0.256 |
| Maximum drawdown | -59.4% | -58.9% |
| Costs, of capital | 17.0% | 15.8% |
| Deflated Sharpe ratio | 0.026 | 0.029 |

The verdict does not change.
