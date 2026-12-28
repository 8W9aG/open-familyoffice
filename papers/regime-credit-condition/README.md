# Does a Credit Spread Improve a Market Regime Model That Already Reads the VIX?

A regime model that reads only the stock market's fear and the yield curve may miss stress that starts in credit. We add a credit spread to such a model and ask whether it then forecasts better, or gates strategies better. The free records of credit default swap indices and of high-yield spreads by rating hold at most one shock, so we use the spread of Moody's Baa yields over Treasuries. It is daily from 1990 to 2026, a time with five credit cycles, of which our tests cover at most four. The model is a hidden Markov model of four market conditions, refitted on past data only. The model with credit names another condition than the model without it on more than half of the days, but we find no gain. Its one-month forecast of SPY's variance is worse, with a loss of 0.51 against 0.42. Forecasts of the returns of SPY and of a high-yield fund do not improve reliably. Across 16 strategies that traded through 2008, 2020 and 2022, credit changes the mean Sharpe ratio of a regime gate by $+0.03$ (90% interval $-0.12$ to $+0.18$) and that of a regime scale by $-0.02$ ($-0.21$ to $+0.17$). About half of 100 placebo spreads, shifted in time, do as well. The test had good power only against a gain of about 0.26 or more, so a small gain is not excluded. With or without credit, the gate and the scale have a mean Sharpe ratio 0.4 to 0.5 below that of the strategies left alone. A plain regression on the VIX forecasts the variance better than any of the regime models, and credit adds nothing measurable to it either.

**Status:** Published 2026-12-28. Changes since are in the addenda at the end.

## Introduction

Investors often describe markets as a sequence of regimes, such as calm, stress and recovery, and hold less risk in the bad ones. A model of regimes needs inputs that show the regime early. The VIX, the implied volatility of the S&P 500, is the usual first choice, and the slope of the yield curve is another. Credit is a natural third. A corporate bond pays its holder for the risk of default, so its spread over Treasuries should widen when lenders start to worry, and lenders may worry before shareholders do.

There is evidence for that view in the economy at large. Gilchrist and Zakrajšek (2012) build a spread from the prices of individual corporate bonds and find that it predicts economic activity. They also find that shocks to the part of the spread that expected defaults do not explain lead to a fall in the stock market. It does not follow that a credit spread helps a regime model that already has the VIX. The two rise together in a crisis, and the question for an investor is what the spread adds.

This repository has a regime model with two inputs, the VIX and the slope of the Treasury curve. Two earlier studies found that it does not help as a gate. [One](../../docs/analyses/regimes-for-strategies.md) found that no regime variant beats a volatility target in any of 49 strategies. [The other](../regime-gates-random/README.md) found that the gate does worse than random gates that hold as much. Both leave open whether the model failed because it lacked a sight of credit. That is the question here.

The contributions are these:

- A test of a credit input on 36 years of daily data, where the records of credit default swap indices have two years and at most one shock.
- A placebo for the input. A third factor of any kind changes a regime model, so the real spread is compared with 100 copies of itself shifted in time.
- A comparison with a plain regression on the same inputs, which shows whether credit adds to the VIX when no regime model stands between them.
- An account of how fragile the model's labels are. An underflow in the arithmetic of the fit changes 14% of them, and moves the gate's result by more than credit does.

The paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on how to evaluate strategies.

## Related work

Botte and Bao (2021, [review](../../docs/literature/regime-modeling-gmm.md)) fit four market conditions to 17 factors with a Gaussian mixture. They state that their model "is not predictive", and propose it mainly for stress tests. Our model also has four conditions. It differs in that it has memory, reads two or three public series, and is fitted only on data from before each day. We ask it to do what they did not claim for theirs.

Gilchrist and Zakrajšek (2012) bear on the choice of spread. In the open draft of April 2011, which is the version that we read, the predictive ability of their own spread "significantly exceeds that of the widely-used default-risk indicators such as the standard Baa–Aaa corporate bond credit spread". They call the forecasting ability of the Baa–Aaa spread "modest". Ours is the Baa yield over Treasuries, not over Aaa. It is a spread of the standard kind, not theirs. A better spread could therefore do more than ours, and we return to this in the Limitations.

