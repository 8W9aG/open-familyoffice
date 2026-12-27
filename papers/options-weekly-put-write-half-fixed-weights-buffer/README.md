# Half in Put-Writing: A Verdict That Rests on an Estimated Spread

A backtest charges each trade a spread, and when no quote exists the spread must be estimated. We show that such an estimate can decide a verdict, and in a direction that is easy to miss. The case is a weekly portfolio with half of its capital in S&P 500 put-writing, a quarter in 15 commodity futures and a quarter in rising bond funds. From October 1997 to December 2026 it earned 4.8% a year net of costs, and the evaluator gives it the verdict "paper trade". Its own thesis, that it beats put-writing alone, was refuted: from February 2007 its Sharpe ratio over bills was 0.44 against 0.45. Rolls of the futures are most of its costs, and each roll pays a spread that the evaluator estimates from daily price ranges. That estimate averages 28 to 123 basis points, whereas three price steps of the same contracts are 2 to 23. We replay the portfolio and its benchmark on the evaluator at ten levels of the spread. At three price steps the portfolio's ratio is 0.57, above put-writing alone, but the verdict's check against the benchmark fails, with a p-value of 0.20 in place of 0.056. The benchmark is mostly futures, so a lower spread helps it more than it helps the portfolio. The check already fails when the spread is 60% of the estimate. The verdict, and the main ground on which the thesis was refuted, therefore both depend on a cost that was never measured, and the first use of a paper trade is to measure it.

**Status:** Preprint. Work left: #1659 (a quoted spread for the futures, which can change the verdict), #1554 (a family trial count for portfolios).

## Introduction

Transaction costs are often treated as a hurdle that makes a backtest conservative. If the charge is too high, the argument runs, a strategy that passes would also pass at the true cost. The argument holds for a test against cash. It can fail for a test against a benchmark that trades, because the benchmark pays the charge too. When the benchmark holds more of the overcharged asset than the strategy does, a charge that is too high makes the strategy look better than it is.

