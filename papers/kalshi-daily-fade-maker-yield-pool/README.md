# Better Members, Not a Better Pool: Three Kalshi Rules in One Bankroll

A portfolio can improve because it uses its capital better, or because its author chose better parts. We separate the two for a pool of three daily rules on Kalshi's markets for US economic releases. The pool replaced a rejected portfolio of three earlier rules, and it changed both the members and the way in which they share capital. From July 2021 to December 2026, net of fees, it earned 14.2% a year against 3.7% for bills, with a Sharpe ratio over bills of 0.89 and a largest fall of 14.7%. The evaluator gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.983 over one trial. No member was ever short of capital, so the shared pool only changed the size of the positions and gave none of the gain in the ratio. The three new members have the same ratio of 0.89 in fixed thirds, and the three old members have 0.01 under both rules. The gain comes from the choice of members, which was made with their results known. Over the five portfolios tried in this line of work, the deflated Sharpe ratio is 0.69, and the verdict needs 0.95. The positions settle on 147 economic releases, with a t-statistic of 1.98. Payrolls reports gave 63% of the profit, and the years 2025 and 2026 gave almost all of it.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios).

## Introduction

A rule that trades event contracts uses little capital. It buys a few contracts, waits for an economic release, and holds cash for most of the year. If a portfolio gives each such rule a fixed share of the money, then most of each share is idle. A shared pool looks like the natural answer: each rule draws on one bankroll when it has a trade, and the rest earns interest. When a portfolio changes to a shared pool and its results improve, it is easy to credit the pool.

That credit needs a test, because portfolios are seldom revised one part at a time. This paper studies a revision that changed two things at once. The portfolio `kalshi-daily-fade-optimism-equal`, which we call the *parent*, held three daily rules on Kalshi in equal shares, and the evaluator rejected it. The revision replaced all three members, and it also put them in one shared pool. Its write-up gives four causes of the parent's failure, and the first is that "fixed sleeves starved every rule". The revision, `kalshi-daily-fade-maker-yield-pool`, has the verdict "paper trade", which lets it run forward on live data with no money at risk. Its page is [portfolios/kalshi-daily-fade-maker-yield-pool.html](https://open-familyoffice.com/portfolios/kalshi-daily-fade-maker-yield-pool.html). By the project's rule (#1846), each portfolio with that verdict gets a paper.

Our contributions are:

- A test that separates the rule of capital from the choice of members, with both sets of members under both rules.
- A count of the evidence by economic release, across the three members, because all the markets of one release settle on one number.
- A measure of how much the members overlap, and of how often two of them hold opposite sides of one market.
- The verdict's margin against more trials, against worse fills, and against data that arrived after the record was made.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The maker rule of the pool rests on Bartlett and O'Hara (2026), who measure adverse selection in 41.6 million Kalshi trades. They find "a pervasive YES optimism" on markets about one company or person. There, the typical market trades 4.5 percentage points above the rate at which it settles yes. The pool trades none of those markets. On broad-based markets, which include economic releases, they find prices that "track the diagonal closely", with a gap of 0.2 points. Makers there earn 0.82 cents a contract, but that number is before Kalshi's fees, and the group holds many index and crypto markets. The source places the optimism on markets that the pool does not trade.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) study Kalshi's contracts to April 2025. They find that prices become more accurate near the close, and that takers lose more after fees than makers. Two of the three members here are takers. Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) survey earlier prediction markets and report some lag on thin ones, which is the premise of the payrolls member. [The paper on that member](../kalshi-payrolls-two-year-yield/README.md) found its evidence weak: 39 reports, and five rejected rules on the same markets. Bixhili (2026, [review](../../docs/literature/kalshi-contract-efficiency.md)) shows on Kalshi that a test which pools the contracts of one event can find a false signal. Our count by release follows from the same concern.

Three more works bear on the members. Hosseininasab and Shayegan (2026, [review](../../docs/literature/kalshi-macro-calibration-bias.md)) report that the price bias in Kalshi's CPI and GDP markets does not persist from release to release. We read their code and results and not the paper. Our review of those files notes that yes still cost too much in 32 of 40 price groups, which is the maker's premise in a weak form. Domenig (2026, [review](../../docs/literature/resting-bids-on-favourites.md)) simulates resting bids on Kalshi. The favourites whose bids filled returned less than those whose bids did not, so a maker's fills are the worse part of its orders. Bixhili also tests a mean-reversion rule, which lost 38 cents for each dollar staked before costs. The fade is a rule of that kind.

