# Do Kalshi's GDP Markets Lag the Stock Market's Move in the Quarter?

Kalshi lists contracts that pay one dollar if the first estimate of a quarter's US real GDP growth is above a threshold. We test a rule that reads the S&P 500's move in the quarter that a market resolves on. After a rise of 5% or more, the rule buys yes, and after a fall of 5% or more, it buys no, at prices from 15c to 85c. From July 2021 to December 2026, a replay of the rule earned 6.2% a year against 3.7% for bills, with a Sharpe ratio over bills of 1.14 $\pm$ 0.43 and a drawdown of 1.4%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.957 over two trials. The sides bought won 68 of 102 settled positions, where their prices implied 51.2. The same orders on the opposite side lost 34% of each dollar staked. But the evidence comes from 18 quarters, not 102 independent bets. Thirteen quarters made money (sign test p = 0.048), and three quarters gave 78% of the profit. The market's trades also cap the rule at about \$28,000 staked in five years. A paper trade that counts quarters needs about 16 years to show the measured edge, so the verdict says that the rule is worth watching, not that it is proven.

**Status:** Published 2026-12-16. Changes since are in the addenda at the end.

## Introduction

A thin market can lag a deep one. Wolfers and Zitzewitz (2004) report that a prediction market on the fall of Saddam Hussein "responded to news about Iraq with a slight lag relative to deeper financial markets". The stock market is one of the deepest markets that price the US economy each day. Kalshi's markets on GDP are thin: in this test, only 105 of 3,364 daily orders found a later taker trade on their side. Each quarter's ladder of thresholds settles on one number that the Bureau of Economic Analysis (BEA) publishes about a month after the quarter ends. If those markets are slow to take in what share prices say about the same quarter, a rule that reads the stock market should buy the side that later wins more often than its price implies.

Two facts make the test hard to read. First, the stock market moves for reasons other than output, such as interest rates and risk appetite. So a large move does not always forecast growth, and a rule that trusts it can lose for a whole quarter. Second, all of a quarter's markets settle on one print. A rule that buys seven thresholds of one quarter makes one bet seven times, so a count of positions overstates the evidence. The harness rejected each of the repository's nine other rules on these markets. They read the Atlanta Fed's nowcast, credit spreads, a survey of banks, financial conditions or the revisions of the last week, and three bought the favourite side.

This paper reports the evidence on [`kalshi-gdp-stock-quarter`](https://open-familyoffice.com/strategies/kalshi-gdp-stock-quarter.html), a rule whose recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what a paper trade must show before any capital goes in. This paper is that record. Its questions are whether the side that the stock market chose won more often than its price, how much of the excess comes from a few quarters, and how long a paper trade must run with so few fills.

The contributions are these:

- A replication of the recorded backtest from the harness's own contract replay, exact on each of 1,994 days, with each position and the stock move that the rule read taken from the replay.
- A test of the wins against the prices paid, by position and by quarter, with the quarter as the unit that the paper trusts.
- A control that buys the opposite side of the same markets on the same days, which separates the stock signal from the band of prices and from the fills.
- The split of the result by side, by year, by quarter and by whether the quarter had ended at the decision, and a grid of nearby rules.
- The rule's fees, capacity, factor loadings, and the length of paper trade that it needs.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) survey prediction markets and find their prices about as accurate as polls and forecasters. They name two known faults: a bias against long shots, and a lag on thin markets. The lag is the mechanism of this rule. Their evidence is one market on one event, and the step to a rule that reads the stock market and trades Kalshi's GDP markets is the repository's, not theirs. The claim that stock returns move with later output is a standard one. The paper that the repository would cite for it has no review yet (#2526), so this paper does not rest on it: the test measures directly whether the side that the stock market chose won.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) study Kalshi's contracts from 2021 to April 2025. They find that prices predict outcomes, with a favourite–longshot bias in which cheap contracts win too rarely, and that takers lose much more after fees than makers. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) trace that bias in horse racing to misjudged probabilities. Page and Clemen (2013, [review](../../docs/literature/prediction-market-calibration.md)) find on Intrade that prices far from resolution sit too close to 50%, and Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) finds that calibration on Kalshi and Polymarket varies by domain and by time to resolution. Each of these predicts a bias by price, whatever the stock market did. The opposite-side control of this paper tests that alternative, because it buys the same markets at the other side's price.

