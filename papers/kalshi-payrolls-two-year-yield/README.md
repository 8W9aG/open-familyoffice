# Do Kalshi's Payrolls Markets Lag the Move in the 2-Year Treasury Yield?

Kalshi lists contracts that pay one dollar if the first estimate of a month's US nonfarm payrolls is above a threshold. We test a rule that reads the 2-year Treasury yield's change over the last 28 days. In the week before a report, after a rise of 0.10 points or more, the rule buys yes, and after a fall of 0.10 points or more, it buys no, at prices from 15c to 85c. From March 2023 to December 2026, a replay of the rule earned 12.1% a year against 4.6% for bills, with a Sharpe ratio over bills of 0.92 $\pm$ 0.52 and a drawdown of 6.7%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.963 over one trial. The sides bought won 129 of 215 settled positions, where their prices implied 116.8, and the same orders on the opposite side lost 25% of each dollar staked. But the evidence comes from 39 payrolls reports, not 215 independent bets. Twenty-four reports made money (sign test p = 0.10), and three reports in 2026 gave 65% of the profit. Larger moves of the yield did no better than small ones. Five other rules on the same markets were rejected. With all six counted as trials, the deflated Sharpe ratio falls to 0.65, or to 0.90 if they count as two independent trials. The verdict says that the rule is worth watching, not that its edge is shown.

**Status:** Published 2026-12-16. Changes since are in the addenda at the end.

## Introduction

A thin market can lag a deep one. Wolfers and Zitzewitz (2004) report that a prediction market on the fall of Saddam Hussein "responded to news about Iraq with a slight lag relative to deeper financial markets", which is evidence from one contract. The market for Treasury notes is deep and trades all day. The thesis of the rule assumes that the 2-year yield moves on news that bears on the Federal Reserve's next steps, which include the state of the labour market. Kalshi's markets on the monthly payrolls report are thin: in this test, only 226 of 909 daily orders found a later taker trade on their side. Each report's ladder of thresholds settles on one number that the Bureau of Labor Statistics (BLS) publishes once a month, usually early in the month. If those markets are slow to take in what the bond market has learned since the last report, a rule that reads the bond market should buy the side that later wins more often than its price implies.

Three facts make the test hard to read. First, the 2-year yield can also move on inflation and on the Fed's own words, so a large move need not forecast payrolls. Second, all of a report's markets settle on one print. A rule that buys twelve thresholds of one report makes one bet twelve times, so a count of positions overstates the evidence. Third, the repository tried five other rules on these markets alone before this one. They read weekly jobless claims, the ADP survey, a base rate of past reports, claims and ADP together, and small-cap stocks, and the harness rejected each of them.

This paper reports the evidence on [`kalshi-payrolls-two-year-yield`](https://open-familyoffice.com/strategies/kalshi-payrolls-two-year-yield.html), a rule whose recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what a paper trade must show before any capital goes in. This paper is that record. It asks whether the side that the yield chose won more often than its price, and how much of the result comes from a few reports. It also asks what the other rules on the same markets imply, and how long a paper trade must run.

The contributions are these:

- A replication of the recorded backtest from the harness's own contract replay, exact on each of 1,376 days, with each position and the yield's change that the rule read taken from the replay.
- A test of the wins against the prices paid, by position and by report, with the report as the unit that the paper trusts.
- A control that buys the opposite side of the same markets on the same days, which separates the yield signal from the band of prices and from the fills.
- The split of the result by side, by size of the yield's move, by year and by report, and a grid of nearby rules.
- The deflated Sharpe ratio with the five earlier rules on the same markets counted as trials, the rule's fees, capacity and factor loadings, and the length of paper trade that it needs.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) survey prediction markets and find their prices about as accurate as polls and forecasters. They name two known faults: a bias against long shots, and a lag on thin markets. The lag is the mechanism of this rule. Their own evidence on payrolls is weak, and it does not test a lag. On 16 releases, the Economic Derivatives market of Goldman Sachs and Deutsche Bank forecast payrolls with a mean absolute error of 72.2, against 71.1 for the survey consensus. The authors find "no statistically (or economically) meaningful differences in forecast performance". They also warn that "this early sample is sufficiently small that precise conclusions are difficult to draw", and they report no test statistic. That market matched the consensus, which says nothing on whether it lagged a deeper market. The step from their survey to a rule that reads the 2-year yield and trades Kalshi's payrolls markets is the repository's, not theirs. The claim that the 2-year yield responds to news about jobs is the thesis's assumption, and no reviewed source in the repository tests it. So this paper does not rest on it: the test measures directly whether the side that the yield chose won.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) study Kalshi's contracts from 2021 to April 2025. They find that prices predict outcomes, with a favourite–longshot bias in which cheap contracts win too rarely, and that takers lose much more after fees than makers. The bias weakens in 2025, the last year of their sample. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) trace that bias in horse racing to misjudged probabilities. Page and Clemen (2013, [review](../../docs/literature/prediction-market-calibration.md)) find on Intrade that prices far from resolution sit too close to 50%, and Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) finds that calibration on Kalshi and Polymarket varies by domain and by time to resolution. Each of these predicts a bias by price, whatever the bond market did. But Page and Clemen find the bias grows with the time to expiration, and that prices near expiration are close to calibrated. The rule trades only in a market's last seven days, so these sources predict little bias in its sample. The opposite-side control of this paper tests that alternative, because it buys the same markets at the other side's price.

