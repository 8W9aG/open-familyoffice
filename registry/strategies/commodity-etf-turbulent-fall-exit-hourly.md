# Gold, silver and crude oil ETFs, each sold only while it is turbulent and falling, hourly

## In brief

- **Claim:** GLD, SLV and USO do better than the three held when each is sold only while it is both turbulent and falling.
- **Rule:** Each hour, hold the three at 1/σ weights over a year, with a fund's share in bills while its volatility is high and its quarter is down.
- **Result:** Sharpe +0.43 against buy and hold's +0.30 from 2005 to 2026, with a drawdown of 56% against 59%; candidate.

## The claim

A book of GLD (gold), SLV (silver) and USO (front-month WTI crude oil futures) earns a higher Sharpe ratio than the three bought and held, and a smaller drawdown, when it does two things. It weights each fund by the inverse of its volatility over a year. And it moves a fund's share to bills only while that fund is both turbulent and falling, never because it is turbulent alone.

## Why this revision

This revises `commodity-etf-vol-target-hourly` (`family: commodity-etf-vol-target-hourly`), for `draw-1225125245`. The parent held the three in equal shares and scaled the whole book to a 12% volatility on a week of hourly bars. It was rejected: a Sharpe ratio of +0.25 against buy and hold's +0.30, and a drawdown of 56% against 59%. Its write-up points to three causes, and each part of this rule answers one:

- **The scale sold in rallies too.** The write-up says that gold's volatility often rises when its price rises, so the scale cut some of its gains. Here, a fund is cut only when its price is also lower than a quarter earlier.
- **The scale acted on the whole book.** A turbulent week in crude oil cut gold as well. Here, each fund's state is its own, and a cut fund's share goes to bills, not to the other two.
- **The equal share kept a third of the book in USO,** and bought more as it fell. Here, the share is proportional to 1/σ over a year, so the most volatile fund holds the least.

The volatility target is gone. So two things change from the parent, the weights and the reason to cut, and one result can't tell which of them made a difference.

## The mechanism

Harvey et al. (2018) explain why scaling by volatility helps stocks: volatility rises after losses, so the scale sells after losses, which works like momentum. Commodities have no such steady link, so a scale sells about as often after gains, and they find no gain in the Sharpe ratio. This rule puts the missing link in by hand. It acts on volatility only when the price has fallen.

A commodity can fall for months in a glut, because supply takes long to close. Producers must keep selling, and holders with borrowed money are forced out as the volatility raises their margin. While that lasts, a fund that holds futures falls and also pays to roll them. A turbulent rise is different: it is often a shortage, or a flight to gold, and the rule keeps it. The ones who lose are the holders who keep buying a falling fund back to a fixed share.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018. It gives the mechanism, not this rule.
- **Moskowitz, Ooi and Pedersen (2012)**, `docs/literature/time-series-momentum.md`, for trends in a market's own past return.
- **Gorton and Rouwenhorst (2006)**, `docs/literature/commodity-futures-facts.md`, on the roll yield, which turned negative in later years.

## What I knew before the test

This rule comes from hindsight, so its test is weaker than a new idea's:

- The parent's write-up reads the full span to December 2026.
- `commodity-gold-rotation-spy-volatility-hourly` split the same three funds by the volatility of **SPY** after its test. In turbulent bars, USO lost 31% a year and gold rose. I read that split. This rule reads each fund's own volatility and not SPY's, but the two overlap in 2008 and 2020.
- `time-series-momentum-long-commodities` and `commodity-etf-trend-filter` hold commodity funds by trend alone. Both are rejected, with Sharpe ratios of +0.24 and +0.21. So a trend by itself is not enough.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD. SLV and USO have no report. This rule uses no edge. The same section says that gold's mean return was not negative in its most turbulent market condition, which agrees with keeping gold in a turbulent rise.

## The exact rule

- **Tickers:** GLD, SLV and USO, on hourly bars from `alpha-vantage-intraday`.
- **Shares:** each hour, weights of 1/σ, from each fund's last 1,764 hourly returns (252 sessions of 7 bars), that sum to 1. A held share stays while its target is within 25% of it.
- **Turbulent:** the volatility of a fund's last 35 hourly returns (a week), over that of its last 1,764, less 1. The state starts when this is above 0.25. It ends when it is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **Falling:** the fund's close is below its close 441 bars (63 sessions) before.
- **The cut:** while a fund is turbulent and falling, its share is 0 and that money is in three-month Treasury bills. The other two keep their shares.
- **Parameters:** `short: 35` and `buffer: 0.25` are the parent's. `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147` are those of `commodity-gold-rotation-spy-volatility-hourly`. `quarter: 441` is a round number. None is fitted, and no other value was tried.
- **Benchmark:** GLD, SLV and USO bought and held.

## The result expected, and what refutes it

Expected: a drawdown well below 59%, because the book holds less USO, and a Sharpe ratio a little above buy and hold's. Much of any gain may come from the weights, which hold more gold in a span when gold rose the most.

Any one of these refutes the thesis:

- The Sharpe ratio after costs is at or below buy and hold's.
- The largest drawdown is not smaller than buy and hold's.
- The exposure null does not support the timing (p above 0.10). Then the weights did the work, and the cut did not.

## The result

