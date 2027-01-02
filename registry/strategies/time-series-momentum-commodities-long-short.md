# Time-series momentum in commodity funds, long and short, in fixed risk slots

A revision of `time-series-momentum-etf` in the `time-series-momentum` family, drawn as `draw-1225183318` (commodities, monthly, revise). This thesis was written before any test.

## In brief

- **Claim:** Trend in commodity funds earns more when it is held long and short, because a short collects the roll cost that the fund's holder pays.
- **Rule:** Each month, hold each of GLD, SLV, USO, DBA, DBB and DBE long if its 252-day total return beats bills, else short, at 0.15 / σ / 6, capped at a sixth.
- **Result:** Sharpe +0.16 against buy and hold's +0.21 from 2005 to 2026, with a drawdown of 25% against 65%; rejected.

## What failed in `time-series-momentum-etf`

It is rejected. Its net Sharpe ratio is +0.31 against buy and hold's +0.53, and its DSR is 0.112 over 38 trials. Its write-up and later trials of the family give these causes:

1. **It shorts assets that pay their holder.** It sells SPY and TLT after a bad year, though stocks and long bonds have a positive mean return. `time-series-momentum-long-trend` is the same rule without the shorts, and its Sharpe ratio is higher, +0.42.
2. **The held assets share the whole book.** From 1994 to 2002, SPY was the only asset, long or short, at a gross of 1.
3. **The signal is a price return against zero.** Moskowitz, Ooi and Pedersen use the return over bills.
4. **Its worst loss came after a turn.** The trends of 2008 reversed from early 2009.

The family has tested long and short trend in bonds, in currencies and in crypto. Its five trials in commodities alone are all long only. So no trial has tested the short side in the one market where a short has a cost of its own to collect.

## The claim

In commodity funds, trend earns more over bills when it is held on both sides than it earned in the family's mixed book, and the short positions earn a positive return of their own.

## The mechanism

A fund that holds commodity futures doesn't earn the change in the spot price. When the curve is in contango, it sells a cheap near contract and buys a dear later one at each roll. Bhardwaj, Gorton and Rouwenhorst (2015) find that spot prices rose 9.42% a year from 2005 to 2014, while the futures returned 5.09%. A fund's rolls are also known in advance, and traders ahead of them earned 3.71% a year on a calendar spread (`goldman-roll.md`). The holder of the fund pays both costs. A short seller of the fund collects them.

Contango comes with full stocks and weak demand, which is also when prices fall for long. So a fund with a bad year is probably one that pays a roll cost, and the cost goes on while the stocks last. That gives the short side a reason to earn that a short in SPY or TLT lacks. The loser is the investor who holds the fund as an inflation hedge and doesn't watch the curve.

GLD and SLV hold metal, not futures, so they have no roll cost. They stay in the book because the sources trade them, and because leaving them out now would be a choice made with knowledge of gold's rise.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the sign of the past 12 months' excess return, with each position scaled to its own volatility, in 24 commodities among 58 contracts. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`: the short legs of the rule earn nothing significant across 55 assets. That is evidence against this thesis. The review asks that a trend test report its long and short legs apart, so this one does.
- Gorton and Rouwenhorst (2006) and its follow-up, reviewed in `docs/literature/commodity-futures-facts.md`: the gap between spot and futures returns.

**What was known before the test.** The family's long-only trials in these funds have Sharpe ratios from +0.14 to +0.26. `commodity-etf-mom-tom` held five of these six funds long and short for three days a month, and lost 7.4% a year. It paid for a full entry and exit each month, which this rule doesn't. `commodity-momentum` ranked four futures against each other, and lost heavily.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4, `data_through: 2026-12-10`). The other five funds have no report.

## The exact rule

At the start of each month, for each of GLD, SLV, USO, DBA, DBB and DBE:

- The signal is the total return over the last 252 weekday bars, with dividends reinvested, less the mean of the three-month bill rate (FRED `DTB3`) over its last 252 values, divided by 100.
- The position is long if the signal is above zero, and short if it is below.
- Its size is `0.15 / σ / 6`, where σ is the fund's annual volatility over the last 252 bars, capped at a sixth. Six is the number of funds, whether they are listed yet or not. The rest is in bills.

Parameters: `lookback: 252`, `vol_window: 252`, `percent: 100`, `zero: 0`, `target_vol: 0.15`, `one: 1`, `sixth: 0.1667`. The windows are the family's. The target of 15% is near the volatility of the calmest of the funds. So the book needs no leverage, and each fund carries about the same risk. Moskowitz, Ooi and Pedersen's 40% would put almost every fund at the cap, so oil and silver would carry most of the risk. No other value was tried. The benchmark is the default: buy and hold of the same six, and 1/N of them.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above +0.31, a drawdown shallower than 29%, and a gain on the short positions taken together. A pass of the deflated Sharpe ratio is unlikely after 38 trials, so the likely verdict is rejected.

Refuted if the net Sharpe ratio is at or below +0.31, or if the short positions together lost money before costs.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-commodities-long-short`, on Yahoo's prices from 2005-12-02 to 2026-12-24 (5,298 periods), with idle cash at the three-month bill rate. The spec was run once, as the thesis states it. The family now counts 39 trials, and every other member was rerun to count them. No member's verdict changed.

