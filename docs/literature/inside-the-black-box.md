# Inside the Black Box

**Citation.** Rishi K Narang (T2AM). *Inside the Black Box: A Simple Guide to Systematic Investing*, third edition. John Wiley & Sons, 2024. The issue names the second edition, of 2013, with the subtitle *A Simple Guide to Quantitative and High-Frequency Trading*. The copy that I read is the third edition, which has the new subtitle. A book, with no peer review. Pete Muller, the founder of PDT, wrote the foreword.

**Disclosure.** The author runs T2AM, which allocates to quant funds. The foreword calls him "a long-term allocator to smaller quant funds". The book makes no formal disclosure, but its case for small funds (Section 11.5) matches that business.

**Status.** **Used.** The repo already has the book's five parts in some form, and its alpha taxonomy sorts the repo's 99 strategies below. #699 would add the book's missing cost shape, and #1390 would add its signal-decay test.

**Read.** Read on 2026-12-02 from a PDF of the third edition that the maintainer supplied, 431 pages, with a text layer. Two subagents read Chapters 2 to 7, 9, 10, 11 and 12, the foreword, the preface and the author's page in the book's own text. They returned quotes with page numbers. I checked eight of those quotes against the text, and each matched. Chapter 8 (data) and Chapters 13 to 16 (high-speed trading and the future) were not read. Exhibits 12.1 and 12.2 are images, so I read only their captions. Page numbers on this page are the PDF's, not the print edition's.

## Summary

**Claim.** A quant strategy is a system of parts, and an investor can understand each part without the code. "If both the question of what positions to own and how much of each to own are usually answered systematically, that's a quant" (p. 37–38).

**Method.** A guide for investors, not a study. It takes each part of the system in turn, with examples, and then the risks, the criticisms and how to judge a quant manager.

- **The parts** (Chapter 2): "The trading system has three modules—an alpha model, a risk model, and a transaction cost model". These "feed into a portfolio construction model, which in turn interacts with the execution model" (p. 38). Data and research sit under all five.
- **The alpha taxonomy** (Chapter 3): theory-driven alphas fall into "eight classes of phenomena: trend, mean reversion, technical sentiment, value/yield, growth/sentiment, supply/demand, quality, and tactical/events" (p. 51). The first three use prices, the other five fundamental data. Each alpha is then set by its "forecast target, time horizon, bet structure, investment universe, model specification, conditioning variables, and run frequency" (p. 81).
- **Data-driven alphas:** "in general, strategies that use data-mining techniques to forecast markets do not work, though there are a few exceptions" (p. 77).
- **Costs** (Chapter 5): "commissions and fees, slippage, and market impact" (p. 121). A cost model is "flat, linear, piecewise-linear, and quadratic" (p. 127).
- **Portfolio construction** (Chapter 6): rule-based weights, "equal position weighting, equal risk weighting, alpha-driven weighting, and decision-tree weighting" (p. 136), or an optimiser.
- **Research** (Chapter 9): in-sample fitting and out-of-sample tests. It judges a model by its profit chart, drawdowns, R², Sharpe and related ratios, and the decay when the entry comes later. It also asks for "smoothness of the goodness of outcomes with respect to parameter values" (p. 223).
- **Risks** (Chapter 10): model risk, regime change, exogenous shocks, and contagion, with August 2007 as the main case.

**Findings, as the source reports them.**

| Statement | Setting | Page |
| --- | --- | --- |
| Costs "eat away between 20 and 50 percent of their returns" | Many successful quants | 120 |
| "a superb R2 in our industry is 0.05 (out of sample" | Forecasts of returns | 217 |
| An out-of-sample R² of "about half or better" of the in-sample R² is good | The same | 232 |
| "trend-following futures strategies tend to lose as much as 70 percent of the time" | Win rates | 295 |
| "it makes more sense to overestimate cost than to underestimate" | Backtest assumptions | 235 |
| "most quant models eventually decay into mediocrity" | Judging a manager's edge | 298 |
| Quant long-short traders "likely controlled about $1 trillion in gross positions" | August 2007 | 254 |
| Leverage rose "by at least one-and-a-half to two times" under risk targeting | August 2007 | 256 |
| "For the first time, crowding became a risk of quant trading strategies" | August 2007 | 260 |
| An S&P 500 timing model returned 12.1% a year, with a maximum drawdown of −39.7% and an information ratio of 0.57 | Daily, 1982–2000, before costs | 214–220 |
| Its return rose to 12.9% a year when its entry was one day later | The same | 222 |

## Where the claims go beyond the evidence

**A guide, not a test.** The book gives examples, not samples with intervals. Its claims about what works, such as that data mining fails over months or years, rest on the author's experience.

**The author sells what he defends.** He allocates to small quant funds, and argues that funds under $500 million can do better than larger ones (p. 281). His evidence is the separately managed accounts of his own firm.