This paper studies such a case. The portfolio `options-weekly-put-write-half-fixed-weights-buffer`, whose page is [portfolios/options-weekly-put-write-half-fixed-weights-buffer.html](https://open-familyoffice.com/portfolios/options-weekly-put-write-half-fixed-weights-buffer.html), holds three rules at fixed weights. Its thesis was written before its one test. It claimed a higher Sharpe ratio than its parent portfolio at half of the parent's costs, and a higher ratio than put-writing alone with a much smaller drawdown. Both claims were refuted. The evaluator nevertheless gave the verdict "paper trade", which lets a portfolio run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper.

The verdict and the refutation ask different questions. The verdict asks whether the portfolio earned a return that its own tickers, bought and held, do not explain, and whether its risk-adjusted return beat theirs. It does not ask whether the two members beside put-writing earned their place. We take up both questions, and we find that one input moves both.

Our contributions are:

- A replay of the portfolio, its parent and smaller books of its members on the evaluator's own simulator, so that each comparison pays the same costs.
- A split of the costs into fills and rolls, by contract, and a comparison of the estimated spread with the price steps of the 15 futures.
- The verdict's check and the thesis's claims at ten levels of the futures' spread. The two move in opposite directions.
- The Sharpe ratio that each member needs before it helps the rest, beside the ratio that it had.
- An account of what a paper trade of this portfolio can settle, and what it cannot.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

**The members' sources.** Carr and Wu (2009, [review](../../docs/literature/variance-risk-premiums.md)) find that realised variance is on average far below the rate that S&P 500 options imply, so that selling variance earned a large premium. Bollerslev et al. (2009, [review](../../docs/literature/expected-stock-returns-variance-risk-premia.md)) find that the gap between implied and realised variance predicts stock returns, most strongly over a quarter. The put-writing member rests on the second result, although it uses a ratio of variances where they use a difference. Gorton and Rouwenhorst (2006, [review](../../docs/literature/commodity-futures-facts.md)) report that an equal-weighted index of commodity futures earned 5.23% a year over bills from 1959 to 2004, with a Sharpe ratio of 0.43. They charge no costs. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that a contract's return over the past twelve months predicts its next month's return. The bond member applies that sign to four bond funds. None of these sources tests the combination.

**Weights and trading.** DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that equal weights are hard to beat out of sample. The thesis used that result to replace the parent's hierarchical risk parity, the method of López de Prado (2016, [review](../../docs/literature/hierarchical-risk-parity.md)). Its weights are not equal, however, and the step from equal weights to a half and two quarters is the thesis's own. Gârleanu and Pedersen (2013, [review](../../docs/literature/dynamic-trading-transaction-costs.md)) show that with costs that grow with the square of the trade, the best policy trades only part of the way to its target. Their own application holds commodity futures, and its rolls are free. The portfolio's trading buffer is a simpler rule with the same aim. Its nearest precedent is the buy/hold spread of Novy-Marx and Velikov (2016, [review](../../docs/literature/trading-costs-anomalies.md)), which keeps a stock that has only just left the group to buy. Over 23 stock anomalies it cut costs by 42%. Carver (2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)) uses buffers on futures, and charges each roll twice, as the evaluator does.

**The spread.** Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)) estimate a spread from daily high, low and closing prices. They test it on United States stocks, and rank it mainly by its correlation with the measured spread. A cost model needs the level. In their pooled sample the median estimate is 1.02% where the measured median is 0.27%. In their simulations a true spread of 0.5% gives an estimate about 0.7 percentage points too high when prices move by 3% a day. The evaluator applies the estimate to futures, which the authors did not test, and whose spreads are probably far below 0.5%. Mou (2011, [review](../../docs/literature/goldman-roll.md)) puts the cost of trading index commodities at only a few basis points. Serfaty (2026, [review](../../docs/literature/costs-first-locked-rules.md)) assumes round trips of 1.5 basis points in gold, 5 in silver and 12 in natural gas. Those are contracts for difference at a broker, whose prices are not the exchange's. Neither source measures fills on these futures, but both put the cost far below the estimate used here.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`). The *Sharpe ratio* is the mean excess return over its sample standard deviation, annualised by $\sqrt{P}$, where $P$ is the number of periods in a year. The *maximum drawdown* is the largest fall of compounded wealth from its earlier peak. A *basis point* is 0.01%. A *price step* is the smallest amount by which a contract's price moves. *Look-ahead bias* is the use of data that were not yet public at the time of a trade.

A *roll* sells a future before it expires and buys the next contract. The *cost model* charges a roll as two fills. Each fill pays half of the spread, a commission and a price impact. The options index pays 1.7 basis points for its new option each month. The *tax regime* is that of a UK investor. Every return, ratio and drawdown here is before UK tax on gains, except in the verdict's check against the benchmark, which is after it.

**The verdict.** A *paper trade* runs a portfolio forward on live data that it never saw, with no money at risk. The evaluator gives one of three verdicts: rejected, candidate or paper trade. For "paper trade" it needs all of these:

- It catches a planted look-ahead oracle, a rule that reads data before they were public.
- The *deflated Sharpe ratio* (DSR) is at least 0.95 (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). This is the probability that the true ratio is above what the best of the counted trials would show by luck. With one trial, it is the probability that the true ratio is above zero.
- The *alpha* against the benchmark is above zero in the StepM test (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)) at a 10% error rate. This alpha is the portfolio's excess return less its slope on the benchmark times the benchmark's excess return.
- The *excess check*: the monthly Sharpe ratio after costs and tax is above the benchmark's, with a one-sided p-value of at most 0.10. The benchmark is the portfolio's 20 tickers bought and held, each from the day that its prices start, with the futures resized weekly to their share of the account. The check also tests two rebalanced versions of it, and reads the largest p-value.
- The maximum drawdown is at most 50%, and the mean gross exposure is at least 1%.

A portfolio that passes all but the excess check is a candidate.

