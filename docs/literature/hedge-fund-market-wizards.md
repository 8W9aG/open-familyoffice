# Hedge Fund Market Wizards

**Citation.** Jack D. Schwager. *Hedge Fund Market Wizards: How Winning Traders Win*. John Wiley & Sons, Hoboken, NJ, 2012. ISBN 978-1-118-27304-3. Fifteen interviews with hedge-fund managers, in three parts: macro, multistrategy and equity. It ends with a conclusion of 40 lessons, an epilogue, and two appendices. Appendix A defines the Gain to Pain ratio, and Appendix B is an options primer.

**Status.** **Used.** Woodriff's guard against overfitting, a search run again on noise, is reported beside DSR's expected maximum in `open_familyoffice/evaluation/stats/placebo.py` (#485). The rest of the book is interviews with survivors: it shows what the winners say, not what separates them from the losers.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer. Two subagents read:

- **Reader A:** chapter 5 (Jaffray Woodriff) and chapter 7 (Jamie Mai).
- **Reader B:** the preface, the conclusion, the epilogue and both appendices, with chapter 6 (Edward Thorp) and chapter 2 (Ray Dalio).

I checked the quotes and numbers below against the text. Not read: the other 11 interviews: O'Shea, Benedict, Ramsey, Platt, Clark, Taylor, Claugus, Vidich, Daly, Balodimas and Greenblatt. The conclusion's lessons draw on them.

## Summary

**Claim.** Winning managers differ widely in method, but share habits: risk control, flexibility, sizing, and waiting for asymmetric trades.

**Method.** Interviews. The managers were chosen for "superior return/risk track records for significant length periods", for openness, and for a readable chapter. "A half dozen of the interviews I did for this volume were not used because they fell short in one or more of these categories."

**Findings, as the managers report them.**

| Manager | Record, as stated | Method |
| --- | --- | --- |
| Woodriff (QIM) | futures clients, October 2003–2011: 12.5% a year, 10.5% standard deviation | a blind search of variables made from daily prices, 24 hours ahead, over a thousand models |
| Mai (Cornwall) | 2003–2011: 40% a year net, 32% standard deviation, Sharpe 1.12. The net figures take the new fund's fees off a family office's fee-free returns | long options that pricing models make too cheap |
| Thorp (PNP) | 1969–1988: 19.1% a year (15.1% after fees), "227 winning months and only 3 losing months" | warrants, convertible arbitrage, statistical arbitrage |
| Dalio (Bridgewater) | about 20 years at 14.8% a year (22.3% gross), 14.6% standard deviation | about 100 uncorrelated return streams, "99 percent systematized" |

**Woodriff's guards against overfitting.** He trains on data up to a year before today, and tests on the last year. His live record is the final test set. He also runs the search on "random numbers that have the same distribution characteristics". Then "The performance of the best model on the fictitious data provides a baseline". He judges all the models out of sample, not the winners. He combines them, because it is "much better to use multiple models than a single best model". And he applies common models across markets, after finding "I was cherry-picking the markets that looked best in backtesting".

**Schwager's metric.** The Gain to Pain ratio is "the sum of all monthly returns divided by the absolute value of the sum of all monthly losses". He calls above 1.0 very good and above 1.5 excellent, for liquid strategies.

## Where the claims go beyond the evidence

**The sample is survivors, chosen after the fact.** In Schwager's words, "The one characteristic that all the managers share is that they have demonstrated an ability to generate superior return/risk performance." The book never discusses managers who did the same things and failed. Its last lesson, that past performance "has no predictive value" for choosing managers, cuts against its own method of choice.

**The records are self-reported.** No return series, audits or drawdowns by year appear in the chapters read. Woodriff's client and own accounts cover different years at different leverage. Mai's net figures apply a fee to returns that paid none. No maximum drawdown is given for QIM.

**The one test of luck is wrong.** Schwager likens Thorp's 227 winning months in 230 to coin tosses. He concludes "Track records such as Thorp's prove conclusively that it is possible to beat the market". Monthly wins of a hedged arbitrage book aren't fair coins, and the manager was chosen for the record being tested.

**No search is counted.** Woodriff searched "trillions of combinations" but gives no trial count. Thorp's 1979 project tested "about 30 or 40" indicators, with no correction. Dalio "was careful to avoid data mining", with no method stated. Dalio's claim on diversification is that 15 uncorrelated assets "cut the volatility by 80 percent". But it is a calculation, and for equal weights and volatilities the reduction is 1 − 1/√15, or 74%.

**Most lessons rest on interviews.** Of the 40, only those on sizing (Kelly) and on choosing managers point at evidence beyond the book. Neither gives it in the text.

**Credit.** Woodriff names the error that most searches make: picking the out-of-sample winners "simply turns the out-of-sample data into part of the training data". He admits his own risk overlay hurt in 2010–2011. Schwager calls Mai's fund "the poster child for the inadequacy of the Sharpe ratio". He warns that "the most important risks don't show up in the track record". Thorp found Madoff's fraud in 1991: "Half the option trades were for options that didn't even trade on the transaction date".

## Use in this repo

**Woodriff's random targets are now reported as a placebo baseline (#485).** DSR deflates the best trial by an analytic expected maximum (`metrics.expected_max`), which needs the number of independent trials (#89). For a strategy with a declared `search`, `open_familyoffice/evaluation/stats/placebo.py` flips the signs of centred excess returns in shared blocks across the regenerated variants. That gives an empirical expected maximum and its spread, allowing for correlation between trials. The harness reports it beside DSR's expected maximum and warns when they disagree. Making it a gate would change the decision rule, so that remains a question for the maintainer.

**The rest of Woodriff's protocol is the repo's.** Each item is his and the repo's:

- judging all models, not the winners, is StepM's family and PBO (`verdict.py`, `overfitting.py`).
- the live record as the test set is the paper trade (#32).
- his rule is that a live Sharpe under 0.3, against an expected 1, means hindsight or costs. That is soundness check P1, which compares the live PSR with the backtest (`docs/soundness.md`).

**Mai's strategy is the one the Sharpe ratio judges badly.** It loses its premium often, and wins rarely and large. A short record of 15 to 20 bets at a time can't separate skill from luck. PSR and DSR take the skew and kurtosis into account (`metrics.psr_from`), and the per-trade P&L would be needed. *Antifragile*'s review makes the same point from the other side (`antifragile.md`). Several of Mai's reasons for cheap options can be tested on option data, such as long-dated implied volatility being too low. That would need an options dataset (`optionsdx.yaml`, `orats.yaml`).

**The risk rules recur, but conflict.** Woodriff cuts exposure at intramonth drawdowns of 6%, 8% and 10%. Thorp cuts his trend system from a 5–10% drawdown to zero at 20%. Dalio says "We don't use stops". A rule like Woodriff's is part of a strategy, and the backtest charges it like any rule. The verdict doesn't impose one. Thorp's half Kelly matches `kelly-criterion.md`.

**The Gain to Pain ratio is a profit factor.** Schwager's own footnote says it plus one is the monthly profit factor, and Omega at zero. The repo reports drawdown, Sortino and CVaR with their errors (#8). It adds no new information to them, and has no error of its own, so the repo has no use for it.
