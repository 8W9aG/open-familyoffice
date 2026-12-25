# Does the Soccer Loss Effect Survive Out of Sample, on Country Funds, After Costs?

Edmans et al. (2007) found that a country's stock index falls on the first trading day after its national soccer team loses a World Cup or continental-cup match. From 1973 to 2004, the fall was 21.2 basis points (bp) over 524 losses. We registered a test of the same effect on the matches that their sample never saw, before we read any return. From 2005 to 2026, 332 losses of 38 national teams give a mean abnormal return of +1.7 bp on the losers' US-listed country funds over 198 date portfolios (t = 0.26, one-sided p = 0.60). The 95% interval, −11.5 to +14.9 bp, leaves out the paper's −21.2 bp. The 28 local indices that Yahoo Finance has give +1.9 bp (p = 0.61), and no subgroup of games shows a significant loss effect. The paper's own trade, short both teams' funds over each match, earned 24.2 bp a trade before costs on the funds from 1996 to 2004 (t = 2.16), but −2.5 bp over 953 trades from 2005. Net of costs, the harness rejects both strategies that we registered. Over the 22 years after the paper's sample, the loss effect is absent at the size that the paper reports.

**Status:** Preprint. Work left: #2063 (close qualifiers, the Elo test and kick-off times).

## Introduction

The soccer loss effect is one of the clearest tests of investor mood. The event is outside the market, its time is known, and psychology gives its sign before the test. Edmans et al. (2007) report that a loss by a national team in an important match lowers the country's index the next day, and that a win has no effect. They read the loss effect as a change in mood, not as news about cash flows. Hirshleifer and Shumway (2003) make a similar argument for sunshine. A mood effect of this size would be a cheap trade to test, because the calendar of matches is public weeks in advance.

The original sample ends in December 2004. Since then there have been six World Cups, five European Championships, and the Copa América and Asian Cup editions between them. The published effect has two reasons to be smaller in that period. McLean and Pontiff (2016) find that 97 predictors from published studies earn 58% less after publication. The paper's own Table VII also gives a smaller and insignificant loss effect for large stocks, which are the stocks that a US-listed country fund holds. The paper itself tests no trade, and it warns that the events are too rare and the costs too high for one.

This paper repeats the source's design out of sample, on instruments that an investor outside each country can trade. Issue #1912 registered the test before any return was read: the events, the sign, the model of the normal return, the instruments and the strategies. Its contributions are:

- the registered one-sided test of the loss effect from 2005, on 38 US-listed country funds and 28 local indices, with the paper's model fitted on earlier days only.
- the same test on the paper's subgroups of games (elimination and group games, the World Cup and the continental cups), and on wins.
- the gross return of the paper's suggested trade, short both countries before a match, in the paper's period and after it.
- two backtests of the registered strategies, net of spreads, fees and borrow costs, with the verdict of the repository's evaluation protocol.

The question belongs with the project's first research question, how to evaluate strategies ([`docs/research-questions.md`](../../docs/research-questions.md), question 14).

## Related work

Edmans et al. (2007) is the source of the hypothesis and of the method ([review](../../docs/literature/sports-sentiment.md)). They take 1,162 soccer matches of 39 countries from 1973 to 2004, 638 wins and 524 losses, from the World Cup, the continental cups and close qualifying games. Their model (1) regresses each country's daily return on its own lag, the world return on the day before, the day and the day after, and weekday and holiday dummies. The residual on the first trading day after a match is the match's abnormal return. On these raw abnormal returns, a loss gives −21.2 bp over all games and −38.4 bp over elimination games (their Table II A). Their date portfolios, which average the countries that share a day, use returns that a GARCH model scales to unit variance for each country (their Table IV A). Those estimates are in units of standard deviation, not in basis points, so this paper compares its results with Table II A. The review notes two limits that this paper addresses. The model uses each country's full sample, which no investor had at the time, and the paper tests no trade.

