# Platinum futures while platinum is cheap against gold, monthly

Draw `draw-1213061421`: an explore draw for a monthly strategy in the futures market. Platinum (`PL`) is one of the draw's suggested tickers. No strategy holds platinum on the gold-to-platinum ratio yet: `es-gold-platinum` reads the ratio, but it holds E-mini S&P 500 futures. This thesis was written before any test.

## The claim

When the ratio of the gold price to the platinum price is above its mean of the past three years, platinum futures earn more in the next month than they do at other times. So a rule that holds `PL` only then earns a higher Sharpe ratio than `PL` held all the time.

## The mechanism

Gold and platinum are both precious metals with jewellery demand. Platinum has much more industrial use, mostly in autocatalysts, so it falls more than gold when the economy is at risk. Huang and Kilic (2019) read the ratio (GP) as a proxy for the risk of a crash. If that is right, a high ratio is a time when investors want a high return to hold risky assets. Platinum is a risky, procyclical asset, so its expected return should also be high when the ratio is high. The rule collects that premium. The people who pay it are the holders who sell platinum when the risk looks high, such as funds that cut industrial-metal exposure in a downturn.

A second channel points the same way. A high ratio means that platinum is cheap against gold. Jewellery buyers and some industrial users can move between the metals, so a cheap platinum draws demand, and the ratio should come back part of the way. This makes the rule partly a bet on reversion in the ratio. Only the platinum leg is held, so it also carries platinum's own market risk.

The counter-arguments are strong. The ratio rose for most of the years after 2011, as diesel cars lost share in Europe and platinum demand fell. A slow trend like that gives a reversion rule few independent swings, and a three-year mean follows the trend late. The rule may hold platinum through long falls.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, doi:10.1016/j.jfineco.2018.11.004. Issue #2216 asks for its review. The page for `es-gold-platinum` reports that only its abstract was read, and that the abstract states no sample end. The paper predicts stock returns, not platinum returns: the use of the ratio for platinum itself is this thesis's extension of the mechanism. The spec gives only the year of publication, 2019, and the harness splits the backtest there. No sample end is given, because no source read states one.
- `es-gold-platinum` (registry), which holds `ES` on the same signal with the same window. Its result was known before this thesis: a Sharpe ratio of +0.33 against `ES`'s +0.46, a candidate. That result is about stocks, and this thesis is about platinum. But the choice of the signal and the window is not blind to it, so this unit is a second test of the same signal, and its result should be read with that in mind.

## What the dependency graph says

The latest build of the dependency graph has no usable edge into `PL=F` (`scripts/ticker_profile.py PL`, run on 2026-12-13). The draw suggested an edge from the build as of 2020-01-01, `EZA -> PL=F` at a lag of one day, which is a daily effect and does not fit a monthly rule. This thesis uses no edge.

## The exact rule

- Ticker: `PL` (traded). `GC` is read only (`reads`). Both are Yahoo Finance's continuous front-month series, daily bars, with unadjusted rolls (#464).
- Horizon: monthly. The rule decides at the start of each month.
- Signal: `zscore(ratio(ticker(GC), ticker(PL)), window)`, the newest ratio against its mean over `window: 756` daily bars (about three years), in standard deviations.
- Gate: hold `PL` when the signal is above `zero: 0`, else three-month Treasury bills.
- Sizing: all of the book in `PL` when the gate is open, with no leverage.
- Benchmark: `PL` bought and held.
- The window and the threshold are those of `es-gold-platinum`, set before this test and not tuned.

## The result expected, and what refutes it

Expected: `PL` is held about half the time, with a Sharpe ratio above `PL`'s own and a smaller drawdown, because the rule is out of platinum in part of the long fall after 2011. The margin should be small: the forecast is weak at one month, and the ratio has few independent swings in 25 years.

Refuted if the rule's Sharpe ratio is not above `PL`'s bought and held, or if it is not above zero after the source's date (2019). It also fails if the harness's deflated Sharpe ratio does not pass.
