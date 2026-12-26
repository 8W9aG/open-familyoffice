# Buy back the covered call once it is deep in the money

Draw `draw-1226181611`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A covered call that is deep in the money earns nothing more, so its seller should buy it back.
- **Rule:** Each day, hold `CBOE-BXM`, but `SPY` alone while it is over one standard deviation above the call's strike.
- **Result:** Sharpe +0.50 against CBOE-BXM's +0.43 from 2002 to 2026, with a drawdown of 42% against 40%; candidate.

## The claim

Hold the S&P 500 with a one-month at-the-money call sold each month. When the index is more than one standard deviation above the strike, buy the call back and hold the stocks alone. Sell a new call at the next monthly expiry. This earns a higher net Sharpe ratio than the covered call held all the time.

## The mechanism

A covered call pays its seller for two things: the stock risk that is left, and the volatility that is sold.

- **At the strike, both are there.** The call's delta is about one half, and its gamma is at its highest. The seller holds half of the stock risk and all of the volatility premium.
- **Deep in the money, both are nearly gone.** The call moves almost one for one with the index, so the stocks and the call cancel. Little time value is left to earn. The position is close to a bill with a jump risk: it earns nothing from a rise and still loses in a large fall.
- **So the capital is idle.** With the call bought back, the same stocks earn the equity premium again until the next expiry.
- **Who is on the other side.** Investors who sell calls for income mostly hold them to expiry, as the index's rule does. They leave the capital idle after each strong start to a month.

The rule acts on one side only. Far below the strike, the call is nearly worthless, and the covered call already moves like the stocks. A switch there would cost money and change little.

Against it:

- **It buys after a rise.** The rule adds stock exposure when the index has risen fast in a few weeks. If such rises tend to reverse, the rule loses.
- **The timing may have no pay.** Israelov and Nielsen find that a covered call's changing stock exposure has 26% of its risk and a return with a t-statistic of 0.4. If the exposure lost deep in the money was not missed, adding it back earns little.
- **More stock is more risk.** A higher return can come only from more stock on average. So the test must also compare the rule with a fixed mix of the two that holds as much `SPY`.
- **Costs.** Each switch pays a spread.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It splits the covered call into passive equity, short volatility and equity timing, and hedges the timing each day with futures. It doesn't test buying the call back. That step is mine.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium that the seller of S&P 500 volatility earns.

**Hindsight.** I read the write-ups of the registry's other covered-call units before this thesis. I know that `CBOE-BXM` trailed `SPY` by about four points a year from 2002 to 2026, so a rule that holds more stock has a better return in this sample. `put-write-model-delta-hedged` is the nearest unit. It hedges the drift of the delta each week, and its long in `SPY` after a rise gained 0.6% a year. That is the same side as this rule, on most of the same years. So this test is not independent of it.

**What I counted first.** Before I fixed the rule, I counted how often its signal is true, from `SPY`'s closes, the VIX and the expiry calendar. It is true on 16% of days, with about 17 switches a year. I computed no return. I counted one threshold only, the one below.

## What the dependency graph says

Neither `CBOE-BXM` nor `SPY` has a report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` names neither. So this thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM` and `SPY`. **Benchmark:** `CBOE-BXM` bought and held.
- **Rebalance:** daily, on daily bars. All in one of the two, always.
- **The strike, K:** `SPY`'s close on the latest monthly expiry, from `market.expiry` in `macro-calendar`. The index sells its call on that day, at the money.
- **The time left, T:** the weekdays to the next expiry, from `market.ahead`, over 252.
- **The volatility, σ:** the last `VIXCLS` that is public, over 100.
- **Condition:** hold `SPY` while ln(S / K) is above σ√T, where S is `SPY`'s last close. That is one standard deviation, a call delta of about 0.84. Otherwise hold `CBOE-BXM`. On the day of an expiry, hold `CBOE-BXM`, because the index sells its new call that day.
- **Timing:** the rule reads the closes to the day before, and trades at the day's close.
- **Parameters:** the threshold of one standard deviation is a convention. The others are facts of the calendar or of units. I tune none of them, and this draw will try no other value.
- **Costs:** the registry's spread of each ticker and the index's monthly roll cost.
- **Sample:** from 2002, when the daily values of `CBOE-BXM` start.

