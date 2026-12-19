# Base metals while they are cheap against gold, monthly

Draw `draw-1219051539`: an explore draw for a monthly strategy in the commodities market. `DBB` is one of the draw's suggested tickers. Each edge that the draw suggested already has a strategy, so this unit uses none of them. No strategy holds base metals on their price against gold yet. This thesis was written before any test.

## The claim

When the ratio of the gold price to the price of a base metals fund is above its mean of the past three years, base metals earn more in the next month than they do at other times. So a rule that holds `DBB` only then earns a higher Sharpe ratio than `DBB` held all the time.

## The mechanism

`DBB` holds futures on aluminium, copper and zinc. Demand for them comes from building, cars and power grids, so their prices fall when growth is at risk. Gold has little industrial use, and investors buy it when risk is high. So the ratio of gold to base metals rises in a downturn. Huang and Kilic (2019) read the gold-to-platinum ratio in this way, as a proxy for the risk of a crash. If that reading holds here, a high ratio is a time when investors want a high return to hold a procyclical asset. The rule collects that premium. The people who pay it are the holders who sell base metals when the risk looks high, such as funds that cut commodity exposure in a downturn.

A second channel is supply. When base metals are cheap, high-cost mines and smelters close, and stocks then fall until the price recovers. When they are dear, new supply comes. Gold does not work this way, because almost all the gold ever mined still exists. So the ratio measures the price of base metals in a unit that moves with money and fear, and it should come back part of the way.

The counter-arguments are strong:

- Unlike platinum and silver, base metals are not a substitute for gold in jewellery or in coins. So no buyer moves from one to the other, and nothing forces the ratio back.
- Gold rose against base metals for most of the years since 2007. A three-year mean follows a trend late, so the rule can hold `DBB` through long falls, such as 2011 to 2015.
- A high ratio can come from a rise in gold alone, which says nothing about base metals.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, doi:10.1016/j.jfineco.2018.11.004. Issue #2216 asks for its review. Only its abstract was read, for `es-gold-platinum`, and the abstract states no sample end. The paper is about platinum and stock returns. The use of base metals, and the trade in the metal itself, are this thesis's extension. The spec gives only the year of publication, 2019, and the harness splits the backtest there.
- `es-gold-platinum`, `platinum-cheap-against-gold` and `silver-cheap-against-gold` (registry) use the same signal shape and the same window. Their results were known before this thesis. The two that hold the metal had a higher Sharpe ratio than the metal held all the time: +0.43 against +0.20 for platinum, and +0.41 against +0.32 for silver. So this is the fourth test of the signal shape, and its deflated Sharpe ratio, which counts one trial, is too kind to it.
- Unattended run: no web search was made.

## What the dependency graph says

The latest build has no usable edge into `DBB` (`scripts/ticker_profile.py DBB`, run on 2026-12-19). The build as of 2020-01-01 has two that the draw suggested. `EZA -> DBB` is a daily effect, and `dbb-follows-eza-weekly` tested it. `IR3TIB01DKM156N -> DBB` is the basis of `dbb-danish-rate-easing`. This thesis uses neither, and neither says anything about gold. There is no ticker report for `DBB`.

## The exact rule

- Ticker: `DBB` (traded). `GLD` is read only (`reads`). Both are Yahoo Finance daily bars.
- Horizon: monthly. The rule decides at the start of each month.
- Signal: `zscore(ratio(ticker(GLD), ticker(DBB)), window)`, the newest ratio against its mean over `window: 756` daily bars (about three years), in standard deviations.
- Gate: hold `DBB` when the signal is above `zero: 0`, else three-month Treasury bills.
- Sizing: all of the book in `DBB` when the gate is open, with no leverage.
- Benchmark: `DBB` bought and held.
- The window and the threshold are those of the three earlier units, set before this test and not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above `DBB`'s, with a smaller drawdown, because the rule is out of base metals for part of the time. The absence of a substitution channel makes a weaker result than platinum's likely.

Refuted if the Sharpe ratio is not above `DBB`'s over the full span, or if it is not above `DBB`'s after 2019, the source's year.
