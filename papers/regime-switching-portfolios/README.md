# Regime Switches That Static Mixes Beat: Six Portfolios That Move Between Two Sleeves

A regime-switching portfolio holds one set of strategies in calm markets and another in stress, so it claims to know when each set earns more. We test that claim on six portfolios, fixed before any run. Each portfolio moves between an offensive sleeve and a defensive sleeve, and each uses one of three causal stress signals: a high VIX, SPY below its 200-day mean, or the two most turbulent states of a hidden Markov model. Every run covers 1993 to 2026, is net of costs and UK tax, and uses only data published before each decision. Five of the six portfolios have a lower Sharpe ratio than the equal mix of the same two sleeves, by 0.06 to 0.19. The mean gap is −0.11. Fourteen of the 18 comparisons with a static mix favour the static mix, but 17 of their 95% intervals include zero. The one switch that beats every static mix, the SPY trend on a momentum and credit pair, also beats 99 of 100 shifts of its own switches in time. Its one-sided p-value is 0.020, which does not survive a correction for the twelve tests of this paper. In the other five portfolios, the real switches fall inside the range of their random shifts. The switches lose mainly because they hold one sleeve at a time: their returns are close to those of a static mix with the same mean weights, but their volatility is up to 3.5 points higher. Six probability-weighted blends of the same sleeves, on the same three signals, cut that volatility in every case, by 0.3 to 2.7 points. Yet they did not beat the switches reliably: three blends had a higher Sharpe ratio than their switch and three a lower one, and every interval of the gap includes zero. Five of the six blends also trail the equal mix. A regime signal therefore has to be strong to pay for the diversification that a hard switch gives up, and none of these three was strong enough with confidence, as a switch or as a blend.

**Status:** Published 2026-12-17. Changes since are in the addenda at the end.

## Introduction

Many allocators change their mix of strategies when the market changes. They hold more of an equity strategy in calm markets, and more of a bond, credit or gold strategy in stress. The idea is attractive because many strategies earn different amounts in different conditions. But a switch has three costs that a static mix does not have. It trades each time the signal flips. It holds one sleeve at a time, so it gives up the diversification of a mix. And its gain depends on the signal's timing, which a backtest can fit by chance. A switch adds value only if its timing gain is larger than these three costs.

Earlier work in this repository tested a regime model as a gate on single strategies. [Regime Timing That Random Timing Beats](../regime-gates-random/README.md) found that a hidden Markov gate on 49 strategies did worse than random gates that held as much. That paper did not ask whether a regime signal can choose between two strategies, which is the use that most allocators have in mind. A switch between two sleeves that earn in different conditions might succeed where a gate fails, because a gate can only cut exposure, whereas a switch can also move it to a sleeve that earns more in the new condition.

The contributions are these:

- A `regime` weighting for this repository's portfolios. A portfolio names a condition in the rule grammar of its strategies, two sets of weights and a minimum hold. The condition reads only data published before each decision, through the same feed as every strategy.
- A test of six regime portfolios, fixed before any run, against three static mixes of the same sleeves on the same market and costs. One of the static mixes has the regime portfolio's own mean weights, so it holds as much of each sleeve, but at all times.
- A randomisation test of each portfolio's timing, with 100 circular shifts of its own state path. Each shift keeps the number, the order and the lengths of the spells, and pays the same costs.
- A decomposition of each sleeve's return by the state of each condition. It shows whether the premise of each switch held in the data.
- A `blend` form of the regime weighting, whose weight on the defensive sleeve is a value in [0, 1] from the rule grammar, and a test of six such blends against the same controls and against the hard switches.

The paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on how to evaluate strategies and portfolios. It asks which controls a test of a regime switch needs.

## Related work

DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that out of sample, the 1/N rule usually has a higher Sharpe ratio than optimised portfolios, because the gain from optimal weights is smaller than the loss from estimating their inputs. A regime switch is an extreme form of an estimated allocation: it moves all the weight on one estimated signal. Their result therefore suggests the equal mix as the first control, and this paper uses it. It also uses inverse volatility, a rule that estimates only risk, and a matched mix that removes the timing but keeps the mean weights.

Botte and Bao (2021, [review](../../docs/literature/regime-modeling-gmm.md)) fit a Gaussian mixture with four market conditions to 17 factors. They state that their model is not predictive, and propose it mainly for stress tests. This repository's model has four states too, and is fitted on past data only, so that it can drive a switch in real time. Baitinger and Hoch (2024, [review](../../docs/literature/hmm-vs-hsmm-regimes.md)) fit hidden Markov models to S&P 500 returns, and find that an advantage in sample "largely disappears in out-of-sample applications". Their model reads the asset that it trades. The switches here read the stock market or the VIX, and trade between two strategies in other assets.

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale a factor by the inverse of last month's variance. One of the offensive sleeves here, `volatility-managed-spy`, uses their rule with a fixed target and no leverage. So that sleeve already holds less SPY in volatile months, and a VIX switch on top of it acts twice on the same risk. The paper returns to this in the Discussion.