## The result expected, and what refutes it

I expect `SPY` on about 16% of days, a return a year of up to one point more than `CBOE-BXM`, and a slightly higher volatility. I expect a small gain in the Sharpe ratio at best. I don't expect `paper trade`.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXM` held.
- The net Sharpe ratio is at or below that of a fixed mix of `SPY` and `CBOE-BXM` with the rule's own average share of `SPY`.
- On the days when the rule holds `SPY`, `SPY` returned no more than `CBOE-BXM` on average, before costs.
- The beta of `CBOE-BXM` to `SPY` on those days is above 0.4. The call would then not have cancelled most of the stocks, and the mechanism would be wrong.

## The test

I ran `uv run python scripts/backtest.py covered-call-lift-deep-in-money` once, on 2026-12-26, on daily bars from 2002-05-02 to 2026-12-24 (6,203 periods). It charges the spreads and the monthly roll cost. It is one trial, in a family of its own. No parameter changed after the thesis.

I rebuilt the signal from the stored closes, the VIX and the expiry calendar, with no code from the interpreter. It agrees with the record on 6,199 of the 6,200 days that I could check. The other day has the index 0.94 standard deviations above the strike.

## The result

**Verdict: `candidate`. None of the thesis's four refutations came true, but the gain is small, and UK tax removes it.** The deflated Sharpe ratio passes, at 0.994 against the level 0.95 over one trial. StepM rejects a zero alpha against bills. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.103 below that of `CBOE-BXM` held (one-sided p 0.998).
- **Shared pool:** it does not qualify. Against random times with the same exposure, p is 0.20.

The first two columns are the harness's record. I ran the other three in the harness's own simulator, on the same days. The fixed mix holds 15.6% in `SPY`. All figures are net of costs and before UK tax, except the last row.

| 2002 to 2026 | The rule | `CBOE-BXM` held | Fixed mix | Equal shares | `SPY` held |
| --- | --- | --- | --- | --- | --- |
| Total | +470.9% | +322.4% | +369.3% | +529.4% | +890.7% |
| Return a year | +7.3% | +6.0% | +6.5% | +7.8% | +9.8% |
| Volatility | 14.5% | 13.7% | 14.3% | 16.0% | 19.0% |
| Max drawdown | −41.9% | −40.3% | −42.7% | −48.0% | −55.4% |
| Sharpe ratio over the bills, my computation | +0.44 | +0.37 | +0.39 | +0.44 | +0.49 |
| Return a year after UK tax, my computation | +2.0% | +6.0% | +6.3% | +7.3% | +9.5% |

The record's Sharpe ratios are +0.50 and +0.43. They don't subtract the bills' return.

