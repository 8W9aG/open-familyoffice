# Handbook of Price Impact Modeling

**Citation.** Kevin T. Webster. *Handbook of Price Impact Modeling*. Chapman & Hall/CRC Financial Mathematics Series, CRC Press (Taylor & Francis), first edition, 2023. ISBN 978-1-032-32822-5 (hardback), 978-1-032-32823-2 (paperback), 978-1-003-31692-3 (e-book). DOI [10.1201/9781003316923](https://doi.org/10.1201/9781003316923). The title page gives no affiliation. The acknowledgments say that the author is a visiting reader in mathematics at Imperial College London, and teaches price impact at Columbia and Imperial. The book has no companion repository. Appendix A prints kdb+/q code for the generalized Obizhaeva–Wang model and for cost analysis. The empirical chapter uses LOBSTER's order-book data, which LOBSTER gave to Imperial. The book states no funding and no use of tools. The issue's citation matches the book's own pages.

**Status.** **Planned.** #699 would charge square-root impact on each fill, and #1382 reports each strategy's capacity under it (`fees/capacity.py`). This book gives the form, the scaling by daily volatility and volume, and the size of the costs that those issues need. It gives no number for the constant.

**Read.** Read on 2026-12-02 from the maintainer's PDF, 433 pages, extracted with `pdftotext -layout`. A subagent read Chapters 1, 4 and 7 in full. From Chapters 2, 3 and 6 it read the parts on the models, sizing, the square-root law, the backtest simulator and calibration bias. Chapter 5 (causal inference) and the appendices were only searched. I checked its key quotes and Tables 3.1, 7.1 and 7.5 against the text. The figures, the causal graphs and most formulas set on their own lines did not survive extraction. So the formulas below come from the text's own words. The PDF is not in the repo.

## Summary

**Claim.** Price impact is the main cost of trading at size, and the main limit on a portfolio's scale. Models of it should be simple enough to optimise against, and fitted with care for the biases of observational data. "The primary obstacle to scaling up portfolios is price impact" (p. 147).

**Method.** A textbook in three parts.

- **Acting on impact (Chapters 2 to 4).** The backbone is the Obizhaeva–Wang (OW) propagator. Impact is an exponential moving average of past trades, with a decay rate β and a liquidity λ. Extensions add a time-varying λ and a concave response to each fill (Bouchaud's form). Another adds a concave response to the whole order (Alfonsi, Fruth and Schied's form, AFS). The book applies them to execution, cost analysis, statistical arbitrage, risk and simulation.
- **Measuring impact (Chapters 5 to 7).** Causal inference, then four biases in fitting impact (prediction, synchronization, implementation and issuer). Then a comparison of five models on public order-book data.
- **Data.** LOBSTER's Nasdaq level-1 events for S&P 500 stocks in 2019, in 10-second bins. Each model is trained on one month and tested on the next. The inputs are scaled by each stock's daily volatility σ and average daily volume (ADV).

**Findings, as the source reports them.**

| Topic | The book's statement | Page |
| --- | --- | --- |
| Size of impact | "Price impact's magnitude for funds is around 30bps on liquid stocks". It is "five to ten times larger than the bid-ask spread" | 285 |
| Paper profit | An optimally sized order "pays half their alpha in impact costs". Under square-root impact it pays "two-thirds of their paper P&L" | 111–112 |
| Execution simulation | At an implied alpha of 50 bps, an order of 14% of ADV pays 37 bps by TWAP and 27 bps when optimised. At 10 bps, 3% of ADV pays 7.5 and 5.3 bps | 123 (Table 3.1) |
| Square-root form | Impact grows as λσ times the square root of the trade over ADV, inside an exponential decay | 289–291 |
| Volume | Under square-root impact, "doubling the market activity reduces impact costs by about 30%" | 90 |
| Fit, 1 minute ahead | Out-of-sample R²: order-flow imbalance 31%, Bouchaud 18%, reduced form 14%, OW 10%, AFS 9% | 294 (Table 7.1) |
| End-of-day impact | 43, 25, 28 and 23 bps for Bouchaud, reduced form, OW and AFS: 34%, 20%, 23% and 19% of daily σ | 303 (Table 7.5) |
| Concavity | "The AFS model is too concave": its λ rises with the day's imbalance | 300 |
| Fitting bias | A broker's observational fit "overstates λ by a third regardless of the sample size" | 257 |
| Backtests | Simulate prices as the recorded price, less the impact of the trades that were made, plus the impact of the strategy's trades. In Waelbroeck's words, "first subtract out the impact" | 158–159 |

## Where the claims go beyond the evidence

**The empirical chapter is one year of one venue's public tape.** The data are Nasdaq-only fills for 2019, with no orders. The book proxies large orders by the day's imbalance. It says so itself: the study "should not" be read as finding "the best overall price impact model" (p. 284).

**The headline cost results are model results.** "Half their alpha" and "two-thirds" follow from the OW and AFS models with an optimally sized order. They are not measured on any fund's trades. Table 3.1 comes from a simulation calibrated to history, and the text does not give its year.

**No numbers come with intervals.** The tables give R² and a "t-stat" across monthly fits, but no confidence intervals. The fitted λ values appear only in figures, and only as ratios to their mean.

**The book gives no value for the square-root constant.** It adopts the √ form, but never states the coefficient that a cost model needs.

**Its own concavity test disagrees with the consensus that it states.** It calls the square root "the general consensus" for large orders (pp. 290–291). Its public-tape fit then finds that model "too concave" (p. 300). It warns that "prediction bias likely affects" the large imbalances, so it doesn't settle the point.

**Credit to the author.** He states that the representative agent "hides a vast heterogeneity" (p. 303). He calls his total cost "a severe underestimate" and suggests factors for less liquid stocks, other venues and multi-day impact (p. 305). Chapter 6 is a careful account of how impact fits go wrong.

## Use in this repo

**It agrees with #497's form for #699.** Webster's square-root model charges λσ times the square root of the trade over ADV (p. 289). That is #497's Yσ√(Q/V), with λ in the place of Y. Neither source gives Y a measured value. So #699 still has to choose Y, and should record that choice as a calibration, not a finding.

**Its magnitudes give #699 a check.** Impact on liquid stocks is "around 30bps" for funds, and five to ten times the spread (p. 285). End-of-day impact is 19% to 34% of daily σ (Table 7.5). Almgren et al.'s 20 bps for 10% of ADV in IBM is also quoted (p. 27). My own arithmetic: at a daily σ of 1.5%, Y = 1 charges 47 bps for 10% of ADV. That is about twice Almgren's figure. So a Y of 0.5 to 1 fits these numbers. #699's tests could check that its charge falls in this range for a 10% order.

**The day's volume belongs in the charge.** Square-root impact means that liquidity grows with the square root of market activity (p. 89). #699's plan already uses each day's volume, not a long average. The book supports that choice.

**Decay is where it differs from #497.** #497's page reads Bacry et al. as finding no permanent impact, so it charges each day alone. Webster quotes Bucci et al. (2018): impact decays as a power law over days, to about half of the first day's impact after about 50 days (p. 82). If that holds, a strategy that trades in the same direction for days pays more than #699's day-by-day charge. The repo's monthly and daily strategies rarely do that at their current size, so day-by-day charging is a fair first step. #699 should state the assumption.

**Capacity, for #1382.** The book shows why capacity is finite, but gives no formula for it. Its sizing rule sets the order at the implied alpha over a liquidity term (pp. 109–110). Under square-root impact, costs grow as the order's size to the power 3/2 (p. 112). So #1382 can take the capacity at which costs take the whole edge from #699's charge, as `quantitative-portfolio-management.md` gives it.

**Marking a large position at the close flatters it.** A strategy whose trades move the price marks its own position up, and "these mechanical profits dissipate when closing the position" (p. 148). The harness marks each holding at the recorded close, with no impact. That is harmless at the harness's capital. #1382's capacity report charges the cost to close the last position, not only the cost to open.

**The backtest recipe needs no history of the strategy's trades.** The recorded prices hold no trades of a strategy that never traded. So the recipe reduces to adding the strategy's own impact to each fill, which is what #699 plans.

**Not applicable here.** The calibration chapters need the repo's own fills or order-book data, and it has neither. Cross-impact matters only for orders large against several assets at once.

**No new issue is needed.** #699 and #1382 hold the work. The decay question goes on #699 as a comment.