The random shifts follow the circular block bootstrap of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)), as the earlier gate paper did: the whole state path moves in time and wraps at the end, so each spell keeps its length. The deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) counts the six portfolios as trials of one question.

## Method

**Terms.** A *sleeve* is one registered strategy, held inside a portfolio. A period's *excess return* is the net return less the return on three-month Treasury bills. The *Sharpe ratio* is the mean daily excess return over its standard deviation, times $\sqrt{252}$. All returns are net of the venue's fees and spreads and of UK tax, from the harness of this repository. Each sleeve sees only the data that was published before each decision.

**The regime weighting.** A regime portfolio gives a condition $c_t$, read at each of the portfolio's decisions $t$, and two sets of weights. While the switch's state $s_t$ is on, the portfolio holds the weights $w^{\mathrm{on}}$. Otherwise, it holds $w^{\mathrm{off}}$:

$$
w_t = s_t \, w^{\mathrm{on}} + (1 - s_t) \, w^{\mathrm{off}}, \qquad s_t \in \{0, 1\}.
$$

The state follows the condition, but a new state is kept for at least $h$ decisions, the *hold*:

$$
s_t = \begin{cases} c_t & \text{if } t - \tau \geq h, \\ s_{t-1} & \text{otherwise,} \end{cases}
$$

where $\tau$ is the decision at which the state last changed. The first decision sets the state at once. Before the condition can be read, it does not hold, so the state is off. The registry reads the condition as a strategy on one ticker, so it uses the same grammar, the same feed and the same publication lags as any strategy. The portfolio reads the condition only when its finest sleeve is due, so a regime portfolio and its static mixes trade at the same times.

**The pairs.** Each portfolio holds one of two pairs. The first is `volatility-managed-spy` (SPY at a target volatility, monthly) as the offensive sleeve, and `gold-real-yield-shock-exit` (gold, except after a sharp rise of the real yield, weekly) as the defensive one. It acts weekly, with a hold of 4 decisions, about a month. The second is `etf-momentum` (the two of five equity and bond ETFs with the best year, monthly) as the offensive sleeve, and `hyg-ief-relative-momentum` (high yield or Treasuries, by six-month return, monthly) as the defensive one. It acts monthly, with a hold of 1 decision. Each sleeve had the verdict "candidate" or "paper trade" in this repository when the study was fixed. While the condition holds, the portfolio holds only the defensive sleeve. Otherwise, it holds only the offensive one.

**The conditions.** Each condition holds in stress, and each is read on SPY's bars:

- *VIX*: the z-score of the VIX close (FRED `VIXCLS`) over 252 trading days is above 1.
- *SPY trend*: SPY's close is below its mean over 200 trading days.
- *Markov*: the most likely state of this repository's hidden Markov model is 2 or 3, the two most turbulent of four. The model reads the VIX and the 10-year less 2-year Treasury spread, and is refitted every 63 days on past rows only.

The two pairs and the three conditions give six switches. Their hold, thresholds and windows were fixed before the first run, and none was changed after it. The six blends of the same pairs and conditions were fixed after the switches' results were published, but before any blend ran. Every statistic that allows for the number of trials counts all twelve portfolios as trials of one question.

**The blends.** A blend replaces the state $s_t \in \{0, 1\}$ with a weight $b_t \in [0, 1]$, read from the rule grammar at each decision and clipped to that range:

$$
w_t = b_t \, w^{\mathrm{on}} + (1 - b_t) \, w^{\mathrm{off}}, \qquad b_t \in [0, 1].
$$

A blend has no switch, so it has no hold. Each condition has one blend, fixed before any blend ran, and each blend is 0.5 where its switch flips. The *VIX blend* is the VIX z-score divided by 2, so it is 0 at a z-score of 0 or less and 1 at 2 or more. The *SPY trend blend* is $(1.1 - P_t / \bar{P}_t) / 0.2$, where $P_t$ is SPY's close and $\bar{P}_t$ its mean over 200 trading days, so it is 0 at 10% above the mean and 1 at 10% below it. The *Markov blend* is one minus the filtered probability of the model's calmest state. The grammar gives only that state's probability, so this blend reads a wider stress than the switch's "state 2 or 3". A blend's *movement* is the sum of $|b_t - b_{t-1}|$ over the run. For a switch, that sum is its number of switches.

**The static mixes.** Each pair also runs as three static mixes on the same market: *equal* weights, *inverse volatility* over 60 trailing daily bars, and a *matched* mix with fixed weights equal to the regime portfolio's mean weights over the run. A blend's matched mix uses its mean weight $\bar{b}$. The matched mix holds as much of each sleeve on average as the regime portfolio, but at all times, so its gap to the regime portfolio is the value of the timing. Its weights are known only after the run, so it is a control and not a strategy.