**The portfolio.** It acts weekly and holds three rules at fixed weights:

- **Put-writing, one half** (`put-write-variance-ratio`). It holds the Cboe PutWrite index, which is Treasury bills with a one-month at-the-money S&P 500 put sold each month. The share is $\min(1, \mathrm{VIX}^2 / \mathrm{RV}^2)$, where VIX is the index of implied volatility and RV is the realised volatility of the S&P 500 over 21 days. The rest is in bills. Investors who insure against a crash pay the seller, who loses in the crash.
- **Commodities, one quarter** (`commodity-futures-equal-weight-index`). It holds 15 commodity futures long in equal shares. Producers who hedge pay the holder, who loses when demand falls.
- **Bond trend, one quarter** (`bond-etf-tsmom-12m`). It holds, in equal shares, each of four bond funds whose twelve-month total return is above that of bills. The holder is paid for the risk of rising yields, and loses when yields turn upwards before the trend does.

A *trading buffer* leaves a position alone when its target is within a quarter of its size. The capital of a member in bills stays in bills. The *parent*, `options-weekly-put-write-commodities-bond-trend-hrp`, holds the same rules under hierarchical risk parity with no buffer.

**Data and spans.** The record has 7,345 daily periods from 30 October 1997 to 24 December 2026, and one trial. Futures and fund prices are Yahoo Finance's. The futures are continuous front-month series, adjusted by ratio at each roll. The index of implied volatility is FRED's. The *full record* starts with platinum alone, the other 14 futures join in 2000 and 2001, and the bond rule joins in 2003. The thesis is judged on the *claim's span*, which starts on 6 February 2007, the first day that the put rule holds its index.

**The runs.** We ran every book on the evaluator's simulator, at the time of the record. The replay gives the recorded return on every day, to the rounding of the record. The smaller books keep the members' own weights, the buffer and the calendar, and the capital of a member left out stays in bills. A member alone has a weight of one and no buffer. Each of these books is a diagnostic made after the result was known. None is a trial, and none is evidence for another portfolio.

**The spread's level.** We scale the estimate of the 15 futures by 90%, 80%, 70%, 60%, 50%, 25% and zero. We also set the spread to one and to three price steps, as a share of each month's mean price. We take three steps as the main alternative, because one step is the least that a spread can be. The steps are read from the closes themselves: at least 98% of the stored closes of 14 contracts lie on the grid. The closes of silver move by 0.001, and we use 0.005 for it, which is dearer. The benchmark always pays the same spread as the portfolio. The spreads of the bond funds and the cost of the options index do not change.

**Tests.** Two books are compared by a paired circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 5,000 draws, in blocks of 63 days or 6 months, which gives a 95% percentile interval. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference in the same blocks. The excess check is the evaluator's own code, whose p-value comes from the same studentised test on months. Ratios are on daily returns, unless the text says monthly. Figure 3 moves, because its argument is about what changes as the spread falls.

## Does the mix add anything to put-writing?

At the recorded costs it does not. Half in the put rule and half in bills had a Sharpe ratio of 0.46, against 0.44 for the portfolio, and a drawdown of 17.2% against 23.3% (Table 1). The portfolio earned 0.4 points more a year than that simple mix, and took 1.4 points more volatility for it. The difference in the ratios is −0.02, with an interval of −0.21 to 0.17 and a p-value of 0.89, so the data cannot separate the two. On monthly returns the difference is −0.09, with an interval of −0.32 to 0.12.

**Table 1.** Results on the claim's span, February 2007 to December 2026, net of costs and before UK tax. The first columns pay the estimated spread, as the record does, and the last two pay three price steps. Books with no futures have the same result at both.