Fang and Ślepaczuk (2026, [review](../../docs/literature/fang-slepaczuk-regime-volatility.md)) add a filtered regime probability to a volatility model of Chinese stocks. The forecast of the next day's volatility improves by about 5% in QLIKE, the loss that we use too, whereas a rule that trades on the regime alone loses money. The stock index itself also lost 1.11% a year in their test. Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) give a reason for such a gap: volatility predicts volatility, but it barely predicts returns. They use the first fact to scale positions, and report higher Sharpe ratios. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that such scaling helps about as often as it hurts, over 103 strategies. Han and Qu (2026, [review](../../docs/literature/finregimebench.md)) show that conclusions about regimes change with the protocol of the evaluation. For that reason we fixed the models, the tests and the decision [before any return was read](https://github.com/8W9aG/open-familyoffice/issues/4608). We made two changes later. The fit with logarithms, described below, was posted before any return was read. A correction of the forecasts was made after the results had been seen, and we report both versions.

Two papers suggest that a credit spread will not forecast stock returns. Bollerslev et al. (2009, [review](../../docs/literature/expected-stock-returns-variance-risk-premia.md)) use the spread of Baa over Aaa yields as a control for the S&P 500's returns, and it is insignificant at every horizon. Welch and Goyal (2008, [review](../../docs/literature/welch-goyal-equity-premium.md)) test the popular predictors, that spread among them. None would have helped an investor to beat the historical mean out of sample. On the model itself, Baitinger and Hoch (2024, [review](../../docs/literature/hmm-vs-hsmm-regimes.md)) show that the fit of a hidden Markov model depends on its starting values. Our results on fragile labels agree with theirs.

## Method

**Data.** The inputs of the models are daily series from FRED: the VIX (`VIXCLS`), the 10-year less the 2-year Treasury yield (`T10Y2Y`), and Moody's seasoned Baa corporate bond yield less the 10-year Treasury yield (`BAA10Y`), which we call the *credit spread*. A day's values count only from the time when they were public. FRED's own record of those times starts on 23 November 2010 for the VIX, and on 28 January 2014 for the other two. Before then, we estimate them from each series' usual delay. The first day is 2 January 1990, when the VIX starts. Returns are the total returns of SPY, an S&P 500 fund, and of VWEHX, Vanguard's high-yield bond fund. *Excess* returns are over three-month Treasury bills. We leave out the CDX indices, for which free records start in September 2024, and the ICE spreads by rating, whose free history starts in December 2023. A regime built on either has seen at most one shock, in April 2025.

**Credit cycles.** We take the five cycles of [an earlier paper](../vwehx-lending-standards/README.md) on high-yield bonds: 1990 to 1992, 1998 to 2002, July 2007 to December 2009, 2020, and 2022 to 2023. The inputs cover all five, but the tests do not. The forecasts start in 1996. Only one strategy traded in the first cycle, 10 traded in the second, and all 16 in each of the last three. And neither V's nor P's gate opened before 1997, so the first cycle says nothing about the gates.

**The model.** Let $x_t$ be the inputs on day $t$. A hidden Markov model says that the market is in one of four conditions $s_t$, that $s_t$ depends on $s_{t-1}$ alone, and that each input is normal given $s_t$, with a mean and a variance of its own. The model is first fitted on 252 days and again after every 63 days, each time on all earlier days. The conditions are numbered by their variance, so that condition 0 is the calmest. We use the *filtered* probabilities

$$
\pi_{k,t} = \Pr(s_t = k \mid x_1, \dots, x_t),
$$

which read no later day. These settings are those of the repository's model, and we did not change them. Only the inputs differ:

- **V**, the control, reads the VIX and the term spread, as the repository's model does.
- **P**, the main test, reads V's inputs and the credit spread.
- **S1** reads V's inputs and the return of VWEHX over 63 days less that of a five-year Treasury bond, whose return we compute from its yield.
- **S2** reads the credit spread and the term spread, without the VIX.

S1 and S2 are sensitivity runs. No claim rests on them.

