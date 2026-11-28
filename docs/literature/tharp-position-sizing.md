# Van Tharp's Definitive Guide to Position Sizing

**Citation.** Van K. Tharp. *Van Tharp's Definitive Guide to Position Sizing: How to Evaluate Your System and Use Position Sizing to Meet Your Objectives*. The International Institute of Trading Mastery (IITM), Cary, NC, 2008. Self-published by the author's firm, with no ISBN in the copy read. IITM claims "System Quality Number", "SQN" and "Position Sizing" as service marks. The firm sells courses, workshops, a newsletter and a trading game, and the book promotes them. **A mismatch:** the issue names a second edition of 2013. The copy that the maintainer supplied is the 2008 edition, so this page reviews that one.

**Status.** **Planned.** The path-risk check (`docs/soundness.md`, M8) and the Carver review (#156) need a sizing rule, and the stress tests by market condition (#328) need sizing by regime. No code in the repo uses R-multiples, SQN or a sizing model.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, a scan with no text layer. I ran OCR on all 399 pages, and three subagents read the text in full, one part each. I checked the formulas and the main quotes against the OCR text myself. The OCR lost most tables. I read Table 3-11 from its page image, and give other table numbers only where the OCR kept them. The book's figures and the screenshots in Appendix I weren't read.

## Summary

**Claim.** Position sizing, the rule that sets "how much" for each trade, decides most of a trader's results. A trader should measure a system in units of its initial risk and rate it by its SQN. Then a simulation chooses the sizing model that meets a stated objective.

**Method.**

- **R and R-multiples.** R is the loss per unit if the initial stop is hit. Each trade's result is a multiple of R. If the initial risk is unknown, "use your average loss as 1R".
- **Expectancy.** "Expectancy really refers to the mean (average) R-multiple of your system."
- **SQN.** "System Quality Number = (Expectancy / Standard Deviation R) x square root of Number of Trades". The book says that this "is actually equivalent to a statistical t-score". With over 100 trades, the book caps N at 100: "simply multiply the ratio … by 10".
- **Sizing models.** Thirty-one of them. The core five give units per fixed amount of money, equal units, percent margin, percent volatility and percent risk. Percent risk sets units = (r% × equity) / R.
- **Simulation.** A simulator draws R-multiples at random from the trade sample, and "it could select the same value again". It runs 5,000 or 10,000 paths of 50 to 300 trades. It does this at each risk level, typically from 0.2% to 30% in steps of 0.2%. Then it reports the chance of reaching a goal, the chance of ruin and the mean and median gain.
- **Objectives.** A goal and a ruin level, such as +300% before −25%. The book prefers the risk level that maximises the chance of the goal minus the chance of ruin.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| SQN rating, Table 3-11, "Based Upon 100 Trades" | bands | below 1.0 "very hard to trade", 1.01–2.00 average ("about 1.7 to be statistically significant"), 2.01–3.00 good, 3.01–5.00 excellent, 5.01–7.00 superb, 7.01 or more "Holy Grail" |
| Table 3-12: 198 trades, mean 0.39R, sd 1.06R | SQN | 5.19, or 3.68 with N capped at 100 |
| System 11-1: expectancy 0.75R, SQN 2.05, 10,000 paths of 100 trades, goal +300%, ruin −25% | risk that maximises the mean | 30%, with a 99.8% chance of ruin |
| The same | risk that maximises the median | 4.2%: 69.0% goal, 28.0% ruin |
| The same | risk that maximises goal minus ruin | 1.8%: 76.4% goal, 4.9% ruin |
| Ch. 10: random entries on 12 futures, 1985–1995, 1,306 trades | one unit a trade | $0.38M profit, 4.72% maximum drawdown |
| The same | 2.5% risk | $75.74M final equity, 44.92% maximum drawdown |
| Ch. 15: Kelly | formula | "Kelly % = W -[(1— W)/R]", with R the average win over the average loss |

## Where the claims go beyond the evidence

**SQN is a t-statistic, and its error is about one.** The book says so itself, and Appendix II compares it with the t table. So SQN is √N times a per-trade Sharpe ratio, and its standard error is about √(1 + SR²/2). I simulated a system whose true SQN at 100 trades is 2.0. Its estimates had a standard deviation of 1.02, and 90% of them fell between 0.34 and 3.71. One estimate in six reached 3.0. So the bands in Table 3-11, one unit wide, can't tell an "average" system from a "good" one on 100 trades.

**The cap at 100 trades mixes two measures.** With N capped at 100, SQN is 10 times the mean over the standard deviation, a rescaled Sharpe ratio, not a test. The book still uses it as a t-test, which depends on the true N. It also rescales other people's results this way: 838 trades with SQN 5.52 become 1.91.

**Resampling trades one at a time hides regimes.** The book admits that "Real trades are not necessarily independent". Its simulator still draws them independently. I simulated a system that switches between a good regime and a bad one, about every 50 trades. Over 500 trades, the true 95th percentile of the maximum drawdown was 60.1R. Resampling one history with replacement gave a median of 15.7R, and reached the true value in only 4.5% of histories. A circular block bootstrap with blocks of 50 trades gave 41.6R, still short. The book's six market types name the problem, but its simulations don't use them.

**The book chooses a size on the sample that it tests it on.** Each risk level is a trial on one set of trades, and the chosen level is the best of up to 150. The book offers no hold-out test. In Chapter 10 it ran a random-entry system "until we got an exceptionally profitable set of data", and used those signals for every sizing study. It reports one of "at least 30 versions" of scaling out. So the gains it credits to sizing include selection.

**The Kelly section is half right.** The formula, W − (1 − W)/R, is the right Kelly fraction for a bet with two outcomes. Its example, 25% at W = 0.5 and R = 2, is also right. The book also groups Kelly with rules that "produce the largest average ending equity". Kelly maximises the growth rate, not the mean. The book's own Table 11-4 puts the highest mean at 30% risk, with near-certain ruin.

**Claims with no data.** The text promotes IITM's game, courses and newsletter, and the software that ran every simulation is "not available for sale". Many figures have no source, such as the "91%" from Brinson recast as position sizing. The software chapter reviews products that the author "had not personally tried", from questionnaires that some vendors filled in. The book's remarks on Ralph Vince's education attack the person, not the method.

**Credit.** The book states its formulas, shows the set-up of its simulations, and admits the limits that matter. It warns that "you've probably not seen your worst R-multiple" and that a losing system can give a sample with a positive expectancy. It also warns that a highly optimised system "usually does a poor job". Defining objectives as a goal and a ruin level, with probabilities, is a sound way to choose a size.

## Use in this repo

**R-multiples fit the harness.** A strategy with a stop has a defined risk per trade. Reporting trades in R makes systems with different stops comparable, and the costs (#9) can go into R as the book suggests. The harness reports returns per period. R-multiples would be a second view for strategies that trade.

**Report SQN as a Sharpe ratio, with its error.** The repo already has the inference that SQN lacks. `metrics.py` computes the PSR with `psr_from`, which allows for skew and kurtosis, and the DSR for many trials (`deflated-sharpe-ratio.md`). With normal R-multiples, SQN 2.0 at 100 trades is a PSR of 0.976, and Tharp's 1.7 is about 0.95. Trend-following systems give skewed R-multiples, so the PSR's correction matters there. The repo should not adopt the bands of Table 3-11.

**Simulate drawdown with blocks, and by regime.** `bootstrap.py` already has the circular and stationary block bootstraps. A sizing simulation should use them, not draws one at a time. My check shows that even blocks fall short when a regime lasts as long as the sample. So the stress tests by market condition (#328) should also report drawdown within each regime.

**Choose a size out of sample.** A risk level chosen by simulation on a backtest is one more trial. It belongs in the trial count (`forking-paths.md`) and needs a test on later data, as the splitters (`splits.py`) allow.

**Kelly stays the ceiling.** The book's objection to Kelly is that it bets too much on estimated odds, the same point as the Kelly reviews (`kelly-criterion.md`, `kelly-parameter-uncertainty.md`). Soundness check M8 already sets a stated fraction of Kelly as the rule, never above full Kelly. Percent risk at a small fixed level is a fractional Kelly in effect. The goal-minus-ruin objective is one way to choose the fraction, and the harness could report it beside the chance of doubling before halving.

**A question for the maintainer.** Should the harness report a strategy's trades as R-multiples when it has a stop? That would need each strategy to log its initial risk at entry.
