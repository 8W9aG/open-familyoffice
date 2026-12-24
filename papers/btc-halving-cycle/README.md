# Bitcoin for 18 Months After Each Halving: A Better Sharpe Ratio From Three Cycles, Not Proof of a Cycle

Bitcoin's block reward halves about every four years, and a common account holds that its price rises most in the months after each halving. We test a monthly rule that holds bitcoin for 18 months after each halving and three-month bills otherwise. From August 2015 to December 2026, net of trading costs, the rule grew 1 to 171, with a Sharpe ratio over bills of 1.19 and a maximum drawdown of 59%. Bitcoin bought and held grew 1 to 167, with a Sharpe ratio of 0.98 and a drawdown of 84%. The repository's harness gives the rule the verdict "paper trade" (DSR 1.000 over one trial). The rule held bitcoin only 40% of the time, so we compare it with a control that holds bitcoin at 40% in every month. The control grew 1 to 16, with a Sharpe ratio of 0.97. The rule's gain of 0.22 in the Sharpe ratio has a 95% bootstrap interval from −0.28 to 0.73. In the 54 months inside the window, bitcoin returned 12.2% a month on average, against 1.9% in the other 83 months (Welch t = 2.65), and the gap is positive in each of the three cycles. Only 0.1% of 2,000 random gates reach the rule's Sharpe ratio. But 15% of the window's shifts in time reach it, and those shifts place the windows near or up to about a year before the halvings. The window of 18 months is also the best of six windows from 6 to 36 months. The evidence rests on three cycles, and a paper trade will see the next one only from 2028.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Bitcoin's protocol pays the miner of each block a fixed subsidy of new coins, and it halves that subsidy every 210,000 blocks, about every four years. The halvings are known years ahead, to the block. If markets priced known events in advance, a halving would move nothing. Yet a widely told story of the crypto market says that each halving starts a bull market that peaks a year or so later, and a long bear market follows. The story rests on few cycles, and the people who tell it often chose its dates after they saw the prices. The question is whether a rule fixed in advance, on data that a trader could have had, earns more than holding bitcoin throughout, after costs and with an honest count of what was tried.

The rule tested here is [`btc-halving-cycle`](https://open-familyoffice.com/strategies/btc-halving-cycle.html), from this repository's registry. At the start of each month it holds bitcoin when a halving happened in the last 18 months, and bills otherwise. The mechanism's claim is that miners' smaller new-coin supply lifts bitcoin after each halving. Holders who stay invested through the bear markets of the third and fourth years then lose to a rule that exits to bills after 18 months. Its recorded backtest (run on 13 December 2026) gives it the verdict "paper trade", with a deflated Sharpe ratio of 1.000 over one trial and StepM rejecting zero alpha at a 10% family-wise error. That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. This paper is that record.

A rule that holds a volatile asset 40% of the time can have a higher Sharpe ratio than the asset for two reasons. Its timing can be good, or it can be lucky in a sample with few independent events. The recorded backtest shows that the rule's mean daily excess over bitcoin is negative (−0.000471 a period), and that the verdict came from protocol 11 (#2948), under which its after-tax Sharpe ratio over bills beats bitcoin's by 0.004342 a period. The issue that asked for this paper therefore asks whether the rule adds value at the same exposure. That is the main question of this paper.

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 4,151 days.
- A control that holds bitcoin at the rule's mean exposure in every month, with no gate, and the bootstrap interval of the rule's gain over it.
- The mean monthly return of bitcoin inside and outside the window, in each cycle, and by months since the halving, with a permutation test and a test by shifts in time.
- The rule against 2,000 random gates and against each of its 136 shifts in time.
- The rule's result with windows from 6 to 36 months, before and after the source's date, and after costs, with its factor loadings, and what a paper trade can show.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

The rule's source is Meynkhard (2019). The paper argues that each halving halves the flow of new coins to the market, because miners sell much of their reward to pay their costs, and that a smaller supply raises the price. Its data are weekly opening and closing prices of bitcoin from November 2010 to December 2018, which it groups into 98 monthly periods. It reports that the price rose 9,200% after the halving of November 2012, and 2,910% in the 520 days after the halving of July 2016. It finds that "after halving, the price over the next four periods was still at the previous levels in both cases", and that the market "needed an interim period of five months for the onset of reactions to halving". Its test is a Kendall rank correlation of 0.27 between each month's change in the mean price and the block reward, against a critical value of 0.13. We note that the reward is a step function of time, so this correlation cannot separate the halvings from any other change over the eight years. The source does not state a trading rule or a window after the halving. The 18 months of the rule are the thesis's own choice. They are close to the source's 520 days, and they come from the historical peaks of late 2013 (outside our Coinbase dataset) and December 2017, which followed their halvings by about 12 and 17 months.

The halvings' timing comes from the protocol. Antonopoulos and Harding (2023, [review](../../docs/literature/mastering-bitcoin.md)) give the subsidy as 50 BTC at the start, halved every 210,000 blocks, with halvings in November 2012, July 2016 and May 2020, and a fourth expected in April or May of 2024. Blocks come about every 10 minutes on average, so a halving's date is known to within weeks some years before, and to the minute only when its block is mined. Treating halvings as scheduled events also faces a severe sample-size limit. MacKinlay (1997, [review](../../docs/literature/event-studies.md)) shows that event studies typically need 20 to 60 independent events for reasonable power, whereas our Coinbase sample holds only three complete halving windows.

Crypto returns have factors of their own. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md), read from the 2019 NBER working paper) find that three factors built from the coins themselves, the crypto market, size and momentum, price the cross-section of weekly crypto returns. This paper has one coin, so a cross-sectional model does not apply. It reports the stock-market factors only because the harness records them. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of coins traded from 2014 to 2021 left the market, mostly at a total loss, but delisting bias is under 1% a year for value-weighted portfolios. Because bitcoin was already the largest coin at the start of our sample, delisting bias from dropped coins does not distort the data. The real selection concern is choosing bitcoin and the halving story after a decade in which both thrived, and the sections below return to it.

