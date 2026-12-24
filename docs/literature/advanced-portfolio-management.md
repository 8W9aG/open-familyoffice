# Advanced Portfolio Management

**Citation.** Giuseppe A. Paleologo. *Advanced Portfolio Management: A Quant's Guide for Fundamental Investors*. John Wiley & Sons, Hoboken, New Jersey, 2021. ISBN 9781119789796 (hardback). The publisher and year in the issue were correct. The book states no edition and gives no funding or tool disclosure. Its results come from the author's simulations on US stocks, with no code or data released.

**Status.** **Planned.** #614 builds the first portfolios, and #731 adds post-trade attribution to the tearsheet. This book gives a practitioner's rules for both. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from a PDF of the book, 211 pages, that the maintainer attached to the issue. I extracted the text with `pdftotext`, which lost the figures and set the formulas out of line. I read these in full: Chapter 2, Chapter 6, Sections 8.1 and 8.2, Section 9.3, and the takeaway messages of every chapter. I skimmed Chapters 3, 4, 5 and 7, the rest of Chapters 8 and 9, and Chapter 10. I didn't read the Appendix (Chapter 11), except the factor model's first formula. The copy is not in the repo.

## Summary

**Claim.** A fundamental investor's edge is in stock-specific returns. A factor risk model separates those returns from the market, industry and style returns. With that model, a few simple rules size the positions, limit the risk, attribute the result and set the stop-loss.

**Method.** The book takes the investor from an idea to a position, step by step:

- **The model (Chapters 3 to 5).** A stock's return is its expected return, plus its loadings times the factor returns, plus an idiosyncratic return. Models are fundamental (loadings from stock characteristics), time series (loadings from regressions on known factor returns) or statistical. Fundamental investors mostly use the first.
- **Expected returns (Procedure 6.1).** Take a price target over a horizon, subtract the industry's forecast return, and divide by the horizon. That gives each stock's idiosyncratic return per unit of time.
- **Sizing (Procedure 6.2).** Four rules set a position's net market value from its expected return $\alpha$ and idiosyncratic volatility $\sigma$. They are proportional, $\kappa\alpha$, risk parity, $\kappa\alpha/\sigma$, mean variance, $\kappa\alpha/\sigma^2$, and a shrunk mean variance. A constant $\kappa$ meets the target gross market value or volatility.
- **Factor neutrality (Procedure 6.3).** Regress the expected returns on the loadings, and size the positions from the residuals. The portfolio then has no factor exposure.
- **Over time (Section 6.6).** Scale the whole portfolio so that its predicted idiosyncratic volatility meets a target.
- **Risk limits (Chapter 7).** Limits on the share of variance that is idiosyncratic, on market exposure, on single stocks and on single factors.
- **Attribution (Chapter 8).** Split the profit and loss (PnL) into factor and idiosyncratic parts. Then split the idiosyncratic part into selection, sizing and timing. Equalise the positions within each date (XSE), then across dates too (XSTSE). Sizing is the actual PnL less the XSE PnL. Timing is the XSE PnL less the XSTSE PnL. Selection is what XSTSE earns.
- **Stop-loss (Chapter 9)** and **leverage (Chapter 10).** Simulations of the cost of a stop-loss, and bounds on leverage from a target return and a maximum loss.

The sizing tests use the Russell 3000 stocks with at least $2M of daily volume, 1998–2019, with one-month horizons. The author simulates the alpha signals, with a 5% cross-sectional correlation with the next month's idiosyncratic returns.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Sharpe ratio, proportional rule | 100 stocks, Gaussian signals, predicted volatility (Table 6.1) | 1.61 |
| Sharpe ratio, risk parity | The same | 1.46 (−9%) |
| Sharpe ratio, mean variance | The same | 1.07 (−34%) |
| Sharpe ratio, mean variance | The same with the month's realised volatility, known in advance (Table 6.2) | 0.86 (−46%) |
| Sharpe ratio, proportional against mean variance | Simulated, 100 stocks, the spread of stock volatilities at 0 and at 33.8 (Table 6.3) | 3.5 against 3.5, and 3.3 against 1.1 |
| Gain in Sharpe ratio from volatility targeting over a constant gross value | By sector, one-month signals (Table 6.5) | 2.2% to 11.5% |
| A PM's book: total PnL against idiosyncratic PnL | One US net-long book, 2017–2018 (Section 8.1) | Sharpe ratio 1.56 against 2.4 |
| Equal-sized against actual book | One energy book, 2018–2019 (Section 8.2) | Sharpe ratio 3.4 against 3.2, long and short |
| The information ratio from the hit rate | $IR = (2p - 1)\sqrt{252 N}$, with $p = 0.51$ and $N = 70$ (Section 8.2.2) | 2.6 |
| Stop-loss efficiency | Realised over true Sharpe ratio, a stop at 1.4 times the annual volatility, five years (Table 9.1) | 0.96 for a Sharpe ratio of 2, 0.58 for 0.5 |
| Limit on idiosyncratic variance | Takeaways of Chapter 7 | At least 70% of the variance, and almost never below 50% |