Bixhili (2026, [review](../../docs/literature/kalshi-contract-efficiency.md)) tests 244 Kalshi contracts from 21 events, and finds that naive contrarian and momentum rules lose after fees. Her paper also shows why the count of independent events matters: when folds pool contracts of one event, a predictor's out-of-sample $R^2$ rises from −0.034 to a spurious +0.028. Kolari and Pynnönen (2010, [review](../../docs/literature/event-study-cross-correlation.md)) show the same fault in event studies: when firms share an event date, a small correlation between their returns makes the usual tests reject far too often. This paper reports each result by quarter for the same reason.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs. [Does the Cleveland Fed's Inflation Nowcast Beat Kalshi's CPI Prices?](../kalshi-cpi-nowcast-value/README.md) is the repository's paper on a rule on Kalshi's CPI markets, and its method is the model for this one.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price in dollars reads as an *implied probability* of that side. Kalshi's book for a market is one book for both sides, so the no price is one less the yes price, and a trade has no *margin* of its own: the fee is the cost. A *taker* accepts an offer that is already on the book. The *return on each dollar staked* is what a set of positions paid over what it cost, with fees, less one. A day's *excess return* is the bankroll's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of the periods a year. The replay counts every calendar day as a period. Its standard error is Lo's (2002) error for independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak. *Capital efficiency* is the harness's yearly excess return over bills for each unit of gross exposure, from the daily excess returns and exposures.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, a Sharpe ratio over bills after costs and tax above the benchmark's, and a maximum drawdown of at most 50%. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market.** Kalshi's GDP series (`KXGDP`, and the older `GDP` ids) holds, for each quarter, a ladder of markets, one for each threshold, such as `KXGDP-25APR30-T2.0`. The id gives the day on which the market closes, at the BEA's advance estimate, and the threshold of annualised real growth in percent. A market pays yes when the advance estimate is above its threshold. The market resolves on the quarter before the one in which it closes. The repository holds the trades of 225 such markets, with the side of the taker of each trade. Of these, 192 had settled by the run, on 22 quarters from the second quarter of 2021 to the third quarter of 2026.

**The signal.** The rule reads the S&P 500 through the daily close of the SPDR S&P 500 ETF (`SPY`, from Yahoo Finance), as it was known at the decision. The thesis first named FRED's index series `SP500`, but the repository cannot pull it, so the fund's close took its place before any result was seen. The close is not adjusted for dividends. The fund pays about 1.3% a year, so its close understates a quarter's move by about 0.3%. For a market, the *move* is the log of the newest close dated in its quarter, less the log of the last close dated before the quarter began. Until the quarter ends, the move is the move so far.

**The rule.** Once a day at 00:00 UTC, for each open market that closes within 90 days, the rule computes the move of the market's quarter. After a move of +0.05 or more, the side is yes. After a move of −0.05 or less, the side is no. Otherwise the market gets no order. The rule buys the side when its last traded price is from 15c to 85c. Each order spends 3% of the bankroll, and each market is bought at most once. Each position is held to its payout. Idle cash earns the bill rate. The thesis fixed every parameter before the test, on 10 December 2026, and none was changed after it. The family has two trials. The second, `kalshi-gdp-stock-prior-quarter`, reads the move in the quarter before the resolved quarter, so its signal ends before the outcome's quarter starts. The DSR counts both.

**Fills, costs and tax.** The repository holds no record of Kalshi's order book. So an order fills only at the trades after its decision in which a taker bought the same side, within one day, at each trade's price and up to its size. Each order is cancelled at the next scheduled GDP release, so no fill uses a price set after the print. Each fill pays Kalshi's taker fee, $0.07 \times C \times p (1 - p)$ for $C$ contracts at price $p$, rounded up to the cent, as Bürgi et al. (2025) give it. Positions are marked each day at their side's last traded price. The daily returns and the metrics of this paper are before tax. The harness's excess check reads them after the United Kingdom's tax, which the repository's tax regime applies to the gains.

