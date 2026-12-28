# Can a Transparent Election Model Beat Kalshi's Prices?

Nate Silver's election forecasts are the best-known alternative to a prediction market. We ask whether a small investor could rebuild enough of the method to trade against election prices, and how long a proof would take. We describe the method from its author's own pages and find that free, dated sources exist for its polls and its simplest fundamentals. We then build a transparent model from those parts, fit it to 11 election cycles from 2002 to 2022, and compare it with Kalshi's quotes for 53 Senate and governor races of November 2026. We fixed the test before we computed any score. A day before the election the mean squared error of the chances, the Brier score, is 0.061 for the model and 0.055 for the market. The gap of 0.006 has a 95% interval from −0.012 to 0.029, so the test shows no edge. One cycle could not have shown one, because all the races of a cycle share one error. Were the model exactly right, a test would need about 9 cycles, or 18 years, to show it with a probability of 0.80. Were the truth a quarter of the way from the price to the model, it would need more than 100. The results suggest that such a model is feasible and cheap to run, but that it is not a basis for a strategy.

**Status:** Preprint. Work left: #4622 (the checks of this paper).

## Introduction

Election markets state a chance for each candidate, and so do election models. Both have grown. In 2026 Kalshi listed markets for 71 Senate and governor races and for most House districts. A trader who can forecast better than the price now has some hundreds of contracts on which to use the skill.

Silver's models are the natural candidate for such a forecast. They have a public record since 2008, and their author explains how they work in detail. Two obstacles remain. The current race forecasts are sold to subscribers, so an outside test must rebuild the method or rely on its archive. More importantly, elections are rare. Grimmer et al. (2024) argue that presidential forecasts cannot be told apart in less than decades. Races for Congress are more numerous, and it is an open question how much that helps when the same national error moves all of them.

This paper makes these contributions:

- A description of the method in its author's own terms, with the dated source, if any, that each part needs.
- A transparent model of Senate and governor races, whose parameters come only from cycles before 2026, and a check of it against FiveThirtyEight's archived forecasts.
- A test against Kalshi's quotes at three times before the 2026 election, with its design published before any score was computed.
- The number of election cycles that an edge of a given size needs, with an error that all races of a cycle share.

The paper bears on questions 1 and 13 in [`docs/research-questions.md`](../../docs/research-questions.md): how to evaluate a strategy, and what the project has found in prediction markets. It answers issue #4622.

## Related work

Grimmer et al. (2024) ask how many presidential elections would separate a perfect forecaster from a weaker one. By the Brier score over states, their simulation needs 14 elections against FiveThirtyEight's 2016 forecast and 22 against the prices of PredictIt, which is 56 to 88 years. We reach a similar count of cycles for Senate and governor races, although our unit is a two-year cycle and our rival is a market. The agreement is not a replication, because the two studies define success in different ways.

Sethi (2025) compares models and markets for one state of the 2024 election, Wisconsin. He argues that a mean daily Brier score can reward a move that "was eventually and predictably reversed", and he prefers the profit of a trader who holds the model's beliefs. We score each race at three fixed times rather than daily, which avoids that problem, and we also report what a trader would have earned.

Work on market prices gives the other side. Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) finds that political prices on Kalshi and Polymarket sit too close to 50%. If that held, a trader could profit without a model, by moving each price away from the middle. Kampakis et al. (2026, [review](../../docs/literature/polymarket-efficiency.md)) find that a machine-learned model adds nothing to Polymarket's price, and that each taker rule they test loses after costs. Our result for a model with outside information agrees with theirs, on a much smaller sample.

## The method of Nate Silver's models

This section follows two of Silver's posts: his account of the 2026 model for Congress and governors, called FLIPR (Silver, 2026), and his update of the presidential model (Silver, 2024). The second describes the model as the one that he ran at FiveThirtyEight in 2020, with a few changes.

**Polls.** Polls are weighted by "recency, sample size, and their Silver Bulletin pollster rating". They are then adjusted for *house effects*, the lasting lean of a polling firm towards one party. Polls of registered voters are moved towards what a poll of likely voters would say, and old polls are moved with the national trend. Where a race has few polls, a system of similarity scores borrows from polls of similar states and districts.