The method is a standard event study (MacKinlay, 1997, [review](../../docs/literature/event-studies.md)). A normal return is fitted on a window before the event, and the abnormal return is the difference between the actual return and the normal one. Many of the events share a day: two teams play each match, and several matches fall on one date. Kolari and Pynnönen (2010, [review](../../docs/literature/event-study-cross-correlation.md)) show that even a small correlation between the abnormal returns of events on one date makes the usual tests reject far too often. Date portfolios, as in the source, treat the events of one day as one observation, and this paper uses them for its primary test. The review notes that a portfolio test still rejects too often when the event also raises the variance of returns.

McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) give the prior for a test after a source's sample. Their predictors earn 26% less out of sample and 58% less after publication, and the return after publication stays above zero. Our result is a larger decline: the effect is absent at the size that the paper reports. The paper was published in August 2007, so 2005 to mid-2007 is out of sample but before publication. Two later tests of the effect, on European indices and on the US market, wait for review in issue #1913, so this paper does not use them.

## Method

**Terms.** A *basis point* (bp) is 0.01%. A *loss* is a match that a team loses after extra time, or loses in a penalty shoot-out. The source says only that a knockout game allows no ties, so the shoot-out rule is our choice. A draw in the group stage is no event. An *elimination game* is a match after a team's group stage. The group stage of an edition is each team's first $g$ matches, where $g$ is the fewest matches that any team of the edition plays. Every later match is an elimination game. The source defines one as a match whose loser leaves the tournament, so counting the third-place match is also our choice. *In-sample* data is data that the source could have seen, to December 2004. *Out-of-sample* data came later. *Survivorship bias* is a sample that keeps only the assets that survived. *Look-ahead bias* is the use of data that was not public at the time of the trade.

**Events.** The matches are the finals of the FIFA World Cup, the UEFA European Championship, the Copa América and the AFC Asian Cup, from Mart Jürisoo's `international_results` dataset on GitHub (CC0 1.0). The data gives each match's date, teams, score after extra time, tournament and host country, and a second file gives the winner of each shoot-out. The registered sample is each win and loss from 1 January 2005. The first match in the sample is on 9 June 2006, because 2005 had none of the four cups. The data gives dates, not kick-off times.

**Instruments.** The registration fixed the instruments before any return was read. Each country with a cup win or loss from 2005 has a US-listed single-country equity fund where Yahoo Finance has its daily closes: the iShares MSCI fund where one exists, else the oldest other fund. The 39 funds trade on NYSE Arca, Nasdaq or Cboe BZX in US dollars. England is the United Kingdom's fund, as the source's England is the UK market. One fund, Kuwait's, has no event after its first close, so 38 funds have events. The second set of instruments is each country's main index on Yahoo Finance, in local currency, where its history starts before 2005 or soon after. Yahoo Finance has such an index for 28 of the countries.

**The abnormal return.** Let $r_t$ be an instrument's log return from its close on trading day $t - 1$ to its close on day $t$, and $m_t$ the log return of the MSCI World index over the same span. Model (1) of the source is

$$
r_t = \alpha + \rho\, r_{t-1} + \beta_{-1} m_{t-1} + \beta_0 m_t + \beta_1 m_{t+1} + \sum_{k=1}^{4} \gamma_k D_{k,t} + \sum_{h=1}^{5} \delta_h H_{h,t} + \varepsilon_t,
$$

where $D_{k,t}$ is 1 when day $t$ is the $k$-th weekday from Monday to Thursday, and $H_{h,t}$ is 1 when $h$ weekdays without trading come before day $t$, with five or more counted as five. The event day of a match is the first trading day after its date. The abnormal return $\hat\varepsilon_t$ is the residual on that day, from an ordinary least squares fit on the earlier days only, with the days of other events left out. A fit needs at least 250 earlier days. This expanding window is the change that the registration made, because the source fits each country's full sample. The setup differs from the source's in four other ways. The world return is MSCI World's, not Datastream's world index. The fund's return is in US dollars, whereas the source uses local-currency index returns. The fit leaves out the days of other events. A fit needs 250 earlier days. One guard was added before any return was read. The trading day before the event day must be on or before the match's date and at most 10 days before the event day, so that a gap in the data does not move an event to a later day.