**The split at the source's date.** The harness splits the run at the end of the year of the source's publication, 31 December 2004. All 1,994 days are after it, so the whole run is out of sample for Wolfers and Zitzewitz (2004).

**The replication and the runs.** The script `scripts/gdp_stock_quarter_study.py` loads the contracts, the fund's closes and the bills as the backtest did, and calls the harness's replay with the recorded run's time. Its daily returns equal the recorded backtest's on each of 1,994 days. The script wraps the rule, to note the move that each order read, and the replay's fill function, so each position's cost, fee and payout come from the replay itself. The variants use the same replay with one change each. The *opposite side* gives each of the rule's orders with the other side. One run pays no fee. Two runs start with 10 and 100 times the capital. A grid of 12 runs varies the least move (0.025, 0.05, 0.075 and 0.10) and the days to the close (30, 60 and 90). The grid and the control describe the recorded rule: none of them is a trial of the unit.

**The quarter as the unit.** Each quarter's positions settle on one print, so they are not independent. The paper reports the wins and the returns by position, and then by quarter: the profit of each quarter's settled positions, their mean and its standard error, and a sign test of the quarters that made money. Where the two differ, the paper trusts the quarters.

**The figures.** Figure 2 moves. It adds each quarter's profit in time order, with the running total, so that a reader sees how few quarters make the result. The other figures are still.

## Does the rule beat bills?

The rule earned more than bills, with a small drawdown, but on a small exposure. Over 1,994 days from 2 July 2021 to 16 December 2026, the bankroll grew 39.0%, or 6.2% a year, while bills grew 22.1%, or 3.7% a year (Figure 1). The Sharpe ratio over bills was 1.14, with a standard error of 0.43 under Lo's (2002) formula, and the maximum drawdown was 1.4%. The harness's verdict is "paper trade": the DSR is 0.957 over two trials, StepM rejects a zero alpha, and the Sharpe ratio over bills after tax beats the benchmark's.

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth from 1 at 2 July 2021, after Kalshi's fee and before tax, for the recorded run, the same orders on the opposite side, and three-month bills. The recorded bankroll ends at 1.39, bills at 1.22, and the opposite side at 1.15.

The rule is mostly cash. Its mean gross exposure was 0.82% of the bankroll, so most of its return is the bill rate on idle money, and the excess over bills is about 2.5% a year. Its capital efficiency, the yearly excess return for each unit of exposure, is 2.90. Of 3,364 orders, which count each market on each day that it qualified, 105 filled at a later taker trade, and 102 had settled by the run. The fills spent 7.4% of what the orders could spend. The fees were 0.71% of the starting capital.

## Did the side that the stock market chose win more often than its price?

The side bought won much more often than its price implied. Of 102 settled positions, 68 won, or 66.7%, at a mean price of 50.2c before the fee and 51.6c with it. The prices imply 51.2 wins, and the costs with the fee imply 52.6. For independent positions, the chance of 68 or more wins at those prices is 0.0001, and at those costs 0.0003. Each dollar staked returned 56.3% after fees, and \$27,219 paid made \$15,321. A bootstrap over positions, with 10,000 draws, puts that return from +30.5% to +86.9% at the 5th and 95th percentiles.

![Figure 3](media/calibration.svg)

**Figure 3.** For each band of the price paid for the side bought, the share of its settled positions that won, against the band's mean price. The diagonal is a fair price.

Every band of price won more often than its price said (Figure 3). The cheapest band, at a mean of 23.6c, won 40.6% of 32 positions. The bands at 42.0c and 58.0c won 64.3% and 83.3%, and the dearest band, at 76.4c, won 85.2% of 27 positions. A favourite–longshot bias would make the cheap sides lose and the dear sides win. Here the cheap sides won too, which suggests that the stock signal, and not the price band, picked the winners.