**Fundamentals.** The simple version adds the generic ballot, which is the national poll of the vote for the House, to a state's *partisan lean*, which is how much more it votes for one party than the country does. The fuller version adds incumbency, fund-raising, experience and scandals, among others. Silver (2026) writes that the simple version "can increasingly be equally if not more predictive". The presidential model instead relies on polls almost alone by election day.

**Expert ratings.** The default version also blends in the ratings of three outside groups. They have about one-sixth of the weight in a race for Congress that has polls. The post calls them "probably the least important" layer.

**Correlated error.** The model draws a national error that moves every race, an error for each state, an error for each race, and errors shared by similar places. It then runs 40,000 simulated elections. For a trader this is the most important part, because it says how far one bet's result repeats another's.

Table 1 sets each part beside what we found for a *point-in-time* test, which is one that reads only what was public at the time of each decision. A price test needs that, or it suffers from *look-ahead bias*, the use of later information.

**Table 1.** The parts of the method and the free sources that we checked.

| Part | Source | Dated to the time it was public? | In our model? |
| --- | --- | --- | --- |
| Polls of 2026 | New York Times poll files | Yes, the time of entry | Yes |
| Polls from 1998 to 2022 | FiveThirtyEight's `raw_polls.csv` | Field dates only | Yes, to fit |
| Generic ballot | The same two files | As above | Yes |
| Partisan lean | Certified presidential results | Yes, known since the last election | Yes |
| Pollster ratings | FiveThirtyEight's files, to 2023 | By year | No |
| Fund-raising, experience, scandals | Not checked | Not checked | No |
| Expert ratings | Not checked | Not checked | No |
| Silver's own chances up to 2022 | FiveThirtyEight's archive | Yes, by day | As a check |
| Silver's own chances in 2026 | Subscribers only | Not used | No |
| Prices of 2026 | Kalshi's hourly bid and ask | Yes | The rival |

Polymarket also listed the 2026 races: we counted events for 431 House districts and 35 governors. Its free history gives a price without a bid or an ask, so it can mark a position but cannot say what a trade would have cost. Both venues list elections abroad too. Each country needs its own polls and its own history, and we did not test any.

## Method

**The model.** Let $m$ be the Republican's margin over the strongest other candidate, in points. For a race with poll average $a$, partisan lean $\ell$ and generic ballot $g$, the model expects

$$
\hat m = w\,a + (1 - w)(\beta_1 \ell + \beta_2 g), \qquad w = \frac{n}{n + k},
$$

where $n$ is the effective number of polls, $k$ is the number of polls that the fundamentals are worth, and $\beta_1$ and $\beta_2$ are weights fitted for each office. The lean comes from the last presidential election. The Republican's chance is $\Phi(\hat m / s)$, where $\Phi$ is the standard normal distribution function and

$$
s^2 = \sigma^2 + \frac{\tau^2}{n + k}.
$$

Here $\sigma$ is the error that remains with many polls and $\tau$ is the error of one poll. The poll average keeps the newest poll of each pollster. It halves a poll's weight every 14 days and weights it by the square root of its sample size, up to 1,500. Polls paid for by a party or a campaign are left out. We chose these settings before any fit and did not vary them.

**The fit.** The weights $\beta$ are a least-squares fit without a constant, so the model favours neither party. The other parameters maximise the likelihood of the certified margins. The data are the Senate and governor races of even years from 2002 to 2022: 561 a day before the election, 557 at 7 days and 501 at 30 days. We leave out races that went to a runoff, and races in which the two main candidates took less than 75% of the vote. Each time before the election has a fit of its own. No parameter uses 2026.

**The market.** Kalshi's contract pays 1 dollar when a Republican wins the race. Its *implied probability* is the middle of the bid and the ask at the end of the last hour before the decision. The decisions are at midnight in New York, 30, 7 and 1 days before 3 November 2026. A race enters when it had a two-sided quote and at least one nonpartisan poll by then. Of 71 races, 53 qualify a day before, 52 at 7 days and 47 at 30 days, and every exclusion is for want of a poll. The median spread between bid and ask is 0.7 cents a day before.

**The scores.** The main score is the Brier score, the mean of $(p - y)^2$, where $p$ is the chance and $y$ is 1 if the Republican won and 0 if not. It is a *proper* score: a forecaster gets the best expected value only by stating an honest chance (Gneiting & Raftery, 2007, [review](../../docs/literature/proper-scoring-rules.md)). The log score is the mean of the negative logarithm of the chance given to what happened. Lower is better for both. The *calibration slope* is the coefficient of a logistic regression of the result on the logit of the chance. It is 1 for a calibrated forecaster and above 1 for one whose chances sit too close to 50%.

