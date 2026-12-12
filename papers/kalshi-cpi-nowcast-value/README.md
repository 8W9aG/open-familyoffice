# Does the Cleveland Fed's Inflation Nowcast Beat Kalshi's CPI Prices?

Kalshi lists contracts that pay one dollar if a month's published change in the US consumer price index (CPI) is above a threshold. The Federal Reserve Bank of Cleveland publishes a free nowcast of that change each business day. We test a rule that turns the nowcast into a chance for each threshold and buys the side whose chance is 10c or more above its last price, in a market's last 30 days. From July 2021 to December 2026, a replay of the rule earned 11.3% a year against 3.7% for bills, with a Sharpe ratio over bills of 0.81 $\pm$ 0.43 and a drawdown of 6.1%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.970 over one trial. But the result does not rest on the nowcast. One position, bought at 10.1c in the hour after the September 2026 CPI release, made \$37,592 of the \$58,439 profit. The replay can fill a daily order at trades up to a day after the decision, so the order took a price that came after the release. When each order is cancelled at the next release, the rule earns 6.4% a year, and the harness rejects it (deflated Sharpe ratio 0.908). The nowcast's chances were also too confident: the sides bought had a mean chance of 73.6% and won 57.7% of the time, a little more than the prices implied (p = 0.037 before the fee, 0.092 with it). The verdict is a reason to fix the replay's fills and to run the rule forward, not evidence of an edge.

**Status:** Preprint. Work left: #1991 (a review of Knotek and Zaman, 2014), #2296 (a review of Knotek and Zaman, 2023).

## Introduction

A prediction market is efficient in the weak sense when its price takes in public information. A free, published forecast is the simplest test of this. If a forecast that anyone can read gives a chance that is far from the market's price, and the forecast's side wins more often than the price says, then the market did not take in that forecast. Kalshi, a US exchange, lists monthly CPI markets that make this test sharp. Each market asks whether the seasonally adjusted, month-on-month change in the CPI, as the Bureau of Labor Statistics (BLS) first publishes it to one decimal, is above a threshold. The Cleveland Fed's nowcast (Knotek & Zaman, 2014) forecasts the same month-on-month change each business day, from oil and gasoline prices and the past monthly price indexes.

Two facts make the test hard to pass. First, the nowcast is free and well known, so professional traders on Kalshi are likely to read it. Second, the nowcast forecasts core inflation from its average over the past 12 months, so it cannot see a turn in shelter or core goods prices before the release. So a gap between the nowcast and the price can be the nowcast's own error, not a mispricing. The repository's earlier rules on these markets read the nowcast too, but they bought only after a week's move in the price, and the harness rejected each of them.