| Book | A year | Volatility | Sharpe ratio | Maximum drawdown | Sharpe ratio, three steps | Maximum drawdown, three steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **4.9%** | **7.9%** | **0.44** | **23.3%** | **0.57** | **22.4%** |
| Half put-writing, half bills | 4.4% | 6.5% | 0.46 | 17.2% | 0.46 | 17.2% |
| The put rule alone | 6.8% | 13.1% | 0.45 | 33.5% | 0.45 | 33.5% |
| The commodity rule alone | 1.7% | 14.1% | 0.08 | 62.4% | 0.37 | 46.6% |
| The bond rule alone | 3.1% | 6.3% | 0.27 | 16.5% | 0.27 | 16.5% |
| Without commodities | 4.9% | 6.4% | 0.53 | 15.0% | 0.53 | 15.0% |
| Without bonds | 4.7% | 8.1% | 0.40 | 26.5% | 0.53 | 25.7% |
| Without put-writing | 2.4% | 3.8% | 0.22 | 12.1% | 0.48 | 11.5% |
| The parent | 2.9% | 6.2% | 0.23 | 13.7% | 0.42 | 12.6% |
| The benchmark | 2.1% | 10.8% | 0.09 | 47.7% | 0.41 | 36.3% |

The commodity member is the reason. Without it, the other two members have a ratio of 0.53 and a drawdown of 15.0%, both better than the portfolio's. The lead over the portfolio is 0.09, although its interval of −0.10 to 0.29 includes zero. A small position in an asset raises a book's Sharpe ratio only if

$$
S_i > \rho_i \, S_{-i},
$$

where $S_i$ is the asset's own ratio, $S_{-i}$ is the ratio of the rest of the book, and $\rho_i$ is the correlation of their excess returns. At the recorded costs, commodities had a ratio of 0.08 and needed 0.13. The bond rule needed less than zero, because its correlation with the other two is −0.12, and it had 0.27. The bonds thus helped, whereas the commodities did not pay for the risk that they brought.

![Figure 1: growth of 1 of the portfolio, of half put-writing, of the put rule and of bills](media/wealth.svg)

**Figure 1.** Month-end growth of 1 on a log scale on the claim's span, at the recorded costs. The put rule and the portfolio hold different amounts of risk, so their final wealth does not rank them.

The crashes show the same pattern (Figure 1). In the fall of stocks from October 2007 to March 2009 the portfolio lost 16.1%, and half put-writing beside bills lost 15.1%. In February and March 2020 the losses were 18.5% and 14.9%. The bond rule gained 17.4% in the first fall, but commodities lost 22.5%. In 2022, when stocks and bonds fell together, the portfolio lost 1.6% and half put-writing beside bills lost 2.0%. Commodities gained 16.2% in that year, but the bond rule lost 10.3%, so the mix helped little even then.

The portfolio is also mostly a position in stocks. On the claim's span its loading on the US market is 0.33 ($t = 20.7$), and the five Fama–French factors and momentum explain 66% of its variance. The alpha is −0.1% a year, with a $t$-statistic of −0.1. At three price steps the alpha is 0.9% a year, with a $t$-statistic of 0.8. The record thus shows no clear return beyond what those factors pay.

## What do the rolls cost?

The rolls of the futures are 80% of the portfolio's costs. It pays 1.48% of its capital a year on the claim's span, of which those rolls take 1.19 points, fills take 0.19 and the monthly roll of the options index takes 0.10 (Table 2). The commodity rule alone pays 5.0% a year, 4.6 points of it in rolls. The two changes from the parent did their work on the fills. The portfolio makes 156 trades a year, against 988, and its fills cost a fifth as much. Fixed weights alone bring the fills from 0.96% to 0.45%, and the buffer brings them to 0.19%. A buffer cannot reduce the rolls, because each held contract must roll.

**Table 2.** Trading costs on the claim's span, in percent of the capital a year. The cost of the futures' rolls is the difference between a run and the same run with those rolls free. The index's roll is found in the same way, and it does not change with the futures' spread.