**Table 1.** The settled positions by group: the count, the quarters, the share that won, the mean price before the fee, the return on each dollar staked, and the profit.

| Group | Positions | Quarters | Won | Mean price | On stake | Profit |
|---|---:|---:|---:|---:|---:|---:|
| All | 102 | 18 | 66.7% | 50.2c | +56.3% | \$15,321 |
| Bought yes | 82 | 14 | 59.8% | 49.6c | +36.2% | \$5,603 |
| Bought no | 20 | 5 | 95.0% | 52.6c | +82.8% | \$9,719 |
| Quarter in progress | 90 | 17 | 66.7% | 51.0c | +48.0% | \$12,228 |
| Quarter ended | 12 | 6 | 66.7% | 44.2c | +179.2% | \$3,093 |
| Without the best quarter | 95 | 17 | 65.3% | 50.5c | +56.3% | \$10,313 |
| Without the 3 best quarters | 85 | 15 | 61.2% | 50.3c | +29.0% | \$3,361 |
| Opposite side | 97 | 18 | 37.1% | 52.2c | −34.3% | −\$5,964 |

The no side carried most of the profit. The rule bought no in only five quarters, after the falls of the first two quarters of 2022, the first quarter of 2025, the first quarter of 2026 and one market of the third quarter of 2024. Those 20 positions won 19 times and made \$9,719, more than the 82 positions on the yes side, which won 59.8% and made \$5,603 (Table 1). Most positions were bought while the quarter was still in progress, on the move so far. The 12 positions bought after the quarter had ended won as often as the others, at a lower price, but they are too few to separate.

## Is the stock signal the cause, or the prices and the fills?

The opposite side is the control. It orders the same markets on the same days, with the same stake, and fills at the same kind of trade. Only the side differs. If the profit came from the band of prices, from the timing of the orders or from the fill rule, the opposite side would earn some of it. It earned none: its 97 settled positions won 37.1% at a mean price of 52.2c, and lost 34.3% of each dollar staked, or \$5,964 (Table 1). Its bankroll grew 15.3%, less than bills, with a Sharpe ratio over bills of −0.50 (Figure 1). Only 4 of its 18 quarters made money.

The control is not a mirror of the rule. The opposite side's fills differ, because its orders fill only at trades in which a taker bought its side. So it filled 101 orders against the rule's 105, and paid a slightly higher mean price. But the gap between the two is large against those differences. The rule's sides won 29.6 points more often than the control's, at prices 2.0c lower.

The family's other trial is a second control. `kalshi-gdp-stock-prior-quarter` buys the same way after the move in the quarter before the resolved quarter. The harness rejected it, with a Sharpe ratio over bills of −0.22 and a DSR of 0.078. So the move in the outcome's own quarter carries the signal, whereas the move of the quarter before carries none. That fits the claim that the GDP markets lag what the stock market says about the same quarter, and not a claim that stock returns lead output.

## How many quarters make the result?

The quarters agree less than the positions do. The 102 settled positions fall in 18 quarters, and the rule bought from one to eleven markets in each. Thirteen quarters made money and five lost. The mean profit was \$851 a quarter, with a standard error of \$370 and a t-statistic of 2.30. A sign test of 13 of 18 quarters against even odds gives a one-sided p of 0.048. So the quarters support the claim at the 5% level, but only just, whereas the positions give a p of 0.0001. The difference is the dependence: a quarter whose print surprised the market wins or loses on every threshold at once.

![Figure 2](media/quarters.svg)

**Figure 2.** The profit after fees of each quarter's settled positions, by the quarter that the GDP print resolves, added in time order with the running total. The colour is the side that the stock market's move chose. Quarters with no settled position are left out.

