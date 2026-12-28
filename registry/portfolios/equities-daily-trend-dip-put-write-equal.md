# Trend, dips and put-writing in stocks, daily, with equal weights

Draw `draw-1228130358`: an explore draw for a daily portfolio in the equities market. This thesis was written before any test of this portfolio.

## In brief

- **Claim:** Trend, dip-buying and put-writing rules leave stocks at different times, so equal thirds beat each rule alone.
- **Rule:** Each day, give a third of the capital to each of three stock rules, and hold what a rule doesn't use in bills.
- **Result:** Sharpe +0.57 against buy and hold's +0.47 from 2000 to 2026, with a drawdown of 15% against 54%; candidate.

## The claim

Three daily stock rules hold stocks for three different reasons, and leave them at different times. With a fixed third of the capital each, they give one book with a higher Sharpe ratio over bills than each rule alone, and that book earns more than its exposure to the S&P 500 explains.

## The mechanism

- **Slow trend.** `us-intl-dual-momentum-daily` holds the better of IVV and EFA over 252 days while IVV's 252-day return is above 0. Whole markets have tended to carry on in the direction of the last year. The rule earns the equity premium outside long falls. Holders who sell late into a long fall lose to it.
- **Short dips.** `soxx-lag1-etf-reversion` holds SOXX after a five-day loss inside a 200-day uptrend, at a volatility of 20% a year. Sellers who need cash at once push a fund below its value for a few days, and a buyer who waits is paid for it. Those sellers lose to it.
- **Calm insurance.** `put-write-vix-curve` holds `CBOE-PUT` while the VIX is below the three-month index. Buyers of puts pay more than the later variance costs. They lose to it on average, and win in a crash.

**Why they should add up.** The dip rule buys in the weeks when the put rule tends to leave, since a loss over five days raises the VIX. The trend rule ignores both, and leaves only after months of losses. So the three positions should not all be large on the worst days. If each sleeve earns a premium and they don't move as one, the mix has less volatility than the mean of its sleeves, and so a higher Sharpe ratio.

**The case against it.** All three are long US stocks when they hold anything. In a fast fall from a high, such as in February 2020, all three can be in the market on the first days. If the shared exposure to stocks sets their returns, the mix is only a smaller holding of stocks, and its best sleeve or SPY does as well.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, for the trend.
- Lehmann (1990), reviewed in `docs/literature/weekly-reversal-lehmann.md`, for reversal over a week. It ranks single stocks against each other. The sleeve times one fund, which is a weaker form.
- Carr and Wu (2009), reviewed in `docs/literature/variance-risk-premiums.md`, for the premium in index options. Its sample holds no large crash.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for equal weights.

No source tests this mix, and a portfolio spec has no `source` field. So the harness gives no split at a source's date.

**The choice carries hindsight.** I read the records of the registry's daily stock and option rules before I chose, and all three sleeves are candidates there: Sharpe ratios of +0.50, +0.38 and +0.60. The research report `docs/tickers/SOXX.md`, with data through 2026-12-23, led to the SOXX rule. So the sleeves' own returns are not evidence here. The spec sets `chosen_by_results`, so the portfolio can't earn "paper trade" until later returns pass on their own. I did not compute any correlation or any mix of the sleeves before this thesis.

The draw suggested five other strategies. I used its weighting, `equal`, and not its strategies: two hold Treasuries, one is hourly, and the two others are weekly and monthly. The draw is for daily stock rules.

I left out `pead-sp100-sue`, the other daily stock candidate. Its own write-up finds no drift in its releases before costs.

## What the dependency graph says

Only `SOXX` has a research report. Its section 4 says that the latest build has no usable edge into `SOXX`. No sleeve rests on an edge, and this portfolio adds none.

## The exact rule

- **Sleeves, unchanged:** `us-intl-dual-momentum-daily` (IVV and EFA), `soxx-lag1-etf-reversion` (SOXX) and `put-write-vix-curve` (`CBOE-PUT`). Each acts each day.
- **Weighting:** `equal`, a third of the capital each. There is no window and no other parameter.
- **Benchmark:** the harness's own, the tickers bought and held.

I try no other weighting and no other sleeve.

## The result expected, and what refutes it

I judge the claim on the days from the first position of the last sleeve to start, because before that the book is not the three rules. The figures come from the daily returns in the record, over bills.

Expected: a Sharpe ratio of about +0.7 and a maximum drawdown under 20%.

Refuted if one of these is true:

- The Sharpe ratio is at or below that of the best sleeve alone, on the same days.
- The alpha to SPY has a t-statistic below 2, with Newey–West errors of 21 lags. Then the book is mostly a smaller holding of stocks.
- Without the dip sleeve, an equal mix of the other two has a Sharpe ratio at least as high. Then buying dips adds nothing.
- The maximum drawdown is more than half of SPY's.

## The result