**The arithmetic of the fit.** The repository's code fits the model with probabilities. A transition between conditions that becomes smaller than the smallest number of the computer is stored as zero, and the fitting algorithm can never raise it again. With the credit spread, the code then divides by zero and gives no fit. We therefore fit all models with logarithms, which cannot underflow. Everything else is the same. **V0** is V as the repository's code fits it, and we report it beside V. The issue of that code is [#4620](https://github.com/8W9aG/open-familyoffice/issues/4620).

**Placebos.** A placebo is P with the credit spread moved in time by $k$ days, and wrapped round at the end. A placebo keeps the spread's own ups and downs, but not their dates. We draw 100 values of $k$, each at least 252 days from the real series in both directions. If $g$ is a figure for which more is better, and $g_j$ is that of placebo $j$, the placebo p-value is

$$
p = \frac{1 + \#\{j : g_j \ge g\}}{101}.
$$

**Forecasts.** From February 1993 we cut SPY's days into blocks of 21 days that do not overlap. At the start of each block, a model forecasts three outcomes: SPY's realised variance, SPY's excess return and VWEHX's excess return. With $y_b$ the outcome of block $b$, the forecast is $\sum_k \pi_{k,b}\, m_{k,b}$. Here $m_{k,b}$ is the mean outcome of the earlier blocks, each weighted by its probability of condition $k$, with one more block at the overall mean. All the probabilities in one forecast come from one model, the one in force at the start of block $b$. This matters because each refit numbers the conditions again, so condition 1 of one fit need not be condition 1 of the next. Our first version took each earlier block's probabilities from the model of its own time, and so mixed conditions that were not the same. A reviewer of the draft found this. The first 36 blocks only train the forecasts, which leaves 370 blocks from 1996 on. The loss for the variance is

$$
\mathrm{QLIKE}(y, f) = \frac{y}{f} - \ln\frac{y}{f} - 1,
$$

which ranks forecasts correctly although the realised variance is a noisy measure of the true one (Patton, 2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)). The loss for a return is the squared error. We compare two forecasts with the test of Diebold and Mariano (1995, [review](../../docs/literature/diebold-mariano-predictive-accuracy.md)), one-sided, with three lags in the variance.

**Regressions.** The same outcomes are also forecast by least squares on the inputs themselves, with and without the credit spread, on the same earlier blocks. For the variance, the regression is of its logarithm on the logarithm of the VIX. This shows what the inputs hold when no regime model stands between them and the forecast.

**Strategies.** The sample is every strategy of the repository's regime study whose returns start before 2008, so that each has traded through 2007 to 2009, 2020 and 2022. Of the 49 strategies there, 16 qualify. They trade stock and bond funds, spin-offs, gold and futures. Each runs in three ways, as in that study. *A* is the strategy as it is. *B*, the *gate*, holds it only when the most likely condition is 0 or 1. *C*, the *scale*, multiplies each position by $\pi_{0,t}$. All runs use the repository's simulation of fills, and pay fees, spreads and financing. They do not pay tax on gains.

**The test across strategies.** The *Sharpe ratio* is the mean monthly excess return over its standard deviation, times $\sqrt{12}$. The main number is the *gap*: the mean over the 16 strategies of the Sharpe ratio under P less that under V. Its error comes from a bootstrap of circular blocks (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) of 12 months, with 5,000 draws. Each draw takes the same months for all strategies, because their returns move together.

**The decision.** We said before the run that credit *helps* the model if, for B or for C, the bootstrap gives $p < 0.025$ and the placebos give $p < 0.05$. It would become an input of the repository's model only if that variant also had a higher mean Sharpe ratio than A.

## Does credit change what the model sees?

The question is whether the credit spread matters to the model at all. It does. The most likely condition under P is that under V on only 47% of days (Table 1). P's conditions also last longer: it changes condition 58 times in 36 years, and V 143 times. The gate, which joins the two calmest conditions, agrees on 79% of days.

**Table 1.** The models on 9,363 weekdays from February 1991 to December 2026. The gate is open when the most likely condition is 0 or 1. "Same" is the share of days on which the model agrees with V.

| Model | Gate open | Changes of condition | Changes of the gate | Same condition | Same gate |
| --- | --- | --- | --- | --- | --- |
| V: VIX, term spread | 27% | 143 | 68 | 100% | 100% |
| P: V and credit | 23% | 58 | 33 | 47% | 79% |
| S1: V and high-yield return | 29% | 124 | 62 | 76% | 89% |
| S2: credit, term spread | 22% | 39 | 19 | 53% | 82% |
| V0: V, with underflow | 28% | 141 | 76 | 86% | 88% |

![When the gate is open, by quarter, for the model without credit and the model with it](media/gates.svg)

**Figure 1.** (Animated.) The share of each quarter's days on which the gate is open, without credit (V) and with it (P). The motion adds three years at a time. The grey bands are the five credit cycles.

In the credit cycles, P is the more careful model. From July 2007 to December 2009, its gate is open on 4% of days, and V's on 15%. In 2020 the figures are 25% and 67%, and in 2022 and 2023 they are 27% and 47%. That is what one would hope for from a credit input. It is not yet evidence of skill, because P's gate is also open less often in all.

Figure 1 also shows a fault that credit does not remove. The conditions are ordered by their variance, not by whether markets are calm in the usual sense. V's gate never opens in 1993 to 1996 or from 2008 to 2015, although the VIX averaged less than 17 in each year from 1993 to 1996 and from 2013 to 2015. P's gate is almost as closed, apart from 2014. A gate that is shut for so long gives up most of what a strategy earns, whatever its third input is.

## Does credit improve the forecasts?

If the regimes with credit are better regimes, they should say more about the month ahead. Table 2 gives the losses. For SPY's variance, credit raises the regime model's loss from 0.425 to 0.512, or by 20%. The one-sided p-value for a gain is 0.98. A two-sided test, which we did not plan, would give 0.04 for the harm. So credit does not help here, and it may hurt.

The placebos put this in context. All 100 have a higher loss than V. So a third input of this shape makes the forecast worse, even one with the wrong dates. The real spread does less harm than most, because only 10 of the placebos have a lower loss than P (placebo p = 0.11). A likely reason is that four conditions can describe only so much. When some of them must follow credit, fewer are left to follow the VIX. We did not test that reason.

For returns there is no reliable gain. The loss for SPY's return falls by 0.3% with credit (p = 0.38), and that for the high-yield fund rises by 1.9%. No model, with credit or without it, has a lower loss for SPY's return than the plain mean of the past. This agrees with Welch and Goyal (2008).

**Table 2.** The mean loss of each forecast over 370 blocks of 21 days, from 1996 to 2026. Lower is better. The losses for returns are in squared percentage points. The first p-value is for P against V, one-sided. The last is for the regression with credit against the one without.

| Forecast | SPY variance, QLIKE | SPY return | VWEHX return |
| --- | --- | --- | --- |
| Mean of the past | 0.647 | 20.47 | 4.01 |
| V: VIX, term spread | 0.425 | 20.99 | 4.00 |
| P: V and credit | 0.512 | 20.92 | 4.07 |
| S1: V and high-yield return | 0.446 | 20.65 | 3.98 |
| S2: credit, term spread | 0.614 | 20.76 | 4.02 |
| V0: V, with underflow | 0.446 | 20.82 | 3.99 |
| Regression without credit | 0.285 | 21.22 | 4.19 |
| Regression with credit | 0.284 | 21.54 | 4.24 |
| *p*, P against V | 0.98 | 0.38 | 0.85 |
| *p*, P among the placebos | 0.11 | 0.85 | 0.96 |
| *p*, credit in the regression | 0.41 | 0.69 | 0.74 |
| Placebos with a lower loss than V | 0 of 100 | 93 of 100 | 16 of 100 |
| Placebos with a lower loss than P | 10 of 100 | 85 of 100 | 96 of 100 |
| V, labels of each block's own time | 0.570 | 20.84 | 4.02 |
| P, labels of each block's own time | 0.541 | 20.96 | 4.01 |

![The loss of each forecast of SPY's variance](media/losses.svg)

**Figure 2.** The mean loss of each forecast of SPY's variance. The line on P's row spans its 100 placebos, from 0.449 to 0.713.

The last two rows of Table 2 are our first version, which mixed the labels of different fits. There credit appears to lower the loss for the variance by 5%. That small gain was a product of the fault, and it does not survive the correction.

The regressions ask what the inputs hold without a regime model. A regression on the VIX and the term spread has a loss of 0.285 for the variance, below that of every regime model (Figure 2). Measured from the past mean, V gains 0.222 and the regression 0.362. So V keeps about three fifths of what the regression finds in the same inputs, and P keeps less than two fifths. When the spread is added to the regression, the loss moves by 0.001 (p = 0.41). So we find no sign that the spread adds to the VIX for this forecast. For returns the regressions are worse than the regime models and worse than the past mean, so they are not better forecasts in general.

## Does credit improve the gates?

The use that matters to an investor is the choice of when to hold a strategy. Table 3 gives the test across the 16 strategies. With credit, the gate's mean Sharpe ratio rises by 0.03 and the scale's falls by 0.02. Neither differs reliably from zero. Credit raises the gate's Sharpe ratio in 8 of the 16 strategies, and the scale's in 6.

**Table 3.** The gap of the mean Sharpe ratio over 16 strategies, from April 1991 to December 2026, net of costs. The bootstrap p-value is one-sided, for a gap above zero. The first two rows are the main tests.

| Gap | Mean gap | 90% interval | Bootstrap *p* | Placebo *p* |
| --- | --- | --- | --- | --- |
| P − V, the gate B | +0.033 | −0.117 to +0.184 | 0.34 | 0.55 |
| P − V, the scale C | −0.021 | −0.215 to +0.168 | 0.54 | 0.47 |
| P − V, B, without July 2007 to 2009 | +0.053 | −0.107 to +0.213 | 0.29 | — |
| P − V, C, without July 2007 to 2009 | −0.010 | −0.225 to +0.183 | 0.51 | — |
| P − V0, B | −0.175 | −0.417 to +0.062 | 0.88 | — |
| P − V0, C | −0.042 | −0.234 to +0.145 | 0.62 | — |
| P − A, B | −0.414 | −0.627 to −0.214 | 1.00 | — |
| P − A, C | −0.497 | −0.743 to −0.262 | 1.00 | — |
| V − A, B | −0.448 | −0.631 to −0.271 | 1.00 | — |
| V − A, C | −0.476 | −0.712 to −0.254 | 1.00 | — |

![The gap with the real credit spread, among the gaps of 100 placebos](media/gaps.svg)

**Figure 3.** The change of the mean Sharpe ratio when credit joins the model. The bars count the 100 placebos. The dot is the real spread, and the line is its 90% interval.

The rows for V0 compare P with the model that the repository uses today. There the point estimate for credit is negative in both uses.

The placebos make the same point without the bootstrap's errors (Figure 3). A spread moved to the wrong years changes the gate's mean Sharpe ratio by $-0.18$ to $+0.33$, and 55 of the 100 placebos do better than the real one. A gain of 0.2 or more comes from 10 of the placebos for the gate, and from 5 for the scale. An analyst who tried one third input and saw such a gain would have weak evidence at best.

As a check on the average of 16 ratios, we also formed one equal mix of the strategies under each model. We added this test after the plan. The mix's Sharpe ratio under P is 0.01 above that under V for the gate and 0.12 below it for the scale, with two-sided p-values of 0.95 and 0.52 from the studentised test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)).

By credit cycle, the gate's mean return moves by less than a percentage point a year in 1998 to 2002, in 2007 to 2009 and in 2020. In 1990 to 1992 neither gate was open, so the gap is zero. In 2022 and 2023 the gate gains 2.3 points a year. The scale gains 7.4 points in 2020 and loses 1.1 in 1998 to 2002. These are single episodes, and we did not test them. They do show that the more careful gate of P in 2007 to 2009 earned nothing: its return was 0.5 points a year lower than V's.

The size of the test matters for a null result. With these errors, a true gap would have to be about 0.26 for the gate, or 0.33 for the scale, to be found with a probability of 80%. That is for the bootstrap alone. The placebo test also needs a gap above about 0.29 for the gate and 0.21 for the scale, so the rule that joins the two is stricter. The intervals of Table 3 exclude a large gain from credit. They do not exclude a small one.

The last rows of Table 3 decide the practical question. As they are, the strategies have a mean Sharpe ratio of 0.55. Under the gate it is 0.11 without credit and 0.14 with it, and under the scale 0.08 and 0.06. Even at the top of its interval, the gain from credit is less than half of what the gate costs. The gates do cut the largest loss: its mean is 38% for the strategies as they are, 29% under the gate with either model, and 23% (V) and 16% (P) under the scale. But they also hold far less. The mean exposure is 0.30 (V) and 0.26 (P) of the strategy's own under the gate, and 0.22 and 0.12 under the scale. Credit does not enter the repository's model.

## How much do the labels depend on small choices?

Two results that we did not look for put the others in proportion.

The first is the effect of the arithmetic. V and V0 are the same model on the same data, and differ only in whether tiny probabilities become zero, by underflow. Their conditions differ on 14% of days. The mean Sharpe ratio of the gate is 0.32 under V0 and 0.11 under V, a difference of 0.21. That is six times the effect of the credit spread. The exact fit gives the lower number, so the better result of the code in use may owe something to an error. For the scale, the difference is 0.02. We read this as a sign that the fit has several solutions that are nearly as good as each other, and that small changes decide which one it finds. That would agree with Baitinger and Hoch (2024), but we did not test it further.

The second is the sensitivity run S2, which reads credit in place of the VIX. Its gate and scale have mean Sharpe ratios of 0.30 and 0.29. These are higher than V's by 0.19 and 0.21, with bootstrap p-values of 0.04 and 0.03. The scale of S1 gains 0.11 (p = 0.013). These p-values belong to four runs that were set as sensitivity runs, and none is below 0.0125, the level that a Bonferroni correction for four tests asks for. On the equal mix, the p-values of S2 are 0.17 and 0.24, and that of S1's scale is 0.76. S2 also has the worst forecast of variance of all the models, close to that of the past mean. And both of its Sharpe ratios are still about half of A's. The placebos were built for P, so S2 has no matched placebo. Among those of P, 12 reach S2's gain for the gate and 5 for the scale. We therefore do not read S2 as good evidence for credit. A new test, planned for it alone, could settle that.

## Discussion

The simplest account of these results is that the credit spread and the VIX tell much the same story about the next month, so the spread has little to add. The regression supports this for the variance, because it has no regimes in it. In the regime model, a third input also has a cost. The model must describe three series with the same four conditions, and every placebo made its variance forecast worse.

The regime model itself is a second concern, though a separate one. For the variance, a regression on the same inputs does better. That does not make the regression a good gate, because it forecasts returns worse than the regime models do. A fairer rival for the gate is a volatility target, which holds less when the strategy itself is volatile. [The earlier study](../../docs/analyses/regimes-for-strategies.md) made that comparison, and no regime variant beat the target in any of its 49 strategies.

This fits the earlier work. Botte and Bao (2021) do not claim that their conditions predict. Bollerslev et al. (2009) and Welch and Goyal (2008) find little in default spreads for stock returns, and we find little too. Fang and Ślepaczuk (2026) do find a small gain in a volatility forecast from a regime. They add the regime to a full volatility model, whereas our regime must make the forecast alone. Gilchrist and Zakrajšek (2012) find that standard spreads are weak predictors of the economy beside their own. Their results concern output and employment over quarters. Ours concern markets over a month, so the two do not conflict.

Another explanation is that the cycles are too few. A credit input could be of great value in the one crisis in a generation that starts in credit. The crisis of 2007 to 2009 was such a crisis, and P closed its gate for almost all of it. But V had closed it for most of that time too, and the gap is no worse when those months are left out. The sample gives no support to the idea that credit pays off in a crisis, although one crisis cannot refute it.

For the evaluation of strategies, the placebos are the most useful part. A model with hidden states responds to any new input with new labels, and each new set of labels gives a different backtest. The placebo gaps span about half a unit of Sharpe ratio from end to end. That is the range of results from an input that has no information about the right dates. A gain from a new input to such a model should be judged against that range, and not against zero. The fault in our first forecasts adds a second lesson. A label from one fit means nothing in the next, so a study of outcomes by condition must take all its labels from one fit.

## Limitations

- **One credit spread.** Baa bonds are investment grade. The spread is not that of high-yield bonds, and its yields come from bonds that seldom trade, so it moves late. S1 uses high-yield returns. Its gate gives a similar answer, and its scale a better one, by 0.11. But the spread of Gilchrist and Zakrajšek was not tested.
- **One model.** The number of conditions, the refits, and the gate's threshold are those of the repository. We did not search for settings that suit credit, because each would be a further trial.
- **The control is nested in the test.** V's inputs are a part of P's. For nested linear forecasts under squared error, the usual test is conservative, so it can miss a small gain (Clark & West, 2007, [review](../../docs/literature/clark-west-nested-models.md)). Our models are not linear, and QLIKE is not squared error, so the size of this effect here is not known. The placebos do not have this problem.
- **The sample of strategies is not neutral.** The 16 strategies had passed the repository's tests before the regime study chose them. Strategies that need no gate may be over-represented. Nor are they 16 separate cases. Three are versions of one equity-premium strategy, and there are two each of the spin-off, risk-parity and lending-standards strategies. The bootstrap allows for returns that move together, but the count of 8 in 16 does not. Only 4 of the 16 start before December 2000.
- **Low power.** The test is likely to find a gap of 0.26 for the gate, or 0.33 for the scale, but not a smaller one.
- **Estimated times of publication.** Before FRED's own record starts, the times when the inputs became public are estimates.
- **No tax on gains.** A gate that trades more often would pay more. This would add to the cost of the gates against A.
- **The credit indices themselves remain untested.** The CDX indices and ICE's spreads by rating need more years, and at least one more credit cycle, before a test like this one could use them.

## Conclusion

A credit spread changes the labels of a market regime model, but we find no reliable gain from it in forecasts or in gates. The inputs cover 36 years and five credit cycles, and the tests cover four of those at most. The variance forecast is worse with credit than without it. The change in the gates is no larger than that from a spread with the wrong dates. For the next month's variance, we find no sign that the spread adds to the VIX, even in a plain regression. The repository's regime model keeps its two inputs, and the gates that it drives remain worse than no gate.

## References

- Baitinger, E., & Hoch, L. (2024). *Simplicity versus complexity: A comparative analysis of HMM and HSMM for regime-based asset allocation*. SSRN working paper 4796238. [doi.org/10.2139/ssrn.4796238](https://doi.org/10.2139/ssrn.4796238).
- Bollerslev, T., Tauchen, G., & Zhou, H. (2009). *Expected stock returns and variance risk premia*. Review of Financial Studies, 22(11), 4463–4492. [doi.org/10.1093/rfs/hhp008](https://doi.org/10.1093/rfs/hhp008).
- Botte, A., & Bao, D. (2021). *A machine learning approach to regime modeling*. Two Sigma, Street View. [twosigma.com](https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling/).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Clark, T. E., & West, K. D. (2007). *Approximately normal tests for equal predictive accuracy in nested models*. Journal of Econometrics, 138(1), 291–311. [doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Fang, X., & Ślepaczuk, R. (2026). *Volatility forecasting and return prediction under market regimes: Evidence from high-frequency Chinese equity data*. [arXiv:2606.09478](https://arxiv.org/abs/2606.09478).
- Gilchrist, S., & Zakrajšek, E. (2012). *Credit spreads and business cycle fluctuations*. American Economic Review, 102(4), 1692–1720. [doi.org/10.1257/aer.102.4.1692](https://doi.org/10.1257/aer.102.4.1692). We read the [open draft of April 2011](https://www.mnb.hu/letoltes/gilchrist-20110420.pdf).
- Han, W., & Qu, L. (2026). *FinRegimeBench: Evaluation protocols change conclusions in self-supervised market regime identification*. [arXiv:2611.39172](https://arxiv.org/abs/2611.39172).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. The Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).

## Appendices

### Reproduce

The study reads the backtests' shared cache as it is, and pulls nothing. The cache is private, because the terms of several providers do not allow us to publish their data. With the cache in place:

```bash
export OMP_NUM_THREADS=1
uv run --with numba python scripts/regime_credit_study.py models
uv run --with numba python scripts/regime_credit_study.py histories
uv run python scripts/regime_credit_study.py gates
uv run python scripts/regime_credit_study.py report
uv run python scripts/paper_figures.py
```

The first step fits 105 models in about 6 minutes on 10 cores. The second reads each block's past from the model in force, in about 5 minutes. The third runs the strategies in about 28 minutes, and the fourth writes [`results.jsonl`](results.jsonl). The seed is 4608. The model is in [`regime_credit_model.py`](../../scripts/regime_credit_model.py), and the measures are in [`regime_credit_measures.py`](../../scripts/regime_credit_measures.py).

### Checks

A copy of our code that keeps probabilities instead of logarithms gives the probabilities of the repository's model on V's inputs to within $6 \times 10^{-12}$ on each day. So the logarithms are the only cause of the difference between V and V0. The gate and the scale of V0, run through the wrapper that applies every model, give the returns of the repository's own runs of B and C to within $5 \times 10^{-6}$ a day in each of the 16 strategies.

### Each strategy

**Table 4.** The Sharpe ratio of each strategy on monthly returns: as it is, and under the gate B and the scale C without credit (V) and with it (P).

| Strategy | From | A | B, V | B, P | C, V | C, P |
| --- | --- | --- | --- | --- | --- | --- |
| `equity-premium-combination` | 2003 | 0.64 | 0.08 | 0.03 | −0.06 | −0.01 |
| `equity-premium-timing` | 2003 | 0.65 | 0.12 | 0.07 | −0.05 | 0.12 |
| `equity-premium-timing-sized` | 2003 | 0.57 | 0.06 | −0.02 | −0.10 | 0.05 |
| `es-vol-target` | 2000 | 0.48 | −0.00 | 0.15 | 0.06 | 0.11 |
| `etf-momentum` | 1994 | 0.41 | 0.11 | 0.07 | 0.27 | 0.02 |
| `futures-risk-parity-commodities` | 2001 | 0.68 | 0.13 | 0.22 | 0.08 | 0.03 |
| `futures-risk-parity-commodities-vol-target` | 2001 | 0.72 | 0.23 | 0.24 | 0.15 | 0.01 |
| `gold-dollar-trend-dxy` | 2005 | 0.52 | 0.59 | 0.57 | 0.42 | 0.32 |
| `gold-real-yield` | 2004 | 0.46 | 0.36 | 0.41 | 0.13 | 0.12 |
| `hyg-lending-standards` | 2007 | 0.58 | −0.10 | −0.21 | −0.18 | −0.31 |
| `macro-cues` | 1995 | 0.42 | 0.12 | 0.15 | 0.25 | 0.21 |
| `spin-offs` | 2001 | 0.45 | −0.16 | 0.07 | −0.14 | 0.04 |
| `spin-offs-capped-2y` | 2001 | 0.42 | −0.04 | 0.30 | 0.04 | 0.12 |
| `us-intl-dual-momentum-daily` | 2001 | 0.56 | 0.25 | 0.20 | 0.23 | 0.19 |
| `volatility-managed-spy` | 1993 | 0.61 | 0.19 | 0.18 | 0.36 | 0.10 |
| `vwehx-lending-standards` | 1991 | 0.70 | −0.24 | −0.20 | −0.22 | −0.22 |

Among the five models and two uses, at least one variant has a higher Sharpe ratio than A in two strategies, `gold-dollar-trend-dxy` and `spin-offs-capped-2y`. We tried 160 such runs, so we read nothing into two.

### How the work was done

An AI agent (Claude Opus 5.6) proposed the design, wrote the code, ran the study and wrote the text. A second agent, which did not write the paper, checked its numbers and its citations. It found the fault in the first forecasts. The maintainer set the question in issue #4608.

## Addenda

### 2026-12-28

**The repository's model is now V (#4620).** The paper reports V0, the model as the repository's code fitted it, with underflow. That code now fits with logarithms, and gives V's condition on each of the 8,982 days. So V0 is no longer in use, and only a commit before the fix, such as `7ca60916f`, can make its rows again. No number in this paper changes, and its comparison of P with V is the one that applies to the repository's model.