**The test.** The registered primary test is the loss effect on the funds, one-sided, over date portfolios. A date portfolio is the mean abnormal return of the losses that share an event day, as in the source's Table IV A. The test is a $t$-test of the portfolios' mean against zero, with the alternative that it is negative. The pooled $t$-test over all losses, the test on the local indices, the subgroups and the wins are reported beside it. For wins the alternative is a rise, although the registration expects no effect. We report 20 tests, and none of them is the basis of a trade. So we make no correction for multiple tests, and read only the primary one.

**The strategies.** Two strategies, registered with the test, trade the funds through the repository's harness. Each acts at a fund's daily bar, fills at its close and holds to the next close.

- `soccer-loss-both-short` sells short the funds of both teams over the session that holds the match's event day. It acts on the last trading day on or before the match's date, when the fixture was public by then. This is the trade that the source's conclusion suggests.
- `soccer-loss-short` sells short the loser's fund once the loss is public. The data has no kick-off times, so a result counts as public at 03:00 on the day after the match, in the host country's westernmost time zone. For a match in Europe, the first bar that can see the loss is the next day's, so the trade holds the second day after the match, not the event day.

Both strategies hold cash otherwise, and the benchmark is cash. The fixtures are public in advance. A team's first match is public 30 days before its edition starts, and each later match is public once the match before it is public, so no trade reads the future.

**Costs and the verdict.** Each fill pays the fee of Interactive Brokers for US stocks and half the fund's spread. No fund has a quoted spread for the whole period, so the harness estimates each spread from the fund's daily high, low and close. Each short position pays a borrow fee of 0.20% a year. The backtests run from 20 March 1996, the first day with the oldest funds' data, to 4 December 2026, 7,728 daily periods. So 1996 to 2004 is in-sample and 2005 to 2026 is out-of-sample. The *Sharpe ratio* is the annualised mean of the net daily return over its standard deviation. The repository's evaluation protocol gives each strategy the verdict *rejected*, *candidate* or *paper trade*. A paper trade, which runs the strategy forward on new data with no money at risk, needs among other checks a deflated Sharpe ratio of at least 0.95 (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). The two strategies are the two trials of one family.

**Figures.** Figure 2 moves. It builds the running mean up one year at a time, because its argument is about how the estimate settles as the years add matches.

## Does a loss lower the loser's fund the next day?

The registered test finds no loss effect on the funds. Over 198 date portfolios, the mean abnormal return after a loss is +1.7 bp, with a standard error of 6.7 bp (Table 1). The one-sided p-value is 0.60. The 95% interval, −11.5 to +14.9 bp, leaves out the source's −21.2 bp. The pooled test over the 332 losses gives +2.5 bp (p = 0.66). So the sign is the opposite of the hypothesis in both tests, and the data reject an effect as large as the source's.

**Table 1.** The mean abnormal return on the first trading day after a loss, from 2005, in basis points, with the one-sided test of a negative mean.

| Instrument | Test | Events | Mean | t | p |
| --- | --- | --- | --- | --- | --- |
| Fund (primary) | Date portfolios | 198 dates | +1.7 | 0.26 | 0.60 |
| Fund | Pooled | 332 losses | +2.5 | 0.40 | 0.66 |
| Local index | Date portfolios | 180 dates | +1.9 | 0.27 | 0.61 |
| Local index | Pooled | 269 losses | +0.6 | 0.09 | 0.54 |
| The source, to 2004 | Panel regression | 524 losses | −21.2 | −3.27 | |

The local indices agree with the funds. A US-listed fund trades in another time zone and another currency from its local market, so its next close is not the local next close. The local index removes both differences. Over 180 date portfolios its mean after a loss is +1.9 bp (p = 0.61), close to the funds' +1.7 bp. So the null result is not a matter of the time zone or the currency.

