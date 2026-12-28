# Not Feeling the Buzz: Correction Study of Mispricing in Online Sportsbooks

**Citation.** Lawrence Clegg and John Cartlidge (Department of Computer Science, University of Bristol). "Not feeling the buzz: Correction study of mispricing and inefficiency in online sportsbooks." *International Journal of Forecasting* 41(2), 2025, pp. 798–802. [doi.org/10.1016/j.ijforecast.2024.06.012](https://doi.org/10.1016/j.ijforecast.2024.06.012). The version reviewed is the longer preprint, [arXiv 2306.01740](https://arxiv.org/abs/2306.01740), v4 of 11 July 2024 (v1 May 2023). Code and cleaned data are on [GitHub](https://github.com/Faxulous/notFeelingTheBuzz). UKRI grant EP/Y028392/1 supported the work. The text states no conflicts. It corrects Ramirez, Reade and Singleton, "Betting on a buzz", *International Journal of Forecasting* 39(3), 2023, pp. 1413–1423.

**Status.** **Planned.** The guard of `atp-odds-dispersion` (#4674) is this paper's cleaning step, and that strategy is not merged yet.

**Read.** Read on 2026-12-28 from arXiv v4 in HTML. A model read it for me: a subagent fetched the full text in two parts, with Appendices A to D, and quoted from it. The columns of Tables 1, 4 and 8 came back out of line, so I use no number that depends on their order. I checked the returns below against each table's own profit and stakes. Nobody saw Figures 1 and 2, the profit curves. Nobody opened the journal version, the GitHub repository or the paper that it corrects.

## Summary

**Claim.** A published betting profit on women's tennis came mostly from one wrong price. Without it, the main strategies lose money. One selective strategy keeps a profit to February 2020, and makes no more after that.

**Method.**

- **The model.** Ramirez et al. regress the bookmakers' error on three things: the price, the gap in ranking, and "WikiBuzz". WikiBuzz compares a player's Wikipedia page views on the day before with the median of the past year. The fit uses matches to 2018.
- **The bets.** Matches of the women's tour (WTA) from January 2019 to February 2020, at bet365's price from tennis-data.co.uk. Each stake is the Kelly fraction of a bankroll that is set back to 1 before each bet. "Best Odds" bets at Odds Portal's highest price instead.
- **The correction.** The authors run the original again, remove one match, and run it once more.
- **The extension.** They clean the data, and run the best strategy to August 2023 with the original coefficients.
- **The null.** Place the same number of bets at random, 100,000 times, as Wunderlich and Memmert do ([review](betting-returns-accuracy.md)).

**Findings, as the source reports them.** All are at bet365's price, from January 2019 to February 2020. Profit and stakes are in bankrolls.

| Strategy | Bets | Profit | Return on stakes | Profit without one match | Return without it |
| --- | --- | --- | --- | --- | --- |
| Full model | 312 | 1.24 | 17.29% | −0.50 | −7.36% |
| Model without ranking | 276 | 1.44 | 28.82% | −0.29 | −6.31% |
| The same, price-implied chance 0.2 to 0.8 | 384 | 1.44 | 18.13% | −0.25 | −3.36% |
| The same, price-implied chance 0.4 to 0.6 | 263 | 2.72 | 29.38% | 1.11 | 12.44% |

| Setting | Result |
| --- | --- |
| The wrong price | bet365 at 5.50, with Odds Portal's highest at 2.10 and its mean at 1.85 |
| The stake on it | 39.3% of the bankroll |
| The last strategy without that match, 262 bets, against random bets | p = 0.002 |
| The model on 2020 to 2023, 13,913 rows | ranking and WikiBuzz are "no longer reliable predictors" |
| The last strategy after February 2020 | "no further profits are generated" |

**The cleaning steps of Appendix D.** They take 37,700 rows, one for each player in a match, to 35,274.

| Step | Rows removed |
| --- | --- |
| A player's Wikipedia page is less than a year and a day old | 2,020 |
| bet365's price is above Odds Portal's highest | 32 |
| A price is missing | 174 |
| The implied chances of the highest and the mean price differ by more than four standard deviations of that difference (one is 0.014) | 200 |

**On prices far above the mean.** The remark is in Section 5, not Section 4.3. The authors say that profit can come from "exploiting bookmaker odds that are significantly larger than the mean". Such a profit needs no better forecast. They call returns "particularly sensitive to outlier odds". They test no rule on this.

## Where the claims go beyond the evidence

**The end of the profit has no number.** The paper gives no count of bets, stakes or return after February 2020, only a figure. The authors say that markets have "potentially" become more efficient, and that unknown factors may matter. They don't raise the size of the sample.

**The random bets lose the margin.** The surviving 12.44% has p = 0.002 against random bets, which lose about the bookmaker's margin of 7%. A test against zero is weaker. One flat bet near even odds has a standard deviation of about 1. So 262 bets have a standard error of about 6 points, and unequal Kelly stakes make it larger. By my estimate, 12.44% is about two standard errors from 0, or less.

**The surviving strategy is a choice after the fact.** It is one of four in the table above, and the paper corrects for none of them.

**One match was removed by hand.** The rule that removes such rows came with the extension. The tables for 2019 use the original data less one match, not the cleaned data.

**Some errors remain.** The date of the match is 22 March 2019 in the text and 23 March in Table 8. The example row of the fourth step seems to be a lost decimal point in the highest price.

**Credit.** The authors show the mistake with the original data and code, and publish theirs. They warn that errors in the page views could affect the profit that is left.

## Use in this repo

The paper studies the women's tour, and our rows are the men's. So its counts don't carry over, and I counted our own on 2026-12-28. The rows are private, so this page gives counts only. Odds Portal's highest and mean price are in 42,073 of our matches, from April 2010 to November 2026.

**How many such prices do we have?** Few at bet365, and more at Pinnacle. A price is one player's price at one bookmaker.

| Bookmaker | Prices | Above Odds Portal's highest | More than 10% above | More than 25% above |
| --- | ---: | ---: | ---: | ---: |
| Pinnacle | 78,558 | 853 | 58 | 21 |
| bet365 | 83,766 | 70 | 30 | 21 |
| Ladbrokes | 43,254 | 113 | 26 | 18 |
| Expekt | 44,612 | 59 | 22 | 18 |
| Stan James | 23,738 | 67 | 18 | 13 |

Of Pinnacle's 853, 577 are from 2025 alone, and most are small. That looks like a change in what Odds Portal's highest price covers, not 577 wrong prices.

**Often the highest price is the wrong one.** The paper blames the bookmaker whenever its price is above the highest. I compared each price with the median of the other named bookmakers.

| Prices above the highest by more than | Count | The others side with the bookmaker | The others side with Odds Portal | No other price |
| --- | ---: | ---: | ---: | ---: |
| 5% | 269 | 88 | 176 | 5 |
| 10% | 154 | 84 | 67 | 3 |
| 25% | 91 | 67 | 22 | 2 |

So for the largest gaps, about three in four prices are backed by the other bookmakers, and Odds Portal's figure is the odd one. The paper's own case can't be checked this way here, because it is a women's match. As a filter the step is safe, since it only removes bets. As a verdict on who is wrong, it often points at the wrong source.

**Should the dataset drop them for every strategy?** No. I replayed the bets of the five ATP strategies on main with their registered parameters. Each replay gives the bets and the return of its record. Then I left out the bets at a price above Odds Portal's highest. The ± is one standard error.

| Strategy | Bets | Return per unit | Bets above the highest | Return without them |
| --- | ---: | ---: | ---: | ---: |
| `atp-deep-run-fade` | 1,086 | +1.3% ± 7.2 | 10 | +1.5% |
| `atp-layoff-return-fade` | 4,629 | −0.5% ± 2.0 | 47 | −0.5% |
| `atp-odds-momentum` | 13,225 | −4.1% ± 1.0 | 99 | −4.0% |
| `atp-retirement-quarter-fade` | 10,514 | −6.1% ± 1.2 | 115 | −6.2% |
| `atp-three-set-fade` | 6,362 | −3.7% ± 1.3 | 57 | −3.3% |

The largest change is 0.4 points, and the harness rejected all five. Between 14% and 19% of each strategy's bets have no highest price to compare with, because Odds Portal's prices start in April 2010. This check doesn't cover those bets. A dataset that drops these prices would also lose the right ones that the table above shows. A guard belongs in a rule that seeks high prices, as `atp-odds-dispersion` does. The other five choose a player from the schedule or the results, so a wrong price reaches them only by chance.

**One bet can still carry a result.** `atp-deep-run-fade` won 14.6 units in all, and its largest win paid 35. Without that bet it returned −1.9%. That bet isn't one of the 10 above the highest, so the paper's step doesn't catch it. #4687 adds this figure to the report of every betting strategy.

**The fourth step doesn't carry over as it stands.** The standard deviation in our rows is 0.0148, near the paper's 0.014. But four of them is 0.059, and 1,706 of our prices are above it, in 1,621 matches. That is 2.0% of the prices, against 0.6% of the paper's rows. Most are from 2010 to 2013, when bookmakers differed more. The step would remove real disagreement, which is what a rule on dispersion bets on.

**Market or few bets?** The paper can't tell. If the strategy kept its rate of bets, it placed about 790 after February 2020. Flat bets would then have a standard error of about 3.6 points. That is enough to show that a 12% edge had gone, but not a 5% edge. The regression is better evidence, because it uses all 13,913 rows, and it finds neither factor. This agrees with a market that changed, or with a factor that was luck from the start.

**How to test its judgement.** "This price is an error" becomes a rule on data known at the time of the bet. Flag a price when it is far from both the mean and the median of the other bookmakers. The rows hold what that needs up to 2018. From 2019 only bet365 and Pinnacle are left beside Odds Portal, so a second opinion is one bookmaker. A result must also be shown with its largest bets removed, which is the paper's real lesson. The time of a quote is not in the files, so an old price can't be told from a wrong one.

**Flat stakes limit the damage.** The wrong price mattered because Kelly staked 39.3% of the bankroll on it. The authors note that a unit stake shows a much smaller jump. Our tennis rules stake 1% a bet, so one wrong price of 5.50 adds at most 4.5% to the bankroll. A Kelly rule on these prices would need the guard far more ([Kelly under uncertainty](kelly-parameter-uncertainty.md)).

**Random bets.** The paper is one more use of the null that #744 adds. It also shows its limit: a wrong price passes the random-bets test with ease.

**For the maintainer.** None. The paper suggests no change to the decision rule.