This paper follows the repository's earlier papers on rules that hold crypto only part of the time. [The paper on `crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md) compares a gated rule with a control at the same mean size, and with random and shifted gates. We apply the same tests here. [A trend condition that random gates match](../crypto-vol-managed-trend/README.md) finds that 36% of random gates do as well as a trend gate on the same two coins. It warns that a gate can look good by chance when its sample has few independent states.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). It also draws on McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)), who find that published return predictors earn 26% less out of sample and 58% less after publication. Coqueret (2024, [review](../../docs/literature/forking-paths.md)) further shows that varying design choices widens the range of outcomes far beyond a single-trial count. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* $r_{e,d}$ is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Because bitcoin trades on every day of the year, the *Sharpe ratio over bills* $S$ scales the mean daily excess return $\bar{r}_e$ over its sample standard deviation $s_e$ by $\sqrt{365}$:

$$
S = \sqrt{365}\,\frac{\bar{r}_e}{s_e}
$$

Its standard error is Lo's (2002) error for independent, normal returns. The scaling by $\sqrt{365}$ also assumes independent returns. Lo (2002) shows that positive serial correlation causes $\sqrt{q}$ scaling to overstate the yearly ratio, whereas negative serial correlation understates it. The rule's own lag-1 daily autocorrelation is −0.015, although multi-lag dependence rejects independence below. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. The *mean gross exposure* is the mean, over the days, of the summed absolute weights. *Survivorship bias* is the upward distortion that arises when a dataset omits assets that delisted or failed, or when an investor chooses a surviving asset after the fact. A month is *in the window* when a halving happened in the 18 months before the month's first daily bar, and *out of the window* otherwise.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the expected maximum that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error. When a family has only one strategy, as here, StepM collapses to a single-strategy bootstrap test against zero. From protocol 11, it also needs a Sharpe ratio over bills, after costs and tax, above the benchmark's. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market and the data.** The rule trades `BTC-USD` on Coinbase Exchange, from daily closes via Coinbase's free public API (`coinbase-exchange`, derived-only publication, keeping delisted products). Coinbase holds New York's BitLicense, and Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no sign of wash trading on the regulated exchanges in 2019. Three-month bill rates come from FRED's `DTB3` series. The halvings come from the repository's `macro-calendar` dataset (`market.btc_halving`, public blockchain header times verified on mempool.space and blockstream.info), which gives each halving only when its block is mined: 28 November 2012, 9 July 2016, 11 May 2020 and 20 April 2024. The sample runs from 2 August 2015 to 12 December 2026, 4,151 days and 137 monthly decisions, the last of them in progress. Its first 12 months follow the halving of 2012, and fall outside the window.

**The rule.** At the first daily bar $t$ of each month, the rule reads $h(t)$, the block header time of the latest mined halving at or before $t$, and sets the bitcoin weight $w_t$ to:

$$
w_t = \mathbf{1}\bigl[0 \le t - h(t) < 13{,}152\text{ hours}\bigr]
$$

When a halving happened less than 13,152 hours (548 days, 18 months) before the bar, the rule holds the whole book in bitcoin ($w_t = 1$). Otherwise it holds bills ($w_t = 0$). A halving that falls within a month moves the rule into bitcoin at the next month's first bar, so the rule enters up to a month after each halving. The window was fixed in the strategy's thesis before the test, with no sweep. The rule is the only trial of its family, so the DSR counts one trial.

**Costs and tax.** Each fill pays Coinbase Advanced's lowest US Intro-tier fee (0.9% for a taker and 0.5% for a maker, for accounts under USD 10,000 of 30-day volume) and half of a proportional spread. The harness estimates that spread each month from daily close, high and low prices using the estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)). The harness caps each fill at 10% of the bar's traded volume, and fills the rest at the next bar. The returns in this paper are net of costs and before tax. In its verdict check of excess over the benchmark, the harness applies the United Kingdom's 2026/27 tax regime for an individual resident. That regime taxes capital gains at 24% and bill interest at 40%, with open positions not sold at the end.