| Book | Total | Fills | Futures' rolls | Index's roll | Total, three steps | Futures' rolls, three steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The portfolio | 1.48 | 0.19 | 1.19 | 0.10 | 0.46 | 0.22 |
| The commodity rule alone | 5.01 | 0.38 | 4.63 | 0.00 | 0.91 | 0.81 |
| The parent | 1.95 | 0.96 | 0.95 | 0.05 | 0.80 | 0.18 |

The buffer also raised the Sharpe ratio, by a small and fairly clear amount. The same weights with no buffer have a ratio of 0.40, which is 0.04 lower, with an interval of 0.01 to 0.06 and a p-value of 0.04. This replaces the first reading on the portfolio's page, which found no gain because it compared the portfolio with a mix that paid nothing for its resets.

The charge for the rolls depends on the estimated spread, and that estimate is far from the size of the contracts' price steps. It averages 123 basis points for natural gas, 82 for heating oil, 59 for corn and 36 for gold (Figure 2). Over the 15 contracts the estimate is 8 to 137 times one price step. Natural gas and heating oil roll every month, so these two take over a third of the cost of the futures' rolls.

![Figure 2: the estimated spread of each future beside three price steps](media/spreads.svg)

**Figure 2.** The mean spread that the evaluator charges for each future, beside three of its price steps, in basis points of the price.

The gap has a known cause. The estimator reads the distance between a day's close and the middle of its range. When the spread is small beside the day's price move, most of that distance is volatility, and the estimator sets negative values to zero, so the noise does not cancel. Abdi and Ranaldo (2017) report this bias for small spreads in their simulations. The order of the contracts in Figure 2 fits this account, because natural gas is a volatile contract and live cattle a calm one. The project records the same fault for futures in #1659, with other strategies. We have no quotes for these contracts, so we cannot say what the true spread is. We can say that three price steps are of the size that Mou (2011) and Serfaty (2026) use, and that the estimate is several times larger.

## Does the verdict survive a lower spread?

It does not. The excess check passes at the recorded spread with a p-value of 0.056, against the level of 0.10 (Table 3, Figure 3). At 80% of the estimate the p-value is 0.087. At 70% it is 0.0999, and at 60% it is 0.117. The random draws of the test move the p-value at the estimate between 0.055 and 0.060, so the crossing lies near 70% and no more exactly than that. At three price steps it is 0.20. The other conditions still hold. The DSR rises from 0.988 to 0.999. The alpha against the benchmark falls from 2.0% to 1.6% a year, and its $t$-statistic from 2.4 to 2.0, but StepM accepts it at every level. The excess check alone would thus turn "paper trade" into "candidate".

