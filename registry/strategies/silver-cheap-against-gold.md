# Silver while silver is cheap against gold, monthly

Draw `draw-1217020952`: an explore draw for a monthly strategy in the commodities market. `SLV` is one of the draw's suggested tickers. No strategy holds silver on a slow gold-to-silver ratio yet: `gold-silver-ratio-hourly` trades the ratio within hours, and `platinum-cheap-against-gold` holds platinum, not silver. This thesis was written before any test.

## The claim

When the ratio of the gold price to the silver price is above its mean of the past three years, silver earns more in the next month than it does at other times. So a rule that holds `SLV` only then earns a higher Sharpe ratio than `SLV` held all the time.

## The mechanism

Gold and silver are both monetary metals, but about half of silver's demand is industrial (electronics, solar panels, brazing). So silver falls more than gold when growth is at risk, and the ratio rises in a downturn. Huang and Kilic (2019) read the gold-to-platinum ratio as a proxy for the risk of a crash. The gold-to-silver ratio has the same build: a safe metal over a procyclical one. If that reading is right, a high ratio is a time when investors want a high return to hold a procyclical asset, and silver is such an asset. The rule collects that premium. The people who pay it are the holders who sell silver when the risk looks high, such as funds that cut metal exposure in a downturn, and so sell silver cheap against gold.

A second channel points the same way. A high ratio means that silver is cheap against gold. Investors who hold both metals, and some industrial users, can move between them, so a cheap silver draws demand, and the ratio should come back part of the way. This makes the rule partly a bet on reversion in the ratio. Only the silver leg is held, so the rule also carries silver's own market risk.

The counter-arguments are strong. The ratio has long trends (it went from about 30 in 2011 to above 100 in 2020), and a three-year mean follows them late, so the rule can hold silver through a long fall. Silver is a volatile asset, with a 76% drawdown in `SLV` from 2011 to 2020, so the rule's result rests on a few swings of the ratio.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, doi:10.1016/j.jfineco.2018.11.004. Issue #2216 asks for its review. The page for `es-gold-platinum` reports that only its abstract was read, and that the abstract states no sample end. The paper is about the gold-to-platinum ratio and stock returns, not silver: the use of the gold-to-silver ratio for silver itself is this thesis's extension of the mechanism. The spec gives only the year of publication, 2019, and the harness splits the backtest there. No sample end is given, because no source read states one.
- `es-gold-platinum` and `platinum-cheap-against-gold` (registry), which use the same signal shape, a ratio above its mean over 756 daily bars, on platinum. Their results were known before this thesis: `es-gold-platinum` a Sharpe ratio of +0.37 against `ES`'s +0.58, and `platinum-cheap-against-gold` +0.43 against `PL`'s +0.20, both candidates. So the choice of the signal and the window is not blind to them. This unit is a third test of the signal shape on a new metal, and its result should be read with that in mind.
- `gold-silver-ratio-hourly` (registry), rejected, which trades a stretch of the same ratio within hours. It says nothing about a slow, monthly ratio.
- Unattended run: no web search was made, and no page in `docs/literature/` covers the gold-to-silver ratio.

## What the dependency graph says

The latest build of the dependency graph has no usable edge into `SLV` (`scripts/ticker_profile.py SLV`, run on 2026-12-17). The draw suggested an edge from the build as of 2020-01-01, `EEM -> SLV` at a lag of one day, which is a daily effect and does not fit a monthly rule; `slv-follows-eem-hourly` already tests it. There is no ticker report for `SLV`. The report for `GLD` (`docs/tickers/GLD.md`, data through 2026-12-10) names the gold-against-silver units only as rejected short-horizon trials. This thesis uses no edge.

## The exact rule

- Ticker: `SLV` (traded). `GLD` is read only (`reads`). Both are Yahoo Finance daily bars. Neither fund pays a distribution.
- Horizon: monthly. The rule decides at the start of each month.
- Signal: `zscore(ratio(ticker(GLD), ticker(SLV)), window)`, the newest ratio against its mean over `window: 756` daily bars (about three years), in standard deviations.
- Gate: hold `SLV` when the signal is above `zero: 0`, else three-month Treasury bills.
- Sizing: all of the book in `SLV` when the gate is open, with no leverage.
- Benchmark: `SLV` bought and held.
- The window and the threshold are those of `es-gold-platinum` and `platinum-cheap-against-gold`, set before this test and not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio above `SLV`'s, with a smaller drawdown, because the rule is out of silver for about half the months.

Refuted if the Sharpe ratio is not above `SLV`'s over the full span, or if it is not above `SLV`'s after 2019, the source's year.