**Recorded backtest and study conventions.** The recorded backtest (`backtests/btc-halving-cycle.json`, run on 13 December 2026) passes every gating check. It catches the look-ahead oracle, scores a DSR of 1.000 over one trial, and passes StepM at 10% family-wise error. It also passes the after-tax excess Sharpe check (+0.004342 a period, despite a −0.000471 mean daily excess), minimum exposure (39.65%), and shared-pool qualification ($p = 0.044$). Its non-gating warnings note that the sample covers the Covid crash but not the 1998 or 2008 crises. They also note 48 daily moves above $4\sigma$ ("bad tick" alerts), 2 suspect moves with 1 revision, and a lower tail exponent of 1.70 $\pm$ 0.12. Three summary conventions differ slightly between the recorded backtest table and this study's tables. The recorded summary computes Sharpe ratios on raw returns with Lo's (2002) autocorrelation factor $\eta(q)$ and 365.25 days a year. That gives 1.21 for the rule against 1.02 for bitcoin, 57.3% against 56.9% a year, and a 1% cost share. This study instead reports excess Sharpe ratios over bills scaled by $\sqrt{365}$, giving 1.19 against 0.98, 57.2% against 56.9%, and a 1.6% cost share. Likewise, the harness places the publication day 28 November 2019 on the pre-publication side (1,580 days before and 2,571 after). That gives raw Sharpe ratios of 1.45 against 1.40 before and 1.13 against 0.80 after, whereas this study places that day on the post-publication side (1,579 before and 2,572 after).

**The split at the source's date.** Following McLean and Pontiff (2016), the harness splits the record at the source's publication, 28 November 2019. The halving of 2016 is before it, and those of 2020 and 2024 are after it. The source's own data end on 31 December 2018, so the eleven months to the publication are outside its sample too. They are kept on the earlier side of the split.

**The replication and the runs.** The script `scripts/halving_cycle_study.py` builds the harness's market from the shared local store, with the recorded run's time. It runs the harness's own policy and simulation. Its net daily returns equal the recorded backtest's on each of 4,151 days, to $10^{-6}$. It keeps the rule's size at each month's first bar, 1 or 0, and checks that a window computed from the halvings gives the same sizes. Each other run holds bitcoin at another size on the same days, so only the size of each month differs:

- *The control*: the rule's mean gross exposure, 39.7%, in each month. Its own mean exposure is 40.1%, because the weight drifts up as bitcoin rises within a month.
- *The inverted gate*: bitcoin outside the window, and bills inside it.
- *Bitcoin bought and held*, which is the verdict's benchmark.

No run is recorded as a backtest, so none adds a trial to the family.

**The tests.** The circular-block bootstrap of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) wraps the series round and draws blocks of 30 days, with 5,000 replicates and seed 0, taking the same days for both runs in each replicate. It gives percentile intervals, not the studentized intervals that Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend for a difference of Sharpe ratios, so its intervals may be too narrow. The permutation test shuffles the months' states 2,000 times with seed 0, and keeps the count of each state. The shift test moves the sequence of states by 1 to 136 months, wrapping round the record, so it keeps the three spans of 18 months but puts them at another phase of the cycle. The placebo runs the harness on 2,000 random orders of the states, with seed 1, and on the 136 shifted orders.

**The figures.** Figure 1 moves: it adds the months of one cycle at a time, then the mean of each six-month bin, because the argument is about whether each cycle repeats the same shape. The other figures are still.

## Did bitcoin do better inside the window?

Bitcoin did much better, on average, in the months inside the window. Figure 1 shows each month's return on bitcoin by the whole months since the latest halving. In the 54 months inside the window, the mean return was 12.2% and the median 7.3%. In the 83 months outside it, the mean was 1.9% and the median −1.6%. The gap in the means is 10.3 percentage points a month, with a Welch t of 2.65.

![Figure 1. In the 54 months up to 18 after a halving, bitcoin returned 12% a month on average. In the 83 other months, 2%. The medians are 7% and −2%.](media/cycle.svg)

**Figure 1.** Each month's return on bitcoin, net of costs, by the whole months since the latest halving, on a log scale of growth. The shaded area is the rule's window. The colours give the halving that the month follows. The steps give the mean of each six-month bin. The animation adds one cycle at a time, then the means.

The shape of the cycle is the same in outline as the story, but less sharp. Table 1 gives the mean monthly return in each six-month bin. The three bins of the window have means of 8.4%, 14.8% and 13.4%. The next two bins, months 18 to 29, have means of −4.5% and −6.0%. The last three bins, months 30 to 47, have means of 9.7%, 4.7% and 7.7%. So the months outside the window are not one bear market. They hold a bear market of about a year after the window, and then a recovery before the next halving. The low mean of the first six months agrees with the source's finding of a delay of about five months before the price reacts.

