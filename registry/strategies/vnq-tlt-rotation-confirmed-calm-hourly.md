# REITs in a calm that prices confirm, long Treasuries in turbulence, hourly

Draw `draw-1230003837`: a revise draw for [`vnq-tlt-rotation-spy-volatility-hourly`](vnq-tlt-rotation-spy-volatility-hourly.md). This thesis was written before any test of the revision.

## In brief

- **Claim:** A calm that is measured against a crisis year can be false, and a falling REIT price shows that it is.
- **Rule:** Each hour, hold VNQ while SPY is calm, unless the year is unusually volatile and VNQ is falling; else TLT if it hedges stocks, or bills.
- **Result:** Sharpe +0.50 against buy and hold's +0.29 from 2005 to 2026, with a drawdown of 31% against 38%; candidate.

## What failed in `vnq-tlt-rotation-spy-volatility-hourly`

That unit holds `VNQ` (US real estate investment trusts) while US stocks are calm. In turbulence it holds `TLT` (long-term Treasuries) if they hedge stocks, and bills if not. It is a `candidate`, with a Sharpe ratio of +0.53 against +0.30. But its thesis was refuted: it claimed a smaller drawdown than the benchmark's, and got 48% against 38%.

The whole drawdown ran from 17 December 2008 to 6 March 2009. The rule calls the market calm when a week's volatility is not above the year's. By 2009 the year held the autumn of 2008, so its volatility was very high. A violent week looked calm beside it. The rule bought `VNQ` and lost 43% in nine weeks.

## The claim

A calm that is measured against a crisis year can be false. A falling price shows that it is false. So a rule that ignores such a calm while `VNQ` is falling has a smaller drawdown than the old rule and than the benchmark, and keeps a higher Sharpe ratio than the benchmark.

## The mechanism

- **The yardstick stretches.** The year's volatility is a fair yardstick in most years. After a crash it is not. The rule can see this, because the year's volatility is then above the five-year volatility.
- **Forced selling shows in the price.** While funds and leveraged owners must still sell, `VNQ` keeps falling below its recent mean, although each week is no worse than the last. When the selling ends, the price goes back above the mean. The buyers who trust the first quiet week lose to those who wait.
- **Why not a plain volatility floor.** `vnq-vol-target-hourly` cuts `VNQ` whenever its volatility is high. It missed most of the recovery of 2009, because volatility was still high then. The price test lets the rule back in while volatility is high, once the fall has stopped.

**What speaks against it.** A price test over a month trades more, and can sell at a low before a rebound. The years after 2020 have a high year's volatility and many short falls, so the test can cost money there.

**Hindsight.** I know that the old rule lost its money early in 2009, and I built this test for that loss. So a smaller drawdown in that window is close to certain, and it is weak evidence. The evidence that counts is what the test does in the other windows where it acts. `VNQ`'s path in those years is also known in outline from its ticker report. A fair count of trials is at least four: the commodity, high-yield and `VNQ` units with this volatility state, and this one. The harness counts two, those in the family.

## The sources

No paper states this rule. These sources bear on it:

- **Moskowitz, Ooi and Pedersen (2012)**, [`docs/literature/time-series-momentum.md`](../../docs/literature/time-series-momentum.md): a market's own past return predicts its next one, over 1 to 12 months. The page also records that the rule lost sharply from March to May 2009, as the crisis ended. That is the risk here too.
- **Harvey et al. (2018)**, [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md): volatility rises after losses, so less exposure in volatile times works like momentum in stocks and credit. The paper does not test REITs.
- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`docs/literature/flights-to-safety.md`](../../docs/literature/flights-to-safety.md): bonds beat stocks on days of flight to safety, which cluster when stocks are under stress.

The direct source is the record of the old unit, which read the data to 2026-12-28. The spec's `source` names it with that `sample_end`, so the backtest has no bar after it.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The volatility state,** unchanged: the volatility of `SPY`'s last 35 hourly returns over that of its last 1,764, less 1. Turbulence starts above 0.25. It ends at or below 0, or when the last bar above 0.25 is 147 bars old.
- **The stretched yardstick,** new: the volatility of `SPY`'s last 1,764 hourly returns is above that of its last 8,820 (five years).
- **The falling price,** new: `VNQ` is falling from when it is more than 3% below the mean of its last 147 bars (a month) until it is back at that mean, or until the last bar past the 3% line is 147 bars old.
- **A false calm** is a calm state with a stretched yardstick and a falling `VNQ`. The rule treats it as turbulence.
- **The book:** `VNQ` at 100% in a true calm. Otherwise `TLT` at 100% if its hourly returns moved against `SPY`'s over the last 147 bars, else bills.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147` are the old unit's. `cycle: 8820` is five years of bars. `fall: 0.03` is the line that `vnq-tlt-selloff-cause-hourly` uses for a fall. I run this one version only.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a drawdown near 35%, and a Sharpe ratio near the old unit's +0.53.

The thesis is refuted if the largest drawdown is not smaller than both the old unit's and the benchmark's, or if the net Sharpe ratio is at or below the benchmark's. If both hold, but the false calms outside December 2008 to March 2009 did not have a lower return for `VNQ` than for what the rule held in its place, then the mechanism is not supported, and the gain is one repaired event. I expect the check after costs and UK tax to fail, as it did for the old unit.

## The result