**The primary test.** The primary measure is the Brier score of the model less that of the market, over all races, a day before the election. The other times, the log score, the races priced between 0.10 and 0.90 and the traded return are secondary. This design was posted on issue #4622 before any score was computed. Some results of single races were visible while we listed the markets.

**Uncertainty.** The races of one cycle are not independent. We therefore give two kinds of interval. The first resamples states, and holds the national error at what it was in 2026. The second simulates cycles in which either the market or the model states the true chances, and in which the races share part of their error. That part is $\rho = \nu^2 / s^2$, where $\nu$ is the standard deviation of the error that a cycle's races share, estimated from the past cycles. At one day $\nu$ is 3.0 points and $\rho$ is 0.34 for a race with three polls.

**The trade.** The rule buys the side whose price is at least 5 cents below the model's chance, one contract a race, and holds it to settlement. It pays the ask, or one less the bid for the other side, and Kalshi's taker fee of $0.07\,p(1-p)$ dollars. One set of rules was tried.

## Does the model forecast past elections?

A model that failed on past cycles would make a weak rival for the market. We therefore forecast each cycle from 2002 to 2022 with parameters fitted on the others. A day before the election the Brier score is 0.054 over 561 races, and it rises to 0.072 at 30 days. The calibration slope is 1.37 at one day, so the model's chances are somewhat too cautious.

FiveThirtyEight's archive gives a direct comparison on the same races. Over 229 races from 2012 to 2022, its score a day before is 0.051 and ours is 0.055. At 7 days the two are 0.060 and 0.059, and at 30 days its forecast is better, with 0.065 against 0.081 over 147 races. Our fit for a cycle uses later cycles as well as earlier ones, which FiveThirtyEight could not do, so the comparison flatters our model. Even so, it suggests that simple parts give most of the method's accuracy close to an election, and that the fuller method earns its cost earlier.

The fit also speaks to the design. The fundamentals are worth only 0.04 of a poll at one day. Silver (2026) describes "more of an even blend between polls and fundamentals". The two do not conflict, because our sample holds only races that have a poll, and the fundamentals matter most where none exists.

Figure 2 shows the error that matters most to a trader. In 2020 the forecasts were too Democratic by 7.5 points on average, and in 2016 by 5.2 points. Errors of that kind do not cancel over 50 races.

![Bars of the mean error in each cycle from 2002 to 2022](media/errors.svg)

**Figure 2.** The mean error of the model over the races of each cycle, a day before the election. A negative value means that the forecast was too Democratic.

## Does the model beat the price?

The answer in 2026 is that no edge appears. Table 2 gives the scores. The market has the lower Brier score at each of the three times over all races, and the interval for the gap holds zero each time. In the primary test the gap is 0.006, with an interval from −0.012 to 0.029.

**Table 2.** The model against Kalshi's prices in 2026. The interval resamples states. The last two columns give the share of simulated cycles whose gap is at least as good for the model as the observed one, when the market or the model states the true chances.

| Days before | Races | Set | Brier, model | Brier, market | Gap (95% interval) | If the market is right | If the model is right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 53 | all | 0.061 | 0.055 | 0.006 (−0.012 to 0.029) | 0.42 | 0.94 |
| 7 | 52 | all | 0.083 | 0.070 | 0.013 (−0.007 to 0.034) | 0.66 | 0.98 |
| 30 | 47 | all | 0.099 | 0.093 | 0.006 (−0.021 to 0.030) | 0.25 | 0.90 |
| 1 | 24 | close | 0.132 | 0.119 | 0.013 (−0.028 to 0.064) | 0.42 | 0.91 |
| 7 | 25 | close | 0.169 | 0.143 | 0.026 (−0.015 to 0.070) | 0.67 | 0.97 |
| 30 | 25 | close | 0.172 | 0.173 | −0.001 (−0.046 to 0.043) | 0.21 | 0.74 |

The simulated cycles say how to read the gap. If the market's chances were the true ones, a result at least as good for the model as the observed one would occur in 42% of cycles, so the data fit that view well. If the model's chances were the true ones, a result as poor for the model as this or poorer would occur in 6.5% of cycles, and in 2.3% at 7 days. The three times share the same races and the same winners, so they are not three separate pieces of evidence. The data therefore lean towards the market without settling the matter.

