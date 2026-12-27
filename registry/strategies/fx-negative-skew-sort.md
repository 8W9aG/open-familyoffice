# The G10 dollar pairs sorted on skewness: long the two most negative, short the two most positive

Draw `draw-1210031141`: a revise draw for a daily strategy in the FX market. It revises `fx-negative-skew-side`, as a new trial in its family. This thesis is committed before any test.

## In brief

- **Claim:** Among the G10 dollar pairs, the ones whose daily returns skew most negative earn a crash-risk premium over the ones that skew most positive.
- **Rule:** Each day, hold the two pairs of most negative 252-day skewness long and the two of most positive skewness short, at equal weights.
- **Result:** Sharpe -0.70 and -2.9% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 56%; rejected.

## The claim

Each day, rank the seven G10 US dollar pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`) on the skewness of their daily returns over the last 252 days. Hold the two pairs with the most negative skewness long and the two with the most positive skewness short, at equal weights and unit gross. Over the sample, the book should earn more than three-month bills after spreads, with carry included.

## What failed in `fx-negative-skew-side`, and what this trial changes

`fx-negative-skew-side` held each pair on the side of the sign of its own skewness, at inverse-volatility weights. It lost 8.3% a year (Sharpe −1.45). Its write-up found two parts to the loss:

1. **Costs: 3.8% a year.** Turnover was 3.7% of the book a day, mostly from the daily change of the inverse-volatility weights, and seven orders a day each paid IBKR's USD 2 minimum fee.
2. **The signal: −4.6% a year before costs.** The write-up also noted that the rule was a time-series sign on each pair, not the cross-sectional sort of the skewness papers. A time-series sign leaves the book with a net position in the dollar, set by how many pairs skew each way. So the dollar's own path decides much of the result, not the skewness premium.

This trial makes two changes:

- **A cross-sectional sort,** as the skewness papers do (Fernandez-Perez, Frijns, Fuertes and Miffre 2018 for commodities, the source of the window in `fx-negative-skew-side`). The book is long two pairs and short two pairs, so it holds as much long as short. Seven pairs give no quintiles. Two on each side is the nearest to a top and bottom third, and it is chosen before the test, not tuned.
- **Equal weights,** in place of inverse-volatility weights, so the weights change only when the ranking changes and the book trades less each day.

The window (252 days) and the skewness measure stay the same, so the trial tests the sort and the weights, and not a new window.

One cause in the old write-up is not addressed: a skewness of 252 days remembers a single crash, such as the franc's jump of 15 January 2015, for a year. The grammar has no quantile operator for a robust skewness. That stays a limit of this trial.

## The mechanism

A currency that falls in sudden, large steps and rises in small ones has negatively skewed returns. Investors who fear a crash ask a premium to hold it: a long position there sells crash insurance. The carry trade is the known case: high-rate currencies "go up by the stairs and down by the elevator", and currency carry has a skewness of −0.68 (`docs/literature/carry.md`) or about −1 (`docs/literature/carry-fx-volatility.md`). A sort on skewness, long the most negative and short the most positive, should earn that premium and lose in the crashes. Who loses to it: hedgers and risk-averse holders who pay to be on the positively skewed side, such as investors who buy the yen or the franc as a haven.

In the G10, the negative-skew side is often the carry side, so the book may repeat `g10-fx-carry` in part. Where skewness and carry disagree, it tests skewness alone.

A pair's quote decides the side that it holds: long `USDJPY` is long the dollar against the yen, and long `AUDUSD` is long the Australian dollar against the dollar. The skewness is of the pair as quoted, which is what the book holds, so the sort reads the right side of each pair. But a long `USDJPY` and a short `EURUSD` both hold the dollar long, so the book can still hold the dollar on one side. It is less than in a time-series sign, not zero.

## The sources

- Brunnermeier, M. K., Nagel, S. and Pedersen, L. H. (2008). Carry trades and currency crashes. *NBER Macroeconomics Annual* 23. Open issue #1612 will review it. No page in `docs/literature/` covers it, so neither its sample end nor its publication day is used here.
- Rafferty, B. (2012). Currency returns, skewness and crash risk. SSRN 2022920. Open issue #2351 will review it. It is not read here, so no dates are used.
- Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018). The skewness of commodity futures returns. The form of the rule (a cross-sectional sort on 252-day skewness of daily returns) is taken from it (issue #2030).
- `docs/literature/carry.md` and `docs/literature/carry-fx-volatility.md` give the negative skewness of currency carry.
- This is an unattended run, so no source was read on the web. No source's dates are read, so the spec has no `source` and no after-source split.

## What the dependency graph says

No ticker report exists for any of the seven pairs (`docs/tickers/`), and the rule reads only each pair's own prices. It uses no edge of the graph, so it neither agrees nor disagrees with one.

## The exact rule

- Tickers: the seven G10 dollar pairs above, Yahoo daily closes, each earning its OECD three-month carry (#1081).
- Horizon: `daily`.
- Parameters: `zero: 0`, `window: 252`, `holdings: 2`.
- Score: `0 − skewness(price, 252)`, so the most negative skewness has the highest score.
- Sizing: `weights: equal`, `side: long_short`, `top: 2`, gross 1.
- Benchmark: `cash`.
- Family: `fx-negative-skew-side`.

## The result expected, and what refutes it

Expected: a small return over bills, Sharpe about 0.1 to 0.4, with a loss in the 2008 carry crash, and costs far below the 3.8% a year of `fx-negative-skew-side`. A Sharpe at or below 0, or a return below bills, refutes it. If the loss before costs stays near −4.6% a year, the skewness signal itself fails in these seven pairs, and the dollar exposure was not the cause.

## The test

`uv run python scripts/backtest.py fx-negative-skew-sort`, on Yahoo daily closes of the seven pairs from 7 September 2004 to 9 December 2026 (5,793 days), with each pair's OECD three-month carry and IBKR's spot FX fees. The harness starts the run on the first day where the rule can rank the pairs. It is the family's second trial, so the family was rerun with `--family`. `fx-negative-skew-side` stays rejected.

## The result

**Rejected.** The book lost 2.8% a year, with a Sharpe ratio of -0.68, against bills' +1.8% a year, and fell 56% from its peak. Its Carhart alpha is -5.7% a year (standard error 1.4%). The deflated Sharpe ratio over the family's 2 trials is 0.000.

The thesis does not hold. Summed over the days, the book returned -0.1% a year before costs, below bills' 1.8%, so the sort earns no premium even before costs. Costs took 2.5% a year.

The two changes did less than the thesis expected:

- **The costs fell less than expected.** Over its whole record, `fx-negative-skew-side` now pays 3.2% a year in costs (its record was rerun after its write-up, and now gives -4.3% a year and a Sharpe ratio of -0.87). This trial pays 2.5% a year. But its turnover is higher: 5.4% of the book a day, against 3.7%. When two pairs swap places at the edge of the top two, the whole of each position trades. Equal weights stop the daily drift of the weights, but the ranking changes often, because a 252-day skewness moves when one large day enters or leaves the window.
- **The sort does not change the signal much.** Its daily returns have a correlation of 0.83 with those of `fx-negative-skew-side` over the same days. From 7 September 2004, `fx-negative-skew-side` returned -5.1% a year (summed), and this trial -2.6%. So the sort halves the loss, but the side that skews negative still loses.

Thirteen of the 23 calendar years (2004 and 2026 in part) lost more than 1%. The largest losses were 2008 (-16%, and -20% from July 2008 to March 2009, the carry crash that the thesis expected), 2013 (-12%) and 2022 (-17%). So the book pays in the crashes, as the thesis expected, but it does not earn a premium in the calm years in between.

The cause that `fx-negative-skew-side` suggested still holds here: a skewness of 252 days is set by the large days of the last year. So the book holds a pair long after it has crashed, not before. The premium in the papers is for a crash risk that is to come. Past skewness in seven pairs does not measure that risk well.

## What it had to do without

- The sources were not read: this is an unattended run, so no web page was fetched, and no page in `docs/literature/` covers them. So the rule's window and the top two are this thesis's own, and there is no after-source split.
- Seven pairs against the dollar, not a cross-section of 20 to 40 currencies, so the sort holds two pairs on each side, not quintiles.
- The pairs are quoted both ways (`USDJPY` and `EURUSD`), so a long and a short can both hold the dollar long. The book is not neutral to the dollar.
- No robust skewness: the grammar has no quantile operator, so a single large day sets the moment skewness of a year.
- No implied skewness: option risk reversals, which measure the crash risk that the market expects, are not in a registered dataset.

## Literature issues

No new source. The sources have open issues already:

- #1612: Brunnermeier, Nagel and Pedersen (2008), *Carry trades and currency crashes*.
- #2351: Rafferty (2012), *Currency returns, skewness and crash risk*.
- #2030: Fernandez-Perez, Frijns, Fuertes and Miffre (2018), *The skewness of commodity futures returns*.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.77% | -2.88% |
| Sharpe ratio, net | -0.684 | -0.702 |
| Maximum drawdown | -55.6% | -56.5% |
| Costs, of capital | 56.5% | 57.7% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