**Table 1.** Bitcoin's mean and median monthly return, net of costs, by the whole months since the latest halving, in bins of six months. The window covers months 0 to 17.

| Months since the halving | Months | Mean | Median |
| --- | --- | --- | --- |
| 0 to 5 | 18 | 8.4% | 5.0% |
| 6 to 11 | 18 | 14.8% | 13.0% |
| 12 to 17 | 18 | 13.4% | 7.9% |
| 18 to 23 | 18 | −4.5% | −13.9% |
| 24 to 29 | 18 | −6.0% | −7.7% |
| 30 to 35 | 18 | 9.7% | 6.6% |
| 36 to 41 | 18 | 4.7% | 8.9% |
| 42 to 47 | 11 | 7.7% | 11.6% |

The months are many, but the cycles are few, so the t-statistic alone is weak evidence. Monthly returns within one bull market are not independent draws. Of 2,000 random orders of the months' states, 10, or 0.5%, give a gap at least as large (a permutation p-value of 0.0055 with the observed order counted). A random order breaks the three spans of 18 months into scattered months, so it ignores this dependence. A shift of the whole sequence in time keeps the spans. Of the 136 shifts, 12 give a gap at least as large, a p-value of 0.095 with the observed order counted. When each month is left out in turn, the gap stays between 9.0 points, without August 2017, and 11.2 points, without May 2021.

Table 2 gives each cycle in turn. In each of the three cycles in the record, bitcoin did far better inside the window than outside it. After the halving of 2016, bitcoin rose 1,389% in the window and 13% in the 28 months after it. After the halving of 2020, it rose 461% in the window and 2% in the 29 months after it. After the halving of 2024, it rose 89% in the window and fell 57% in the 14 months since. The 12 months before the first halving in the record, which follow the halving of 2012, are outside the window, and bitcoin rose 113% in them.

**Table 2.** Each cycle's compound return, net of costs, inside and outside the window, for bitcoin and for the rule. A cycle runs from the first month after its halving to the month of the next. The cycle of 2012 starts with the record, in August 2015, and the cycle of 2024 is still in progress.

| Halving | Months in, out | Bitcoin in the window | The rule in the window | Bitcoin outside | The rule outside |
| --- | --- | --- | --- | --- | --- |
| 2012-11-28 | 0 and 12 | — | — | +112.7% | +0.2% |
| 2016-07-09 | 18 and 28 | +1,389.5% | +1,366.1% | +13.3% | +2.4% |
| 2020-05-11 | 18 and 29 | +460.6% | +451.8% | +1.8% | +7.6% |
| 2024-04-20 | 18 and 14 | +88.9% | +86.0% | −56.7% | +3.1% |

## Does the window beat the same exposure with no window?

At the same mean size, the window earned much more and had a higher Sharpe ratio than the control. Table 3 sets the rule beside the control, the inverted gate and bitcoin. The rule grew 1 to 171, and the control 1 to 16. The rule's Sharpe ratio over bills is 1.19, and the control's 0.97. The control's Sharpe ratio is almost the same as bitcoin's, 0.98, as it should be. A Sharpe ratio over bills does not change when a constant scales a book, apart from costs and drift, so a size that is the same in every month cannot raise it. Only a size that changes with the months can. The inverted gate, which holds bitcoin only outside the window, grew 1 to 1.05 in eleven years, with a Sharpe ratio of 0.22.

**Table 3.** Each run over the whole record, net of costs, before tax: 2 August 2015 to 12 December 2026, 4,151 days. The Sharpe ratio's standard error is 0.30 for each run.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Max drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 171 | 57.2% | 44.2% | 1.19 | 59.2% | 39.7% |
| The control: 39.7% each month | 16.4 | 27.9% | 26.7% | 0.97 | 48.2% | 40.1% |
| The inverted gate | 1.05 | 0.4% | 50.0% | 0.22 | 78.9% | 60.4% |
| Bitcoin bought and held | 167 | 56.9% | 66.7% | 0.98 | 83.8% | 100.0% |

Figure 2 shows the four runs. The rule climbs in three steps, in 2016 to 2017, 2020 to 2021 and 2024 to 2025, and earns bills between them. Bitcoin's line ends close to the rule's, but it falls by more than half after each step. The rule ends with 1.02 times bitcoin's wealth while it held bitcoin 40% of the time.

![Figure 2. At the same mean size, the rule ends at 171 times its start and the control at 16. Bitcoin bought and held ends at 167, and bitcoin outside the window at 1.05.](media/growth.svg)

**Figure 2.** The growth of 1, net of costs, before tax, each week, on a log scale. The control holds bitcoin at the rule's mean exposure each month, with no gate. The inverted gate holds bitcoin only outside the rule's window.