Bixhili (2026, [review](../../docs/literature/kalshi-contract-efficiency.md)) tests 244 Kalshi contracts from 21 events, and finds that naive contrarian and momentum rules lose after fees. Her paper also shows why the count of independent events matters: when folds pool contracts of one event, a predictor's out-of-sample $R^2$ rises from −0.034 to a spurious +0.028. Kolari and Pynnönen (2010, [review](../../docs/literature/event-study-cross-correlation.md)) show the same fault in event studies: when firms share an event date, a small correlation between their returns makes the usual tests reject far too often. This paper reports each result by report for the same reason.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs. [Do Kalshi's GDP Markets Lag the Stock Market's Move in the Quarter?](../kalshi-gdp-stock-quarter/README.md) tests the same kind of rule on Kalshi's GDP markets, with the stock market as the deep market. Its method is the model for this paper, and its result is the closest comparison.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price in dollars reads as an *implied probability* of that side. The replay treats a market's book as one book for both sides, so the no price is one less the yes price, and a trade has no *margin* of its own: the fee is the cost. A *taker* accepts an offer that is already on the book. The *return on each dollar staked* is what a set of positions paid over what it cost, with fees, less one. A day's *excess return* is the bankroll's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of the periods a year. The replay counts every calendar day as a period. Its standard error is Lo's (2002) error for independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak. *Capital efficiency* is the harness's yearly excess return over bills for each unit of gross exposure, from the daily excess returns and exposures.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). With one trial, it is the probabilistic Sharpe ratio (PSR) against zero. The verdict also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, a Sharpe ratio over bills after costs and tax above the benchmark's, and a maximum drawdown of at most 50%. From protocol version 12, a run on discrete events passes the position check with one filled order. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market.** Kalshi's payrolls series (`KXPAYROLLS`, and the older `PAYROLLS` and `PROLLS` ids) holds, for each monthly report, a ladder of markets, one for each threshold, such as `KXPAYROLLS-26NOV-T200000`. The id gives the month of the data and the threshold of the change in nonfarm payrolls. A market pays yes when the BLS's first estimate is above its threshold, and it closes at the report. The repository holds the trades of 441 such markets, with the side of the taker of each trade. Of these, 409 had settled by the run, on 44 reports from April 2023 to November 2026.

**The signal.** The rule reads the 2-year Treasury yield at constant maturity, FRED's `DGS2`, as it was known at the decision. The repository's FRED store keeps the time at which each value became known, so the rule never reads a value before its publication. The *change* is the newest known value less the last value dated 28 or more days before it, in percentage points.

**The rule.** Once a day at 00:00 UTC, the rule computes the change. After a change of +0.10 or more, the side is yes, because a rising yield says that the bond market expects a stronger labour market. After a change of −0.10 or less, the side is no. Otherwise no market gets an order. For each open market that closes within 7 days, the rule buys the side when its last traded price is from 15c to 85c. Each order spends 5% of the bankroll, and each market is bought at most once. Each position is held to its payout. Idle cash earns the bill rate. The thesis fixed every parameter before the test, on 12 December 2026, and none was changed after it. The price band and the stake are those of the first payrolls rule, `kalshi-payrolls-claims`. The thesis chose 0.10 points as about one standard deviation of the yield's 28-day change in calm years. The unit's family has one trial.

**The other rules on these markets.** Before this rule, the repository tested five rules that trade only these payrolls markets, each in a family of its own: `kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge`, `kalshi-payrolls-base-rate`, `kalshi-payrolls-claims-agree` and `kalshi-payrolls-small-cap-lead`. The thesis of this rule names the first three among the write-ups read before it was written. Because each rule is its own family, the harness's DSR does not count them. This paper also gives the DSR with all six counted, from each rule's recorded daily excess return over the 1,376 days that all six share, and with the number of independent trials that the repository estimates from their correlation. A seventh rejected rule, `kalshi-large-taker-follow`, trades these markets with Kalshi's Fed and CPI markets, and the count leaves it out.