This paper reports the evidence on [`kalshi-cpi-nowcast-value`](https://open-familyoffice.com/strategies/kalshi-cpi-nowcast-value.html), a rule that reads the nowcast's gap from the price with no move first. Its recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what a paper trade must show before any capital goes in. This paper is that record. Its questions are whether the nowcast's side won more often than its price, whether the result holds without fills at the release, and how much of the result a paper trade could show.

The contributions are these:

- A replication of the recorded backtest from the harness's own contract replay, exact on each of 1,990 days, with each position and the chance that the rule read taken from the replay.
- A test of the wins against the prices paid and against the nowcast's chances, and a calibration of those chances.
- The split of the positions by side, by days to the release, by year, and by whether they filled after the release.
- Two runs that refuse fills after a release, which the issue for this paper asked for, with the harness's verdict on each.
- The rule's sensitivity to its error and its gap, its fees, its capacity, its factor loadings, and the length of paper trade that it needs.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Knotek and Zaman (2014) build the nowcast from "only 8 data series": six monthly price indexes, weekly retail gasoline prices and daily oil prices. Their nowcasts of headline CPI inflation beat the Blue Chip consensus and the Survey of Professional Forecasters, whereas for core inflation the model is "not statistically distinguishable" from private forecasters. Two of their results bear on this rule. The nowcast's edge is in headline inflation, which is what Kalshi's markets settle on. And its error shrinks through the month: "Immediately prior to the inflation releases, nowcasting RMSEs for headline CPI and PCE are about one-half their values compared with the day prior to the start of the month." Knotek and Zaman (2023) check the nowcasts that the Cleveland Fed published in real time from 2013:Q3. They find them more accurate on average than the Survey of Professional Forecasters and the Blue Chip consensus, though against the Blue Chip consensus "with the notable exception of very recent quarters". They also find that "the magnitude of the errors experienced since the onset of the pandemic is notably larger", which bears on the error that this rule uses. The 2014 paper's monthly evaluation ends in December 2013, so the whole test is out of its sample. The 2023 commentary's sample runs to 2022:Q4, so it overlaps the first year and a half of this test. The step from their accuracy results to a rule that trades against Kalshi's prices is the repository's, not theirs.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) study Kalshi's contracts from 2021 to April 2025. They find that prices predict outcomes, with a favourite–longshot bias in which cheap contracts win too rarely, and that takers lose much more after fees than makers. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) trace that bias in horse racing to misjudged probabilities. Both predict a bias by price. This rule instead buys by the gap from a forecast, so the paper sets each band of the forecast's chance against its price and its outcome. Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) finds, on Kalshi and Polymarket trades, that calibration varies by domain and by time to resolution. In the markets that Le studies, prices far from resolution sit too close to 50%, so favourites win more often than their price. Page and Clemen (2013, [review](../../docs/literature/prediction-market-calibration.md)) find the same pattern on Intrade, and trace it to traders who will not lock up money for long. Both predict that a dear side bought weeks before the release wins more often than its price, whatever a forecast says. Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) compare an earlier market on economic data releases, Goldman Sachs and Deutsche Bank's Economic Derivatives, with the survey consensus. That is the closest earlier test of a market on data releases against forecasters.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs. [Does fading one-sided taker flow pay in Polymarket's monthly Bitcoin markets?](../polymarket-btc-monthly-taker-flow-fade/README.md) is the repository's other paper on a contract rule, and its method is the model for this one.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price in dollars reads as an *implied probability* of that side. Kalshi's book for a market is one book for both sides, so the no price is one less the yes price, and a trade has no *margin* of its own: the fee is the cost. A *taker* accepts an offer that is already on the book. The *return on each dollar staked* is what a set of positions paid over what it cost, with fees, less one. A day's *excess return* is the bankroll's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of the periods a year. The replay counts every calendar day as a period. Its standard error is Lo's (2002) error for independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark, which is cash. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market.** Kalshi's CPI series (`KXCPI`, and the older `CPI` ids) holds, for each month, a ladder of markets, one for each threshold, such as `KXCPI-26OCT-T0.2`. The id gives the month of the release and the threshold in percent. A market pays yes when the first published month-on-month change is above its threshold. The repository holds the trades of 554 such markets, from July 2021 to December 2026, with the side of the taker of each trade.

**The nowcast and the chance.** The rule reads the Cleveland Fed's daily nowcast of the month's CPI change, as it was known at the decision: a nowcast counts as known one day after its date. For a market with threshold $L$, the chance of yes is

$$
P(\text{yes}) = \Phi\left(\frac{n - L - 0.05}{\sigma}\right),
$$

where $n$ is the nowcast in percent, $\Phi$ is the standard normal distribution function, and $\sigma$ = 0.14 is the nowcast's error in percentage points. The term 0.05 is there because the published change is rounded to one decimal, so it is above $L$ only when the change before rounding is at least $L + 0.05$. The error of 0.14 is the root mean square error of the nowcast at the release, for the CPI releases of August 2013 to May 2021, all before the first market of the test. It is close to the error of 0.136 that Knotek and Zaman (2014, Table 3) report for the CPI on the last day of the month. The rule uses the same error on every day of the month.

**The rule.** Once a day at 00:00 UTC, for each open market that closes within 30 days and whose last trade is at most one day old, the rule computes the chance of each side. It buys the side whose chance is 10c or more above that side's last traded price, when that price is from 15c to 85c. Each order spends 3% of the bankroll, and each market is bought at most once. Each position is held to its payout. Idle cash earns the bill rate. The thesis fixed every parameter before the test, and none was changed after it. The unit is a family of its own, so its DSR counts one trial. Five earlier units traded Kalshi's CPI, GDP and payrolls markets with nowcasts or base rates. All five were rejected, and they are in other families, so they do not count against this one.

**Fills, costs and tax.** The repository holds no record of Kalshi's order book. So an order fills only at the trades after its decision in which a taker bought the same side, within one day, at each trade's price and up to its size. This is the harness's general rule for contract strategies. For this rule it has a flaw that the paper tests. An order made at 00:00 UTC can fill at a trade after that day's CPI release, a price that the decision could not see. FRED's release calendar puts each release at 12:30 or 13:30 UTC. Each fill pays Kalshi's taker fee, $0.07 \times C \times p (1 - p)$ for $C$ contracts at price $p$, rounded up to the cent, as Bürgi et al. (2025) give it and the repository's cost model records it. The replay applies no tax, so its returns are before tax. The repository's tax regime is the United Kingdom's, and the treatment of gains on these contracts under it is not tested here. Positions are marked each day at their side's last traded price.

**The split at the source's date.** The harness splits the run at the end of the year of the source's publication, 31 December 2014. All 1,990 days are after it, so the whole run is out of sample for Knotek and Zaman (2014).

**The replication and the runs.** The script `scripts/cpi_nowcast_value_study.py` loads the contracts, the nowcast and the bills as the backtest did, and calls the harness's replay with the recorded run's time. Its daily returns equal the recorded backtest's on each of 1,990 days. The script wraps the rule, to note the nowcast and the chance of each order, and the replay's fill function, so each position's cost, fee and payout come from the replay itself. The CPI release times come from FRED's release calendar (release 10). The variants use the same replay with one change each. *Until the release* cancels each order at the first CPI release after its decision, so no fill is at or after the release. *Without the release hour* refuses only the trades in the hour that starts at each release. One run pays no fee. Two runs start with 10 and 100 times the capital. A grid of nine runs varies the error and the gap. The grid describes the rule's sensitivity: its runs are not trials of the unit.

**The figures.** Figure 1 moves. It adds the run without fills after the release to the recorded run, and then marks the fill that makes the difference. The paper's main claim is that one change to the fills removes most of the result, and the motion shows that change. The other figures are still.

## Does the rule beat bills?

The rule beat bills on the record, by a margin that one standard error covers twice. Table 1 gives the recorded run and four variants. From 2 July 2021 to 12 December 2026 the bankroll earned 11.3% a year, against 3.7% a year for bills, and grew 79.5% in all. Its Sharpe ratio over bills was 0.81, with a standard error of 0.43, so the ratio is about 1.9 standard errors from zero. The worst drawdown was 6.1%. The DSR is 0.970 over one trial, above the level of 0.95. StepM rejects a zero alpha, and the mean excess over bills is positive. So the harness gives the verdict "paper trade". Two warnings do not change the verdict: the run covers none of the crisis windows that the harness knows, and its lower tail exponent, 1.22, is low enough that errors based on kurtosis may not hold.

**Table 1.** The recorded run and its variants. Returns are before tax. Fees are a share of the starting capital of \$100,000. The verdict is the harness's, where it was run.

| Run | Return a year | Sharpe over bills | Max drawdown | Positions settled | Each dollar staked | Fees | Verdict (DSR) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Recorded | 11.3% | 0.81 | 6.1% | 222 | +43.9% | 3.52% | paper trade (0.970) |
| Until the release | 6.4% | 0.57 | 6.1% | 216 | +16.6% | 3.06% | rejected (0.908) |
| Without the release hour | 8.1% | 0.73 | 6.1% | 221 | +24.0% | 3.45% | paper trade (0.957) |
| No fee | 11.9% | 0.86 | 5.9% | 222 | +48.4% | 0 | — |
| Bills | 3.7% | — | 0.0% | — | — | — | — |

The exposure was small. The rule gave 2,770 orders, and only 224 bought a contract, because most orders found no later taker trade on their side within the day. The fills spent 17.7% of the money that the orders could spend. The mean gross exposure was 1.77% of the bankroll, just above the harness's least of 1%. So the rule's return is that of a small book of bets beside a large holding of bills.

![The bankroll grew 80%, but only 40% when each order stops at the CPI release. Bills grew 22%, and one fill at the release made most of the gap.](media/wealth.svg)

**Figure 1.** Wealth from 1 at 2 July 2021, net of Kalshi's fee. The recorded run (blue) ends at 1.80, the same rule with each order cancelled at the next release (orange) at 1.40, and bills (grey) at 1.22. The vertical line marks the decision of 14 October 2026, whose fill after that day's release made most of the difference. The figure first shows the recorded run, then adds the run that stops at the release, then marks that fill.

## Did the nowcast's side win more often than its price?

The sides bought won a little more often than their prices implied, and much less often than the nowcast said. Of the 222 settled positions, 128 won (57.7%). The prices paid before the fee imply 116.1 wins. If each position were an independent bet at its price, the chance of 128 or more wins would be 0.037. With the fee in the price, the expected wins are 119.0 and the chance is 0.092, so the edge over the cost is not significant at 5%. The nowcast's chances imply 163.4 wins. The chance of 128 or fewer under those chances is below 0.001. So the nowcast was too confident, as the thesis warned that it might be.

Table 2 shows the sides. The rule bought yes 104 times and no 118 times. Both sides won more often than their cost, but the profit is almost all on yes, and on yes it is almost all one position.

**Table 2.** The settled positions of the recorded run by side. The chance is the nowcast's chance of the side at the decision, and the cost is the mean cost of one contract with the fee. The profit is after fees, on the money paid.

| Side | Positions | Won | Mean chance | Mean cost | Paid | Profit | Each dollar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| yes | 104 | 55.8% | 71.0% | 49.9c | \$54,721 | +\$50,477 | +92.2% |
| no | 118 | 59.3% | 75.9% | 56.9c | \$78,360 | +\$7,962 | +10.2% |
| both | 222 | 57.7% | 73.6% | 53.6c | \$133,081 | +\$58,439 | +43.9% |

Figure 2 sets the chances against the outcomes. In each of five bands of the nowcast's chance, the share that won is below the chance. It is also above or equal to the mean price, and the price is nearer to the share that won than the chance is. In the band of chances from 70% to 80%, the 19 positions cost a mean of 42c and won 42% of the time: the market was right, and the nowcast's gap of more than 30 points was its own error. In the top band, the nowcast gave a mean chance of 96.9%, the market priced the side at 75c, and the side won 81% of the time.

![The sides bought won 58% of the time against a mean chance of 74%: in every band the nowcast was too sure, and the price was nearer the outcome.](media/calibration.svg)

**Figure 2.** For each band of the nowcast's chance for the side bought, the share of the settled positions that won (filled dots, with the count) and their mean price before the fee (open dots). A diagonal marks a chance that comes true as often as it says.

The bands of days to the release do not explain the overconfidence by themselves. The rule decided 141 of its 222 positions 21 to 30 days before the release, mostly because a market enters the rule's window 30 days before it closes, and the rule buys a market at most once. Those positions had a mean chance of 73.4% and won 53.9%, with a return of +15.4% on each dollar. A month before the release falls near the middle of the month that the release reports. There the nowcast's error is not much larger than at the release: Knotek and Zaman (2014, Table 3) give a CPI error of 0.161 points on day 15 of the month and 0.142 on day 22. A more likely cause is the period. Knotek and Zaman (2023) find the nowcast's errors notably larger since the pandemic, and this test runs from 2021, whereas the error of 0.14 was measured mostly before it. The 57 positions decided within a week of the release had a mean chance of 79.4% and won 68.4%. Their return of +125.8% on each dollar includes the October 2026 fill, which was decided on the day of the release.

## Does the result hold without fills at the release?

The result does not hold well without fills at the release. Of the 222 settled positions, 36 had a fill at or after the next CPI release, within the day after their decision. They cost \$24,688 and made \$40,443, or +163.8% on each dollar, and 77.8% of them won. The other 186, whose fills were all before the release, made \$17,996, or +16.6% on each dollar, and 53.8% of them won against a mean chance of 71.9%.

The largest of the 36 is the position that makes most of the profit. On 14 October 2026 at 00:00 UTC the rule bought yes on `KXCPI-26OCT-T0.2`, whether the September change would be above 0.2%. The last price was 38c, and the nowcast gave yes a chance of 55.5%. Before the release, the market traded only 121 contracts that day, at 43c and 45c. The September CPI came out at 12:30 UTC. From 12:45, after two trades at 43c and 44c, the yes price traded at 5c to 10c, and takers bought more than 50,000 yes contracts at 9c and 10c by 13:15. For the rest of the day the price stayed from 13c to 40c, and the market paid \$1. The trades do not show why the price stayed so far below the payout after the release, and the nowcast had no part in it. (The issue for this paper called the drop a dislocation of about 30 minutes. The stored trades show a low price for the rest of the day, with a few trades at 52c to 74c at 13:17.) The replay filled the order at a mean of 10.1c, or 10.7c with the fee. The position cost \$4,514 and made \$37,592. At the last price of 38c, the same money would have made about \$6,900. The fill at 10c is a product of the replay's rule that an order fills at later trades for a day, not of the nowcast.

Two runs test this. The first cancels each order at the next CPI release, which the issue for this paper asked for. It keeps 216 settled positions, earns 6.4% a year with a Sharpe ratio of 0.57, and returns +16.6% on each dollar staked (Table 1). The harness's DSR for it is 0.908, below the level of 0.95, so its verdict is "rejected", although StepM still rejects a zero alpha and its mean excess is positive. Without its own best position, its other 215 return +8.6% on each dollar. The second run refuses only the trades in the hour that starts at each release. It keeps the fills later in the day, at prices that are again near the pre-release range, and earns 8.1% a year with a DSR of 0.957, just above the level. Neither run is the right model of a taker. The first is nearer to it, because a taker who decided at 00:00 and did not fill before the release would not still hold an order at the release's prices.

![The best position made $37,592 of the $58,439. Without the five best, the other 217 made $203, or +0.2% on each dollar staked.](media/concentration.svg)

**Figure 3.** The profit after fees summed over the 222 settled positions of the recorded run, ranked from the position that made the most to the one that lost the most. The horizontal line marks the total.

Figure 3 shows how concentrated the profit is. Without the October 2026 fill, the other 221 positions made \$20,846, or +16.2% on each dollar. Without the five best, the other 217 made \$203, or +0.2%. A bootstrap of the positions, 10,000 draws with seed 0, puts the return on each dollar between +4.0% and +95.5% in 90% of draws, and at or below zero in 2.6%. But the bootstrap treats the October fill as a draw that can repeat, which the two release runs show it cannot.

## Do the years and the releases agree?

The years do not agree. 2022 lost 10.6% on each dollar over 69 positions, when the nowcast's chances averaged 82.8% and the sides won 58.0%. Knotek and Zaman (2023) report larger errors since the pandemic, and that the nowcast's edge over the Survey of Professional Forecasters, which held in 2021 and early 2022, reversed at the end of 2022. 2023 made +21.7% over 38 positions, 2024 +68.6% over 21, 2025 +47.9% over 36, and 2026 +100.5% over 45, most of it from the October fill. The years with the most confident chances, 2021 and 2022, made the least.

The releases are the units of risk, because all the markets of one month settle on one number. The positions fall in 62 releases, of which 38 made money. The mean profit of a release was \$943, with a standard error of \$649, so the mean is 1.5 standard errors from zero. Several positions on one release share its outcome, so the win test and the bootstrap, which treat positions as independent, overstate the evidence.

## How sensitive is the result to the error and the gap?

Every cell of the grid beat bills, but the grid keeps the fills after the release. Table 3 gives nine runs. A wider error of 0.20 points gave the best run, with a Sharpe ratio of 0.96 and +57.8% on each dollar, although its sides won only 53.7% of the time. The widest error with the largest gap gave the worst, with 0.41. A wider error makes the chances less confident, so the rule buys fewer sides, and the sides that it buys are those with the largest gaps. The grid suggests that the error of 0.14 was too narrow, but not that a wider one would remove the dependence on the release fills, which all nine runs keep.

**Table 3.** The Sharpe ratio over bills, and the return on each dollar staked, for each error (in points) and gap (in dollars). The spec's cell is 0.14 and 0.10. These runs describe the rule's sensitivity, and they are not trials.

| Error | Gap 0.05 | Gap 0.10 | Gap 0.15 |
| --- | --- | --- | --- |
| 0.14 | 0.78 (+60.0%) | 0.81 (+43.9%) | 0.82 (+50.3%) |
| 0.20 | 0.84 (+45.0%) | 0.96 (+57.8%) | 0.93 (+66.3%) |
| 0.28 | 0.84 (+51.1%) | 0.68 (+45.8%) | 0.41 (+18.4%) |

## What do costs, capacity and the factors allow?

Costs matter little, and capacity is small. With no fee, the rule earns 11.9% a year in place of 11.3%: Kalshi's fee took 3.52% of the starting capital over five and a half years. With 10 times the capital, the same orders filled only 2.6% of their budgets, and the larger bankroll earned 6.0% a year. With 100 times, they filled 0.28% and it earned 4.0%, near bills. The trades that the replay can fill are few, so money beyond the recorded size finds no seller at these prices.

The equity factors explain none of the return. We fit the rule's excess return over bills on the Fama–French five factors plus momentum, over the 1,338 days on which the factors are published. The factors explain 0.3% of the variance, and the loading on the stock market is −0.005 ($\pm$ 0.005). The alpha after the factors is 6.1% a year ($\pm$ 3.6%), and Carhart's four factors give the same. A bet on a CPI release has no reason to load on equity factors, and it does not.

## What must a paper trade show?

A paper trade cannot show the edge in a useful time. The rule makes about 40.8 positions a year. Each position's return on its cost has a mean of 8.2% and a standard deviation of 127%, since a position either loses everything or pays a multiple of its cost. A one-sided test at 5% with 80% power needs about $(2.49\,\sigma/\mu)^2$ positions, where $\mu$ and $\sigma$ are that mean and standard deviation. That is 1,494 positions, or 37 years at the rule's pace. The paper-trading-length paper gives a shorter answer from the Sharpe ratio: at 0.81 a forward test needs about 9.4 years, and at half of it 38 years. The two counts differ because the mean of the positions' returns weights each position equally, whereas the Sharpe ratio weights each by its stake. Either count is long beside the sample, and both count the October fill.

The paper trade should therefore check what can be checked in months. First, the fills: for each order, it should record the ask and its size on the book at the decision, and the time of each fill against the release time. That measures the error of the fill model, which decided this result. Second, the chances: it should record the nowcast's chance and the outcome of each market that the rule reads, whether or not it buys, so that the error can be measured by days to the release. Third, the orders must match the backtest's on the same data. It should run for at least 12 releases, to see each kind of month, and the rule should not go live before #2852 sets how a daily order meets a release.

Three results would refute the thesis. The first is a return at or below zero on each dollar over the next 100 positions with no fill after a release. The second is a win count at or below the costs' sum over the same positions, which would show that the nowcast's side is fairly priced. The third is a calibration in which the price stays nearer to the outcome than the nowcast's chance at every error, which would show that the market already holds what the nowcast knows.

## Discussion

The results fit one reading best. Kalshi's CPI prices take in the nowcast, and the replay's fills, not the nowcast, made the recorded result. The evidence is that the price was nearer to the outcome than the nowcast's chance in every band, and that the sides won only a few points more often than their prices, a margin that the fee halves. The one large gain came from a fill at a price that appeared after the release, and when such fills are refused, the harness rejects the rule. The finding agrees with the review of Bürgi et al. (2025), whose Kalshi prices predict outcomes better near the close, and with the finding of Knotek and Zaman (2023) that the nowcast's errors grew after the pandemic, when this test began.

A second reading keeps a small edge. Without fills after the release, the rule still won more often than its costs and returned +16.6% on each dollar, with a Sharpe ratio of 0.57. The calibration does not show the favourite–longshot pattern of Snowberg and Wolfers (2010), in which cheap sides win too rarely: in the lowest band, sides bought at a mean of 26c won 31% of the time. The grid suggests that a wider error would give fewer, better sides. But a rule with a wider error, or one that stops at the release, is a new trial of the family, and with two or more trials its DSR would fall further below the level. So this reading is a reason to test such a rule, not a result.

Who would lose to the rule, if it had an edge, is the bettor who holds the side that the nowcast disfavours a month before the release. The rule's capacity is set by the taker trades on its side, and at ten times the size the fills reached under 3% of the budgets. Crowding would show as fills that come later or not at all. A change in Kalshi's rules could also change the bets: a higher fee would cut the small edge before the release, and a change in the threshold ladder or in the BLS's rounding would change the chance's rounding term.

The finding about fills applies beyond this rule. Any daily contract strategy that trades a market with a scheduled release can fill after the release in this replay. Issue #2852 asks for a rule for such orders, and for the reruns that follow from it.

## Limitations

- **A fill model from trades.** The repository has no order book for Kalshi. Orders fill only at later taker trades within a day, so 2,546 of 2,770 orders bought nothing, and the fills at and after the release decided the result. The fill prices, the capacity and the share filled are all estimates of this model.
- **One error for every day.** The rule uses the nowcast's error at the release for every day of the month. The test does not measure the error by days to the release or by period. Knotek and Zaman (2014) show it about twice as large at the start of the month that the release reports, and Knotek and Zaman (2023) show it larger since the pandemic.
- **No consensus forecast.** The repository has no record of the economists' median forecast of each release, so the test does not compare the rule with it.
- **No tax.** The replay's returns are before tax. The treatment of these gains under the UK's regime is not tested.
- **Dependence.** The positions of one release settle on one number. The win test and the bootstrap treat positions as independent, so they overstate the evidence.
- **A small sample and no crisis.** The test has 62 releases. The sample holds no crisis window that the harness knows.
- **A record that differs a little from the unit's write-up.** The unit's write-up counts 103 yes and 119 no positions in 64 releases. This study's replay, which matches the record on each day, counts 104 and 118 in 62. The difference is in how the write-up matched positions to sides and releases, and it changes no total.

## Conclusion

A rule that buys the side of Kalshi's CPI markets that the Cleveland Fed's nowcast calls cheap earned 11.3% a year from 2021 to 2026, against 3.7% for bills, with a Sharpe ratio of 0.81 and the verdict "paper trade". But the nowcast was too confident, the prices were nearer to the outcomes, and one fill at a price after a CPI release made most of the profit. When orders stop at the release, the rule earns 6.4% a year and the harness rejects it. So the result does not show that Kalshi's prices miss the nowcast. It shows that the replay's fills need a rule for scheduled releases (#2852), and the verdict should be read again once that rule is in place.

## Addendum: the replay cancels a taker's order at the release

From #2852 (12 December 2026), the harness's contract replay cancels a taker's order at the first scheduled event of its series after the decision. For Kalshi's CPI markets, the events are the CPI release times from FRED's release calendar. This is the rule of the "until the release" run in Table 1. The rerun of the record (`backtests/kalshi-cpi-nowcast-value.json`) reads the same days, from 2 July 2021 to 12 December 2026. It earns 6.4% a year, with a Sharpe ratio over bills of 0.57 and a drawdown of 6.1%. Its DSR over the one trial is 0.908, below the level of 0.95, so **the verdict changes from *paper trade* to *rejected***. StepM still rejects a zero alpha, and the mean excess after costs and tax is still positive. These figures are the same as those of the "until the release" run, so the paper's findings hold. The rule is not a paper trade now. The tests in *What must a paper trade show?* apply again only if a later run passes the harness.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Knotek, E. S., & Zaman, S. (2014). *Nowcasting U.S. headline and core inflation*. Federal Reserve Bank of Cleveland Working Paper 14-03. [doi.org/10.26509/frbc-wp-201403](https://doi.org/10.26509/frbc-wp-201403).
- Knotek, E. S., & Zaman, S. (2023). *A real-time assessment of inflation nowcasting at the Cleveland Fed*. Federal Reserve Bank of Cleveland Economic Commentary 2023-06. [doi.org/10.26509/frbc-ec-202306](https://doi.org/10.26509/frbc-ec-202306).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. arXiv preprint. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The Kalshi CPI contracts are on the project's Modal Volume, under `observations/kalshi/`. The study reads them from the staging folder of `scripts/pull_series.py`, or from the local backtest store. The bills, the Cleveland Fed nowcast, FRED's CPI release times and the Fama–French factors come from the shared local cache, which `scripts/backtest.py` fills.

```bash
uv run python scripts/backtest.py kalshi-cpi-nowcast-value   # the recorded run
uv run python scripts/cpi_nowcast_value_study.py    # results.jsonl
uv run python scripts/paper_figures.py              # the figures
```

The study stops if its replay differs from the recorded backtest by more than $10^{-6}$ on any day. The bootstrap uses 10,000 draws with seed 0. The models that wrote this paper are Anthropic's Claude models, run as the repository's agents: they proposed the rule in a draw, wrote its code and this text, and ran the checks. No person reviewed the text before it was merged.

### Calibration by band

**Table 4.** The settled positions of the recorded run by band of the nowcast's chance for the side bought.

| Chance band | Positions | Mean chance | Won | Mean price |
| --- | --- | --- | --- | --- |
| 0.25–0.60 | 68 | 41.9% | 30.9% | 26.4c |
| 0.60–0.70 | 19 | 64.4% | 47.4% | 40.5c |
| 0.70–0.80 | 19 | 74.4% | 42.1% | 42.3c |
| 0.80–0.90 | 32 | 84.7% | 68.8% | 60.0c |
| 0.90–1.00 | 84 | 96.9% | 81.0% | 75.2c |