The figures come from the record, on 38,587 hourly bars from 2005-01-14 to 2026-12-28. The returns are net of costs and before UK tax. Dividends are net of the tax withheld at source. The old unit's column is its own record, cut to the same bars.

| | This unit | The old unit | The two bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: | ---: |
| Return a year | +8.7% | +11.0% | +4.9% | +3.7% |
| Volatility a year | 17.6% | 19.3% | 12.7% | — |
| Sharpe ratio | +0.45 | — | +0.30 | +0.20 |
| Largest drawdown | 33.3% | 47.9% | 37.8% | 42.6% |

- **Verdict label: candidate.** The deflated Sharpe ratio is 0.976 against the level 0.95, over 2 trials. StepM rejects a zero alpha.
- **It fails the check after costs and tax, so it is not a paper trade.** Its monthly Sharpe ratio over bills is 0.014 below the benchmark's, with a one-sided p of 0.60 against the level 0.10. The old unit's was 0.026 above.
- **The timing.** No random exposure in the exposure null did as well (p = 0.001).
- **Costs.** They take 14% of the Sharpe ratio before costs. They took 9% for the old unit.
- **Factors.** The alpha against the five factors and momentum is +7.4% a year, with a standard error of 3.7%.
- **After the source.** No bar follows 2026-12-28.

### A first run that did not test the thesis

I ran the harness twice. The first spec wrote the five-year volatility as `volatility(ticker(SPY), cycle)`. That counts the bars of the fund that the rule scores, not those of `SPY`. `VNQ` has 8,820 bars only from 15 October 2009, so the rule could not hold `VNQ` before then. That run started in August 2007 and gave a Sharpe ratio of about 0.49 and a drawdown of 26%. The low drawdown came from the missing `VNQ`, not from the rule.

The second spec reads `SPY`'s own bars with `series(alpha-vantage-intraday.SPY, Close)`, as the thesis says. No parameter changed. Before the second run, I compared its holdings with a separate rebuild of the rule at 85 times, and all 85 agreed. The record is the second run. I had seen the first result by then.

## Did the thesis hold?

**The claim held, but the mechanism did not.** The drawdown is smaller than both the old unit's and the benchmark's, and the Sharpe ratio is above the benchmark's. The thesis also set a test of the mechanism, and the rule fails it.

That test asks what `VNQ` did in the false calms, against what the rule held in its place. I rebuilt the rule from the raw bars, before costs and without dividends. The means are simple returns a year, with one standard error in brackets.

| False calms | Bars | VNQ | TLT or bills | VNQ less the other |
| --- | ---: | ---: | ---: | ---: |
| 17 December 2008 to 6 March 2009 | 211 | −256% (226) | −38% | −218 points (261) |
| All others | 1,909 | +43% (27) | −14% | +57 points (31) |

- **Outside the window that I built it for, the test did harm.** `VNQ` beat the other holding there by 1.8 standard errors. The test helped in only 8 of those 36 spells, and cost a mean of 1.7 points a spell, with a standard error of 0.9.
- **The repair cost more than it saved.** Added up without compounding, the test gained 26 points inside the window and lost 62 points outside it.
- **It missed the recovery.** From 7 March to the end of 2009 this unit made 31%, where the old one made 116%. The thesis named this risk.
- **It did not stop the fall.** The unit still lost 23% from 17 December 2008 to 6 March 2009, against the old unit's 43%. Its drawdown ran on to 1 April 2009.

These totals come from the two records.

| Period | This unit | The old unit | Benchmark |
| --- | ---: | ---: | ---: |
| 2005 to 2006 | +31% | +31% | +33% |
| 2007 to 2009 | +24% | +46% | −15% |
| 2010 to 2017 | +125% | +149% | +106% |
| 2018 to 2026 | +72% | +109% | +23% |
| 2022 alone | −13% | −20% | −29% |

The new unit is behind the old one in each span of years after 2006, and level with it before, when the test never acted. In 2022 it lost less than the old unit.

**What this says about `VNQ`.** After a volatile year, a `VNQ` price 3% below its monthly mean was more often the start of a rebound than of a further fall. That fits the short-term reversal in section 4 of the ticker's report. It is also a split found after the test, so a rule that buys those falls would be a new trial with hindsight.

**How much to trust the label.** The harness counts two trials, and a fair count has at least four. The only part of this unit that works is the part it shares with the old unit. I would not prefer it to the old one: it trades about 2.3 points of return a year for a smaller loss in one crisis. I would not revise this family with another filter for early 2009.

## What it had to do without

- **The spread of `VNQ`.** The harness estimates it from hourly ranges. The spec lists quoted spreads under `wanted`. This unit switches more than the old one, so the estimate matters more.
- **A second property crash.** The repair was built for the one deep fall in the sample, so no other event can confirm it.
- **`VNQ` in most of 2005.** The year's volatility of the old rule still counts `VNQ`'s own bars, which start in October 2004. So the rule can't hold `VNQ` until about October 2005.
- **Clean bars.** The harness warns of 13 suspect moves in `VNQ`'s bars, 32 in `TLT`'s and 13 in `SPY`'s. These warnings do not change the verdict, and I did not check each move.

## Literature issues opened

None. Each source has its page in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +8.72% | +9.69% |
| Sharpe ratio, net | +0.454 | +0.504 |
| Maximum drawdown | -33.3% | -30.8% |
| Costs, of capital | 108.1% | 56.3% |
| Deflated Sharpe ratio | 0.976 | 0.988 |

The verdict does not change.