**Fills, costs and tax.** The repository holds no record of Kalshi's order book. So an order fills only at the trades after its decision in which a taker bought the same side, within one day, at each trade's price and up to its size. Each order is cancelled at the next scheduled payrolls release, so no fill uses a price set after the print. Each fill pays Kalshi's fee, $0.07 \times C \times p (1 - p)$ for $C$ contracts at price $p$, rounded up to the cent, which Bürgi et al. (2025) give as the fee on both sides of a trade. Positions are marked each day at their side's last traded price. The daily returns and the metrics of this paper are before tax. The harness's excess check reads them after the United Kingdom's tax, which the repository's tax regime applies to the gains.

**The split at the source's date.** The harness splits the run at the end of the year of the source's publication, 31 December 2004. All 1,376 days are after it, so the whole run is out of sample for Wolfers and Zitzewitz (2004).

**The replication and the runs.** The script `scripts/payrolls_two_year_study.py` loads the contracts, the yield and the bills as the backtest did, and calls the harness's replay with the recorded run's time. Its daily returns equal the recorded backtest's on each of 1,376 days. The script wraps the rule, to note the change that each order read, and the replay's fill function, so each position's cost, fee and payout come from the replay itself. The variants use the same replay with one change each. The *opposite side* gives each of the rule's orders with the other side. One run pays no fee. Two runs start with 10 and 100 times the capital. A grid of 12 runs varies the least change (0.05, 0.10, 0.15 and 0.20 points) and the look-back (14, 28 and 56 days). The grid and the control describe the recorded rule: none of them is a trial of the unit.

**The report as the unit.** Each report's positions settle on one print, so they are not independent. The paper reports the wins and the returns by position, and then by report: the profit of each report's settled positions, their mean and its standard error, and a sign test of the reports that made money. Where the two differ, the paper trusts the reports.

**The figures.** Figure 3 moves. It adds each report's profit in time order, with the running total, so that a reader sees how few reports make the result. The other figures are still.

## Does the rule beat bills?

The rule earned more than bills, with a small drawdown, but on a small exposure. Over 1,376 days from 12 March 2023 to 16 December 2026, the bankroll grew 53.7%, or 12.1% a year, while bills grew 18.6%, or 4.6% a year (Figure 1). The Sharpe ratio over bills was 0.92, with a standard error of 0.52 under Lo's (2002) formula, and the maximum drawdown was 6.7%. The harness's verdict is "paper trade": the DSR is 0.963 over one trial, StepM rejects a zero alpha, and the Sharpe ratio over bills after tax beats the benchmark's.

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth from 1 at 12 March 2023, after Kalshi's fee and before tax, for the recorded run, the same orders on the opposite side, and three-month bills. The recorded bankroll ends at 1.54, bills at 1.19, and the opposite side at 0.84.

The rule is mostly cash. Its mean gross exposure was 0.42% of the bankroll, and it held a position on 14.5% of the days. So most of its return is the bill rate on idle money, and the excess over bills is about 7.5 points a year. Its capital efficiency is 17.0. Of 909 orders, which count each market on each day that it qualified, 226 filled at a later taker trade, and 215 had settled by the run. The fills spent 11.5% of what the orders could spend. The fees were 3.72% of the starting capital. The bankroll was flat for most of 2023 to 2025 and made most of its gain in 2026 (Figure 1), a pattern that the section on reports explains.

## Did the side that the yield chose win more often than its price?

The side bought won more often than its price implied, though by less than in the GDP paper. Of 215 settled positions, 129 won, or 60.0%, at a mean price of 54.3c before the fee and 55.7c with it. The prices imply 116.8 wins, and the costs with the fee imply 119.9. For independent positions, the chance of 129 or more wins at those prices is 0.036, and at those costs 0.090. Each dollar staked returned 23.3% after fees, and \$148,208 paid made \$34,564. A bootstrap over positions, with 10,000 draws, puts that return from +10.2% to +36.1% at the 5th and 95th percentiles, and 0.4% of the draws are at or below zero. The bootstrap treats positions as independent, so it is too narrow.

**Table 1.** The settled positions by group: the count, the reports, the share that won, the mean price before the fee, the return on each dollar staked, and the profit after fees.