**The random shifts.** For each regime portfolio, the study takes its state path, one state per decision, and rotates it by a random number of decisions of at least a year from either end. The shifted path then runs in place of the condition, through the same switch and the same harness. A shift keeps the share of time in each state, the number of switches and the length of each spell. It changes only when the spells fall. The study draws 100 shifts for each portfolio with seed 3126. The one-sided p-value is $(1 + k)/(1 + 100)$, where $k$ is the number of shifts whose Sharpe ratio is at least the real one. With 100 shifts, the smallest possible p-value is 0.0099. That is above the Bonferroni level for six tests at 5%, 0.0083, so no single portfolio could pass that level. A blend's shifts rotate its path of weights in the same way. We fixed the number of shifts before we saw this. The same path, forced without a shift, reproduces each real run exactly (largest gap 0 in any day's return).

**The gaps.** The gap between two Sharpe ratios has a 95% interval from a paired circular block bootstrap with 63-day blocks and 2,000 draws.

**The animated figure.** Figure 1 shows the six portfolios one at a time, so that a reader sees each one against its own random shifts before the next one.

## Do the regime portfolios beat the static mixes?

The first question is whether a switch beats a mix of the same two sleeves that does not switch. Table 1 gives each regime portfolio and the static mixes of its pair. Five of the six regime portfolios have a lower Sharpe ratio than the equal mix of their pair. On the SPY and gold pair, the three switches have ratios of 0.47 to 0.50, whereas the equal mix has 0.65 and the matched mixes have 0.59 to 0.61. On the momentum and credit pair, the VIX switch has the lowest ratio of all, 0.24, against 0.43 for the equal mix.

**Table 1.** Each regime portfolio and the static mixes of its pair, 1 February 1993 to 14 December 2026, 8,526 days, net of costs and UK tax. Sharpe: ratio over bills a year. Return and volatility: a year. Costs: trading costs a year, as a share of capital. On: share of decisions in the stress state.

| Pair | Portfolio | Sharpe | Return | Volatility | Drawdown | Costs | On | Switches |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| SPY or gold | VIX switch | 0.47 | 8.2% | 13.2% | −35.6% | 0.70% | 20.8% | 132 |
| SPY or gold | SPY trend switch | 0.50 | 8.8% | 13.7% | −27.4% | 0.52% | 26.3% | 87 |
| SPY or gold | Markov switch | 0.47 | 8.5% | 13.9% | −37.8% | 0.32% | 70.6% | 61 |
| SPY or gold | equal mix | 0.65 | 8.7% | 9.8% | −21.9% | 0.19% | | |
| SPY or gold | inverse volatility | 0.60 | 9.0% | 11.2% | −43.8% | 0.33% | | |
| SPY or gold | offensive sleeve alone | 0.49 | 8.2% | 12.5% | −43.8% | 0.16% | | |
| SPY or gold | defensive sleeve alone | 0.46 | 8.5% | 14.4% | −37.8% | 0.12% | | |
| momentum or credit | VIX switch | 0.24 | 5.2% | 16.0% | −69.8% | 0.70% | 17.6% | 87 |
| momentum or credit | SPY trend switch | 0.51 | 9.6% | 15.5% | −40.3% | 0.45% | 24.3% | 43 |
| momentum or credit | Markov switch | 0.37 | 6.3% | 11.2% | −30.4% | 0.43% | 69.9% | 43 |
| momentum or credit | equal mix | 0.43 | 6.7% | 10.5% | −32.6% | 0.24% | | |
| momentum or credit | inverse volatility | 0.31 | 6.0% | 13.4% | −60.4% | 0.27% | | |
| momentum or credit | offensive sleeve alone | 0.36 | 8.0% | 19.2% | −60.4% | 0.24% | | |
| momentum or credit | defensive sleeve alone | 0.40 | 4.8% | 5.8% | −25.6% | 0.19% | | |

The gaps are consistent in sign but uncertain in size (Figure 2). Of the 18 gaps between a regime portfolio and a static mix, 14 are below zero, and the mean gap to the equal mix is −0.11. Yet 17 of the 18 intervals include zero, because 34 years of daily returns cannot separate two Sharpe ratios that differ by 0.1 to 0.2 when the two portfolios share a sleeve. The one interval that excludes zero is the VIX switch on the momentum and credit pair against the equal mix: the gap is −0.19 (95% interval −0.36 to −0.03). The SPY trend switch on the same pair beats all three static mixes, by 0.07 against the equal mix (−0.10 to 0.27), by 0.12 against the matched mix (−0.06 to 0.33) and by 0.19 against inverse volatility (−0.07 to 0.46).

![Figure 2. The gap between each regime portfolio's Sharpe ratio and each static mix's, with 95% intervals.](media/gaps.svg)