**The square-root endnote contradicts itself.** It says that "cost per share scales with an exponent of 1.5, or in other words, as the square root of trade size" (p. 134). The total cost has the exponent 1.5. The cost per share has the square root.

**The worked backtest has no costs and no null.** The S&P 500 example's statistics are before costs. Its later entry improves it, which the text uses to show the test, not to judge the model.

**Small errors.** Chapter 3 sends the reader to Chapter 7 for blending, which is in Chapter 6. A Black–Litterman date is 1982 in an endnote and 1992 in the text.

**Credit to the author.** He calls the claim that quants "cannot handle unusual events or rapid changes" "perhaps the most valid criticism" (p. 274). He also says that a long track record is not enough without "good answers to good questions" (p. 302).

## Use in this repo

**The five parts, against the repo.**

| The book's part | In the repo | What is missing |
| --- | --- | --- |
| Alpha model | Each strategy's rule, in `registry/strategies/`, read by `spec.py` | Nothing structural |
| Risk model | Limits in the rules, such as volatility targets, and the stress report (`stress.py`) | No factor model that removes unwanted exposures |
| Transaction cost model | `costs.py`: fees and half the spread, linear in size | Impact, the book's quadratic shape. #699 adds it, with the √ law of `trades-quotes-prices.md` |
| Portfolio construction | `portfolio_weights.py`: equal, inverse volatility, hierarchical risk parity and shrunk minimum variance | Alpha-driven weights |
| Execution | Each decision fills at the next close (`docs/soundness.md`), capped at `stress.PARTICIPATION` of the volume | Nothing for daily bars |
| Data and research | The point-in-time store, the ledger of trials (#7) and the harness checks | A signal-decay test, #1390 |

**The alpha taxonomy finds a gap.** I sorted the 99 strategies by their names into the book's eight classes. The sort is mine, not the book's.

| Class | Strategies | Examples |
| --- | --- | --- |
| Trend | 42 | `time-series-momentum`, `crypto-intraday-momentum`, `sp100-momentum-12-1` |
| Tactical/events | 23 | `pre-fomc-drift`, `treasury-month-end`, `spin-offs`, `pead-sp100-sue` |
| Value/yield | 14 | `fx-five-year-value`, `eurusd-carry`, `treasury-curve-carry` |
| Mean reversion | 6 | `metals-weekly-reversal`, `gold-silver-ratio-hourly` |
| Technical sentiment | 5 | `volatility-managed-spy`, `yen-calm-filter` |
| Growth/sentiment | 4 | `crypto-m2-liquidity`, `macro-cues` |
| Quality | 1 | `graham-defensive` |
| Supply/demand | 0 | None |
| No class | 4 | `bitcoin-attention` and `sp100-attention` read Wikipedia views. `futures-risk-parity-*` is portfolio construction |

Trend holds 42% of the strategies, and many of them are variants of one rule. The book warns that one kind of alpha fails together in a regime change (p. 249). So the next draws should favour the thin classes: quality, supply/demand and mean reversion. Supply/demand needs data that the store lacks, such as inventories. The calendar strategies are not the book's tactical events, which have "little or no historical precedent" (p. 74). They are recurring effects, which the book's eight classes don't name.

**The research checks mostly match.** The harness already has most of Chapter 9's tests:

- the deflated Sharpe ratio and StepM, for many trials.
- the plateau test (`overfitting.Profile`, from `pardo-evaluation-optimization.md`), which is the book's "plateau" against a "lonely peak" (p. 225).
- "trading speed", which fails when costs take more than a third of the Sharpe ratio. That is close to the book's 20 to 50% of returns.

One test is missing: delay the entry by 1, 2 and 3 bars, and see how fast the return falls (p. 222). A signal whose return falls fast at one bar's delay is sensitive to fills that the harness can't model. #1390 would add that test as a warning check.

**The risks match the stress report, but crowding has no measure.** The stress report (#219) gives each run's losses in three crisis windows: 1998, 2008–09 and 2020. It lacks August 2007, the one crisis that hit quant strategies more than the market. #1391 would add it. No window can measure crowding itself, which needs other funds' positions. So a crowded trend strategy looks safe in its own data until a crisis.

**For the site.** The book's due-diligence questions (p. 291–293) are a template for each strategy's page. Each page should name its alpha's class, its horizon and its cost model. It should also give its bet structure: one market, or one against another. The write-ups already state the rule, the mechanism and the sources. The class and the bet structure are new. A field in each strategy's YAML would let the strategies index show the spread across classes. That change waits for a maintainer's choice of field name, so this page records it as a question.

**A question for the maintainer.** Should each strategy name its Narang class and bet structure in its YAML, so that the site can show the spread of the repo's alphas?