Figure 1 shows why the gap is small: the two forecasters are close to each other. Their correlation is 0.97 a day before. They differ by 5 points or more in 17 races, and the model is closer to the result in 9 of them. They also failed together. The market expected 19.5 Republican wins in the 53 races and the model expected 19.2, whereas 15 occurred. The market's House prices show the same shared miss. Of the 23 districts that it priced between 0.40 and 0.80 a day before, Republicans won 7, against about 14 expected.

![A scatter of the model's chance against Kalshi's chance, in three steps](media/races.svg)

**Figure 1.** The Republican's chance by the model and by Kalshi in the 45 races priced at all three times. The marks jump from 30 days to 7 days to 1 day before the election.

## Does the gap pay?

A trader needs the gap to exceed the costs. A day before the election the rule makes 16 trades and wins 8, and it returns 2.1% on the money staked. At 7 days it makes 22 trades and loses 8.6%. At 30 days it makes 25 trades and earns 17.2%.

None of these returns differs clearly from luck. If the market's chances were the true ones, the rule would lose 3.6% on average a day before, which is the cost of the spread and the fee, and its standard deviation over cycles would be 19%. At 30 days the figures are a loss of 4.7% and a standard deviation of 25%, and 25% of such cycles would earn 17.2% or more. The lost interest is small beside these numbers. At a bill rate of 4% a year, a stake held for 30 days gives up 0.3%.

## How many elections would prove an edge?

The last experiment asks what any test of this kind could show. Suppose that the true chance lies some part of the way from the price to the model, in logits, and that a forecaster knows it. That forecaster has the largest edge that the disagreement allows. We simulate cycles of the same 53 races and compute how many are needed for a one-sided test at 5% to find the edge with a probability of 0.80. The calculation treats the mean gap as normal, which is rough for a few cycles.

Figure 3 gives the result. If the truth were the model's own chance, the test would need 9 cycles, or 18 years. Half of the way needs 34 cycles, and a quarter needs 117. The counts are similar at 7 and 30 days.

![Bars of the cycles needed for three sizes of edge](media/cycles.svg)

**Figure 3.** The two-year election cycles that a test needs to find an edge, by how far the truth lies from the price towards the model.

The shared error is not what makes the counts large. Without it the counts are 10, 42 and 147. A shared error moves the model's score and the market's score together, and much of it cancels in their difference. The counts are large because the two forecasters agree in most races, which leaves few races in which one can gain on the other. The shared error matters instead for the money, because a trader's bets win or lose together within a cycle.

## Discussion

The question has three parts, and they have different answers. The method can be documented, and a simple version of it can be built from free sources with honest dates. The version is a fair forecaster, close to FiveThirtyEight's archive in the last week. It is testable in the sense that its scores can be computed. It is not testable in the sense that matters for capital, because no small number of elections can separate it from the price.

The result has several explanations, and the data cannot choose among them. The market may read the same polls and the same models, so its price may already hold what our model knows. Silver's own forecast was on sale through the campaign, and a trader who paid for it could act on it. The market may also know more, such as local news or the fuller fundamentals that we left out. A richer model could then close the gap without passing the price.

Calibration offers another path to a profit, because a trader can adjust a price that sits too close to 50% without a model. The House prices of 2026 have a calibration slope of 1.34 a day before, in the direction that Le (2026) reports for politics. But one national error moved these districts together, so a slope from one cycle is again close to one observation. We do not propose a rule on it.

For the project the consequence is practical. A strategy enters paper trading after its test shows an edge, and here the test cannot. We therefore register no strategy. The inputs can be saved cheaply before each election, and the frozen model can be scored on them, which issue #4653 holds.

## Limitations

- **One cycle.** The market test has one draw of the national error. The intervals over states do not include it.
- **A simple model.** The result says nothing about Silver's 2026 model, which has more parts and whose race chances we did not read.
- **Races with polls.** The 18 races without a poll a day before were mostly safe for one party, and House districts are not modelled.
- **The poll file.** The Times's file gives the time when a poll was entered, but we read its text of December 2026. A later edit to a poll would not show.
- **Fitting on field dates.** The past polls carry the dates of the field work, not of publication. The fit may thus see some polls a few days early, which would make the model slightly too confident.
- **Size.** The trade assumes one contract at the quoted price. We did not measure how much could be bought at it.
- **Venue.** We test Kalshi only. Polymarket's free history has no bid or ask.

