# Sell calls on stocks, but buy puts while banks tighten more and more

Draw `draw-0102102349`: a revise draw for a quarterly strategy in the options market, on `covered-call-lending-standards-trend`. I commit this thesis before any test. It is the fourth trial of the family `covered-call-lending-standards`.

## In brief

- **Claim:** While banks tighten loan standards more and more, a bought put on stocks beats a sold call, and the sold call is better the rest of the time.
- **Rule:** Each quarter, hold `CBOE-PPUT` while the Fed survey's net tightening is above zero and has not fallen, else `CBOE-BXMD`.
- **Result:** Sharpe +0.56 against CBOE-BXMD's +0.60 from 1990 to 2026, with a drawdown of 47% against 47%; candidate.

## What failed in the unit that this revises

`covered-call-lending-standards-trend` holds `CBOE-BXMD`, the S&P 500 with a one-month 30-delta call sold each month. It moves to Treasury bills when the Federal Reserve's survey of loan officers (`DRTSCILM`) shows net tightening and the index has lost over 252 days. It failed two of its four tests: the Sharpe ratio was below the benchmark's without the crisis of 2007 to 2009, and after 2009. Its write-up gives two causes:

1. **Bills missed each rebound.** In five of the six spells in bills, `CBOE-BXMD` beat bills, by up to 16 points.
2. **The trend confirmed too late.** The yearly return turned negative only near the low. In 2020 the rule took the whole 32% fall, and then left.

The third trial, `covered-call-credit-six-month`, only shortened the trend to 126 days. It also failed after 2009.

This revision removes both causes:

- **The exit stays in stocks.** It goes to `CBOE-PPUT`, the S&P 500 with a one-month put bought each month, 5% below the market. That index has a floor each month and no cap on a rebound.
- **No price trend.** The survey alone decides, by its level and its direction. The rule leaves the covered call while banks tighten on net and the share has not fallen. It returns as soon as the share falls.

## The claim

At the start of each quarter, hold `CBOE-PPUT` while net tightening is above zero and no lower than in the survey before. Otherwise hold `CBOE-BXMD`. From 1990 to 2026 this earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, with a smaller maximum drawdown. The gain also holds without 2007-07-01 to 2009-12-31, and after 2009.

## The mechanism

- **Tighter credit comes before weaker output.** Lown and Morgan (2006) find that shocks to lending standards go with falls in business loans and in output. So the chance of a large fall in stocks should be higher while tightening builds.
- **A sold call is the wrong side then.** A covered call keeps nearly all of a fall and gives up most of a sharp rise. Large moves in either direction hurt it. A bought put gains from a large fall and leaves the rise open.
- **When tightening fades, the sold call is the right side again.** Fear is still in option prices, and the risk is falling. Israelov and Nielsen (2015) find that the short-volatility part of a covered call earns a premium.
- **Who loses.** The seller of index puts who prices them from recent calm and does not read a quarterly survey. Also the seller of calls who keeps selling through a credit contraction.

Against it:

- **Index puts are dear on average.** A rule that buys them pays the premium that the covered call earns. Option sellers can read the survey too.
- **A monthly put does little in a slow fall.** Each new put is struck lower, so the index can lose about 5% a month before its cover starts. The falls of 2000 to 2002 and of 2022 were slow.
- **The two indices differ in their exposure to stocks.** So the rule can win or lose from the direction of stocks, and not from the price of options.
- **Neighbours failed.** `option-side-nonfinancial-leverage`, `option-side-credit-spread-calm-vix` and `sell-calls-uptrend-buy-puts-downtrend` choose between the same two indices from other signals. None beat its benchmark by a margin that is separate from zero.

## The sources