| Group | Positions | Reports | Won | Mean price | Return on stake | Profit |
|---|---:|---:|---:|---:|---:|---:|
| All | 215 | 39 | 60.0% | 54.3c | +23.3% | \$34,564 |
| Bought yes | 129 | 20 | 64.3% | 55.5c | +23.1% | \$19,945 |
| Bought no | 86 | 19 | 53.5% | 52.6c | +23.6% | \$14,619 |
| Change 0.10 to 0.20 | 132 | 20 | 65.2% | 54.2c | +32.8% | \$34,654 |
| Change 0.20 to 0.40 | 42 | 15 | 47.6% | 50.7c | −10.2% | −\$3,165 |
| Change 0.40 or more | 41 | 9 | 56.1% | 58.6c | +27.4% | \$3,075 |
| 2023 | 17 | 7 | 64.7% | 56.4c | +37.1% | \$2,472 |
| 2024 | 46 | 12 | 50.0% | 54.4c | +2.7% | \$563 |
| 2025 | 35 | 10 | 57.1% | 51.9c | +5.0% | \$2,240 |
| 2026 | 117 | 10 | 64.1% | 54.7c | +38.6% | \$29,288 |
| Without the best report | 203 | 38 | 57.6% | 54.8c | +19.4% | \$26,820 |
| Without the best three | 175 | 36 | 50.9% | 54.5c | +10.3% | \$12,080 |
| Opposite side | 214 | 39 | 40.7% | 49.1c | −24.7% | −\$32,902 |

Both sides made money, but by different routes (Table 1). The yes side won 64.3% of the time at a mean price of 55.5c, about 11 wins more than its prices implied. The no side won 53.5% at 52.6c, less than one win more than its prices implied, yet it returned about as much on each dollar staked. Its wins came on its larger positions, such as the five that all won in February 2025, so it returned more for each dollar than for each position.

The size of the yield's change does not order the result. If the bond market's move carried news about payrolls, a larger move should forecast better. Instead, the positions after a change of 0.10 to 0.20 points made all of the profit, and the positions after a change of 0.20 to 0.40 points lost. Those after a change of 0.40 points or more won less often than the smallest band. One guess is that a large 28-day move of the 2-year yield is more often a move on inflation or on the Fed, which says little about a month's jobs. The test cannot check that guess, and the pattern is also what noise in a small sample would give.

The prices of the sides bought were not well calibrated in the way that a lag predicts at every price (Figure 2). The cheapest band, at a mean price of 24c, won 45% of 60 positions. The band at 43c won 46%, the band at 57c won 62%, and the dearest band, at 75c, won 72%, slightly less than its price. So most of the excess wins came from cheap sides that won. That is the reverse of the favourite–longshot bias that Bürgi et al. (2025) find on Kalshi, in which cheap contracts win too rarely, so the bias does not explain the result. The rule's cheapest band is from 15c to 35c, so it holds no contract as cheap as the long shots in which that bias is strongest.

![Figure 2](media/calibration.svg)

**Figure 2.** Each band of the price paid for the side bought: the share of its settled positions that won, against the band's mean price. The diagonal is a fair price, and the number beside each dot is the count of positions.

## Is the yield signal the cause, or the prices and the fills?

The opposite side lost, so the band of prices and the fills do not make the result alone. The control buys the same markets on the same days with the same stake, but on the side that the yield's move did not choose. It won 40.7% of 214 settled positions at a mean price of 49.1c, and each dollar staked lost 24.7%. Its bankroll fell 16.0%, or 4.5% a year, with a drawdown of 26.4% (Figure 1). Kalshi's fee and the replay's fills are the same for both sides, so they cannot make one side gain and the other lose. Twenty of the control's 39 reports made money, so its loss comes from a few large losing reports, the mirror of the rule's few large gains.

The control does not separate the yield from everything else that moved with it. The yield's change is public, and a trader who read it would have bought the same side. If Kalshi's prices were slow to absorb any public news of the month, the control would lose for that reason too. The test shows that the side that the yield chose was underpriced in this sample, not that the yield itself was the news.

## How many reports make the result?

By report, the evidence is weaker than by position. Each of the 39 reports with a settled position gives one profit, from all of its markets (Figure 3 and Table 2 in the Appendices). Twenty-four of the 39 made money. If each report were a fair coin, the chance of 24 or more is 0.10. The mean profit of a report was \$886, with a standard error of \$486, so the t-statistic is 1.83.

![Figure 3](media/releases.svg)

**Figure 3.** The profit after fees of each report's settled positions, by the day of the report, added one report at a time with the running total. Blue reports bought yes after a rise of the 2-year yield, and orange ones bought no after a fall. The figure moves.