Three quarters gave 78% of the profit (Figure 2). The yes side of the third quarter of 2025 made \$5,008, with 6 of 7 positions won. The no side of the first quarter of 2025, bought after the fund fell 6% within the quarter, made \$3,678, with 5 of 5 won. The no side of the first quarter of 2022 made \$3,274, also with 5 of 5 won. Without these three quarters, the other 85 positions won 61.2% at a mean price of 50.3c, and returned 29.0% on each dollar staked (Table 1). That is still well above zero, which suggests that the result is not only three quarters. The worst quarter was the first of 2024. The fund rose by a log move of up to 0.074 within it, but only 1 of the 7 yes positions won, and the quarter lost \$957.

By the year of the quarter, the rule made money in five of six years. In 2024 it lost \$551, with 5 of 17 positions won. In 2022 it won 19 of 22 and made \$5,641, and in 2025 it won 18 of 23 and made \$9,211. The years 2021, 2023 and 2026 together made \$1,020.

## How sensitive is the result to its parameters?

The recorded rule is the best of its neighbours, but most of them also beat bills. Figure 4 shows the Sharpe ratio over bills of 12 runs that vary the least move and the window of days to the close. Eleven of the 12 are above zero. The one below, a move of 0.025 in a 60-day window, has −0.04. The others range from 0.45 to 1.14, and the median of all 12 is 0.65. The share of positions that won is from 59% to 74% in each run.

![Figure 4](media/grid.svg)

**Figure 4.** The Sharpe ratio over bills of the rule with each least move and each window of days to the close. The ring is the recorded rule. The line is the opposite side of the recorded rule. None of these runs is a trial.

The recorded rule's Sharpe ratio of 1.14 is the highest of the 12, and the next highest is 0.96. So a reader should expect a live Sharpe ratio nearer the grid's median than the record. The thesis fixed the parameters before the test, so the record is not chosen from the grid. But the grid shows that the record sits at the top of its neighbours by chance of the parameters, as well as by any edge. Larger moves give fewer fills: at a move of 0.10, the rule filled 17 to 34 orders in four to seven quarters.

## What do costs, capacity and the factors allow?

The fee costs little, but the market's size caps the rule. Before fees, the rule earned 6.3% a year with a Sharpe ratio over bills of 1.18, against 6.2% and 1.14 after them. The fees took about 4 points of the return on each dollar staked. The fills, not the fees, are the binding limit. With 10 times the capital, the rule's orders spent 0.8% of their budgets and staked \$28,300, about what the recorded run staked with one times the capital. Its return fell to 4.0% a year, and with 100 times the capital to 3.8%, against bills' 3.7%. So the taker trades on the rule's side cap it at about \$28,000 staked over five and a half years, or about \$5,000 a year. At a larger bankroll, the excess return is a rounding error.

The equity factors explain none of the return. We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, over the 1,338 days on which the factors are published. The factors explain 0.8% of the variance. The loading on the stock market is −0.011 ($\pm$ 0.008), and the loading on profitability is −0.010 ($\pm$ 0.005). The alpha after the factors is 2.6% a year ($\pm$ 1.0%), and Carhart's four factors give the same alpha. A rule whose signal is the stock market does not load on it, because it bets on GDP, not on stocks, and because it bets yes after rises and no after falls.

The record also raises two warnings that do not change the verdict. The sample holds none of the crisis windows that the harness checks, so its drawdown comes from calm markets. And the lower tail of the daily returns is heavy, with an exponent of 1.19, so the errors that assume finite kurtosis may be too small.

## What must a paper trade show?

A paper trade must show the edge on new quarters, and it will take years. The rule filled about 18.7 positions a year. At the measured mean return of 0.40 on each position's cost, with a standard deviation of 1.58, a one-sided test at 5% with 80% power needs 94 positions, or 5.1 years. At half that mean, it needs 378 positions, or 20 years. But the positions are not independent. By quarter, the mean return was 0.28 with a standard deviation of 0.81, and the same test needs 53 quarters. At 3.3 quarters with a fill a year, that is 16 years. The rule of the [paper-trading-length paper](../paper-trading-length/README.md), $T = 6.18/S^2$ years for a live Sharpe ratio $S$, gives 4.8 years at the recorded 1.14, and 19 years at half of it.