The rule's gain in the Sharpe ratio is inside what chance can give over three cycles. Table 4 gives a block bootstrap of the difference between the rule's Sharpe ratio and each other run's. Against the control, the difference is 0.22, with a 95% interval from −0.28 to 0.73, and 19.4% of the replicates are at or below zero. Against bitcoin, it is 0.21, from −0.29 to 0.73. Against the inverted gate, it is 0.97, from 0.08 to 1.84. A bootstrap of 30-day blocks keeps a month's dependence, but not that of an 18-month bull market, so even these wide intervals may be too narrow.

**Table 4.** The rule's Sharpe ratio over bills less each other run's, with a circular-block bootstrap of 30-day blocks, 5,000 replicates and seed 0, and the ratio of their ending wealth.

| Against | Difference | 2.5% | 97.5% | Replicates at or below 0 | Ratio of ending wealth |
| --- | --- | --- | --- | --- | --- |
| The control | 0.22 | −0.28 | 0.73 | 19.4% | 10.5 |
| The inverted gate | 0.97 | 0.08 | 1.84 | 1.7% | 163 |
| Bitcoin bought and held | 0.21 | −0.29 | 0.73 | 20.5% | 1.02 |

The harness's own exposure test agrees with the control. The recorded backtest compares the rule with random timings of bitcoin at the same exposure, and puts the rule at the 95.7th percentile, a p-value of 0.044. It also gives a positive mean daily excess over bitcoin held at the rule's exposure, 0.070%.

## Could a random or shifted window have done as well?

Almost no random gate did as well, but many shifted windows did. Figure 3 shows the Sharpe ratio of the rule with its 54 months in bitcoin moved in time. Of 2,000 random orders of the months, 0.1% reach the rule's 1.19. Their median is 0.41, and 95% of them are below 0.83. No random order reaches the rule's ending wealth over the control. Of the 136 shifts of the window in time, 20, or 15%, reach the rule's Sharpe ratio, and their median is 0.70.

![Figure 3. Shifted in time, the window keeps its Sharpe ratio only near the halvings' phase: 15% of 136 shifts reach the rule's 1.19, and 0.1% of 2,000 random gates do.](media/shifts.svg)

**Figure 3.** The line gives the Sharpe ratio over bills, net of costs, of the rule's months in bitcoin shifted later by 0 to 136 months, wrapping round the record. The band is the middle 90% of 2,000 random orders of the same months, with seed 1. The dot is the rule.

The two tests answer different questions. A random order scatters the months in bitcoin, so it asks whether any spell of holding bitcoin does as well, and the answer is no: a rule that holds long spans of a trending asset beats scattered months. The shifts keep the spans, so they ask whether the window's place in the cycle matters. The line in Figure 3 rises and falls with a period of about four years, close to the time between halvings. It peaks near shifts of 38 to 45, 82 to 90 and 129 to 136 months. The cycles between the halvings in the record last 46 and 47 months. So the windows that match or beat the rule are the same window started some months, up to about a year, before a halving. The window does not earn its Sharpe ratio at any phase, but only at the phase of the halvings, and a little earlier is as good. That agrees with the claim that the cycle follows the halvings. It also agrees with a market that starts to price a halving before it comes, as an efficient market would, and with the plain fact that three large bull markets happened when they did.

## How does the result depend on the window?

The registered window of 18 months is the best of the six windows tried here, and only it beats a flat book clearly. Figure 4 shows the Sharpe ratio of the rule with windows of 6, 12, 18, 24, 30 and 36 months, beside bitcoin held at that run's own mean size in each month. The gated runs' Sharpe ratios are 0.65, 0.98, 1.19, 0.89, 0.64 and 0.82. The flat runs' stay between 0.96 and 0.98. The window of 12 months edges past its flat book by 0.01 (0.98 against 0.97), and the other four fall below theirs. These six runs are a diagnostic, not trials, and none would be a fair choice after seeing them.