The book also gives the Sharpe ratio's standard error (Section 6.7), after Lo (2002): $\sqrt{(1 + SR^2/2)/T}$ for $T$ observations. Three years of daily data with an annualised Sharpe ratio of 1.6 give a 95% interval of 0.4 to 2.8.

## Where the claims go beyond the evidence

**The sizing test favours the proportional rule by construction.** The simulated signal correlates with the next month's return, not with its return per unit of risk. A rule that divides by volatility then adds noise. The author shows the effect in Table 6.3: with equal volatilities, all four rules tie. So Insight 6.2 holds for signals of this kind, not for every signal.

**One correlation, one market, no intervals.** Each sizing and targeting test uses a 5% correlation, US stocks and 1998–2019. Tables 6.1 to 6.6 give no standard errors, although Section 6.7 explains how to compute them. Some of the gains in Table 6.5 are under 3%, which may be inside the error.

**The attribution examples are single books.** The equal-sizing result (3.4 against 3.2) is one portfolio over two years. The claim that most PMs have little timing skill rests on what the text calls "anecdotal evidence".

**The stop-loss simulations assume a known Sharpe ratio.** The book takes each PM's true Sharpe ratio as given, and counts no estimation error in it.

**No code or data.** The simulations can't be reproduced from the book, because it gives their design but no code.

**Credit.** The author separates his heuristics from proofs, and marks the optional sections. The author also tests the obvious explanation (volatility estimation error) and rejects it with a foresight test. The book warns that the attribution numbers should not be taken "at face value".

## Use in this repo

**The factor and idiosyncratic split (point 1).** The verdict already tests each trial's alpha against a benchmark: `verdict.alphas` takes $r - \hat\beta b$ (#324). The book's split goes further: several factors, and the idiosyncratic part as the measure of skill. `registry/datasets/french-library.yaml` gives the market, SMB, HML, RMW, CMA and momentum each day. `open_familyoffice/evaluation/betas.py` already has `regression` for several columns. That makes a time-series model, the book's second type, which the book says is "necessary whenever the data are in the form of time series". #731 already plans this split in the tearsheet, with errors, from Paleologo (2025).

**Selection, sizing and timing (point 1).** #731 takes selection and sizing from the 2025 book's Theorem 14.1. This book adds timing: the XSE PnL less the XSTSE PnL, which tells whether a strategy takes more risk when its signals are better. I added it to #731 as a comment. The book's own warning applies: equalised positions ignore liquidity, so a capacity-limited strategy needs the liquidity-aware version (Section 8.2.1).

**The sizing rules (point 2).** The book's rules are for many stocks in one book. The repo's strategies (#425) mostly hold a few ETFs or futures, so cross-sectional sizing applies only to a strategy with a wide universe. Three rules carry over:

- **Proportional sizing as the default.** When a signal predicts returns, not returns per unit of risk, size in proportion to the signal. Each other rule is a trial (#7).
- **Factor-neutral positions.** A strategy that bets on stock-specific returns should first regress its signal on its loadings (Procedure 6.3). Then its result is not a hidden factor bet.
- **Volatility targeting over time.** Section 6.6 reports gains of 2% to 12% in the Sharpe ratio. But they come from simulated idiosyncratic portfolios. `volatility-managed-portfolios-reply.md` finds that scaling a factor by its variance helps about as often as it hurts. #605 tests that rule on SPY, and this book does not change its design.

**A factor risk model from free data (point 3).** The registered French factors are US only, and daily. A model of US stocks or US ETFs could regress each strategy's returns on them. That needs at least a year of daily returns per strategy, and the loadings change over time. The book's fundamental models need characteristics for every stock, such as industry and valuation. `xbrl.py` has some fundamentals from 2009, but no industry classification. A fundamental model is therefore out of reach for now. A time-series model is enough for attribution and for limits on factor exposure.

**Against the other books (point 4).** Paleologo (2025) (`elements-of-quantitative-investing.md`) is the same author's fuller textbook, with proofs. This book is its practitioner's version. Isichenko (`quantitative-portfolio-management.md`) writes for stat-arb with thousands of stocks, and fits costs and impact from the fund's own orders. Paleologo writes for a fundamental PM with 50 to 200 names. Grinold & Kahn's fundamental law (`active-portfolio-management.md`) is the source of the hit-rate formula of Section 8.2.2. Both say that breadth multiplies skill. The proportional rule's win agrees with `optimal-versus-naive-diversification.md`: estimated mean-variance weights lose to simple weights out of sample.

**For the first portfolios (#614).** #614 combines strategies, not stocks, so a strategy is the book's "position". Two of the book's results bear on it. First, dividing by an estimated variance hurts when the strategies' volatilities differ a lot (Table 6.3). So #614's inverse-volatility benchmark should report the spread of the strategies' volatilities. Second, a stop-loss costs a low-Sharpe strategy much more than a high-Sharpe one (Table 9.1). #639 reviews Grossman and Zhou's drawdown rule, which the book cites as an important analysis of stop-losses.

**For the maintainer.** None. The book suggests no change to the decision rule.