Figure 1 shows the subgroups. No subgroup has a significant loss effect, on either instrument. Elimination games come closest to the hypothesis. On the funds their mean is −3.7 bp over 90 date portfolios (p = 0.35), and on the local indices −8.9 bp over 83 (p = 0.19). The pooled tests give −8.3 bp on the funds (p = 0.20) and −13.6 bp on the indices (p = 0.12). These are a quarter to a third of the source's −38.4 bp for elimination games, and they are not significant. Group games have a positive mean on both instruments.

![Figure 1](media/effects.svg)

**Figure 1.** The mean abnormal return on the first trading day after a loss, from 2005, over date portfolios, by subgroup of games, with 95% intervals. Blue is the US-listed fund and orange the local index. The open rings are the source's raw estimates for all games and for elimination games, −21.2 and −38.4 bp (Table II A).

Figure 2 shows how the estimate settled. At the 20th day with a loss, in June 2008, the running mean was −30.6 bp. As later cups added days, it rose towards zero. From July 2010 on, it stayed between −5.9 and +2.3 bp. From June 2018 on, the running interval leaves out the source's −21.2 bp. The early losses were close to the source's value, but they were too few to separate it from zero.

![Figure 2](media/buildup.svg)

**Figure 2.** The running mean abnormal return of the losers' funds over date portfolios, in order of date, with its 95% interval, from the 20th day with a loss. The animation adds one year with a cup at a time. The grey line is the source's −21.2 bp.

The largest abnormal returns show how other news enters a one-day event. The largest fall, −624 bp, is Ireland's fund on 27 June 2016, after Ireland lost to France on 26 June. That was the second trading day after the United Kingdom voted to leave the European Union. The largest rise, +464 bp, is Italy's fund on 23 June 2016, the day after Italy lost to Ireland and the day of that vote. Model (1) removes the world return on the day, but not news that is specific to one region. Date portfolios and many events dilute such days, and the test remains a mean over many matches.

## Does a win move the fund?

The source finds no win effect, and the registration expects none. The funds give a mean of +9.9 bp over 252 date portfolios after a win (one-sided p = 0.073 for a rise). The pooled mean is +1.8 bp over 513 wins. World Cup wins give +13.4 bp pooled (p = 0.043), but only +13.3 bp over date portfolios (p = 0.11). The local indices give −1.9 bp over 224 date portfolios. These 10 win tests include one p-value below 0.05, which is close to what chance gives. So the wins agree with the source: there is no reliable effect.

## Does the paper's trade pay?

The source's conclusion suggests a trade: "shorting futures on both countries' indices before an important match". It adds that "the events we cover do not occur with enough frequency to justify a portfolio fully dedicated to trading on them". On the funds, the trade has one session for each team and match. We measure its gross return before the harness's costs, in the source's period and after it (Table 2).

**Table 2.** The gross return of each short trade on the funds, before costs, in basis points. A positive mean is a gain for the short.

| Strategy | Period | Trades | Mean | Hit rate | t |
| --- | --- | --- | --- | --- | --- |
| Short both before the match | 1996–2004 | 231 | +24.2 | 50.6% | 2.16 |
| Short both before the match | 2005–2026 | 953 | −2.5 | 48.2% | −0.50 |
| Short the loser after the loss | 1996–2004 | 72 | −8.9 | 44.4% | −0.40 |
| Short the loser after the loss | 2005–2026 | 344 | −0.0 | 43.9% | 0.00 |

In the source's period, shorting both teams' funds over the match earned 24.2 bp a trade (t = 2.16). This agrees with the source, whose sample holds those matches. From 2005 the same trade lost 2.5 bp a trade over 953 trades (t = −0.50). The trade after the loss holds the second day after a European match, and it earned nothing in either period. So the one trade with an in-sample edge lost it out of sample, as the event study predicts.

## What do costs leave?

