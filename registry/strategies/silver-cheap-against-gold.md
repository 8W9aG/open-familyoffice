# Silver while silver is cheap against gold, monthly

Draw `draw-1217020952`: an explore draw for a monthly strategy in the commodities market. `SLV` is one of the draw's suggested tickers. No strategy holds silver on a slow gold-to-silver ratio yet: `gold-silver-ratio-hourly` trades the ratio within hours, and `platinum-cheap-against-gold` holds platinum, not silver. This thesis was written before any test.

## In brief

- **Claim:** silver earns more in the month after the gold-to-silver ratio is above its three-year mean.
- **Rule:** Each month, hold SLV while the ratio of GLD to SLV is above its mean of the past 756 daily bars, else bills.
- **Result:** Sharpe +0.41 against SLV's +0.32 from 2009 to 2026, with a drawdown of 54% against 76%; candidate.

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

## The result

The test: `scripts/backtest.py silver-cheap-against-gold`, on Yahoo's daily `SLV` and `GLD` bars, from 2009-05-04 to 2026-12-16 (4,434 periods), rebalanced monthly. The first three years of `SLV` went to the 756-bar window. Idle cash earned the three-month bill rate. It was run once, with the rule above.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.956 against the level 0.95, over one trial. But StepM does not reject a zero alpha at a family-wise error of 10%. After costs and tax, the mean excess over `SLV` bought and held is −0.000187 a period, and the maximum drawdown of 53.8% is over the cap of 50%. Against a random exposure of the same size, the rule's timing is at the 70.2nd percentile (p = 0.30), so the timing is not shown to be better than chance.

| Metric | Strategy, net | SLV bought and held |
| --- | --- | --- |
| Total | +333.0% | +209.7% |
| A year | +8.7% | +6.7% |
| Volatility | 21.5% | 32.1% |
| Sharpe ratio | 0.41 | 0.32 |
| Max drawdown | −53.8% | −76.3% |

The rule held `SLV` 66.1% of the time, in 12 spells. Costs were small, because the turnover is low.

**After the source.** The harness splits at 2019-12-31, the year of publication of Huang and Kilic (2019). Before it, the Sharpe ratio was 0.26 against `SLV`'s 0.24. After it, over 1,749 periods, it was 0.76 against 0.52. So the Sharpe ratio stayed above `SLV`'s after the source's date, but the mean excess per period was −0.003%, below zero.

**The thesis held on its own tests, but only on the Sharpe ratio.** The Sharpe ratio is above `SLV`'s over the full span and after 2019, which the thesis asked for. The drawdown is smaller, as the thesis expected. These readings, made after the test from the recorded series, show where the lead comes from. None of them is a trial or changes the verdict:

- **Held and out.** `SLV` earned about +16.0% a year in the periods held and +3.4% in the periods out. This points the way the thesis says, but silver's volatility is high, and the timing null puts the gap within chance (p = 0.30).
- **Year by year.** The rule was out of most of 2026, when `SLV` lost 40.1% (one day, 2026-01-30, lost 28.5%), and earned +2.4%. It lost to `SLV` in its two best years: 2010 (+30.6% against +82.5%) and 2025 (+64.5% against +144.7%). In a rally, silver gets dear against gold, so the rule leaves it early.
- **Lower risk, not a higher return a unit of exposure.** The excess over a buy and hold matched to the rule's exposure is about zero. Most of the gain in the Sharpe ratio comes from a lower volatility and from the 2026 fall, not from a premium in the months held.

So, as with `platinum-cheap-against-gold`, the gain came from the second channel of the thesis more than the first: the rule left silver when silver was dear against gold, and one of those times came before a large fall. Unlike the platinum unit, the timing does not beat a random exposure, and the return after costs does not beat `SLV`.

## What it did without

- **The paper's own text.** Only the abstract of Huang and Kilic (2019) was read, by an earlier unit. The paper is about gold, platinum and stocks. The use of a gold-to-silver ratio for silver, the sign, the three-year mean and the on-off gate are this thesis's.
- **A longer history.** `SLV` starts in 2006, and the window uses three years of it, so the test starts in 2009. The ratio moves slowly, so 17 years hold only a few independent swings of it. Spot silver and gold prices back to the 1970s would give more swings (`wanted`), but no registered dataset has them, and an unattended run does not add a source.
- **Silver futures.** `SI=F` is not used. Its unadjusted rolls would put jumps in the ratio (#464).

## Literature issues opened

None. The only source is covered by the open issue #2216 (Huang and Kilic 2019). No web search was made in this unattended run.