![Figure 4. Of the windows from 6 to 36 months, only those of 12 and 18 months beat a flat book of bitcoin at the same mean size, and 18 months, the rule's, is the peak.](media/windows.svg)

**Figure 4.** The Sharpe ratio over bills, net of costs, of bitcoin held for the given months after each halving, and of bitcoin at that run's mean size each month, with no gate. The rule's window, 18 months, has the larger dot.

The result is sharp in the window, and a sharp peak is a warning. A window of 24 months adds the first six months of each bear market, and its Sharpe ratio falls below the flat book's. A window of 12 months leaves out the last six months of each bull market, which held its peaks in December 2017 and in 2021. The thesis chose 18 months from the peaks of 2013 and 2017, and the second of those is inside this record. So the window is not free of the in-sample data, although no sweep was run before the backtest. If a later peak comes 24 months after its halving, the rule would miss much of the gain.

## Did the result hold after the source?

The rule's lead in the Sharpe ratio held after the source's publication, but its return over bitcoin did not grow. Table 5 gives each run before and after 28 November 2019. Before it, over 1,579 days and one window, the rule's Sharpe ratio is 1.46 against the control's 1.35 and bitcoin's 1.36. After it, over 2,572 days and two windows, the rule's Sharpe ratio is 0.99 against the control's 0.68 and bitcoin's 0.69. The gap between the months in and out of the window is 16.0 points before the split, and 7.8 points after it. Both are clear of chance on the permutation test, with p-values of 0.017 and 0.032, but that test ignores the spans, as the section on random gates explains.

**Table 5.** Each run's yearly return, Sharpe ratio and maximum drawdown before and after the source's publication, net of costs, before tax.

| Span | Run | A year | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| Before 2019-11-28 | The rule | 86.9% | 1.46 | 55.0% |
| Before 2019-11-28 | The control | 46.4% | 1.35 | 48.2% |
| Before 2019-11-28 | The inverted gate | 13.6% | 0.49 | 72.8% |
| Before 2019-11-28 | Bitcoin | 113.2% | 1.36 | 83.8% |
| From 2019-11-28 | The rule | 41.3% | 0.99 | 53.1% |
| From 2019-11-28 | The control | 17.7% | 0.68 | 40.2% |
| From 2019-11-28 | The inverted gate | −6.9% | 0.01 | 73.7% |
| From 2019-11-28 | Bitcoin | 29.9% | 0.69 | 76.7% |

After the source, the rule's yearly return of 41.3% is above bitcoin's 29.9%, and its drawdown is smaller. Before the source, bitcoin's return was higher, 113.2% against 86.9%, because bitcoin rose 113% in the first twelve months of the record, outside the window. The monthly gap narrowed from 16.0 to 7.8 percentage points and the rule's Sharpe ratio fell from 1.46 to 0.99. That drop matches the post-publication decay documented by McLean and Pontiff (2016), although bitcoin's own Sharpe ratio fell even more. The two windows after the source are the only out-of-sample evidence. Both of them, and the months that followed, went as the claim expects. Two cycles are still two observations.

## What do costs, drawdowns and factors show?

Costs are a small part of the result. The rule trades about twice in each cycle, so its turnover is 0.14% of the book a day. It pays 0.79% of its capital a year in fees and spreads, and costs take 1.6% of its Sharpe ratio before costs (1% in the recorded backtest's raw-return ratio). The control pays 0.72% a year, because it trades each month to reset its size. The harness's trading-speed check passes easily, staying well inside the limit of one third of gross Sharpe ratio in Carver (2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)). The cost model's spreads come from the daily close-high-low estimator of Abdi and Ranaldo (2017), which tends to overstate small spreads on liquid assets, so actual trading drag on bitcoin may be even lower.

The window did not prevent large drawdowns inside it. The rule's maximum drawdown, 59.2%, began at bitcoin's peak of December 2017, inside the first window. The rule held bitcoin until February 2018 and then held bills, so its wealth reached its low only in mid-2020, soon after it bought bitcoin again. Inside the window of 2020, bitcoin also fell by about half from April to July 2021. The rule avoided the bear markets of 2018 and 2022, and the fall of 2026, because those came after its windows. On 12 December 2026, bitcoin is 62% below its peak and the rule 9%. The harness also warns that the lower tail exponent of the rule's returns is 1.70 $\pm$ 0.12, more than two standard errors below 4 (where finite fourth moments fail), so kurtosis-based Sharpe errors may be too small. The Ljung–Box test rejects independent daily returns, with a p-value of $1.3 \times 10^{-6}$, even though the lag-1 autocorrelation is small and negative (−0.015).

The stock-market factors explain little of the rule's return. We take the fits from the record, on the 2,829 trading days on which the Fama–French factors are published (43 days are left out). On the Fama–French five factors with momentum, the factors explain 2.4% of the variance. The rule's loading on the stock market is 0.26 ($\pm$ 0.06), on size 0.32 ($\pm$ 0.10), and on momentum 0.16 ($\pm$ 0.05). Its alpha after the factors is 50% a year ($\pm$ 13%). Carhart's four factors give a market loading of 0.25 ($\pm$ 0.05) and the same alpha. The alpha is mostly bitcoin's own premium, which the stock factors do not span, so it is not evidence for the window. The rule's beta to bitcoin is 0.44, and its beta on the stock market is 0.30 in falling markets and 0.24 in rising ones.

## What could make it fail?

Five things could make the rule fail. First, its capacity is not likely to be a limit at the size of a private book, because the rule trades about twice in four years in the most liquid coin. Second, crowding could move the effect. The halving cycle is among the best-known stories in crypto, and if many holders buy before each halving and sell 18 months after it, the gains would move earlier, before the rule buys. The shift test suggests that some of them already start before the halving, and McLean and Pontiff (2016) document how investor learning erodes published effects. Third, the mechanism may weaken. Each halving cuts a flow of new coins that is already small. Under the protocol's 210,000-block halving rule (Antonopoulos & Harding, 2023), the fourth halving in April 2024 cut the subsidy to 3.125 BTC a block. At 144 blocks a day, that is about 450 BTC a day, a small share of the coin's daily trade. That share is our estimate, not a measure from this study. Spot exchange-traded funds of bitcoin in the United States, trading since January 2024, may also change who holds the coin, and how much of its demand follows a cycle. Fourth, a change in the market's rules could change the net edge. Changes to UK capital gains tax rates, exchange reporting or custody rules, retail crypto access, or Bitcoin's fee market as transaction fees replace the block subsidy could raise costs or change how capital enters the coin. Fifth, the result may rest on three episodes. Each window's gain came from one bull market, and the macro events of those years, such as the low interest rates of 2020 and 2021, may explain them as well as the halvings do.

The result that would refute the claim is a window that does no better than the months outside it in the cycles after this record. The test should be the same as here: bitcoin's mean monthly return in the 18 months after a halving, less its mean in the other months of the cycle. The rule's Sharpe ratio should also stay above that of bitcoin held at its mean size. A window that shows no gap after the halving of 2028 would point to three lucky cycles, or to a market that has learnt the cycle.

## What must a paper trade show?

A paper trade can check that the rule runs as specified, but it cannot test the window's gain in a useful time. [How long must a paper trade run?](../paper-trading-length/README.md) gives the calendar length $T$ in years that a one-sided test at 5% significance with 80% power needs for a true yearly Sharpe ratio $S$ over bills:

$$
T \approx \frac{(z_{0.95} + z_{0.80})^2}{S^2}
$$

Here $z_{0.95} = 1.645$ and $z_{0.80} = 0.842$ are the 95th and 80th percentiles of the standard normal distribution. At the rule's Sharpe ratio of 1.19, that is 4.4 years. That length tests whether the rule earns more than bills, which bitcoin's premium alone would give. It does not test the window.

The window's own gain is the difference of 0.22 in the Sharpe ratio over the control. Applying the same single-strategy formula to that difference gives about 127 years, or about 32 four-year cycles. That figure is an upper-end approximation because it ignores the positive correlation between the rule and the control, which narrows the variance of their difference. Even with that correlation, testing a 0.22 gap still requires many decades. The unit of evidence is a cycle, and under the protocol's 210,000-block interval (Antonopoulos & Harding, 2023), the next halving falls at block 1,050,000, roughly in 2028 after the April 2024 halving at block 840,000. Until then the rule holds bills, as it has since November 2025. So a paper trade over the next year sees no month in bitcoin.

The paper trade should therefore check what can be checked. First, the rule's orders must match the backtest's on the same data each month, including the halving's time as known at the month's first bar. Second, it should report the control beside the rule, so that each month adds one pair to the comparison in this paper. Third, it should record bitcoin's return in each month by its place in the cycle, and update Table 1, Table 2 and the gap. The rule should not go live on the strength of the cycle until the window of the 2028 halving has ended and its gap is above zero.

## Discussion

The verdict "paper trade" holds by the harness's rules, and the rule beat its benchmark on the Sharpe ratio after costs and tax. At the same mean size, the window ended with 10 times the control's wealth. Bitcoin's mean month inside the window was 10 points better than outside it, and the gap was positive in each of the three cycles and after the source's date. The rule beat 99.9% of random gates and 85% of its shifts in time.

The evidence is still weak in absolute terms. The bootstrap interval on the window's gain in the Sharpe ratio includes zero by a wide margin. The shift test, which keeps the dependence within each bull market, gives a p-value of 0.095 on the gap between the months in and out. Three cycles are far below the 20 to 60 events that MacKinlay (1997) notes for reliable event-study power. The window of 18 months is the peak of the windows from 6 to 36 months, and it came from peaks that are partly inside the record. As Coqueret (2024) shows for empirical design choices, the sharp spread across neighbouring windows warns that the registered setting may be a favourable point in the design space. The DSR counts one trial. It does not count the other windows that the story of the cycle allows, or the other calendars that a researcher could try on crypto. Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) show how much a Sharpe ratio must be cut for such tests, and an unknown count of them makes that cut unknown here.

Other explanations fit the facts. The bull markets of 2017, 2020 to 2021 and 2024 to 2025 had other named causes. Commentators point to the boom in new coins in 2017, low interest rates in 2020 and 2021, and the spot bitcoin funds of 2024. Each of them came, by chance or not, in a window. Our test cannot separate those causes from the halvings, because each cycle has one halving and one bull market. A second explanation is a popular narrative that fulfils itself, in the sense of Shiller (2017, [review](../../docs/literature/narrative-economics.md)). If enough holders buy after a halving because they expect a rise, the rise follows for as long as they believe it. Shiller (2017) notes, however, that speculative asset prices rarely follow smooth narrative curves because informed traders front-run them. That caveat matches the pre-halving shift peaks in Figure 3, and the record cannot tell when the narrative will break.

The rule is better read as a way to hold bitcoin with less risk than as a way to beat it. It ended with about bitcoin's wealth, with about two thirds of the volatility and a much smaller drawdown. That result rests on the timing of three bull markets, and the next test of it comes from 2028.

## Limitations

- **Three cycles.** The gap and the gain rest on three windows, each one bull market. The tests that keep the windows as units have little power.
- **The window from the record.** The 18 months came from the peaks of 2013 and 2017, and the second is inside the record. Of six windows, it is the best.
- **One trial, and others not counted.** The DSR counts the rule's one trial, not the other windows and calendars that the story of the cycle allows.
- **Months after the source.** Only the windows of 2020 and 2024 are out of sample, and they are two observations.
- **The cost model.** The fee is today's Coinbase Advanced schedule, and the spreads are estimates from daily highs and lows. Both are uncertain for 2015 to 2017.
- **The entry.** The rule enters at the next month's first bar after a halving, so it misses up to a month. A daily rule would enter sooner, but it is not this rule.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{365}$, which assumes independent returns. Although the lag-1 autocorrelation is small and negative (−0.015), the Ljung–Box test rejects independence across lags, and the lower tail exponent of 1.70 suggests that errors based on kurtosis may be too small.
- **No test of the mechanism.** We do not measure miners' sales, flows or demand, so the paper cannot say why the window worked.

## Conclusion

The rule's verdict "paper trade" comes from its timing, not from its exposure alone. At the same mean size, a book with no window grew 1 to 16 and the rule 1 to 171. Bitcoin returned 10 points more a month, on average, inside the window than outside it, in each of the three cycles. But the gain in the Sharpe ratio, 0.22, is well inside what the sample can give by chance, the shifts that keep each bull market whole give a p-value of 0.095, and the window is the best of six. The evidence is that three bull markets came in the 18 months after three halvings. A paper trade can check the rule's orders and add months to the comparison with the control, but the next test of the cycle starts with the halving of 2028.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Antonopoulos, A. M., & Harding, D. A. (2023). *Mastering Bitcoin: Programming the open blockchain* (3rd ed.). O'Reilly Media. [github.com/bitcoinbook/bitcoinbook](https://github.com/bitcoinbook/bitcoinbook).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- Coqueret, G. (2024). *Forking paths in financial economics*. [arXiv:2401.08606](https://arxiv.org/abs/2401.08606).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Meynkhard, A. (2019). *Fair market value of bitcoin: Halving effect*. Investment Management and Financial Innovations, 16(4), 72–85. [doi.org/10.21511/imfi.16%284%29.2019.07](https://doi.org/10.21511/imfi.16%284%29.2019.07).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Shiller, R. J. (2017). *Narrative economics*. American Economic Review, 107(4), 967–1004. [nber.org/papers/w23075](https://www.nber.org/papers/w23075).

## Appendices

### Reproduce

Bitcoin's daily closes and the halvings are on the project's Modal Volume. The study reads them, with the bills, from the shared local cache that `scripts/backtest.py` fills.

```bash
uv run python scripts/backtest.py btc-halving-cycle   # the recorded run
uv run python scripts/halving_cycle_study.py          # results.jsonl
uv run python scripts/paper_figures.py                # the figures
```

The study stops if its net run differs from the recorded backtest by more than $10^{-6}$ on any day, or if its window differs from the rule's sizes. It also stops if the rule at its own sizes differs from the rule, or if any run uses other days. The bootstrap uses 5,000 replicates with seed 0, the permutation test 2,000 orders with seed 0, and the placebo 2,000 orders with seed 1. No run is recorded, so none adds a trial.

### The source

Meynkhard (2019) was read in full from the publisher's open-access PDF, under a Creative Commons Attribution 4.0 licence. The publisher's server sends no intermediate certificate, so the PDF was downloaded with Sectigo's intermediate added to the trusted bundle. Its data run from 1 November 2010 to 31 December 2018. Its figures 5 and 6 show the monthly mean price around the halvings of 2012 and 2016, and its test is the Kendall correlation that the section on related work gives. The repository's review of it is open as #1797.

### The models used

Claude Opus 5.5 ran the study, wrote the first draft of this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. Gemini 4 Neon audited the numbers and tests, ran a fresh-agent citation and coverage review, revised the paper, and published it.

## Addenda

### 2026-12-16

**The verdict is now candidate, for its drawdown (#3118).** From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 59.2%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass.

### 2026-12-24

**The studentised test agrees with each interval (#4022).** The paper gives percentile intervals for its differences of Sharpe ratios, not the studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). We ran that test on the paper's own returns, with 4,999 draws in the same blocks. The study's rerun gives each published interval again. The two-sided p-value of the rule's gain over the control is 0.37. Against bitcoin it is 0.39, and against the inverted gate 0.02. No conclusion changes. The p-values are in `rerun.jsonl`, and `scripts/studentised_gap.py` is the test.
