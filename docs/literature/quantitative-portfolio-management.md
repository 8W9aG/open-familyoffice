# Quantitative Portfolio Management

**Citation.** Michael Isichenko. *Quantitative Portfolio Management: The Art and Science of Statistical Arbitrage*. Wiley, 2021. ISBN 978-1-119-82132-8. The author is a physicist by training, from the Kurchatov Institute and UC San Diego, who ran equity statistical-arbitrage books for about 20 years. The book covers a stat-arb process from end to end: data, forecasts, forecast combining, risk, costs, portfolio construction and simulation. It has formulas and Python sketches. It has no data, and reports no backtest of a real strategy. The author says it does not disclose whether any approach makes money.

**Status.** **Planned.** #87 is the harness, #9 the cost models, #10 and #11 the splitters and selection tests, #7 the ledger, and #25 the comparison of weights. This book gives a practitioner's rules for each, most of all for point-in-time data, impact and capacity. No code in the repo uses it yet.

**Read.** Read on 2026-11-28 from a copy of the book that the maintainer posted on #128, 298 pages. Two subagents read all seven chapters, the front matter and the afterword with `pdftotext`. They skimmed the high-frequency sections and the appendices. Figures were seen only through their text. I checked three quotes and recomputed the Kelly example and the capacity formula. The copy is not in the repo.

## Summary

**Claim.** Statistical arbitrage lives on forecasts of about 1 basis point a day against volatility of about 2%, and costs of the same size. So everything that makes a backtest look better than trading does decides the result: look-ahead, survival bias, costs and impact, and overfitting by repeated backtests.

**Method.** A textbook built from the author's practice, with synthetic examples.

- **Data.** Store every value point-in-time, with the time it became available. Keep listing and delisting dates. Adjust for corporate actions forward, so history is never rewritten.
- **Forecasts.** Learn them with regularisation (ridge, lasso, shrinkage of the covariance), and evaluate them by MSE, MAD or mutual information, not by simulated pnl.
- **Combining.** Start from equal weights. A non-negative least-squares fit can beat them in the book's synthetic example.
- **Costs.** Slippage = c₁·spread + c₂, plus impact that is linear in the trade and decays over hours to days. Fit both from the strategy's own orders, unfilled ones included.
- **Capacity.** With pnl(G) = BG − CG − AG², capacity is G* = (B − C)/2A. From today's size G it is G·(gross pnl − slippage)/(2 · impact cost).
- **Simulation.** The same code runs the backtest and production. A replay of the live period on the live data must match the live result.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Daily return predictability | correlation with the future return, R² | about 1%, about 10⁻⁴ |
| Mean of N forecasts with average correlation ρ | gain in Sharpe ratio, at most | ρ^(−1/2) |
| 1,000 forecasts in a pool | worth | "maybe effectively just 20" |
| A factor risk model | R² of the factor regression | about 30% |
| US mid-frequency stat-arb | size where impact matters | about $100M gross or less |
| The impact decay rate | its uncertainty | "an order of magnitude" |
| Kelly leverage, 1 bp a day at Sharpe 2 | φ* = Sharpe/(σ√252) | about 159 |
| RenTec, August 2007 | loss | 8.7% |

The Kelly figure checks: a 1 bp daily mean at a Sharpe ratio of 2 means daily volatility of 7.9 bp, and 2/(0.00079 × √252) ≈ 159. The author takes this as a sign that "something may be wrong", and sets leverage by simulation instead.

## Where the claims go beyond the evidence

**Overfitting is described, not measured.** The book calls repeated backtests "a fairly explicit lookahead", and says "it is not clear how to quantify the information leakage". It gives no deflated Sharpe, no expected maximum of N trials and no count of trials. Its rule is to fit forecasts "ideally just once".

**The capacity formula depends on an exponent the author can't identify.** G* = G·(gross − slippage)/(2·impact) assumes impact linear in the trade. Under the square-root law, which the book also cites, it becomes G·((gross − slippage)/(1.5·impact))². Take a book whose gross pnl is 3, slippage 1 and impact 0.5. The first formula gives twice its size, and the second 7.1 times. The author says he can't tell the exponents apart.

**Nothing has an error.** The book reports Sharpe, drawdown, turnover and VaR, and gives no standard error for any of them. Its chapter 3 evidence is synthetic. Fig. 3.2 includes an "undisclosed regularization".

**"Overfitting does not cause the gap from production" needs care.** The book says poor alpha, "including due to overfitting", doesn't make a simulation differ from production. That holds for a replay of the same period. Between a backtest and later live trading, overfitting is the main cause of a gap.

**Small samples.** "Abnormally high performance" after quant crashes rests on two or three events. The claim that catastrophe factors "kill the alphas" is an anecdote.

**Errors in the text.**

- Eq. 2.36 prints the denominator 1 − e^(1/D), which is negative. It should be 1 − e^(−1/D).
- The market-neutral game is "zero-sum" on p. 167 and "negative-sum" in the afterword. With costs, it is negative-sum.
- The chance of no bug, (1 − p)^N, is called "exponentially small" for p > 10⁻⁶. At N = 10⁶ and p = 10⁻⁶ it is about 0.37.
- A Python listing passes an undefined name (`is_lable`), and a figure caption says "overdetermined" for an underdetermined problem.

**Credit.** The author reports his own failures. A daily search over forecast weights "wouldn't consistently beat" equal weights. Mining all pairs of stocks "failed to generate any meaningful pnl". An insider-data signal did "drastically worse" live. He separates forecast research from simulation, so the test sample isn't used up.

## Use in this repo

**Point-in-time data, with the time each value arrived.** The repo's store records when each value was first seen. Vendors rewrite history, so a backtest on a vendor's current history is not point-in-time. The registry should keep listing and delisting dates (#6), and adjust prices forward.

**Evaluate forecasts without simulating pnl.** A forecast is judged by its error (MSE, MAD) or its correlation with the future return. Each simulation of pnl spends the test set. The harness (#87) should report the forecast scores first, and count each simulation as a trial (#7).

**Fit impact from the strategy's own orders, and say which model.** #9's impact model should state whether it is linear or square-root, and fit it from all orders, including unfilled ones. A capacity estimate should be given under both. They can differ several times over.

**Capacity from the current book.** G* = G·(gross − slippage)/(2·impact) is a first estimate the harness can report for a live strategy, beside the strategy's stated capital (`docs/literature/merger-arbitrage-risk.md`).

**Equal weights first.** Combining many forecasts is a search. #25 should start from equal weights. The book's own search didn't beat them. A pool's effective number of forecasts can be far below its count, which bears on #89.

**Paper trading tests the code, not the edge.** The book's paper book is production without execution, used to check the code before a deploy and to find drift. "Things should look as good (or bad) on paper as in reality". It says nothing on how long to trade before trusting a result: that stays with #32.

**A question for the maintainer.** Should #9's cost model fit impact as linear or square-root by default, and should the harness report capacity under both?
