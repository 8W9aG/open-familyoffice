# Sell calls on stocks, but buy puts while banks tighten more and more

Draw `draw-0102102349`: a revise draw for a quarterly strategy in the options market, on `covered-call-lending-standards-trend`. I commit this thesis before any test. It is the fourth trial of the family `covered-call-lending-standards`.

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