I ran the spec with `scripts/backtest.py commodity-etf-turbulent-fall-exit-hourly --family`, on 37,136 hourly bars from 2005-11-17 to 2026-12-24. The figures come from `backtests/commodity-etf-turbulent-fall-exit-hourly.json`. They are net of costs and before UK tax.

| | This unit | The three bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +8.2% | +6.2% | +2.3% |
| Volatility a year | 17.5% | 22.2% | — |
| Sharpe ratio | +0.43 | +0.30 | +0.13 |
| Largest drawdown | 55.6% | 59.2% | 78.1% |

- **Verdict label: candidate,** by a small margin. The deflated Sharpe ratio is 0.953 against the level 0.95, over the family's 2 trials. StepM rejects a zero alpha.
- **After costs and UK tax, it doesn't beat the benchmark.** Its monthly Sharpe ratio over bills is 0.01 below buy and hold's (p = 0.63).
- **The drawdown is over the cap of 50%.** It ran from April 2011 to December 2015, the same fall as buy and hold's. The unit lost 26.6% in 2015, when buy and hold lost 14.5%. It gained most on buy and hold in 2008 (−0.2% against −23.3%) and in 2026 (−1.5% against −25.4%).
- **Costs** take 9% of the Sharpe ratio before costs. The mean gross exposure is 89%.
- **Factors.** Against the Fama–French five factors and momentum, its alpha is +0.070 ± 0.038 a year, which is 1.8 standard errors. Its loading on momentum is 0.12.
- **After the source.** Up to 2017-12-31, the Sharpe ratio is +0.41 against +0.24. After it, it is +0.70 against +0.58, but the mean excess over the benchmark is slightly below zero.
- **The parent,** rerun with 2 trials in the family, is still rejected, with a Sharpe ratio of +0.25.

## Did the thesis hold?

**By the letter of its three tests, yes. But the third test was the wrong one, and the claim about the cut has little support.**

The Sharpe ratio is above buy and hold's, the drawdown is smaller by 3.6 points, and the exposure null gives p = 0.094, under the 0.10 that I set. I set that third test to separate the cut from the weights. It can't do that: the null holds the *benchmark* on random dates, so better weights lower its p-value as well as good timing does.

So I split the result after I saw it. This is a diagnosis in hindsight, not a test. It replays the rule on the same hourly closes, from May 2007, when all three funds have a year of bars, and before costs. With the cut, its returns have a correlation of 0.999 with the record's.

| Book, before costs | Sharpe ratio | Largest drawdown |
| --- | ---: | ---: |
| Equal weights, no cut | +0.26 | 71% |
| Equal weights, with the cut | +0.38 | 63% |
| 1/σ weights, no cut | +0.34 | 58% |
| 1/σ weights, cut when turbulent alone | +0.31 | 47% |
| **1/σ weights, cut when turbulent and falling (this unit)** | **+0.45** | **54%** |

The cut adds about 0.10 to the Sharpe ratio with either set of weights. A cut on turbulence alone, which is closer to the parent's idea, adds nothing. But the gain comes from one fund. These are mean returns a year in each state, with one standard error in brackets:

| Fund | Turbulent and falling: the rule sells | Turbulent, not falling | Not turbulent |
| --- | ---: | ---: | ---: |
| GLD | +17% (20) | +17% (13) | +7% (4) |
| SLV | +26% (31) | +11% (29) | +9% (7) |
| USO | −51% (36) | +70% (38) | +4% (8) |

- **USO behaves as the mechanism says,** at 1.4 standard errors.
- **Gold and silver don't.** They rose, on average, in the hours when the rule had sold them. Neither figure is reliably above zero, but neither gives a reason to sell.
- **The timing isn't proven.** I moved all the cuts together to 2,000 random dates and kept the weights. The real cuts saved 0.8% a year, and 15% of the random dates did at least as well (p = 0.15). That is over the 0.10 that I set for the timing.

So most of what can be relied on is the choice of weights: less USO and more gold, in a span when gold rose the most. The cut is worth a further look for crude oil only. A rule that cuts only USO rests on this split, so it would be a new trial in this family, and it would need data from after December 2026 to be a fair test.

## What it had to do without

- **Proof from new data.** The rule comes from the parent's results on the same span, as the thesis says. The deflated Sharpe ratio counts the family's 2 trials, but not the other commodity units that I had read.
- **Two changes in one trial.** The weights and the cut changed together, so only the split above tells them apart.
- **SLV and USO before 2007.** Both listed in 2006, and a fund needs a year of bars before it has a weight. Until then, the book holds GLD alone, while buy and hold adds each fund when it lists.
- **No quoted spread for USO.** It pays the range estimate from its hourly bars. The `wanted` entry asks for the issuer's figure.

## Literature issues opened

None. Harvey et al. (2018), Moskowitz et al. (2012) and Gorton and Rouwenhorst (2006) have pages in `docs/literature/`. Issue #3343 already asks for a review of Baur (2012), on gold's volatility after gains and losses.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +8.16% | +8.18% |
| Sharpe ratio, net | +0.432 | +0.433 |
| Maximum drawdown | -55.6% | -55.6% |
| Costs, of capital | 43.2% | 41.5% |
| Deflated Sharpe ratio | 0.953 | 0.954 |

The verdict does not change.