The harness rejects both strategies (Table 3). Shorting both funds lost 6.1% a year from 1996 to 2026, with a Sharpe ratio of −1.50 and a maximum drawdown of 86.9%. The strategy held a position on 5.7% of days, and its costs over the 30 years summed to 102% of its starting capital. Its Sharpe ratio was −0.82 before 2005 and −1.18 after, so the spreads took all of the gross edge of 1996 to 2004. Shorting the loser after the loss lost 3.2% a year, with a Sharpe ratio of −0.95. The deflated Sharpe ratio over the two trials is 0.00 for the first strategy and below $10^{-7}$ for the second.

**Table 3.** The two registered strategies, net of costs, 20 March 1996 to 4 December 2026, 7,728 daily periods.

| Strategy | Return a year | Sharpe ratio | Maximum drawdown | Sharpe before 2005 | Sharpe from 2005 | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `soccer-loss-both-short` | −6.1% | −1.50 | 86.9% | −0.82 | −1.18 | rejected |
| `soccer-loss-short` | −3.2% | −0.95 | 67.6% | −0.33 | −0.63 | rejected |

The costs are likely too high, but they do not decide the result. The harness's spread estimate from daily ranges cannot find a spread that is small next to the day's volatility, so it is likely to overstate the spread of a liquid fund. From 2005 the gross trades already have a mean of zero or less (Table 2). So a lower spread would make the losses smaller, but it could not make either strategy pay.

## Discussion

The registered test finds no soccer loss effect from 2005 on either the funds or the local indices, and its interval leaves out the source's estimate. Three explanations fit this. The first is that the effect was a chance result of the source's sample. The source reports more than 100 coefficients without a correction for multiple tests, and its review notes that several loss coefficients in it are close to zero. The second is that the effect was real and shrank after the source's sample, as McLean and Pontiff (2016) find on average for published predictors. Here it is gone, which is a larger decline than their 58%, and Figure 2 shows the running mean near zero from 2010 on. The third is that the effect remains in small stocks, which the funds and the main indices do not hold. Over 1990 to 2004 and 18 countries, the source's Table VII gives a loss coefficient of −0.245 standard deviations for small-cap indices and −0.093, not significant, for large-cap indices. The funds hold large stocks, so this test cannot reject an effect in small stocks.

The expanding window cannot explain the difference. It changes the normal return, not the sign of a large residual. The in-sample trade in Table 2 also shows that the funds did fall over matches before 2005, with no model at all. A gap in the data, a late kick-off or a wrong public time could move a few events to a wrong day. But the local indices use their own calendar and give the same answer.

For the project, the result is another case where the published sample decided a strategy's backtest. The in-sample years gave the trade its only gross edge, and the years after the sample removed it. The harness's comparison before and after the source's sample end showed this in the first backtest, before the event study ran.

## Limitations

- **Survivorship bias.** Yahoo Finance has no closes for five delisted funds of Colombia, Portugal, Russia, Nigeria and Egypt, so those countries are not in the fund sample. Their losses are in no test.
- **No kick-off times.** A result counts as public at 03:00 local time on the next day. This is late for an evening match in Asia, so the loss strategy waits a day longer than it must there.
- **No close qualifiers and no Elo test.** The registration put close qualifying games in a secondary family, and the source's Table VI tests the effect against Elo win probabilities. Both need pre-match ratings, which the data does not have. Issue #2063 holds them.
- **Large stocks only.** The funds and the main indices hold large stocks, where the source's effect was small. This test does not cover small stocks.
- **Estimated spreads.** No fund has a quoted spread for the whole period, so the costs use an estimate that is likely to overstate the spread of a liquid fund. The gross results do not depend on it.
- **Normal standard errors.** The tests use $t$-tests over date portfolios, not the panel standard errors of the source or its GARCH model. Nor do they allow for an event that raises the variance of returns, as the test of Kolari and Pynnönen (2010) does. These choices change the standard error, not a mean near zero.

## Conclusion

