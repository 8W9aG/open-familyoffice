# The G10 dollar pairs sorted on skewness: long the two most negative, short the two most positive

Draw `draw-1210031141`: a revise draw for a daily strategy in the FX market. It revises `fx-negative-skew-side`, as a new trial in its family. This thesis is committed before any test.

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