**Figure 2.** Each regime portfolio's Sharpe ratio minus that of each static mix of its pair, with 95% intervals from a paired circular block bootstrap (63-day blocks, 2,000 draws). The first six rows are the switches and the last six the blends of the section on blends. Most marks are left of zero, but most intervals cross it. The three marks of the SPY trend on the momentum and credit pair are right of zero, as a switch and as a blend.

Neither the matched mix nor the regime portfolio has an advantage of exposure, so the gap to the matched mix is the most direct test of timing. Five of the six regime portfolios trail their matched mix, by 0.10 to 0.14. On the SPY and gold pair, the gap comes from volatility and not from return: each switch earns within 0.3 points a year of its matched mix, but its volatility is 2.7 to 3.5 points higher. A switch holds one sleeve at a time, so it gives up the low correlation between SPY and gold that the matched mix keeps.

The deflated Sharpe ratio asks a narrower question: whether the best of the twelve regime portfolios, six switches and six blends, has a Sharpe ratio above what the best of twelve trials with no skill would show. The best is the SPY trend blend on the SPY and gold pair, with a ratio of 0.57 against an expected best of 0.16 under no skill, and a deflated Sharpe ratio of 0.99. That test is against bills, not against the static mixes. It shows that the portfolio earns more than bills, as each of its two sleeves also does, not that the switch adds to them.

## Is each switch's timing better than chance?

A static mix is one control. The random shifts are a second one, which keeps everything about the switch except when it falls. If the condition carries information about which sleeve will earn more, the real path should beat most of its shifts.

Figure 1 places each real switch among its 100 shifts. In four portfolios, the real Sharpe ratio is above the median shift, but inside the 5th to 95th percentile. Their p-values are 0.32 to 0.43. In the VIX switch on the momentum and credit pair, the real ratio, 0.24, is below 96 of the shifts. Its timing was worse than chance: the switch moved to credit in the months when the momentum sleeve earned most (next section). The one exception is the SPY trend switch on the same pair. Its ratio of 0.51 is above the 95th percentile of its shifts, 0.44, and above all but one of them, so its p-value is 0.020. After a Holm correction for the twelve regime portfolios, the six switches and the six blends of the next section, it is 0.24.

![Figure 1. Each regime portfolio against 100 random shifts of its own switches and against two static mixes.](media/shifts.svg)

**Figure 1.** Net Sharpe ratio over bills, 1993–2026. The first six rows are the switches and the last six the blends of the section on blends. For each regime portfolio, the bar runs from the 5th to the 95th percentile of 100 random shifts of its own state path, and the tick marks their median. The dot is the regime portfolio. The rings are the equal and the matched static mixes. The rows appear one at a time.

The shifts pay about the same costs as the real switches: 0.39% to 0.68% a year, against 0.32% to 0.70%. So the gaps between the real switches and their shifts are gaps in timing, not in trading. The bars are wide, from 0.24 to 0.61 on the SPY and gold pair, which shows how much of a switch's Sharpe ratio depends on when its spells fall. A switch with the same spells at other times could have had a ratio as low as 0.24 or as high as 0.61.

## Did the premise of each switch hold?

Each switch assumes that, while its condition holds, the defensive sleeve earns more than the offensive one. Table 2 tests that premise directly. It splits each sleeve's daily excess return, from the sleeve run alone on the same market, by the state that each condition was in.

**Table 2.** Each sleeve's mean excess return a year, in the days that each condition calls stress and calm. Each sleeve runs alone, on the same days as its portfolio.

| Pair | Condition | Stress share | Offensive, stress | Offensive, calm | Defensive, stress | Defensive, calm |
|---|---|---:|---:|---:|---:|---:|
| SPY or gold | VIX | 20.9% | 3.4% | 6.8% | 6.6% | 6.7% |
| SPY or gold | SPY trend | 26.4% | 5.2% | 6.4% | 9.3% | 5.8% |
| SPY or gold | Markov | 70.7% | 5.3% | 7.9% | 6.3% | 7.7% |
| momentum or credit | VIX | 17.6% | 19.6% | 4.2% | 4.4% | 1.9% |
| momentum or credit | SPY trend | 24.2% | 0.0% | 9.2% | 4.6% | 1.6% |
| momentum or credit | Markov | 69.9% | 5.7% | 9.9% | 2.0% | 3.1% |

The premise held in four of the six cases (Figure 3). On the SPY and gold pair, the defensive sleeve earned more than the offensive one in stress under all three conditions. Under the VIX, gold earned 6.6% a year in stress, as much as it did in calm, whereas SPY at its target volatility earned only 3.4%. Yet the switch still lost to the static mixes, because a gain of about 3 points a year in the 21% of days in stress is too small to pay for holding one sleeve at a time.