**Did the thesis hold?** Before tax, yes, on each test that it fixed:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXM` held | Yes, by 0.07 (95% interval −0.06 to +0.19) |
| Sharpe ratio above that of the fixed mix | Yes, by 0.05 (−0.06 to +0.15) |
| `SPY` returned more on the days that the rule held it | Yes, 4.5 bp a day more, with a standard error of 2.1, over 971 days |
| Beta of `CBOE-BXM` below 0.4 on those days | Yes, 0.19, against 0.70 on the other days |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. Both hold zero, so this is weak evidence. The rule is also no better than equal shares of the two, and worse than `SPY` alone.

**What I expected and what came.** The rule held `SPY` on 15.7% of days and switched 424 times, 17 a year, as I counted before the test. I expected up to one point a year more than `CBOE-BXM`, and it was 1.3 points before tax.

## Where the gain came from

These are my own computations. They chose nothing in the rule.

**The call did cancel the stocks.** On the days in `SPY`, `CBOE-BXM` lost 1.5 bp a day over the bills, before costs. `SPY` earned 3.0 bp, less than the 3.8 bp of the other days. So the stocks were not better than usual after a rise. The covered call was worse than idle.

**More than half of the gain is on expiry days.** The rule still holds `SPY` through the day of the expiry, and returns to `CBOE-BXM` at its close.

| Days in `SPY` | Days | `SPY` less `CBOE-BXM`, a day | Standard error | Sum |
| --- | --- | --- | --- | --- |
| The day of an expiry | 167 | +13.8 bp | 4.3 bp | +23.1% |
| All other days | 804 | +2.6 bp | 2.5 bp | +20.6% |

- **A probable reason.** The index's call settles at the opening quotation on the third Friday, and the index sells its next call later that day. Israelov and Nielsen find that stocks have fallen on average between the two, and that this costs the index about a point a year. A call deep in the money takes the gain of the night, and the seller then holds the stocks with no call. I have no opening prices of the index here, so I did not test this.
- **What it means for the thesis.** I did not name this effect. With `CBOE-BXM` held on those days instead, the Sharpe ratio before costs falls from 0.48 to 0.42, against 0.38 for `CBOE-BXM`. The part that the thesis did name, the equity premium earned on idle capital, is one standard error above zero.

**A few spells carry the rest.** The rule was in `SPY` in 212 spells and gained in 112 of them. 83 spells lasted two days or fewer. The five best spells made 23 points of a net sum of 33. The best was in April 2020 (+6.8 points), and the worst in June 2022 (−4.2 points), when the index fell back at once.

By span, the Sharpe ratio over the bills:

| Span | The rule | `CBOE-BXM` | Fixed mix | `SPY` |
| --- | --- | --- | --- | --- |
| May 2002 to 2007 | +0.48 | +0.44 | +0.40 | +0.32 |
| 2008 to 2009 | −0.22 | −0.12 | −0.14 | −0.18 |
| 2010 to 2014 | +0.82 | +0.63 | +0.69 | +0.96 |
| 2015 to 2019 | +0.83 | +0.61 | +0.64 | +0.78 |
| 2020 to 2026 | +0.40 | +0.36 | +0.41 | +0.61 |

The rule lost in 2008 and 2009, when a fast rise was often a rally in a falling market. From 2020 it is no better than the fixed mix.

**After the source's sample,** from 2015, the record gives +0.83 against +0.75 for `CBOE-BXM`. Up to 2014 it gives +0.51 against +0.46. The edge did not fade.

## Why the tax is so large

The rule's tax takes 5.3 points a year. `CBOE-BXM` held sells nothing, so it pays no tax in the run. Three facts of the harness's model add up:

- **Each switch sells the whole position.** The harness trades tickers. So it sells the covered call, stocks included, and buys `SPY`.
- **A gain on `SPY` is taxed as income.** `offshore_funds` lists `SPY` as a fund without HMRC's reporting status.
- **Losses don't offset it.** A capital loss, such as one on `CBOE-BXM`, gives no relief against such a gain.

A trader who holds the stocks and buys back only the call would not sell the stocks. Their tax would be on the option alone. So the harness probably overstates the tax of the idea, and by how much is not known. The costs took 0.6% a year, against 0.2% for `CBOE-BXM` held.

## What it did without

- **The call's own quotes.** The spread is a mean over many rolls of calls at the money. A call deep in the money has a wider spread, so the real cost of the purchase is probably higher. The `wanted` entry would measure it.
- **A trade in the call alone,** as the section on tax says. It needs single options (#482).
- **The index's strike.** `SPY`'s close on the expiry stands for it. The index sets its strike earlier that day.
- **A VIX for the days that are left.** The VIX covers 30 days, and most of the spells start with fewer.
- **The years before 2002.** The daily values of `CBOE-BXM` start in March 2002.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. No new source was read: this was an unattended run.