A few reports made most of the profit, and all of them were recent. The three best reports, in September, June and April 2026, made \$22,484, or 65% of the total. Without the best report, the rest returned 19.4% on each dollar staked, and without the best three, 10.3%, on 36 reports in which the sides won fewer times than their prices implied. By year, 2026 made \$29,288 of the \$34,564. The rule filled more positions in each report in 2026: 117 positions in ten reports, against 46 in twelve reports in 2024. The years 2024 and 2025 together returned under 5% on each dollar staked. The worst report, in August 2025, lost \$6,857 on three yes positions that all lost.

So the result is mostly 2026. In 2023 to 2025, the rule made \$5,275 on \$72,340 paid, or about 7% on each dollar staked, over 29 reports. That is a small edge that a coin could give. In 2026, it made \$29,288 on \$75,868 paid, over ten reports.

## What do the other rules on these markets imply?

The rule is the best of six that the repository tried on these markets, and the DSR should count the others. Five earlier rules on Kalshi's payrolls markets all failed the harness (Figure 4). Their Sharpe ratios over bills, on the same 1,376 days, range from −0.61 to +0.36 a year. Each is a family of its own, so the recorded DSR of this rule counts one trial, and equals its PSR, 0.963. With all six counted as trials, and the variance of their Sharpe ratios taken from the six, the DSR is 0.653. The DSR assumes independent trials, and these six trade the same markets. The repository's count of independent trials, from the eigenvalues of the six rules' daily excess returns, is 2, and with two trials the DSR is 0.898. Both are under the 0.95 that the verdict needs.

![Figure 4](media/family.svg)

**Figure 4.** The Sharpe ratio over bills a year of each rule's recorded run on Kalshi's payrolls markets, over the same 1,376 days. The 2-year yield's rule alone has the verdict "paper trade".

The six rules read different signals, so they are not one search over a parameter. But they share the market, the period, the price band and the hold to payout, and each was written after the earlier ones had failed. A reader who counts them as the trials of one question, whether any public signal leads Kalshi's payrolls prices, should read a DSR from 0.65 to 0.90, not 0.96. The harness's protocol counts trials by family, and it is not this paper's place to change that rule. The difference is a reason to want more evidence before any capital goes in.

## How sensitive is the result to its parameters?

The recorded rule is the best of its grid, but most nearby rules also beat bills (Figure 5). Of 12 runs that vary the least change from 0.05 to 0.20 points and the look-back from 14 to 56 days, ten have a positive Sharpe ratio over bills. The recorded rule, at 0.10 points over 28 days, has the highest, 0.92. The next best are a change of 0.15 points over 28 days, at 0.71, and 0.15 points over 56 days, at 0.67. The two runs below zero use the 14-day look-back, at the smallest and the largest least change. A change of 0.05 points over 28 days, which trades on most days, has a Sharpe ratio of only 0.19.

![Figure 5](media/grid.svg)

**Figure 5.** The Sharpe ratio over bills of the rule with each least change of the 2-year yield and each look-back. The ring is the recorded rule, and the orange line is the opposite side of the recorded rule. None of these runs is a trial.

So the sign of the result holds across the parameters, but its size does not. The recorded rule's Sharpe ratio is from 0.2 to 0.7 above its four nearest neighbours, which suggests that some of it is luck in the choice. The parameters were fixed before the test, so this is luck of the draw, not a search.

## What do costs, capacity and the factors allow?

The fee costs something, but the market's size caps the rule. Before fees, the rule earned 12.8% a year with a Sharpe ratio over bills of 1.01, against 12.1% and 0.92 after them. The fees took about 3 points of the return on each dollar staked. The fills, not the fees, are the binding limit. With 10 times the capital, the rule's orders spent 1.6% of their budgets and staked about \$203,000 over the run, a little more than the \$167,000 that the recorded run staked with one times the capital. Its return fell to 5.5% a year, and with 100 times the capital to 4.7%, against bills' 4.6%. So the taker trades on the rule's side cap it at about \$200,000 staked over three and three-quarter years, or about \$54,000 a year. At a larger bankroll, the excess return is a rounding error.

The equity factors explain none of the return. We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, over the 914 days on which the factors are published. The factors explain 0.5% of the variance, and no loading is more than 1.5 standard errors from zero. The alpha after the factors is 7.3% a year ($\pm$ 4.0%), and Carhart's four factors give 7.5% ($\pm$ 4.0%).

The record also raises two warnings that do not change the verdict. The sample holds none of the crisis windows that the harness checks, so its drawdown comes from calm markets. And the lower tail of the daily returns is very heavy, with an exponent of 0.48, so the errors that assume finite kurtosis, including the DSR's, may be too small.

## What must a paper trade show?