**Verdict label: rejected.** Three gating checks fail:

- **Deflated Sharpe ratio:** 0.036 against the level 0.95, over the family's 39 trials.
- **StepM:** it doesn't reject a zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the monthly Sharpe ratio over the bills is 0.015 below the benchmark's, with a one-sided p of 0.56. The mean excess over the benchmark is −0.000103 a period.

The figures in this table are net of costs and before UK tax. The tax rules here don't cover shorts, so this unit's side of the verdict is before tax too. The two siblings' figures come from their own records. The span of `time-series-momentum-etf` starts in 1994, so its figures aren't like for like.

| Metric | This trial, net | `time-series-momentum-long-commodities`, net | `time-series-momentum-etf`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- | --- |
| A year | +2.8% | +4.1% | +5.6% | +4.0% | +2.5% |
| Volatility | 8.4% | 11.8% | 12.4% | 18.8% | |
| Sharpe ratio | +0.16 | +0.24 | +0.31 | +0.21 | +0.13 |
| Max drawdown | −24.5% | −38.5% | −29.0% | −64.6% | −71.1% |

The mean gross exposure was 64.4%. Costs came to 17.7% of capital and took 18% of the Sharpe ratio before costs. The exposure null shifts the book's weights in time against each fund's returns (#4282), and gives a p of 0.28. So the timing beat 72% of random shifts, which is not enough to tell it from chance.

**The thesis is refuted.** It named a net Sharpe ratio at or below +0.31 as a refutation, and the Sharpe ratio is +0.16. The drawdown is shallower than 29%, as expected, but the book also carries less exposure than the parent's.

**The two legs.** Each figure is the sum, over the 21 years, of each position's weight times its fund's return over bills. It is before costs, which took 14.2% in all, and before the fee to borrow, about 1.3%.

| Fund | Long | Short |
| --- | --- | --- |
| GLD | +22.7% | −5.5% |
| SLV | +10.7% | −5.7% |
| USO | +1.4% | +4.8% |
| DBA | −1.0% | +0.7% |
| DBB | +2.0% | −0.4% |
| DBE | +7.6% | +6.0% |
| All six | +43.3% (t = 1.36) | +0.04% (t = 0.00) |

- **The shorts earned nothing.** Their sum is +0.04% before costs, so the second refutation, a loss before costs, was missed only by a hair. After costs and the borrow fee they lost money. This agrees with Huang, Li, Wang and Zhou, whose short legs earn nothing significant.
- **The split by roll cost has the sign that the mechanism says, and is too small to count.** Shorts in the four funds that hold futures made +11.2%, and shorts in the two that hold metal lost 11.2%. No short leg has a t-statistic above 1 in size, so chance explains the gap. A book without the metal shorts would be chosen from this table, with hindsight.
- **The shorts paid in the slow falls and gave it back at the turns.** They made 38.2% from 2013 to 2015 and 8.6% in 2008. They lost 8.4% in 2009 and 11.7% in 2016, and lost in each year from 2021 to 2026.
- **Gold carries the long leg.** GLD gave more than half of its gain, and it is the only leg with a t-statistic above 2, out of twelve.

**What did not change.** The worst loss ran from 2008-07-14 to 2013-01-07. The parent's worst loss came from the same turn, from early 2009. Fixed risk slots made the loss smaller, but a 12-month return still leaves a trend too late.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. The harness's split gives raw Sharpe ratios, not over the bills: +0.41 against the benchmark's +0.38 before 2010, and +0.37 against +0.28 after it, over 4,271 periods. The mean excess over the benchmark after 2009 was −0.007% a period, so the edge in return did not hold.

**What the family now shows.** The rule has been tried with shorts in bonds, currencies, crypto, commodities and a mixed book. Every one of these trials is rejected. A next revision should not add shorts again without a signal that reads the cost of the roll itself.

## What it did without

- **The slope of each futures curve.** The rule guesses at contango from a fund's bad year. No registered dataset gives the next contract's price, so the test can't say whether the shorts were in funds that paid a roll cost. The spec asks for back-adjusted futures with the next contract under `wanted`.
- **Breadth.** Six funds stand in for the source's 24 commodities, and USO and DBE both hold crude oil. GLD is alone until SLV and USO list in 2006, and the other three list in 2007.
- **Each fund's own borrow fee.** Shorts pay the default 0.20% a year (#554).

## Literature issues opened

#4319 asks for a full review of Bhardwaj, Gorton and Rouwenhorst (2015), which `docs/literature/commodity-futures-facts.md` reads only in part. The other sources are reviewed already.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.79% | +2.84% |
| Sharpe ratio, net | +0.159 | +0.166 |
| Maximum drawdown | -24.5% | -24.5% |
| Costs, of capital | 17.7% | 16.0% |
| Deflated Sharpe ratio | 0.030 | 0.032 |

The verdict does not change.