On portfolios, DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that equal weights are hard to beat out of sample. Our result is of the same kind but simpler: here the rule of capital sets only the size. An earlier paper of this project, [Idle Capital and One Engine](../commodities-daily-four-drawn-rules-shared-pool/README.md), studied a shared pool whose members stayed the same. There the pool did raise the ratio, because it held more of the best member and spent less on moves of money. The two papers differ for a reason that the Discussion gives. The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), and the block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)).

## Method

**Terms.** A Kalshi *contract* pays \$1 if its side of a question wins and nothing if it loses, so its price reads as an *implied probability*. A *taker* accepts an order that is already on the book, and a *maker* leaves an order there for others to accept. A day's *excess return* is the bankroll's return less the return of three-month US Treasury bills (FRED series `DTB3`). The *Sharpe ratio* is the mean daily excess return over its sample standard deviation, times the square root of 365.25, because Kalshi trades every day. The *largest fall*, or maximum drawdown, is the largest fall of wealth from its earlier peak. A *release* is one publication of one economic number, such as the payrolls report of a month. A *point* is 1% of a member's bankroll on the day of the decision.

A *paper trade* runs a portfolio forward on live data with no money at risk. The verdict of that name needs several checks. The harness must catch a planted rule that reads future data, which guards against *look-ahead bias*, the use of data before they were public. The *deflated Sharpe ratio* (DSR) must be at least 0.95. It is the probability that the true Sharpe ratio is above the best that the number of trials would give by luck. It guards against *data snooping*, the choice of the best of many tests. With one trial it is the *probabilistic Sharpe ratio*, which compares the ratio with zero. The StepM test must reject zero alpha at a family-wise error of 10%. The monthly Sharpe ratio must beat that of cash, after the tax of a UK investor, in a one-sided test at 10%. The largest fall must be at most 50%.

**The members.** Each one decides once a day at 00:00 UTC, buys a market at most once, and holds it to its payout:

- **The fade** (`kalshi-quiet-day-vwap-reversal`): a taker on Federal Reserve, consumer price (CPI) and payrolls markets in their last 30 days. After the average price moves by 10 cents or more in a day with no major release, it buys the side that the move went against, with 5% of the bankroll. It should earn from traders who follow a price that moved without news.
- **The maker** (`kalshi-macro-yes-optimism-early-maker`): a resting bid for no on the same markets and on GDP, from 30 to 7 days before the close. It bids when yes trades from 30 to 70 cents, with 2% of the bankroll. It should earn from traders who pay too much for yes.
- **The yield rule** (`kalshi-payrolls-two-year-yield`): a taker on payrolls markets in their last 7 days. It buys yes after the 2-year Treasury yield rose by 0.10 points or more in 28 days, and no after such a fall, with 5% of the bankroll. It should earn from traders who are slow to read the bond market.