A paper trade must show the edge on new reports, and it will take years. The rule filled about 57 positions a year. At the measured mean return of 0.22 on each position's cost, with a standard deviation of 1.36, a one-sided test at 5% with 80% power needs 231 positions, or 4.0 years. At half that mean, it needs 925 positions, or 16 years. But the positions are not independent. By report, the mean return was 0.088 with a standard deviation of 0.80, and the same test needs 508 reports. At about 10 reports with a fill a year, that is 49 years. The rule of the [paper-trading-length paper](../paper-trading-length/README.md), $T = 6.18/S^2$ years for a live Sharpe ratio $S$, gives 7.3 years at the recorded 0.92, and 29 years at half of it.

So the paper trade cannot show the edge in the usual six months, or in two years. What it can do in a year is check three things. First, that the live fills look like the replay's: about one fill in four orders, at prices that the decision saw. Second, that the side bought keeps winning more often than its price in most reports, and that 2026 was not a single good year. Third, that the edge does not need the cheapest sides alone. A result that would refute the claim is a year of reports in which the side bought wins no more often than its price, or a live Sharpe ratio over bills at or below zero after twelve reports with fills.

## Discussion

The evidence favours the claim, but it is weaker than the verdict suggests. The opposite-side control points the same way as the rule: the side that the yield's change chose won more often than its price, and the other side lost. That fits the lag of thin markets that Wolfers and Zitzewitz (2004) describe. It does not fit a favourite–longshot bias (Snowberg & Wolfers, 2010, and Bürgi et al., 2025), because the cheap sides that the rule bought won more often than their price, not less.

Three findings weigh against the claim. First, larger moves of the yield did not forecast better, although a link from the bond market's news to payrolls predicts that they should. Second, the result is mostly one year, 2026, and three reports in it. In 2023 to 2025, about 7% on each dollar staked over 29 reports is within what chance gives. Third, the rule is the only one of six on these markets that passed, and with the six counted as trials the DSR is 0.65. The GDP paper's rule, which reads the stock market, has a stronger case on fewer events: its sides won 68 of 102 positions against 51.2 implied, and its opposite side lost a third of its stake.

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) find that Polymarket priced the public trades of its skilled traders within seconds by late 2025, so that for a retail trader the market is in effect semi-strong-form efficient. A daily rule that reads a public yield should then find no edge, unless Kalshi's payrolls markets are slower than Polymarket. The rejected `kalshi-large-taker-follow`, which followed large takers on these markets, lost for the reason that review gives: the price had moved before it could trade.

Two other explanations remain. The first is that Kalshi's payrolls markets grew in 2026 and their new traders anchored on the last report, which would make the edge real but recent. The second is that the 2026 reports had news that moved both the yield and payrolls, such as a turn in the labour market, and that a few such months made the result. A longer record can tell these apart, and the paper trade is the way to get it.

## Limitations

- **Few independent events.** The result rests on 39 reports, and the sign test of the reports is 0.10. The p-values by position assume independence, which the shared print breaks. Bixhili (2026) shows the same fault in out-of-sample tests on Kalshi's events, and Kolari and Pynnönen (2010) in tests of events that share a date.
- **One good year.** Most of the profit is from 2026, when the markets were larger. The years before return little.
- **Other rules on the same markets.** Five rejected rules on these markets alone came before this one, and a sixth traded them with other series. The harness counts them in other families, so its DSR does not allow for them.
- **Fills from trades, not quotes.** The replay fills only at later taker trades on the rule's side, so 683 of 909 orders found none. The historical order book would fill at the quotes.
- **A short sample with no crisis, and a heavy tail.** Kalshi's payrolls markets in the store start in 2023, and the sample holds no crisis window that the harness checks. The tail exponent of 0.48 makes the errors that rest on kurtosis unreliable, and Lo's (2002) error and annualisation assume independent returns.
- **No consensus forecast.** The rule cannot tell a move of the yield that the consensus forecast already holds from one that it does not.
- **No source reviewed for the yield–payrolls link.** The test measures the side's wins directly, so the result does not rest on it.

## Conclusion

Kalshi's payrolls markets may lag the 2-year Treasury yield's move over the month before a report, on the evidence of 2023 to 2026. The side that the move chose won 129 of 215 positions against 116.8 implied by the prices, and the opposite side lost a quarter of its stake. But the evidence is 39 reports, three of them gave most of the profit, larger moves did no better, and the rule is the only one of six on these markets to pass. The verdict "paper trade" lets the rule run forward, which is the right next step. A paper trade needs many years of reports to show the edge, and a year of reports can refute it.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bixhili, C. (2026). *Contract-level informational efficiency in prediction markets: Measurable ex post, not predictable ex ante*. SSRN preprint 7673098. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7673098).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. The Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. arXiv preprint. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper 7745681. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The Kalshi payrolls contracts are on the project's Modal Volume, under `observations/kalshi/`. The study reads them from the unit's local backtest store, the shared backtest store, or the staging folder of `scripts/pull_series.py`. The yield, the bills and the payrolls release times come from the unit's local backtest store, and the Fama–French factors from the shared local cache. `scripts/backtest.py` fills them.

