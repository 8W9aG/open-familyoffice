# Systematic Trading

**Citation.** Robert Carver. *Systematic Trading*. Harriman House, October 2015. Carver worked at Man AHL, and trades his own account. **This page doesn't review the book.** The book has no open copy, so the page reviews Carver's own open writing on the same framework, from his blog, [qoppac.blogspot.com](https://qoppac.blogspot.com/p/systematic-trading-start-here.html). The posts read are listed under *Read*. His open-source system, pysystemtrade, implements the framework. Its user guide had moved, and wasn't read. The issue gives the subtitle as "A Unique New Method for Designing Trading and Investing Systems", which the posts read don't state.

**Status.** **Planned.** The framework fits the repo's strategy and portfolio units, with one limit on leverage, below. #425 builds strategies that could use its sizing, and #299 combines them. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 through a `web-fetch` subagent, which read these posts on Carver's blog:

- "pysystemtrader: Estimated forecast scalars", 18 January 2016.
- "Correlations, weights, multipliers.... (pysystemtrade)", 29 January 2016.
- "Optimising weights with costs (pysystemtrade)", 18 May 2016.
- "Portfolio construction through handcrafting", in four parts: 5, 7 and 14 December 2018, and 9 February 2019.
- "New book: Leveraged Trading", 2 October 2019.
- "Forecast linearity and forecasting mean reverting volatility", 1 September 2020, in part.

I then fetched four of the posts myself, and checked the quotes on costs, inverse-volatility weights, equal weights, semi-automatic trading and the handcrafting test. The book wasn't read, and nor was the pysystemtrade user guide.

## Summary

**Claim.** A trading system should turn each rule into a scaled forecast, combine forecasts with fixed weights, and size positions to a volatility target. Weights should come from simple methods, starting with equal weights, because fitted weights mostly fit noise. Costs should be measured in Sharpe ratio units, and any system that costs more than about 0.13 a year should be dropped.

**Method, as the posts describe it.**

- **Forecasts.** Each rule's output is scaled so its average absolute value is 10. The scalar is pooled across instruments, from an expanding window with at least two years. Carver describes a forecast as expected return over expected volatility. A comment reply gives the range as −20 to +20.
- **Combination.** The combined forecast is "the weighted sum of trading rule forecasts, multiplied by the FDM". The forecast diversification multiplier is estimated from the forecasts' correlations.
- **Position.** A subsystem trades one instrument. Its position at a forecast of 10 is set by a volatility scalar, from the instrument's price volatility and a target risk.
- **Portfolio.** Subsystems are combined with instrument weights and an instrument diversification multiplier.
- **Weights.** "Equal weights should be the starting point for any portfolio allocation." Handcrafting groups assets by hand or by clustering, and weights each "1/s where s is the standard deviation" within its group, from the bottom up. Bootstrapping is his "favourite weapon", but slow. Of single-period optimisation he says: "Don't do it."
- **Costs.** In Sharpe ratio units, not money. Don't trade a system "which sucked up more than 0.13 SR of costs a year".
- **Semi-automatic trading.** A "Semi-Automatic Trader" is "someone who chooses which position to hold in some non systematic way, but sizes and closes positions systematically".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Average absolute forecast | target | 10 |
| Cost ceiling | Sharpe ratio a year | 0.13 |
| His own volatility target | annual | 25% |
| An example backtest (29 January 2016) | Sharpe ratio, realised volatility | 0.53, 27.7% |
| Weighting test, 37 futures, out of sample (9 February 2019) | Sharpe ratio: naive Markowitz, shrinkage, bootstrap | 0.82, 0.96, 0.97 |
| The same test | Sharpe ratio: handcrafted, equal weights | 1.01, 1.02 |

## Where the claims go beyond the evidence

**The weighting test favours simple methods, on one data set.** Equal weights scored 1.02 and handcrafting 1.01, against 0.82 for naive Markowitz. Carver says "the test for handcrafting was not to produce superior out of sample performance", and adds "albeit on just this one data set". So the evidence is that complex methods don't help, not that simple ones win.

**The 0.13 ceiling is a rule of thumb.** It is a recommendation from the book, by Carver's account in the 2016 post. The posts read don't show how it was derived.

**The blog and book differ over time.** Several 2018 posts carry notes that Carver no longer uses some of their methods, such as the Sharpe-ratio adjustment. So the blog is a later and changing account, not the book's text.

**Credit.** Carver tests his own preferred methods against equal weights and reports that they don't win. He names the in-sample fitting that creeps in "via the back door" when a method adds tuneable parameters. He publishes his code.

## Use in this repo

**The framework and the repo's units (point 1).** A strategy's `targets(data, now)` returns the share of capital in each ticker, with absolute shares summing to at most 1 (`open_familyoffice/strategies/__init__.py`). Carver's chain fits that:

- **Forecast:** a scaled signal, capped, in the strategy's rule.
- **Position:** the share is forecast/10 times target risk over the ticker's volatility. That is my reading of the posts, which give the volatility scalar for a forecast of 10.
- **Portfolio:** the portfolio unit (`open_familyoffice/portfolios.py`) already weights strategies and nets their trades, like Carver's instrument weights.

There is one limit. Carver runs at 25% volatility, which needs leverage on a low-volatility instrument such as a bond ETF. The repo caps a strategy at 1 times its capital. So a Carver-style strategy here would run at a lower target, or on more volatile instruments. Raising the cap would be a change for the maintainer.

**Few fitted parameters, and the ledger (point 2, #7, #421).** Carver's advice agrees with the ledger: each tuned weight or scalar is a trial. Equal weights add none. Handcrafting adds a few, by hand. The repo's own benchmarks already include 1/N and inverse volatility (`harness.inverse_volatility`, #332). Those are Carver's starting points. Dawes's case for "improper" linear models (#421) makes the same point for any prediction.

**Semi-automatic trading (point 3, #425).** Judgement picks the position's direction, and the system sizes it and closes it. That is a model for the qualitative strategies of #425. The human or an LLM gives a direction, and a fixed rule sets its size from volatility. The sizing rule is then the only part that a backtest can test, and the judgement must be recorded at the time it is made.

**Against the later book (point 4, #156).** `advanced-futures-trading-strategies.md` reviews Carver (2023), which tests 30 strategies on about 100 futures. The 2015 framework is the base that the later book builds on. That base is forecast scaling, combination and volatility sizing. The open posts add handcrafting and the semi-automatic idea, which the later book's review doesn't cover. Both books measure costs in Sharpe ratio units. The 2015 rule is a fixed ceiling of 0.13 a year. The 2023 rule is at most a third of the Sharpe ratio before costs.