The thesis of the fade cites a study of a betting exchange. We could not read its text, so we do not rest a claim on it (#1743). The evaluator rejected the fade and the maker when each ran alone. The yield rule held the verdict "paper trade" on its earlier record, and its rerun on complete data changed that verdict to "rejected" (#4034).

**The two rules of capital.** Let $x_{i,t}$ be the excess return of member $i$ on day $t$ when it runs alone on the whole bankroll. In the shared pool, each member asks for the capital that its open positions use. When the requests sum to at most 1, each one runs at its full size, and the pool's excess return is

$$
r_t = \sum_{i=1}^{3} x_{i,t} .
$$

The three members together used 2.1% of the bankroll on average and 19% at most, so the pool never cut a request. The parent's members would have asked for 24% at most, so the same holds for them. In fixed thirds, with cash moved between the members each day at no cost, the excess return is $r_t / 3$. The parent moved cash on its own calendar, so its weights drifted a little from thirds. The harness gives the parent a ratio of 0.01, and daily thirds give the same.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/kalshi-daily-fade-maker-yield-pool.json`) has 2,002 days from 2 July 2021 to 24 December 2026, with 698 filled orders. The harness replays Kalshi's trades. A taker's order fills only at later trades within one day in which a taker bought the same side, at each trade's price and up to its size. A maker's order fills only when a later trade goes through its price. The *cost model* charges Kalshi's own fee on each fill. Returns in this paper are before tax. The *tax regime* of the verdict's check against cash is that of the UK.

**The replication.** The record was run on 24 December, but it read a pull of Kalshi's trades from 10 December 2026. Its last two weeks thus hold no new trades. We rebuilt that pull from the time at which each line was stored. The replay then gives the record's return on each of the 2,002 days, to within its rounding. Our ratio of 0.89 is that of the record's returns over bills. The record's own summary states 0.90, because the harness annualises with a correction for the autocorrelation of the returns. We also run the members on all the data held on 24 December. Each comparison of two books uses a paired circular block bootstrap, with 5,000 draws in blocks of 30 days and seed 0. Every run in this paper describes the recorded pool on known data. None is a new trial, and all of the data are *in-sample* for the choice of members.

**Figures.** Figure 1 moves, because its argument is about when the profit came.

## Which change made the gain?

The choice of members made all of the gain in the Sharpe ratio. Table 1 and Figure 2 hold the two sets of members under the two rules of capital. The three new members have a ratio of 0.89 in the shared pool and 0.89 in fixed thirds. The parent's members have 0.01 in both. These equalities are arithmetic and not a finding of the test: when no request is cut, the pool is the thirds held at three times the size. Three times the excess return comes with three times the risk, and the ratio does not move.

**Table 1.** Both sets of members under both rules of capital, July 2021 to December 2026, net of fees.

| Members | Capital | A year | Volatility | Largest fall | Sharpe ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| The parent's | Fixed thirds | 3.7% | 3.8% | 6.3% | 0.01 |
| The parent's | Shared pool | 3.2% | 11.4% | 22.6% | 0.01 |
| The new three | Fixed thirds | 7.3% | 3.9% | 4.7% | 0.89 |
| The new three | Shared pool | 14.2% | 11.7% | 14.7% | 0.89 |

![Figure 2: the Sharpe ratio of two sets of members under two rules of capital](media/capital.svg)

**Figure 2.** The Sharpe ratio over bills of the parent's three members and of the new three, in fixed thirds and in one shared pool.

This changes the reading of the parent's failure. Fixed shares did hold each rule at a third of its size, as the write-up says, but that did not cause the rejection. In a shared pool, the parent's members would have returned less than bills, with a largest fall of 22.6%. The pool is still useful. It turned an excess return of about 3.5% a year into one of about 10.5%, with no borrowed money. That is a choice of size, and an investor could make it with fixed shares and larger stakes.

The new members were chosen after their backtests were known, and the write-up says so. Two of them replaced weaker rules of their own families. A portfolio built in this way must look better than its parent on the same years. The gain of 0.87 therefore measures the choice, and it says little about the years to come.

## How many independent bets are there?

The pool's 693 settled positions rest on 147 releases, and the evidence from those is modest. All the thresholds of one release settle on one number, so twelve positions on one payrolls report are close to one bet. Table 2 counts by release. Eighty of the 147 made money. The mean release gave 0.39 points, with a t-statistic of 1.98. No member alone reaches 2: the fade has 1.81, the maker 1.00 and the yield rule 0.68.

**Table 2.** The settled positions by economic series and by member, with the release as the unit. The last column leaves out the five releases with the largest profit.

| Group | Releases | Made money | Points | t | Points without the best five |
| --- | ---: | ---: | ---: | ---: | ---: |
| The pool | 147 | 80 | 57.6 | 1.98 | 21.8 |
| Payrolls | 45 | 28 | 36.3 | 1.64 | 4.3 |
| GDP | 20 | 13 | 13.2 | 1.44 | −1.3 |
| CPI | 65 | 30 | 5.0 | 0.38 | −14.4 |
| Federal Reserve | 17 | 9 | 3.2 | 0.31 | −11.0 |
| The fade | 51 | 29 | 28.9 | 1.81 | 3.0 |
| The maker | 144 | 75 | 14.7 | 1.00 | −6.0 |
| The yield rule | 40 | 24 | 14.0 | 0.68 | −11.9 |

The profit is concentrated in one series. Payrolls reports gave 36.3 of the 57.6 points, or 63% (Figure 1). The yield rule trades nothing else, and the fade earned 19.3 of its 28.9 points there, on 17 positions. The payrolls report of 2 May 2025 alone gave the fade 10.0 points. The three rules read different signals, but two of them earn mostly from one monthly number.

![Figure 1: the profit of the pool by economic series, summed release by release](media/releases.svg)

**Figure 1.** The profit of the pool's settled positions, summed release by release for each economic series, in points of the bankroll. The figure builds up by year.

The profit is also recent. The releases of 2025 gave 30.1 points and those of 2026 gave 27.3. The releases from July 2021 to the end of 2024 gave 0.1 points in sum. On daily returns, the pool's ratio is 0.75 to the end of 2025 and 1.36 in 2026. Kalshi's markets grew over these years, so a later start of the edge is possible. A few good months in a longer record without an edge would look the same.

## Do the members diversify each other?

The members overlap much more than their descriptions suggest. The write-up calls the three signals "structurally separate". Yet of 470 markets held, two or more members held 209, and on 124 of those they held opposite sides. The maker and the yield rule shared 149 markets and disagreed on 94. The maker buys only no, and it does so in the weeks before the yield rule enters the same payrolls markets. When the yield rises, the yield rule then buys yes.

A yes contract and a no contract of one market pay \$1 together, whatever happens. Such a pair carries no risk and keeps only the difference between its costs. In all, 11% of the pool's contracts are in such pairs across members. This also explains a part of the low correlations that the write-up reports. The daily correlation of the maker and the yield rule is −0.21, the only one that is far from zero, and it comes from positions that oppose each other. Over the 40 releases that the yield rule traded, the two members' points have a correlation of −0.30. Without the 94 markets on which they disagree, it is +0.28.

**Table 3.** Each member alone, and the pool without it. The left columns use the full run, and the right columns the days from 12 March 2023, when all three can trade.

| Member | Share of risk | Share of return | Ratio alone | Pool without it | Ratio alone, from 2023 | Pool without it, from 2023 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The fade | 38% | 48% | 0.67 | 0.58 | 0.97 | 0.73 |
| The maker | 15% | 27% | 0.53 | 0.67 | 0.70 | 0.90 |
| The yield rule | 48% | 25% | 0.29 | 0.85 | 0.35 | 1.20 |
| The pool | 100% | 100% | 0.89 | | 1.19 | |

The pool does have a higher ratio than each member. Its lead over the fade, the best of them, is 0.21, but the 95% interval runs from −0.53 to 0.98. The studentised test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value of 0.65 in the same 30-day blocks. The thesis claimed that the pool would beat every member on the shared days, and the point estimates agree. The data cannot separate the pool from the fade or from the maker ($p = 0.52$). Its lead over the yield rule has a p-value of 0.07 over the full run, and of 0.03 on the days on which all three can trade.

The yield rule adds the least (Table 3). It carries 48% of the risk and gives 25% of the return. Without it, the pool's ratio is 0.85 over the full run, and 1.20 against 1.19 on the days on which all three can trade. The other two members would also have had a largest fall of 8.3% in place of 14.7%. This member was the only one with a "paper trade" verdict of its own, and that verdict is now in doubt, as the next section shows.

## How thin is the margin?

The verdict stands on a count of one trial, and the true count is higher. The harness counts trials by family, and a portfolio cannot name its family yet (#1554). This pool is the fifth portfolio in its line of work. We compute the DSR at higher counts, with the variance of the five recorded ratios. It is 0.98 at one trial, 0.92 at two, 0.83 at three and 0.69 at five (Figure 3). The verdict needs 0.95, so a count of two is enough to lose it. The members had trials of their own as well. The families of the fade and the maker have three each, and each choice within them read the same years.

![Figure 3: the deflated Sharpe ratio by the number of trials, and by the extra cost of each contract](media/margin.svg)

**Figure 3.** Left: the DSR by the number of trials counted. Right: the DSR over one trial when each contract costs more. The line at 0.95 is the level that the verdict needs.

The fills leave little room too. The repository holds no history of Kalshi's order book, so the replay reads trades and not quotes. We charge an extra cost on each contract and keep the number of contracts the same. At 1 cent more, the pool's ratio is 0.79 and its DSR over one trial 0.97. At 2 cents they are 0.69 and 0.951, and at 3 cents 0.59 and 0.92. If only the two takers pay the extra cost, the DSR is still 0.952 at 3 cents. We have no quotes from which to say how likely such a cost is. The other checks of the verdict were not run at these costs. The test is also kind to the maker, because a real bid waits behind others in the queue, and this cost does not model orders that never fill.

New data arrived while the pool was being judged. The payrolls report of 4 December 2026 cost the yield rule 13.6 points, the worst release in the record, because all 11 of its positions lost. The pool's record includes that report. The yield rule's earlier record did not, although its span ran to 16 December, because it read trades pulled on 3 December. On its rerun with that report, its DSR fell from 0.963 to 0.758, and its verdict moved to "rejected" (#4034). On all the data held on 24 December, the pool itself has a ratio of 0.86, a largest fall of 15.9%, and a DSR of 0.980. Its rerun on those data keeps the verdict "paper trade" (#4045). Another check is close to its limit as well. In the record, the monthly test against cash has a p-value of 0.051, where the level is 0.10.

Stock market factors do not explain the pool. On the harness's regression with the five Fama–French factors and momentum, the factors explain 0.1% of the variance. No loading is as large as one standard error. The factors are published only to the end of October 2026, so the regression leaves out the loss of 4 December. Its alpha of 13.3% a year, with a standard error of 4.6 points, is thus too high for the full record, whose mean excess return is 10.3% a year. The pool is not a hidden position in stocks. The regression does not allow for the choice of members, so its alpha carries the same hindsight.

## Discussion

Two of the shared pools that this project studied give different lessons, and the difference is in the parts. In the pool of four strategies, three members held prices and used all of the capital that they could get. The rule of capital there changed how much of each member the portfolio held, so it changed the ratio. It also saved the cost of daily moves of money, which gave 0.10 of the gain of 0.61. In this pool every member uses little capital, and all three have the same full size. The rule of capital then changes only the scale. A shared pool can improve the reward for risk only when it changes the mix or saves a cost.

The method matters more than this one portfolio. A revision that changes two things at once cannot say which one worked, and its author will tend to credit the one that sounds like a principle. The comparison of each set of members under each rule answers the question. It costs little, because it needs only the members' own runs. We suggest the same table for each revised portfolio.

Other explanations deserve weight. The fade may have a real edge on payrolls markets, since nine of its ten releases there made money. But ten releases are few, and one of them gave half of the profit. The growth of Kalshi may have made the later years a better guide than the early ones. None of these can be told apart from luck on 147 releases.

**What could make it fail.** The clearest risk is the one already seen: one payrolls report can cost more than a tenth of the bankroll, because the yield rule buys many thresholds of one report. A cap on the money at risk in one release would limit this, but it would be a new trial. The second risk is competition. The edge is a few cents a contract, and the stake is limited by the trades on the other side. A faster reader of the same yield would remove the lag. The third is *capacity*. The paper on the yield rule found that its trades could not absorb a larger bankroll. The maker's fills come from trades that go through its price, so informed traders are likely to be behind some of them. The fourth is a change of Kalshi's fees or rules.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) gives about $6.18/S^2$ years for a one-sided 5% test of an annual Sharpe ratio $S$ with 80% power. At the pool's ratio of 0.89, that is 7.9 years, and at half of it 32 years. By release, the measured mean and spread need 231 releases. At 27 releases a year, that is 8.6 years. A paper trade of a year therefore cannot show the profit. It can test three things that this paper could not:

- **The fills.** Each order should be stored with the bid and the ask at its decision. If the real cost is 2 cents a contract above the replay's, the DSR has no margin left.
- **The maker's queue.** The share of its bids that fill, and whether those win as often as in the replay.
- **The overlap.** On each of the 94 markets that the maker and the yield rule held on opposite sides, the maker bought first. The later order in effect closes the earlier one, and a live test can record what that costs.

We would stop the paper trade after a mean loss over the next 27 releases, or at an extra cost of 2 cents or more. These are rules for stopping and not proofs. A pool with the measured edge would still lose over 27 releases about one time in five. We would not take the pool live on its present evidence.

## Limitations

- **Hindsight.** All three members were chosen after their results were known, on the same years. No test in this paper can remove that. Only new data can.
- **Trades in place of quotes.** The extra cost of a contract stands in for the order book. It does not model the queue, or orders that would not fill.
- **The count of trials.** The DSR assumes independent trials, and the five portfolios share members and markets. Its value at five trials is thus too severe in one way. It also leaves out the trials of the members' families, which makes it too kind in another.
- **Releases are not quite independent.** Two payrolls reports in one season can share a cause. The t-statistics by release assume that they do not.
- **Points and returns.** Points sum each position over its member's bankroll and do not compound. They can differ a little from the daily returns.
- **The maker's fee.** The harness charges Kalshi's present maker fee at every date. Archived schedules show none in February 2025 (Domenig, 2026), so the maker's early returns are a little too low.
- **The block length.** The interval and the studentised test both use one fixed block of 30 days. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values.
- **No crisis in the sample.** The record starts in July 2021, so it holds no crash such as those of 2008 or March 2020.
- **Daily thirds.** Our fixed thirds move cash each day, and the parent did not. The two give the same ratio to two decimals.

## Conclusion

The pool of three Kalshi rules earned its verdict, but not for the reason that its thesis gave. Sharing capital tripled the size of the positions and left the Sharpe ratio at 0.89. The whole gain over the rejected parent came from new members, which were picked with their results known. Counted over the five portfolios of its line, the deflated Sharpe ratio is 0.69. The profit rests on 147 releases, mostly payrolls reports, and almost all of it came in 2025 and 2026. The one member that held a "paper trade" verdict of its own lost it on complete data (#4034). The pool may run forward on paper, where its fills can be measured. The evidence does not support real money.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bartlett, R., & O'Hara, M. (2026). *Adverse selection in prediction markets: Evidence from Kalshi*. Working paper, version of 2 July 2026. [conference.nber.org](https://conference.nber.org/conf_papers/f243677.pdf).
- Bixhili, C. (2026). *Contract-level informational efficiency in prediction markets: Measurable ex post, not predictable ex ante*. SSRN preprint 7673098. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7673098).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Domenig, D. (2026). *Resting bids on favourites a week before the end: A simulated edge in Kalshi event contracts*. Working paper. [diegodomenig.com](https://www.diegodomenig.com/papers/resting-bids-on-favourites/).
- Hosseininasab, S. F., & Shayegan, M. J. (2026). *Calibration bias in Kalshi macroeconomic prediction markets: A cross-market study of non-persistence*. SSRN preprint 7771381. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7771381).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The Kalshi trades are on the project's Modal Volume, under `observations/kalshi/`. The store needs them with FRED's `DGS2` and `DTB3` and the `macro-calendar` series.

```bash
uv run python scripts/kalshi_pool_study.py --store <the store>
uv run python scripts/paper_figures.py
uv run pytest tests/test_kalshi_pool_measures.py tests/test_kalshi_pool_study.py -q
```

The study leaves out each line that was stored after 03:00 UTC on 10 December 2026, which gives the data that the earlier record read. Commit `ceed8f837` holds that record. Issue #4045 later updated `backtests/portfolios/kalshi-daily-fade-maker-yield-pool.json` to complete data, while `results.jsonl` and the tables above stay as published. It keeps each member's replay in a cache, prints the number of days that differ from the record, and uses seed 0 for the bootstrap. In `results.jsonl`, the `release` rows hold each release's points by member, and the `capital`, `overlap`, `fills`, `trials` and `present` rows hold the tests of the sections above. Claude models (Anthropic) wrote the study and this paper. An agent of the repository wrote the portfolio's thesis and ran its backtest. No person reviewed the text before it was merged.

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#5044).** The evaluator caps a portfolio whose members were chosen by their records until later returns pass the checks (#4253). All three members were chosen after reading their records, but the specification did not set the date. It now sets `chosen_by_results: 2026-12-24`. No period of the record ends after that date, so `member selection` fails. The returns, the DSR, every other check, and the findings above are unchanged.