```bash
uv run python scripts/backtest.py kalshi-payrolls-two-year-yield   # the recorded run
uv run python scripts/payrolls_two_year_study.py    # results.jsonl
uv run python scripts/paper_figures.py              # the figures
```

The study stops if its replay differs from the recorded backtest by more than $10^{-6}$ on any day. The bootstrap uses 10,000 draws with seed 0. The models that wrote this paper are Anthropic's Claude models, run as the repository's agents: they proposed the rule in a draw, wrote its code and this text, and ran the checks. No person reviewed the text before it was merged.

### Reports

**Table 2.** Each report with a settled position: the sides bought, the positions, the wins, the mean price before the fee, the money paid, the profit, and the largest change of the 2-year yield that an order read, in points.

| Report | Side | Positions | Won | Mean price | Paid | Profit | Change |
|---|---|---:|---:|---:|---:|---:|---:|
| 7 Apr 2023 | no | 2 | 1 | 61.6c | \$220 | \$58 | −0.80 |
| 5 May 2023 | yes | 3 | 2 | 54.2c | \$1,913 | \$1,009 | +0.17 |
| 2 Jun 2023 | yes | 1 | 1 | 57.0c | \$6 | \$4 | +0.43 |
| 7 Jul 2023 | yes | 4 | 2 | 49.5c | \$162 | \$36 | +0.54 |
| 1 Sep 2023 | yes | 2 | 1 | 56.0c | \$749 | \$152 | +0.16 |
| 6 Oct 2023 | yes | 3 | 3 | 65.9c | \$3,507 | \$1,174 | +0.25 |
| 8 Dec 2023 | no | 2 | 1 | 54.0c | \$102 | \$39 | −0.27 |
| 5 Jan 2024 | no | 1 | 0 | 62.0c | \$16 | −\$16 | −0.47 |
| 2 Feb 2024 | yes | 3 | 3 | 52.3c | \$292 | \$277 | +0.11 |
| 8 Mar 2024 | yes | 3 | 2 | 57.0c | \$486 | \$10 | +0.44 |
| 5 Apr 2024 | yes | 7 | 7 | 50.7c | \$2,208 | \$1,948 | +0.16 |
| 3 May 2024 | yes | 7 | 1 | 45.1c | \$5,286 | −\$2,092 | +0.37 |
| 7 Jun 2024 | no | 3 | 0 | 70.6c | \$627 | −\$627 | −0.12 |
| 5 Jul 2024 | no | 4 | 2 | 62.5c | \$157 | −\$75 | −0.22 |
| 2 Aug 2024 | no | 4 | 4 | 65.4c | \$2,250 | \$862 | −0.41 |
| 6 Sep 2024 | no | 4 | 3 | 49.3c | \$828 | \$2,206 | −0.29 |
| 4 Oct 2024 | no | 4 | 0 | 53.4c | \$1,236 | −\$1,236 | −0.27 |
| 1 Nov 2024 | yes | 4 | 0 | 55.2c | \$2,593 | −\$2,593 | +0.56 |
| 6 Dec 2024 | no | 2 | 1 | 43.5c | \$4,748 | \$1,900 | −0.14 |
| 10 Jan 2025 | yes | 3 | 3 | 50.0c | \$2,855 | \$3,278 | +0.18 |
| 7 Feb 2025 | no | 5 | 5 | 53.0c | \$9,835 | \$6,241 | −0.11 |
| 7 Mar 2025 | no | 4 | 2 | 56.4c | \$3,064 | −\$908 | −0.11 |
| 4 Apr 2025 | no | 3 | 0 | 60.4c | \$900 | −\$900 | −0.10 |
| 2 May 2025 | no | 4 | 2 | 56.9c | \$572 | −\$481 | −0.20 |
| 6 Jun 2025 | yes | 2 | 1 | 64.2c | \$7,431 | \$47 | +0.22 |
| 3 Jul 2025 | no | 2 | 1 | 48.2c | \$2,478 | −\$330 | −0.22 |
| 1 Aug 2025 | yes | 3 | 0 | 51.4c | \$6,857 | −\$6,857 | +0.21 |
| 5 Sep 2025 | no | 4 | 4 | 40.8c | \$1,614 | \$1,250 | −0.32 |
| 16 Dec 2025 | no | 5 | 2 | 45.2c | \$9,349 | \$899 | −0.10 |
| 9 Jan 2026 | no | 10 | 7 | 47.6c | \$9,302 | \$1,747 | −0.14 |
| 6 Mar 2026 | no | 11 | 11 | 51.8c | \$13,680 | \$4,965 | −0.11 |
| 3 Apr 2026 | yes | 13 | 13 | 50.4c | \$5,861 | \$7,117 | +0.54 |
| 8 May 2026 | yes | 13 | 12 | 58.1c | \$12,874 | \$5,952 | +0.11 |
| 5 Jun 2026 | yes | 15 | 15 | 61.8c | \$14,780 | \$7,623 | +0.11 |
| 2 Jul 2026 | yes | 11 | 3 | 57.9c | \$3,204 | −\$292 | +0.11 |
| 7 Aug 2026 | yes | 9 | 0 | 55.8c | \$4,170 | −\$4,170 | +0.14 |
| 4 Sep 2026 | yes | 12 | 12 | 47.2c | \$10,013 | \$7,744 | +0.21 |
| 2 Oct 2026 | yes | 11 | 2 | 67.5c | \$1,008 | −\$422 | +0.67 |
| 6 Nov 2026 | no | 12 | 0 | 47.8c | \$975 | −\$975 | −0.27 |