The soccer loss effect does not survive out of sample on the instruments that an investor can trade. From 2005 to 2026, losses in the four cups were followed by a mean abnormal return of +1.7 bp on the losers' US-listed funds, and +1.9 bp on their local indices. The 95% interval leaves out the effect that the source reports. The source's suggested trade earned a gross 24.2 bp a trade on the funds before 2005 and nothing after. Net of costs, the harness rejects both registered strategies.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Edmans, A., García, D., & Norli, Ø. (2007). *Sports sentiment and stock returns*. Journal of Finance, 62(4), 1967–1998. [doi.org/10.1111/j.1540-6261.2007.01262.x](https://doi.org/10.1111/j.1540-6261.2007.01262.x).
- Hirshleifer, D., & Shumway, T. (2003). *Good day sunshine: Stock returns and the weather*. Journal of Finance, 58(3), 1009–1032. [doi.org/10.1111/1540-6261.00556](https://doi.org/10.1111/1540-6261.00556).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).

## Appendices

### Appendix A: Reproduce

The event study pulls Yahoo Finance's daily closes of the funds, the local indices and the MSCI World index into a private scratch store on the local machine, because Yahoo's terms keep its prices off the site. The match data comes from the repository's `international-results` dataset. Only the derived results go to [`results.jsonl`](results.jsonl). The figures read only the results. Nothing is random, so there is no seed.

```bash
uv run python scripts/backtest.py --family soccer-loss-both-short
uv run python scripts/soccer_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_soccer_model.py tests/test_cups.py tests/test_cup_input.py tests/test_paper_figures.py
```

The model and the trades are in [`scripts/soccer_model.py`](../../scripts/soccer_model.py), the study in [`scripts/soccer_study.py`](../../scripts/soccer_study.py) and the figures in [`scripts/soccer_figures.py`](../../scripts/soccer_figures.py). The match data and its public times are in [`open_familyoffice/data/markets/cups.py`](../../open_familyoffice/data/markets/cups.py), and the rule input `cup` in [`open_familyoffice/rules/cup_reads.py`](../../open_familyoffice/rules/cup_reads.py). The strategies are [`registry/strategies/soccer-loss-both-short.yaml`](../../registry/strategies/soccer-loss-both-short.yaml) and [`registry/strategies/soccer-loss-short.yaml`](../../registry/strategies/soccer-loss-short.yaml), and their records are in [`backtests/`](../../backtests/).

### Appendix B: The subgroups

**Table 4.** The loss tests by subgroup of games, from 2005, in basis points. A date portfolio averages the losses that share an event day.

| Games | Instrument | Losses | Pooled mean | Pooled p | Dates | Date mean | Date p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | Fund | 332 | +2.5 | 0.66 | 198 | +1.7 | 0.60 |
| All | Local index | 269 | +0.6 | 0.54 | 180 | +1.9 | 0.61 |
| Elimination | Fund | 144 | −8.3 | 0.20 | 90 | −3.7 | 0.35 |
| Elimination | Local index | 118 | −13.6 | 0.12 | 83 | −8.9 | 0.19 |
| Group | Fund | 188 | +10.8 | 0.91 | 114 | +5.2 | 0.71 |
| Group | Local index | 151 | +11.7 | 0.91 | 101 | +11.4 | 0.88 |
| World Cup | Fund | 149 | +9.9 | 0.87 | 80 | +1.0 | 0.54 |
| World Cup | Local index | 124 | +4.7 | 0.69 | 76 | +9.1 | 0.77 |
| Continental cups | Fund | 183 | −3.4 | 0.35 | 118 | +2.2 | 0.60 |
| Continental cups | Local index | 145 | −2.8 | 0.39 | 104 | −3.3 | 0.35 |

### Appendix C: Who did the work

Issue #1912 proposed the question and its registration, after the review of the source (#923). Claude Opus 5.5, a model of Anthropic, built the match data and the rule input, ran the event study and the backtests, and wrote this paper. The maintainer set the evaluation protocol.