So the paper trade cannot show the edge in the usual six months, or in two years. What it can do in a year or two is check three things. First, that the live fills look like the replay's: about one fill in 30 orders, at prices that the decision saw. Second, that the side bought keeps winning more often than its price in most quarters, with no quarter like the first of 2024 in each year. Third, that the no side, which made most of the profit, still wins after a fall. A result that would refute the claim is a run of quarters in which the side bought wins no more often than its price, or a live Sharpe ratio over bills at or below zero after four quarters with fills.

## Discussion

The evidence favours the claim more than chance would, but less than the positions suggest. The opposite-side control and the family's other trial both point the same way: the stock market's move in the outcome's own quarter picked the winning side, and neither the price band nor the fills did. That fits the lag of thin markets that Wolfers and Zitzewitz (2004) describe. It does not fit a favourite–longshot bias (Snowberg & Wolfers, 2010, and Bürgi et al., 2025), because the cheap sides that the rule bought won more often than their price too. The three rules of the repository that buy the favourites of these markets were also rejected.

Two other explanations remain. The first is luck in a few quarters. Three quarters gave 78% of the profit, and the 2022 and 2025 falls were large, well-known events. A market that priced GDP from the last print and from surveys may have been slow in those quarters only. The rest still returned 29% on each dollar staked, but on 15 quarters. The second is that the move so far is a better signal late in the quarter, when the market has more to lag. The positions bought after the quarter had ended returned more, but they are 12 positions in six quarters, too few to say.

The rule's capacity limits what an edge could be worth. It staked about \$5,000 a year. Bürgi et al. (2025) find that takers lose much more than makers on Kalshi. A maker version of the rule would not cross the spread, but its orders would fill at other times and prices, so it is a different test.

## Limitations

- **Few independent events.** The result rests on 18 quarters, and the sign test of the quarters is just below 5%. The p-values by position assume independence, which the shared print breaks. Bixhili (2026) shows the same fault in out-of-sample tests on Kalshi's events, and Kolari and Pynnönen (2010) in tests of events that share a date.
- **Fills from trades, not quotes.** The replay fills only at later taker trades on the rule's side, so 3,259 of 3,364 orders found none. The historical order book would fill at the quotes.
- **A short sample with no crisis.** Kalshi's GDP markets start in 2021, and the sample holds no crisis window that the harness checks.
- **The fund for the index.** The rule reads `SPY`'s close, not adjusted for dividends, in place of the index.
- **The record is the best of its grid.** The parameters were fixed before the test, but they give the highest Sharpe ratio of 12 nearby rules.
- **No source reviewed for the stock–output link.** Its review is #2526. The test measures the side's wins directly, so the result does not rest on it.

## Conclusion

Kalshi's GDP markets did lag the stock market's move in the quarter, on the evidence of 2021 to 2026. The side that the move chose won 68 of 102 positions against 51.2 implied by the prices, and the opposite side lost a third of its stake. But the evidence is 18 quarters, three of which gave most of the profit, and the market's size caps the rule at about \$5,000 staked a year. The verdict "paper trade" is right: the rule is worth running forward, but a paper trade needs many years of quarters to show it.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bixhili, C. (2026). *Contract-level informational efficiency in prediction markets: Measurable ex post, not predictable ex ante*. SSRN preprint 7673098. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7673098).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. The Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. arXiv preprint. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The Kalshi GDP contracts are on the project's Modal Volume, under `observations/kalshi/`. The study reads them from the staging folder of `scripts/pull_series.py`, or from the local backtest store. The fund's closes, the bills and the GDP release times come from the unit's local backtest store, and the Fama–French factors from the shared local cache. `scripts/backtest.py` fills both.

```bash
uv run python scripts/backtest.py kalshi-gdp-stock-quarter   # the recorded run
uv run python scripts/gdp_stock_quarter_study.py    # results.jsonl
uv run python scripts/paper_figures.py              # the figures
```