The harness says **candidate**. The run covers 2000-05-22 to 2026-12-24, 6,689 daily periods, on Yahoo Finance bars, Cboe's PutWrite index and FRED's rates and volatility indices. It was the only run. All returns here are net of costs and before UK tax, with dividends net of the tax withheld at source.

The deflated Sharpe ratio is 0.998 over 1 trial, and StepM rejects a zero alpha. Three checks fail:

- **Excess after costs and tax.** The monthly Sharpe ratio over bills is below the benchmark's by 0.092.
- **Member selection.** No period ends after the day when I chose the sleeves by their results.
- **Pool candidate.** The p-value against random timing at the same exposure is 0.69.

The put rule first trades on 2007-12-07. So the claim is judged from that day, over 4,792 days. I computed this table from the daily returns in the record. The Sharpe ratios are over bills, which earned 1.5% a year. The alpha is to SPY with its dividends net of 15% tax.

| From 2007-12-07 | A year | Volatility | Sharpe | Max drawdown | Beta to SPY | Alpha a year (t) |
| --- | --- | --- | --- | --- | --- | --- |
| **This portfolio** | +6.2% | 9.5% | +0.52 | 13.8% | 0.33 | +1.5% (1.05) |
| `put-write-vix-curve` alone | +6.3% | 8.8% | +0.58 | 23.5% | 0.28 | +2.1% (1.45) |
| `us-intl-dual-momentum-daily` alone | +6.1% | 13.9% | +0.39 | 25.9% | 0.47 | +0.6% (0.26) |
| `soxx-lag1-etf-reversion` alone | +5.3% | 12.2% | +0.37 | 25.8% | 0.25 | +1.9% (0.79) |
| SPY | +10.4% | 19.8% | +0.53 | 54.1% | 1 | |

## Did the thesis hold?

**No.** Two of the four refutations are true:

| Test | Limit | Result | Refuted |
| --- | --- | --- | --- |
| Sharpe ratio | above the best sleeve's +0.58 | +0.52 | yes |
| t-statistic of the alpha to SPY | at least 2 | 1.05 | yes |
| Sharpe ratio of the mix without the dip sleeve, with no costs | below the full mix's +0.524 | +0.515 | no |
| Maximum drawdown | at most half of SPY's 54.1% | 13.8% | no |

- **The gap to the best sleeve is inside the noise.** I drew 4,000 paired bootstrap samples in blocks of 63 days. The 95% interval of the gap to the put rule is −0.37 to +0.25. So the test doesn't show that the mix is worse than the put rule. It shows no gain, and the claim needed one.
- **The dip sleeve's test passes by 0.009.** Its 95% interval is −0.15 to +0.17, so this is not evidence that buying dips helps.
- **The book is mostly a smaller holding of stocks.** Its Sharpe ratio is SPY's, to within 0.01, at half of SPY's volatility.

## Why the sleeves didn't add up

- **They move together.** The correlations of daily returns over bills are 0.61 between the trend and put rules, 0.49 between the trend and dip rules, and 0.38 between the dip and put rules. Each rule times the same equity premium.
- **They don't take turns.** The put rule is in the market on 92% of days, and the trend rule on 80%. On the worst 5% of SPY's days, the shares are 68% and 56%, and 31% for the dip rule. So the exits cut the losses, but the rules often hold together on bad days.
- **The worst fall is the one that the thesis feared.** It runs from 2020-02-19 to 2020-03-16. The put rule left after about a week and lost 5%. The dip rule bought on the way down and lost 13%. The trend rule held stocks throughout and lost 23%.
- **Equal money isn't equal risk.** The trend rule gives 43% of the variance, the dip rule 34% and the put rule 23%. The best sleeve has the smallest say.

The drawdown is the one real gain. It is 13.8%, against 23.5% to 25.9% for the sleeves, because their worst falls come at different times.

| Sharpe ratio over bills | This portfolio | Put rule | Trend rule | Dip rule | SPY |
| --- | --- | --- | --- | --- | --- |
| 2007-12 to 2015 | +0.30 | +0.46 | +0.31 | −0.02 | +0.35 |
| 2016 to 2020 | +0.66 | +0.74 | +0.41 | +0.58 | +0.77 |
| 2021 to 2026 | +0.70 | +0.64 | +0.49 | +0.63 | +0.63 |

I chose these three spans after the test. The mix leads its sleeves only in the last one.

## What it did without

- **A source of return that isn't the equity premium.** The draw is in equities, so every sleeve is long US stocks. A long-short stock sleeve would be a better partner than a third way to time the index.
- **The 2000 to 2002 fall.** The put rule needs the three-month volatility index, which starts in late 2007. The trend and dip rules first trade in 2002.
- **Real flows for the dip rule.** It reads a five-day loss, and can't tell a forced sale from news. The spec's `wanted` names the daily shares outstanding of the fund, which show creations and redemptions.

I propose no revision here. A size by past risk would give the put rule more weight, but I would choose it from this result.

## Literature issues opened

None. Each source is reviewed in `docs/literature/`.