![Figure 3. Each sleeve's mean return over bills in the stress and the calm days of each condition.](media/states.svg)

**Figure 3.** Each sleeve alone: its mean excess return a year, in percent, over the days that each condition calls stress (dark bar) and calm (light bar). Blue is the offensive sleeve, orange the defensive one.

The premise failed worst under the VIX on the momentum and credit pair. In the days after a VIX spike, the momentum sleeve earned 19.6% a year, against 4.2% in calm days. We did not test why. One possible reason, which is our conjecture, is that a spike in the VIX often comes near a market low. A year-long momentum rule may then already hold bonds, so it gains in the flight to bonds and then in the rebound. The switch moved to credit in exactly those days. The SPY trend did the reverse: in the days when SPY was below its 200-day mean, the momentum sleeve earned nothing, and the credit sleeve earned 4.6% a year. This is the only case in which the defensive sleeve's gain in stress was large, and it is the only switch that beat its static mixes and its shifts.

The Markov condition did not mark stress. Its two most turbulent states held on 70% of days, because the model sorts its states by the variance of the factors, not by their danger (#2230). Both sleeves earned less in those days than in the other 30%, but by similar amounts, so the switch had little to exploit.

## Do probability-weighted blends do better than the hard switches?

A blend gives the defensive sleeve a weight that rises with the signal, so it can keep part of both sleeves when the signal is unclear. If concentration is the main cost of a switch, as the previous sections suggest, a blend should lose less of the diversification and so beat its switch. A blend could also trade less, because a small change in the signal moves the weights a little and not all the way.

Table 4 gives each blend beside its switch. The blends kept more diversification, as expected: each blend's volatility is below its switch's, by 0.3 to 2.7 points a year. But they did not beat the switches reliably. Three blends had a higher Sharpe ratio than their switch, by 0.04 to 0.07, and three had a lower one, by 0.03 to 0.13, and all six intervals of the gap include zero. The largest loss is the VIX blend on the SPY and gold pair. Its Sharpe ratio of 0.34 is 0.13 below its switch's (95% interval −0.27 to 0.00), and its costs are 0.98% a year against 0.70%. The VIX z-score changes every week, and with no hold the blend follows it, so it moved its weights by the equivalent of 203 full switches, against 132 for the switch with its hold of four weeks.

**Table 4.** Each blend beside the switch on the same condition, 1993–2026, net of costs and UK tax. Gap: the blend's Sharpe ratio less the switch's, with its 95% interval. Mean weight: the blend's mean weight on the defensive sleeve, or the switch's share of decisions in stress. Movement: the sum of the changes of the weight, in full switches. Shifts: the one-sided p-value of the blend against 100 shifts of its own path.

| Pair | Condition | Blend Sharpe | Switch Sharpe | Gap | Blend volatility | Switch volatility | Mean weight, blend / switch | Movement, blend / switch | Costs, blend / switch | Shifts p |
|---|---|---:|---:|---|---:|---:|---|---|---|---:|
| SPY or gold | VIX | 0.34 | 0.47 | −0.13 (−0.27 to 0.00) | 12.2% | 13.1% | 20.1% / 20.8% | 203 / 132 | 0.98% / 0.70% | 0.85 |
| SPY or gold | SPY trend | 0.57 | 0.50 | 0.07 (−0.07 to 0.21) | 11.9% | 13.7% | 31.9% / 26.3% | 107 / 87 | 0.57% / 0.52% | 0.28 |
| SPY or gold | Markov | 0.44 | 0.47 | −0.03 (−0.19 to 0.14) | 13.6% | 13.9% | 83.3% / 70.6% | 68 / 61 | 0.35% / 0.32% | 0.62 |
| momentum or credit | VIX | 0.28 | 0.24 | 0.04 (−0.03 to 0.12) | 15.1% | 16.0% | 19.7% / 17.6% | 81 / 87 | 0.63% / 0.70% | 0.92 |
| momentum or credit | SPY trend | 0.46 | 0.51 | −0.04 (−0.15 to 0.05) | 13.3% | 15.5% | 32.2% / 24.3% | 49 / 43 | 0.46% / 0.45% | 0.030 |
| momentum or credit | Markov | 0.43 | 0.37 | 0.05 (−0.15 to 0.27) | 8.5% | 11.2% | 83.0% / 69.9% | 40 / 43 | 0.37% / 0.43% | 0.35 |

The blends did not trade less in general. Four of the six moved their weights more than their switch did, and four paid more in costs. A blend has no hold, whereas each switch on the SPY and gold pair keeps a new state for four weeks, so the blends on that pair moved more each time their signal moved. On the momentum and credit pair, where the switches have a hold of one month and act monthly, two of the three blends moved less than their switch.

Against the static mixes, the blends did about as badly as the switches. Five of the six blends trail the equal mix of their pair, and the mean gap is −0.12, against −0.11 for the switches. Of the 18 gaps between a blend and a static mix, 14 are below zero. Four intervals exclude zero, and all four are below it. They are the VIX blend on the SPY and gold pair against each of the three mixes, and the VIX blend on the momentum and credit pair against the equal mix. The only blend above the equal mix is the SPY trend on the momentum and credit pair, by 0.03 (−0.10 to 0.18). It is also the only blend whose timing beat its shifts with some confidence, with a p-value of 0.030, which is 0.33 after the Holm correction. That is the pair and the condition on which the switch also did best, so the two results are one finding and not two.

The blend on the SPY trend of the SPY and gold pair has the highest Sharpe ratio of the twelve regime portfolios, 0.57. Yet it still trails the equal mix by 0.08 (−0.25 to 0.11) and its matched mix by 0.06 (−0.22 to 0.11). Its timing is inside the range of its shifts (p = 0.28). A blend therefore recovered part of the diversification that a switch gives up, but not enough to beat a mix that holds both sleeves at all times, and its timing added no more than a switch's did.

## Discussion

The six regime portfolios point the same way. A hard switch between two earning sleeves did not beat the plain equal mix of the same sleeves in five of six cases. Most of the loss is from concentration, because a switch holds one sleeve at a time, whereas a mix keeps the low correlation between its sleeves at all times. On the SPY and gold pair, each switch earned about as much as its matched mix, but at 2.7 to 3.5 points more volatility. Trading costs added a smaller loss of 0.1 to 0.5 points a year. Timing was the third part, and it was close to chance in four of six portfolios, below chance in one and above it in one. The blends confirm that concentration is a cost, because each blend had less volatility than its switch. They also show that it is not the only cost: with the same timing signal, the blends trailed the equal mix as often as the switches did.

This agrees with DeMiguel et al. (2009): the gain from an estimated allocation was smaller than its costs, here the cost of concentration and of trading. It also agrees with the earlier gate paper in this repository, in which the hidden Markov gate did worse than random gates. A switch did not rescue that model, because its two turbulent states did not separate the days in which either sleeve earned less.

The one success has a plausible mechanism, which we state as a conjecture and did not test. When SPY is below its 200-day mean, a year-long equity momentum rule may be late: it can still hold the assets of the past year, which are falling. Credit momentum may then hold Treasuries, which tend to rise in such spells. The SPY trend would then give the switch an earlier signal than the momentum rule's own. Two facts keep this from being a finding. First, it is one of twelve trials, and its p-value of 0.020 does not survive a correction for the twelve. Its blend points the same way (p = 0.030), but it reads the same signal, so it is not independent evidence. Second, its gap to the equal mix has an interval from −0.10 to 0.27. It is a candidate for a further test on new data, not a result.

The overlap between the conditions and the sleeves also matters. Two sleeves here already read the same risk as a condition: `volatility-managed-spy` holds less SPY when its variance is high, and both momentum rules leave falling assets. A condition that reads the VIX or the trend of SPY then acts on a risk that the sleeve has partly handled. A switch is likely to add more when its sleeves do not time the same risk themselves.

## Limitations

- **Two pairs.** The study tests two pairs of sleeves. Other pairs, such as an equity carry sleeve and a Treasury sleeve, could gain from a switch.
- **Known sleeves.** Each sleeve had earned in this repository before the study, so the sleeves are not out of sample. That is the same for the regime portfolios and the static mixes, so it does not favour either.
- **Short defensive histories.** Gold has prices from November 2004, and high yield from April 2007. Before then, a defensive sleeve holds bills or Treasuries alone, and so does each static mix that holds it.
- **One hold and one threshold.** The study fixed the holds, thresholds and windows before the run, and did not search them. Another choice could do better, but a search would need its own correction for the trials.
- **Too few shifts for a Bonferroni level.** With 100 shifts, no single p-value can fall below 0.0099, which is above the Bonferroni level for six tests. The Holm-adjusted value is given instead.
- **The matched mix uses the future.** Its weights are the regime portfolio's mean weights over the whole run. It is a control of timing, and not a rule that an allocator could follow.
- **One form of each blend, with no hold.** Each blend is a fixed line through its switch's threshold, and none has a hold or a smoother. A blend that moves its weights only by a minimum step could trade less. The Markov blend reads a wider stress than its switch, because the grammar gives only the calmest state's probability.
- **Blends fixed after the switches' results.** The blends were fixed before any blend ran, but after the switches' results were published. Their form could therefore reflect what the switches showed. The corrections count them as six more trials for this reason.

## Conclusion

Six regime-switching portfolios, each moving between two earning sleeves on a causal signal of stress, did not reliably beat the static mixes of the same sleeves. Six blends of the same sleeves on the same signals did not either. Five of the six trailed the equal mix, and most trailed it because a switch holds one sleeve at a time. In four of six portfolios, the real switches did no better than the same switches moved to random times. The SPY trend on a momentum and credit pair beat its static mixes and its shifts. But it is one of twelve trials, and its evidence does not survive the correction for them. The blends kept more diversification than the switches, but they beat their switches in only three of six cases, and they did not trade less. A regime signal must therefore earn more than the diversification that a hard switch gives up, and none of these three did so with confidence.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baitinger, E., & Hoch, L. (2024). *Simplicity versus complexity: A comparative analysis of HMM and HSMM for regime-based asset allocation*. SSRN working paper 4796238. [doi.org/10.2139/ssrn.4796238](https://doi.org/10.2139/ssrn.4796238).
- Botte, A., & Bao, D. (2021). *A machine learning approach to regime modeling*. Two Sigma, Street View. [twosigma.com](https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling/).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).

## Appendices

### Appendix A: Reproduce

The runs read the local store of the portfolio backtests (`pullcache.CACHE / "portfolios"`), which `scripts/backtest_portfolios.py --pull` fills. The study runs 1,244 simulations, with the blends, in about 45 minutes on one core.

```bash
uv run python scripts/backtest_portfolios.py --pull --only equities-gold-weekly-vix-regime
uv run python scripts/regime_switching_study.py run
uv run python scripts/regime_switching_study.py report
uv run python scripts/paper_figures.py
uv run pytest tests/test_regime_switch.py tests/test_regime_switching_study.py tests/test_paper_figures.py
```

The evaluation time is fixed at 16 December 2026, so a rerun on the same store gives the same results. The random shifts use seed 3126, and the bootstrap uses seed 3126 with 2,000 draws. The results are in [`results.jsonl`](results.jsonl): one row for each run, each comparison, each set of shifts with every shift's Sharpe ratio, and each split by state. The code is in [`scripts/regime_switching_study.py`](../../scripts/regime_switching_study.py), [`scripts/regime_switching_report.py`](../../scripts/regime_switching_report.py) and [`scripts/regime_switching_figures.py`](../../scripts/regime_switching_figures.py). The weighting and its `blend` form are in [`open_familyoffice/switching/regime.py`](../../open_familyoffice/switching/regime.py).

### Appendix B: The registered portfolio

One of the six portfolios is registered as [`equities-gold-weekly-vix-regime`](../../registry/portfolios/equities-gold-weekly-vix-regime.md): the VIX switch on the SPY and gold pair. Its record in `backtests/portfolios/` has the verdict "candidate", with a net Sharpe ratio of 0.48 against bills. This paper shows that the switch trails the equal mix of its two sleeves, by 0.17 (95% interval −0.40 to 0.06). A regime portfolio cannot be paper traded yet, because the hourly tick keeps no switch state (#3272).

### Appendix C: Each comparison

**Table 3.** Each regime portfolio against each static mix and its random shifts. Gap: the regime portfolio's Sharpe ratio less the mix's, with its 95% interval. Shifts: the 5th percentile, the median and the 95th percentile of the shifts' Sharpe ratios, and the one-sided p-value.

| Pair | Condition | Gap to equal | Gap to matched | Gap to inverse volatility | Shifts | p |
|---|---|---|---|---|---|---:|
| SPY or gold | VIX | −0.17 (−0.40 to 0.06) | −0.12 (−0.31 to 0.08) | −0.13 (−0.33 to 0.09) | 0.29, 0.43, 0.61 | 0.32 |
| SPY or gold | SPY trend | −0.15 (−0.39 to 0.12) | −0.11 (−0.33 to 0.12) | −0.10 (−0.35 to 0.19) | 0.30, 0.45, 0.58 | 0.32 |
| SPY or gold | Markov | −0.18 (−0.39 to 0.04) | −0.12 (−0.31 to 0.08) | −0.13 (−0.41 to 0.15) | 0.24, 0.45, 0.59 | 0.43 |
| momentum or credit | VIX | −0.19 (−0.36 to −0.03) | −0.14 (−0.30 to 0.01) | −0.07 (−0.28 to 0.12) | 0.24, 0.33, 0.43 | 0.96 |
| momentum or credit | SPY trend | 0.07 (−0.10 to 0.27) | 0.12 (−0.06 to 0.33) | 0.19 (−0.07 to 0.46) | 0.20, 0.33, 0.44 | 0.020 |
| momentum or credit | Markov | −0.06 (−0.31 to 0.19) | −0.10 (−0.35 to 0.13) | 0.06 (−0.25 to 0.36) | 0.16, 0.32, 0.47 | 0.33 |

The models that wrote this work are recorded here. A Claude model (Opus 5.5) designed the study, wrote the code and the text, and ran the study. The maintainer opened the issues that asked the question (#3126) and the blends (#3274).

## Addenda

### 2026-12-19

**Each sleeve now decides at its own horizon (#3552).** Before, a portfolio asked every sleeve for new targets each time it acted, at the clock of its fastest sleeve. The registered portfolio `equities-gold-weekly-vix-regime` holds a monthly sleeve and a weekly one. On its rerun, the Sharpe ratio over bills goes from 0.48 to 0.50, and the maximum drawdown from 35.6% to 33.6%. Its verdict stays "candidate". The study's tables were not rerun. They give the results of the earlier clock.

### 2026-12-20

**A regime portfolio can now be paper traded (#3272).** The hourly tick keeps the switch's state in the portfolio's ledger. The first paper decision begins in the backtest's state. No result of this paper changes. `equities-gold-weekly-vix-regime` is not live, because its verdict is "candidate".

### 2026-12-23

**The returns are before UK tax on gains and dividends (#3949).** The abstract, the Method (*Terms*) and the captions of Tables 1 and 4 say that the returns are net of UK tax. That is wrong. The runs come from the harness's simulation, which charges fees, spreads and financing. The harness charges UK tax in a later step, when it judges a run, and this study's runs did not use that step. One tax is in the returns. The simulation receives each dividend net of the tax withheld at source, which is 15% on a US dividend for a UK holder.

No number in this paper changes. The regime portfolios, the static mixes, the blends and the random switches come from the same simulation, so every comparison has the same basis on both sides. The paper does not test whether the results hold after UK tax. A switch between two sleeves realises gains that a static mix can defer, so tax could change the gaps.

### 2026-12-28

**The Markov model had a numerical fault, and its four portfolios are run again (#4620).** The model kept its probabilities as plain floats, so a small transition between two states became exactly 0 and could never grow again. With the fault fixed, 1,264 of the 8,982 days from 1990 (14%) are in another state. We ran the Markov switch and the Markov blend on each pair again, with 100 random shifts each, under the old fit and the fixed one. Both runs use the same data and the same code, so only the fit differs between them. The "before" ratios differ a little from Tables 1 and 4, because the data and the code changed since (for example #3552). The VIX and SPY trend portfolios don't read the model, and were not run again.

**Table 5.** The Markov portfolios before and after the fix. Gap: the Sharpe ratio less that of the equal mix, with its 95% interval. p: the one-sided p-value against 100 random shifts.

| Pair | Portfolio | Sharpe, before | Sharpe, after | Gap to equal, before | Gap to equal, after | p, before | p, after |
|---|---|---:|---:|---|---|---:|---:|
| SPY or gold | switch | 0.48 | 0.32 | −0.18 (−0.40 to 0.04) | −0.34 (−0.58 to −0.10) | 0.40 | 0.85 |
| SPY or gold | blend | 0.45 | 0.42 | −0.20 (−0.44 to 0.02) | −0.23 (−0.46 to −0.01) | 0.57 | 0.66 |
| momentum or credit | switch | 0.34 | 0.24 | −0.07 (−0.32 to 0.19) | −0.16 (−0.41 to 0.09) | 0.44 | 0.67 |
| momentum or credit | blend | 0.46 | 0.49 | 0.06 (−0.22 to 0.33) | 0.08 (−0.21 to 0.36) | 0.18 | 0.13 |

**The conclusion does not change, and the case against the Markov switch is stronger.** Both switches still trail the equal mix, by more than before. On the SPY and gold pair, the interval of the gap now excludes zero, against the equal mix and against the matched mix (−0.27, −0.49 to −0.06). No Markov portfolio beats its random shifts. These statements of the paper do change:

- **The states and the sleeves' returns.** The paper says that both sleeves earned less in the two turbulent states than in the other days, by similar amounts. With the fixed model, three of the four returns turn round. In the turbulent states, SPY at its target volatility earned 7.1% a year over bills, against 4.4% in the other days. For the momentum sleeve it is 8.3% against 2.1%, and for the credit sleeve 3.1% against 0.4%. Only gold earned less in the turbulent states, 4.4% against 12.4%. So on each pair the switch now holds the defensive sleeve when the offensive one earns more, and the premise fails on both pairs.
- **Return as well as volatility.** The paper says that each switch on the SPY and gold pair earned within 0.3 points a year of its matched mix. The Markov switch now earns 6.0% a year, against 8.8% for its matched mix.
- **The blends against their switches.** The Markov blend now has a higher Sharpe ratio than its switch on both pairs, by 0.10 (−0.06 to 0.27) and by 0.25 (0.01 to 0.50). The paper found a lower one on the SPY and gold pair, and found that every such interval includes zero.
- **The blend and the equal mix.** The Markov blend on the momentum and credit pair is now above the equal mix. It was so before the fix too, on today's data and code, so the fix is not the cause. The interval includes zero.

The rows of both runs are in [`rerun.jsonl`](rerun.jsonl). The fixed runs come from these commands:

```bash
uv run python scripts/regime_switching_study.py run --only markov --runs runs.json
uv run python scripts/regime_switching_study.py report --only markov --runs runs.json --results after.jsonl
```