## Conclusion

A transparent model in the style of Nate Silver's is feasible with free data, and it forecasts past Senate and governor races about as well as FiveThirtyEight did in the last week. It did not beat Kalshi's prices in 2026, and the market's score was slightly better. No single election could have proved an edge, and even an exact forecaster would need about 18 years of them. A standalone election model is therefore not a viable basis for a strategy against these prices.

## References

- Gneiting, T., & Raftery, A. E. (2007). *Strictly proper scoring rules, prediction, and estimation*. Journal of the American Statistical Association, 102(477), 359–378. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437).
- Grimmer, J., Knox, D., & Westwood, S. J. (2024). *Assessing the reliability of probabilistic US presidential election forecasts may take decades*. OSF Preprints. [doi.org/10.31219/osf.io/6g5zq](https://doi.org/10.31219/osf.io/6g5zq).
- Kampakis, S., Sun, J., & Firoozye, N. (2026). *How efficient are prediction markets? Evidence from 766 million Polymarket trades*. [arXiv:2612.15568](https://arxiv.org/abs/2612.15568).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Sethi, R. (2025). *Prediction markets and the election*. Imperfect Information. [rajivsethi.substack.com](https://rajivsethi.substack.com/p/prediction-markets-and-the-election).
- Silver, N. (2024). *2024 presidential election model methodology update*. Silver Bulletin. [natesilver.net](https://www.natesilver.net/p/model-methodology-2024).
- Silver, N. (2026). *How FLIPR forecasts the midterm elections*. Silver Bulletin. [natesilver.net](https://www.natesilver.net/p/flipr-midterms-model-methodology).

The data are FiveThirtyEight's [polls](https://github.com/fivethirtyeight/data/tree/master/pollster-ratings) and [archived forecasts](https://github.com/fivethirtyeight/checking-our-work-data), the New York Times's [Senate](https://www.nytimes.com/newsgraphics/polls/senate.csv), [governor](https://www.nytimes.com/newsgraphics/polls/governor.csv) and [House](https://www.nytimes.com/newsgraphics/polls/house.csv) poll files, Wikipedia's [table of the 2024 presidential result](https://en.wikipedia.org/wiki/2024_United_States_presidential_election#Results_by_state), and [Kalshi's public API](https://docs.kalshi.com/). We read them on 27 December 2026.

## Appendices

### Reproduce

The raw inputs are kept in the project's private storage, and the study reads them from a local cache:

```bash
uv run python scripts/election_forecast_study.py --pull   # reads what the cache lacks
uv run python scripts/paper_figures.py election-forecasts-against-markets
```

The seed is 4622. The pull takes about six minutes at Kalshi's request limit, and the study takes under a minute. It writes [`results.jsonl`](results.jsonl), which holds each race's chances, quotes and result. The model is in [`election_forecast_model.py`](../../scripts/election_forecast_model.py), and the inputs are described in [`election_forecast_data.py`](../../scripts/election_forecast_data.py).

### Fitted parameters

**Table 3.** The parameters at each time before the election. The first number of a pair is for the Senate and the second for governors.

| Days before | $\beta_1$ | $\beta_2$ | $k$ | $\sigma$ | $\tau$ | $\nu$ |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.94, 0.54 | 0.95, 0.48 | 0.04 | 3.96 | 5.76 | 2.98 |
| 7 | 0.94, 0.53 | 0.91, 0.47 | 0.05 | 4.06 | 6.42 | 2.96 |
| 30 | 0.91, 0.49 | 1.21, 0.37 | 0.06 | 5.25 | 5.52 | 3.28 |

A governor's race follows the state's partisan lean about half as closely as a Senate race does. Silver (2026) makes the same distinction.

### A wrong ticker

Kalshi's ticker `SENATELA-26-R` looks like the race in Louisiana. Its title and its rules name Kentucky, and Louisiana's market has another ticker. We take the state from the title. A reader who joins these markets by ticker would score two races wrongly.

### How the work was done

An AI agent (Claude Opus 5.6) proposed the design, wrote the code, ran the study and wrote the text. The maintainer set the question in issue #4622.