## Addenda

### 2026-12-24

**The verdict is now "rejected": the recorded run missed a report on which all 11 positions lost (#4034).** The backtest of 16 December 2026 read a local copy of Kalshi's trades and payouts that ended on 3 December. The rule had bought 11 contracts on the payrolls report of 4 December. The copy had no payout for them, so the run held them at their last prices to its end. This paper therefore counts 226 filled orders but only 215 settled positions, and it does not say that a report was missing.

We ran the backtest again to the same end, with the same rule and code, on data that holds every payout. The 2-year yield had risen 0.23 points in 28 days, so the rule bought yes in 11 markets, at a mean price of 59c. It paid \$21,032, its largest outlay on one report, and lost all of it. The bankroll fell 13.5% on 5 December, the first daily mark after the report. No day before 4 December changes.

| | As published | On complete data |
| --- | ---: | ---: |
| Verdict | paper trade | rejected |
| Return a year | 12.1% | 8.0% |
| Sharpe ratio over bills | 0.92 $\pm$ 0.52 | 0.36 $\pm$ 0.52 |
| Maximum drawdown | 6.7% | 13.8% |
| DSR, one trial | 0.963 | 0.758 |
| DSR, six trials | 0.65 | 0.37 |
| DSR, two independent trials | 0.90 | 0.60 |
| Settled positions won | 129 of 215 | 129 of 226 |
| Wins that the prices implied | 116.8 | 123.4 |
| Return on each dollar staked | +23% | +8% |
| Reports that made money | 24 of 39 | 24 of 40 |
| Mean profit a report, t-statistic | 1.83 | 0.47 |

**What no longer holds.** The deflated Sharpe ratio, StepM and the excess check all fail. The wins are no longer unlikely at the prices paid (p = 0.22, before 0.04). The bought yes side now loses 1% of each dollar staked, where it earned 23%. Without its three best reports, the rule loses money. The rule is also no longer the best of the six on these markets: `kalshi-payrolls-adp-bridge`, which is rejected too, has a Sharpe ratio over bills of 0.42 on the same days.

**What still holds.** The paper's own warnings do: the evidence is a few reports, not 215 bets, and the profit came from three of them. One report removed 61% of the profit. The opposite side of the same orders still loses, at 23% of each dollar staked, so the control does not turn the result into an edge for the other side.

The unit needs no paper trade now, so the section on the length of one does not apply. The strategy stays `prelive`. A backtest now stops when its local contracts end more than 3 days before the run does.

To reproduce these numbers, refresh the local copy of Kalshi's data and run `uv run python scripts/payrolls_two_year_study.py`. Its results on complete data are in `rerun.jsonl`. The tables and figures above, and `results.jsonl`, stay as published.

### 2027-01-02

**Correction to the live fill comparison (#5007).** We withdraw the benchmark of one fill in four orders. The replay recorded 909 daily buy requests and bought 226 markets. The rule could ask for the same market again after purchase. The replay counted that request but skipped it before looking for a trade. The difference between the two counts cannot tell us how often a later taker trade was missing.

For the live comparison, count distinct markets requested and bought over the same dates and compare dollars spent per purchase. An estimate of the fill rate per attempt needs a replay that excludes skipped requests. This correction leaves the purchases, returns and verdict unchanged.