The study stops if its replay differs from the recorded backtest by more than $10^{-6}$ on any day. The bootstrap uses 10,000 draws with seed 0. The models that wrote this paper are Anthropic's Claude models, run as the repository's agents: they proposed the rule in a draw, wrote its code and this text, and ran the checks. No person reviewed the text before it was merged.

### Quarters

**Table 2.** Each quarter with a settled position: the sides bought, the positions, the wins, the mean price before the fee, the money paid, the profit, and the largest move that an order read.

| Quarter | Side | Positions | Won | Mean price | Paid | Profit | Move |
|---|---|---:|---:|---:|---:|---:|---:|
| 2021 Q2 | yes | 1 | 1 | 82.5c | \$450 | \$88 | +0.077 |
| 2021 Q3 | yes | 1 | 0 | 71.0c | \$73 | −\$73 | +0.051 |
| 2021 Q4 | yes | 4 | 3 | 44.8c | \$565 | \$317 | +0.101 |
| 2022 Q1 | no | 5 | 5 | 50.6c | \$1,405 | \$3,274 | −0.097 |
| 2022 Q2 | no | 4 | 4 | 61.3c | \$3,428 | \$1,779 | −0.171 |
| 2022 Q3 | yes | 4 | 3 | 45.9c | \$253 | \$133 | +0.088 |
| 2022 Q4 | yes | 9 | 7 | 37.8c | \$757 | \$455 | +0.109 |
| 2023 Q1 | yes | 7 | 3 | 49.3c | \$403 | −\$273 | +0.075 |
| 2023 Q2 | yes | 7 | 5 | 49.6c | \$211 | \$39 | +0.080 |
| 2023 Q4 | yes | 8 | 8 | 57.9c | \$906 | \$573 | +0.106 |
| 2024 Q1 | yes | 7 | 1 | 56.8c | \$958 | −\$957 | +0.074 |
| 2024 Q3 | no, yes | 6 | 3 | 45.5c | \$1,220 | \$441 | +0.053 |
| 2024 Q4 | yes | 4 | 1 | 51.0c | \$74 | −\$35 | +0.057 |
| 2025 Q1 | no | 5 | 5 | 53.4c | \$5,319 | \$3,678 | −0.061 |
| 2025 Q2 | yes | 11 | 7 | 49.7c | \$1,580 | \$525 | +0.061 |
| 2025 Q3 | yes | 7 | 6 | 46.3c | \$8,888 | \$5,008 | +0.067 |
| 2026 Q1 | no | 5 | 4 | 43.9c | \$443 | \$499 | −0.050 |
| 2026 Q2 | yes | 7 | 2 | 54.2c | \$288 | −\$151 | +0.128 |

## Addenda

### 2026-12-27

**The third quarter of 2025 was not paid on its own print, and the results hold (#4436).** That quarter made the largest profit, \$5,008 (Table 2). The BEA cancelled its advance estimate on 24 November 2025, after the government shutdown, and Kalshi paid the markets that day at 3.8%. The contract's [terms](https://assets.kalshi.com/contract_terms/GDP.pdf) then use the previous quarter's most recent estimate, and the second quarter's was 3.8%. The BEA's [first estimate](https://www.bea.gov/news/2025/gross-domestic-product-3rd-quarter-2025-initial-estimate-and-corporate-profits) for the third quarter was 4.3%, on 23 December. It would have paid all 7 yes positions, not 6. The payouts are Kalshi's final ones, so no figure in this paper changes. But this quarter doesn't show that the fund's move told the print to the holders, because the print didn't decide what they got.

### 2027-01-02

**Correction to the live fill comparison (#5007).** We withdraw the benchmark of one fill in 30 orders. The replay recorded 3,364 daily buy requests and bought 105 markets. The rule could ask for the same market again after purchase. The replay counted that request but skipped it before looking for a trade. The difference between the two counts cannot tell us how often a later taker trade was missing.

For the live comparison, count distinct markets requested and bought over the same dates and compare dollars spent per purchase. An estimate of the fill rate per attempt needs a replay that excludes skipped requests. This correction leaves the purchases, returns and verdict unchanged.
