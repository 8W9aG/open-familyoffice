# Base metals while they are cheap against gold, monthly

Draw `draw-1219051539`: an explore draw for a monthly strategy in the commodities market. `DBB` is one of the draw's suggested tickers. Each edge that the draw suggested already has a strategy, so this unit uses none of them. No strategy holds base metals on their price against gold yet. This thesis was written before any test.

## In brief

- **Claim:** base metals earn more in the month after the ratio of gold to base metals is above its three-year mean.
- **Rule:** Each month, hold DBB while the ratio of GLD to DBB is above its mean of the past 756 daily bars, else bills.
- **Result:** Sharpe +0.16 against DBB's +0.10 from 2010 to 2026, with a drawdown of 51% against 57%; rejected.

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

## The result

The test: `scripts/backtest.py base-metals-cheap-against-gold`, on Yahoo's daily `DBB` and `GLD` bars, from 2010-02-02 to 2026-12-18 (4,247 periods), rebalanced monthly. The first three years of `DBB` went to the 756-bar window. Idle cash earned the three-month bill rate. It was run once, with the rule above.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.753 against the level 0.95, over one trial. StepM does not reject a zero alpha at a family-wise error of 10%. The maximum drawdown of 51.3% is over the cap of 50%.

| Metric | Strategy, net | DBB bought and held |
| --- | --- | --- |
| Total | +60.2% | +28.5% |
| A year | +2.8% | +1.5% |
| Volatility | 15.6% | 19.4% |
| Sharpe ratio | 0.17 | 0.10 |
| Max drawdown | −51.3% | −57.0% |

**After the source.** The harness splits at 2019-12-31, the year of publication of Huang and Kilic (2019). Before it, the Sharpe ratio was 0.06 against `DBB`'s −0.05. After it, over 1,751 periods, it was 0.61 against 0.49, but the mean excess was −0.004% a period, below zero.

**The thesis passed its own two tests, but the evidence for it is too weak to use.** The Sharpe ratio is above `DBB`'s over the full span and after 2019, and the drawdown is a little smaller. But the lead is small, and a random exposure of the same size does as well or better 28% of the time (p = 0.28). These readings, made after the test from the recorded series, show where the lead comes from. None of them is a trial or changes the verdict:

- **Few bets.** The rule held `DBB` 62.5% of the time, in only eight spells. The last one began in May 2023 and is still open, so the rule has been the same as `DBB` since then.
- **Held and out.** `DBB`'s mean return was about +6.0% a year in the periods held and −1.0% in the periods out. This points the way the thesis says, but it is within chance.
- **The slow fall of 2011 to 2016.** The rule's largest loss ran from April 2011 to January 2016. It held `DBB` through most of 2011 and 2012, and lost 24.7% in 2011 and 19.5% in 2015. The thesis named this risk: the three-year mean follows a trend late, and a fund that is cheap against gold can get cheaper.
- **The gain came from being out.** The rule was out in 2018, when `DBB` lost 19.7%, and in 2022, when it lost 11.9%. It paid for this in 2017 and 2021, when `DBB` gained 30.1% and 29.0% and the rule gained 0.9% and 7.9%.

Platinum and silver gave a larger lead with the same signal. The thesis expected a weaker result here, because no buyer moves between gold and base metals. This result agrees with that, but it does not prove it: the differences between the three metals are also within chance.

## What it did without

- **The paper's own text.** Only the abstract of Huang and Kilic (2019) was read, by an earlier unit. The use of base metals, the three-year mean and the on-off gate are this thesis's.
- **A longer history.** `DBB` starts in 2007, so the test starts in 2010 and holds only a few independent swings of the ratio. Prices from the London Metal Exchange would give more (`wanted`), but no registered dataset has them.
- **The fund's distributions in the signal.** The ratio uses closing prices, and `DBB` pays a small distribution in some years. Each one moves the ratio up by its size for as long as the window lasts.

## Literature issues opened

None. The only source is covered by the open issue #2216 (Huang and Kilic 2019). No web search was made in this unattended run.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.75% | +2.75% |
| Sharpe ratio, net | +0.161 | +0.161 |
| Maximum drawdown | -51.5% | -51.5% |
| Costs, of capital | 4.5% | 4.5% |
| Deflated Sharpe ratio | 0.746 | 0.746 |

The verdict does not change.