![Figure 3: the portfolio's Sharpe ratio and the p-value of the verdict's check as the futures' spread falls](media/flip.svg)

**Figure 3.** The Sharpe ratio on the claim's span (left) and the p-value of the excess check on the full record (right), at each share of the estimated spread. The vertical line is the share at which three price steps lie, from the means over the 15 contracts.

**Table 3.** The claims of the thesis and the excess check at levels of the futures' spread. The ratios, costs and drawdown are on the claim's span. The check is on the full record, after UK tax. The put rule's ratio is 0.445 and its maximum drawdown 33.5% at every level.

| Futures' spread | Sharpe ratio | The parent's | Commodities alone | Costs a year | Maximum drawdown | Gap in the check | p-value |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **The estimate** | **0.441** | **0.23** | **0.08** | **1.48%** | **23.3%** | **0.062** | **0.056** |
| 80% of it | 0.471 | 0.27 | 0.14 | 1.25% | 23.1% | 0.053 | 0.087 |
| 60% of it | 0.500 | 0.32 | 0.21 | 1.02% | 22.9% | 0.046 | 0.117 |
| 50% of it | 0.514 | 0.34 | 0.24 | 0.91% | 22.8% | 0.043 | 0.133 |
| 25% of it | 0.551 | 0.39 | 0.33 | 0.62% | 22.6% | 0.035 | 0.178 |
| Three price steps | 0.571 | 0.42 | 0.37 | 0.46% | 22.4% | 0.033 | 0.200 |
| One price step | 0.581 | 0.43 | 0.40 | 0.38% | 22.3% | 0.030 | 0.225 |
| No spread | 0.587 | 0.44 | 0.41 | 0.34% | 22.3% | 0.028 | 0.237 |

The reason is the benchmark. On average it holds 81% of its value in futures over the full record, and 75% on the claim's span, whereas the portfolio holds 25%. On the full record the move to three price steps raises the portfolio's daily ratio by 0.13, from 0.39 to 0.52, and the benchmark's by 0.26, from 0.15 to 0.41. The estimate thus charged both sides, and charged the benchmark more. The portfolio passed partly because it held less of what was overcharged.

Three further checks point the same way. First, the pass depends on which tickers form the benchmark. Against the 15 futures alone, at the recorded costs, the p-value is 0.04. Against the five funds alone it is 0.29, and against the PutWrite index held it is 0.81. Second, the pass is not special to the mix. Half put-writing beside bills has a larger gap over the same benchmark than the portfolio has, 0.079, although its p-value of 0.11 just misses the level. Third, the pass is not an accident of the test's random draws or of the years before 2007. Over five seeds the p-value lies between 0.055 and 0.060. On the claim's span it is 0.03 at the estimate, and 0.14 at three price steps.

## Does the thesis survive a lower spread?

Most of it does, by the point estimates. The thesis made four statements, of which the first held at the recorded costs. At three price steps, three hold: the ratio is above the parent's, at 0.57 against 0.42, the costs are 0.46% a year against a limit of 1.0%, and the ratio is above the put rule's 0.45. The fourth asked for a drawdown below two thirds of the put rule's, which is 22.36%. The portfolio's is 22.38% at three steps and 22.33% at one step. By the letter of the thesis the second claim is therefore still refuted at three steps, by 0.02 points of drawdown, and it holds at one step. That statement is on the boundary, and no weight should rest on it. The limit on costs was a fixed number taken from the parent's record. At three steps the parent's own costs fall to 0.80%, and the portfolio pays more than half of that.

The commodity member then earns its place as a small position. Its ratio of 0.37 is above the 0.13 that it needs. Figure 4 shows the consequence for the weights. At the estimate, the ratio is flat, between 0.42 and 0.45, for any weight of put-writing from 40% to 100%, so the other members add nothing. At three price steps the ratio peaks at 0.59 with 40% in put-writing, and falls to 0.42 with put-writing alone.

![Figure 4: the Sharpe ratio at each weight of put-writing, at two levels of the futures' spread](media/weights.svg)

**Figure 4.** The Sharpe ratio on the claim's span of books with a given weight of put-writing and the rest split equally between commodities and bonds. The book with put-writing alone has the buffer, so it differs a little from the put rule in Table 1.

The gain is not statistically clear, however. At three price steps the portfolio leads half put-writing beside bills by 0.11, with an interval of −0.08 to 0.31 and a p-value of 0.30. On monthly returns the lead is 0.05, with a p-value of 0.68. The lead over the two members without commodities is 0.04 on days and −0.01 on months. Twenty years of data are too few to show that the mix helps, even when its costs are low. A lower spread removes the evidence against the thesis, and it does not supply evidence for it.

The commodity premium is itself unstable. At three price steps the member's ratio was 0.24 to the end of 2009, 0.01 from 2010 to 2019, and 0.89 from 2020. The bond rule went the other way, from 0.70 in the second span to −0.42 in the third. The mix looks steady, with ratios of 0.31, 0.66 and 0.65, because the two took turns. One such exchange is a single event, and it need not repeat.

## How many trials?

The DSR of the record counts one trial, because a portfolio cannot yet name its family (#1554). The portfolio is the second trial of its line. With both counted, the DSR is 0.984, still above 0.95. The members were tested too. The put rule's family has nine trials, the bond rule's has six and the commodity rule's has two, so 19 records stand behind this portfolio. With all 19 counted, and the spread of their recorded ratios, luck alone would give a best ratio of 0.39 a year. The DSR is then 0.48 at the recorded costs and 0.76 at three price steps, and both fail the level of 0.95.

The wider count is a rough guide. The 19 records cover different spans and are correlated, which makes the true number of independent trials smaller. Some of them were tested after the member that the portfolio holds. On the other side, the author read the parent's results before setting the weights, and the page says so. A larger weight for the put rule was known to help on the same years. The count of one is therefore a lower bound on the search, and the DSR of 0.988 an upper bound on the evidence.

## Discussion

The case shows that a cost which is too high is not always the safe choice. For a test against bills it is: the DSR is lowest at the recorded spread. For a test against a benchmark that trades, the sign of the error depends on which side holds more of the overcharged asset. A mostly-futures benchmark with an inflated spread is a weak opponent, and a portfolio with fewer futures passes it more easily. The same reasoning applies to any strategy that is judged against its own tickers and holds only part of them, or holds them for part of the time. An audit can find such cases with one extra run: repeat the check with the estimated costs halved, and flag a verdict that changes.

The case also separates two readings of a refuted thesis. The thesis failed at the recorded costs because commodities did not cover their rolls. Its page concluded that the rolls were the larger cost, and proposed deferred contracts, which roll less often. Our results suggest an earlier step. Before the rule changes, the charge should be measured, because most of the roll cost may not exist. If the true spread is near three price steps, the futures' rolls take 0.2% a year, and little is left for deferred contracts to save.

Other explanations deserve weight. The true spread may lie nearer to the estimate than we suppose, at least in part of the record. Trading in these contracts moved from the floor to the screen during the 2000s, and spreads may well have been wider in the early years. The check fails even at 60% of the estimate, so the conclusion does not need three price steps to be right. It does need the true spread to be below roughly 70% of the estimate. The price series may also flatter a holder of futures in ways that a spread does not capture, because a provider's continuous series fixes the day of each roll.

**What could make it fail.** Half of the capital sells insurance against a crash, so a deep and fast fall in stocks is the main danger. The fall of 2020 took 18.5% in a month at the recorded costs. A long decade for commodities like the 2010s would leave the member below its hurdle. The premium of put-writing could narrow if more capital sells options, which we did not test. Capacity is not a concern at the size tested, USD 100,000. A live drawdown beyond the recorded 23.3% would be a warning, and one beyond the put rule's 33.5% would refute the use of the mix.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. The portfolio's monthly ratio is 0.47 on the claim's span at the recorded costs, which gives 28 years, and 0.61 at three price steps, which gives 17. To show the small lead over half put-writing beside bills would take centuries. No practical paper trade can settle either question.

A paper trade can settle the spread, and quickly. The 15 futures roll about 94 times a year between them. If each roll records the quoted bid and ask of both contracts, one year should give enough quotes to tell 60 basis points from 10. The paper trade must record quotes for this. A forward run that charges the same estimate would repeat the fault. We therefore recommend this order: state a quoted spread for the futures (#1659), judge the record again, and only then decide whether a forward run is worth its time. Until then the portfolio should not go live.

## Limitations

- **No quotes.** We do not know the true spreads of the 15 futures. The price steps give a scale and not a measurement, and one level is applied to the whole record.
- **The step is read from the closes.** For lean hogs and live cattle 98% of the closes lie on the grid. For silver 25% do, and we use a larger step than the closes show.
- **The first years.** Until 2000 the portfolio's only future is platinum, and so is its benchmark. The check on the claim's span leaves those years out.
- **Bars with a volume of 0.** The data provider reports a volume of 0 for some futures on days when they traded, and the evaluator filled nothing on such a day when we made these runs. It cut 750 of the portfolio's fills. With those bars read as unreported, the p-value of the check moves from 0.056 to 0.054 at the estimate, and from 0.200 to 0.191 at three steps. The evaluator now reads them so (#4191), and the committed record is a later run with that reading.
- **Few crashes.** The put rule's history starts in 2007, so the claim's span has one long bear market in stocks. The record lists option chains from 1990 as wanted data.
- **Diagnostics and not trials.** The smaller books, the weights in Figure 4 and the levels of the spread were chosen after the result was known.
- **The block length.** The intervals and the studentised tests use one block length for each frequency, and another length would move them. We report 30 comparisons, so one or two could reach the 5% level by chance.
- **Tax.** The returns are before UK tax, and only the excess check is after it.

## Conclusion

The portfolio's "paper trade" shows a return that its own basket does not explain, and a better record than that basket. It does not show a gain over put-writing alone, and its thesis was refuted at the recorded costs. Both results lean on one input that was estimated and not measured, the spread of 15 commodity futures. The estimate is several times larger than three price steps. At that lower spread the mix scores above put-writing alone, by an amount that chance could explain, while its verdict falls to "candidate", because the benchmark holds more futures than the portfolio does. The verdict should be judged again once the futures have quoted spreads. The wider lesson is that an overstated cost is not conservative against a benchmark that pays more of it.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bollerslev, T., Tauchen, G., & Zhou, H. (2009). *Expected stock returns and variance risk premia*. Review of Financial Studies, 22(11), 4463–4492. [doi.org/10.1093/rfs/hhp008](https://doi.org/10.1093/rfs/hhp008).
- Carr, P., & Wu, L. (2009). *Variance risk premiums*. Review of Financial Studies, 22(3), 1311–1341. [doi.org/10.1093/rfs/hhn038](https://doi.org/10.1093/rfs/hhn038).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Gârleanu, N., & Pedersen, L. H. (2013). *Dynamic trading with predictable returns and transaction costs*. The Journal of Finance, 68(6), 2309–2340. [Working paper](https://www.nber.org/papers/w15205).
- Gorton, G., & Rouwenhorst, K. G. (2006). *Facts and fantasies about commodity futures*. Financial Analysts Journal, 62(2), 47–68. [doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out of sample*. The Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Mou, Y. (2011). *Limits to arbitrage and commodity index investment: Front-running the Goldman roll*. Working paper, Columbia University. [SSRN 1716841](https://papers.ssrn.com/abstract=1716841).
- Novy-Marx, R., & Velikov, M. (2016). *A taxonomy of anomalies and their trading costs*. The Review of Financial Studies, 29(1), 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Serfaty, S. (2026). *Costs first: A locked-rule test of 179 publicly circulated short-horizon trading rules*. Preprint. [SSRN 7773300](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7773300).

## Appendices

### Reproduce

The backtest had one run. The study replays it at the time of the record from the local store that `scripts/backtest_portfolios.py` fills, and it stops if a day differs from the record:

```bash
uv run python scripts/half_put_write_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_half_put_write_study.py tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/options-weekly-put-write-half-fixed-weights-buffer/results.jsonl`, with seed 0 for each bootstrap. The books and the levels are in `scripts/half_put_write_lab.py`, and the measures in `scripts/half_put_write_measures.py`. The rows with `kind` set to `span`, `cost` and `level` hold Tables 1, 2 and 3. The `gap` rows hold the excess check for each benchmark and seed, the `alpha` rows the alpha that StepM tests, the `hurdle` rows the ratio that each member needs, and the `trials` rows the deflated ratios. After the study's run, the put rule's family gained a sixth trial, `put-write-hedged-while-vix-rises`, a seventh, `put-write-model-delta-hedged`, an eighth, `put-write-trend-set-delta`, and a ninth, `put-write-high-range-variance`. The commodity rule's family gained a second trial, `commodity-futures-equal-weight-rising`. We updated the two `trials` rows that count the members' families without a new run. The best ratio by luck comes from the committed records of all 19 trials. The DSR comes from the variance of the Sharpe ratio, which the other `trials` rows and the `span` row at the same costs determine. Claude (Anthropic) wrote the portfolio's thesis, ran its backtest, and wrote this paper and its study.
