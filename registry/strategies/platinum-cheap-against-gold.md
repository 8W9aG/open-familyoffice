# Platinum futures while platinum is cheap against gold, monthly

Draw `draw-1213061421`: an explore draw for a monthly strategy in the futures market. Platinum (`PL`) is one of the draw's suggested tickers. No strategy holds platinum on the gold-to-platinum ratio yet: `es-gold-platinum` reads the ratio, but it holds E-mini S&P 500 futures. This thesis was written before any test.

## In brief

- **Claim:** platinum futures earn more in the month after the gold-to-platinum ratio is above its three-year mean.
- **Rule:** Each month, hold PL while the ratio of gold to platinum futures is above its mean of the past 756 daily bars, else bills.
- **Result:** Sharpe +0.43 against PL's +0.20 from 2004 to 2026, with a drawdown of 63% against 71%; paper trade.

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

## The result

The test: `scripts/backtest.py platinum-cheap-against-gold`, on Yahoo's daily `PL=F` and `GC=F` bars, from 2004-01-06 to 2026-12-11 (5,156 periods), rebalanced monthly. Idle cash earned the three-month bill rate. It was run once, with the rule above.

**Verdict label: paper trade.** The deflated Sharpe ratio is 0.985 against the level 0.95, over one trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over `PL` bought and held is +0.000154 a period after costs and tax. Against a random exposure of the same size, the rule's timing is at the 99.5th percentile (p = 0.006).

| Metric | Strategy, net | PL bought and held |
| --- | --- | --- |
| Total | +773.7% | +108.5% |
| A year | +9.9% | +3.3% |
| Volatility | 23.3% | 28.1% |
| Sharpe ratio | 0.45 | 0.20 |
| Max drawdown | −62.9% | −72.2% |

The rule held `PL` 76.5% of the time, more than the half that the thesis expected. Costs were small: turnover is low, and costs took 3% of the Sharpe ratio before costs.

**After the source.** The harness splits at 2019-12-31, the year of publication of Huang and Kilic (2019). Before it, the Sharpe ratio was 0.40 against `PL`'s 0.19. After it, over 1,749 periods, it was 0.73 against 0.37, with a mean excess of +0.036% a period. So the lead held after the source's date.

**The thesis held on its own tests,** but the edge is narrow. The Sharpe ratio is above `PL`'s, it is above zero after 2019, and the deflated Sharpe ratio passes. Three readings, made after the test from the recorded series, show where the lead comes from. None of them is a trial or changes the verdict:

- **Two episodes.** The rule was out of platinum for most of 2008, when platinum was dear against gold before the crash: it earned +16.9% against `PL`'s −37.8%. It was out again in 2026, after platinum's rally of 2025 (+136%), and earned +18.9% against −34.8%. In most other years the rule and `PL` earned about the same.
- **Without 2008 and 2026,** `PL` earned more in the periods out than in the periods held (about +15% a year against +11%, t = −0.4), and the Sharpe ratios were about 0.52 against 0.46. So, outside those two years, the ratio told little about the next month.
- **In and out over the whole span.** `PL` earned about +11.7% a year in the periods held and +0.5% in the periods out, with a t-statistic of only about 0.7.

So the gain came from the second channel of the thesis, more than from the first. The rule left platinum when platinum was dear against gold, and two of those times came just before large falls. It did not show a steady premium for risk in the months held. Paper trading should show whether the rule earns anything outside a crash of platinum.

## What it did without

- **The paper's own text.** Only the abstract of Huang and Kilic (2019) was read, by an earlier unit. The paper is about stocks. The use of the ratio for platinum, the sign, the three-year mean and the on-off gate are this thesis's.
- **A full platinum series before 2010.** Yahoo's `PL=F` lacks about half its daily bars from 2006 to 2009 (#2219). One gap runs from 2008-07-29 to 2008-09-29, so the fall of platinum in those two months shows as one move of −38% on 2008-09-29, which the harness marks as a bad tick. The rule was out of `PL` then, so this gap is part of the 2008 lead. Platinum did fall that much in those months, but a day's return of −38% is not a price that anyone could trade.
- **Clean futures returns.** Yahoo's series are front months with unadjusted rolls (#464). Gold and platinum roll in different months, so the ratio reads some roll jumps. Norgate's back-adjusted series would remove them (`wanted`).
- **Enough history.** The ratio moves slowly, so 23 years hold only a few independent swings of it, and the lead rests on two of them.

## Literature issues opened

None. The sources are covered by open issues: #2216 (Huang and Kilic 2019), #2217 (Pham and Rudolf 2021) and #2218 (Xu, Li and Singh 2022).