- **Lown, C. and Morgan, D. P. (2006).** The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. This is the main source. The project has read only its abstract (#1628), which states no last day of its data, so this page gives none. Published: 2006. It tests loans and output, and no return on stocks or options.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6), 44–57. Reviewed in `docs/literature/covered-calls-uncovered.md`.

**Hindsight.** This is not a blind test. I have read the results of the three earlier trials, with their spells and dates, and the history of `DRTSCILM` in `docs/tickers/DRTSCILM.md` (`data_through: 2026-10-01`). The same signal chose between property shares and Treasuries in `iyr-ief-lending-standards`, and between a bond fund and bills in `vwehx-lending-standards-level-or-easing`. Both had a Sharpe ratio above their benchmark's, and I knew that when I chose it. I also know the results of the three neighbours above. I have computed no return on this rule.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`. Section 4 of the report on `DRTSCILM` says that the latest build has no usable edge for it. The thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXMD` and `CBOE-PPUT`. **Benchmark:** `CBOE-BXMD` bought and held, as for the rest of the family.
- **Rebalance:** quarterly, on daily bars.
- **Signal:** the newest `DRTSCILM` that was public at the decision, and the value of the survey before it.
- **Condition:** if the newest value is above 0 and not below the one before, all in `CBOE-PPUT`. Otherwise all in `CBOE-BXMD`.
- **Parameters:** `zero: 0`, the survey's own balance point, and `surveys: 1`. This draw tries no other value.
- **Survey timing:** ALFRED's vintages from April 2010. Before then, the survey's date plus the median lag since 2010.
- **Costs:** the registry's roll cost and spread of each index.

## The result expected, and what refutes it

Expected: puts for about a quarter to a third of the time, and two to three times as many switches as the revised unit's 12. I expect a smaller drawdown, and a Sharpe ratio within 0.10 of the benchmark's. The cost of the puts makes a clear gain unlikely. The label may still be `candidate`, because both holdings earn from stocks.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is not above that of `CBOE-BXMD` bought and held.
- The maximum drawdown is not smaller.
- The Sharpe ratio is not above the benchmark's with 2007-07-01 to 2009-12-31 removed.
- The Sharpe ratio is not above the benchmark's after 2009-12-31.
- `CBOE-PPUT` does not earn more against `CBOE-BXMD` in the quarters when the rule holds it than in the other quarters.

## The test

`scripts/backtest.py covered-call-or-put-lending-standards`, on daily bars from 1990-10-02 to 2026-12-31 (9,123 periods). It is the fourth trial of its family, and nothing was tuned. I reran the three earlier members on data to the same day, so that each counts four trials. All three are still `candidate`.

From the record, net of costs and before UK tax:

| | The rule | `CBOE-BXMD` held |
| --- | --- | --- |
| Return a year | +9.56% | +10.25% |
| Volatility | 13.8% | 15.4% |
| Sharpe ratio over bills | +0.562 | +0.595 |
| Maximum drawdown | 46.8% | 47.1% |

The label `candidate` says only that the rule earned more than bills: the deflated Sharpe ratio is 0.999 over four trials. The rule always holds stocks, so that is a low bar. It fails the check on its excess over the benchmark. After costs and UK tax, its monthly Sharpe ratio is 0.060 below the benchmark's (one-sided p 0.96). StepM fails too, and the rule does not qualify for the shared pool (null p 0.80).

## Did the thesis hold?

**No.** Three of its five tests fail.

| The thesis needs | Did it hold? |
| --- | --- |
| A Sharpe ratio above that of `CBOE-BXMD` | No: +0.562 against +0.595 |
| A smaller maximum drawdown | Barely: 46.8% against 47.1% |
| A higher Sharpe ratio without 2007-07-01 to 2009-12-31 | No: +0.62 against +0.64 |
| A higher Sharpe ratio after 2009-12-31 | Yes: +0.69 against +0.61. One quarter gives all of it |
| `CBOE-PPUT` earns more against `CBOE-BXMD` in the put quarters than in the others | No: 0.4 bp a day less (90% interval −2.8 to +2.5) |

The last three rows, and the figures below, are my own computations from the record's daily returns and the two indices. Their Sharpe ratios are over bills, with no adjustment for autocorrelation. On that basis the full sample gives +0.536 against +0.538. The index returns are before the registry's costs. The interval for the last row resamples whole quarters. A bootstrap with blocks of 63 days gives a 95% interval of −0.16 to +0.16 for the gap in Sharpe ratio.

The rule held puts for 25% of the days, in 19 spells. `CBOE-PPUT` beat `CBOE-BXMD` in 6 of them. These are the spells that matter most:

| Spell in puts | `CBOE-PPUT` | `CBOE-BXMD` | Bills |
| --- | ---: | ---: | ---: |
| 2000-01 to 2001-07 | −16.7% | −1.9% | +8.4% |
| 2007-10 to 2009-04 | −35.4% | −35.8% | +2.4% |
| 2020-01 to 2020-04 | −4.1% | −23.5% | +0.3% |
| 2020-07 to 2021-01 | +12.2% | +19.5% | +0.1% |
| 2022-10 to 2024-01 | +18.8% | +24.5% | +6.3% |
| 2025-04 to 2025-10 | +16.6% | +9.7% | +2.1% |

- **The survey was right, and the put was the wrong exit.** The rule left the covered call in January 2000 and in October 2007, near both peaks. But each fall was slow. Each month's put was struck lower than the last, so the put index lost as much as the covered call in 2007 to 2009, and far more in 2000 to 2001. The thesis named this risk.
- **One sudden fall paid.** In the first quarter of 2020 the put saved 19 points. Without that quarter, the rule's Sharpe ratio after 2009 is +0.70 against +0.77. So the gain after 2009 is one event. The survey did not foresee the pandemic: the value it read was only +5.4, up from −2.8.
- **The rebound was not worth the put.** The exit stays in stocks, as intended, and it took part in the rises of 2020 and of 2022 to 2024. But the sold call did better in both. The cost of the puts was more than the gain above the call's cap.
- **The drawdown is another one.** The rule's largest fall is from March 2000 to October 2002, and that of `CBOE-BXMD` is from 2007 to 2009. From 1998 to 2002 the rule's Sharpe ratio was −0.32 against +0.04.

**What I expected and what came.** The time in puts is at the low end of what I expected, and the 38 switches are about three times the revised unit's 12. The gap in Sharpe ratio is inside 0.10. I expected a smaller drawdown, and the gain is too small to count.

**After the source.** The harness splits at the end of 2006. Before it, the Sharpe ratio of returns is +0.86 against +1.00, and after it +0.69 against +0.63. The mean excess after it is −0.0002% a day, so the harness warns that the edge was absent.

**Bills in place of the put, seen after the test.** To separate the signal from the exit, I put bills in place of `CBOE-PPUT` on the same days, with no cost for a switch. That gives +0.69 against +0.54 for the full sample. So the fault lies in the put more than in the survey. This is not a result of this unit. I saw it after the test, on the sample that I had already searched. A unit that tests it must count as the family's fifth trial, and must say that its rule was chosen from this figure.

## What the unit had to do without

- **The survey's release dates before 2010.** They are estimates. The `wanted` entry would give the real ones.
- **Option costs before 2008.** The roll cost and the spread come from quotes of 2008 to 2026. Spreads were wider before, so the early years look too good for both indices.
- **Live history of the indices.** Cboe computed part of both indices' history after the fact.
- **Independent cycles.** The sample holds about five credit cycles, so one fall can decide each comparison.

## Literature issues opened

None. Lown and Morgan (2006) has #1628, and `docs/literature/covered-calls-uncovered.md` covers Israelov and Nielsen (2015). This was an unattended run, so I read no new source.
