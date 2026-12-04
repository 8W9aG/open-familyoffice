# The S&P 500 after REITs beat it

Draw `draw-1204235025`: an explore draw for a weekly strategy in the equities market. No strategy uses a REIT fund's return as a signal for the broad market yet. This thesis was written before any test.

## The claim

At the start of each week, hold IVV (the S&P 500) when VNQ (US REITs) returned more than IVV over the last 21 daily bars, about one month. Hold bills otherwise. This rule earns more for its risk than holding IVV, because the weeks after REITs beat the market have higher market returns than the weeks after REITs lag it.

## The mechanism

Hong, Torous and Valkanov say that information diffuses slowly from an industry to the broad market. The investors who trade the market index don't follow each industry. So they learn the news in an industry's price only with a lag. Commercial real estate is one of the industries that they name. Its prices are informative about the economy, and few market investors watch it. When REITs rise, the market rises the month after, because the good news about rents and credit reaches the index late.

The traders who lose to the rule are the market timers and index investors who act on that news a month late.

## The sources

- Hong, H., Torous, W. and Valkanov, R. (2007). *Do industries lead stock markets?* Journal of Financial Economics 83(2), 367–396, February 2007. The text read here is the working paper on eScholarship, *Do Industries Lead the Stock Market? Gradual Diffusion of Information and Cross-Asset Return Predictability*, dated 13 November 2002 (<https://escholarship.org/uc/item/6x49x543>). A web-fetch subagent fetched the PDF, and its text was extracted locally. Its sample is "January 1972 to December 2001", so its sample end is 2001-12-31. The journal gives no day of publication, so the spec gives 2007, the year. The real-estate portfolio (RLEST) is the NAREIT value-weighted index of equity, mortgage and hybrid REITs. Each regression has "a constant, lagged one-month industry return, lagged one-month market return, inflation, term and default spreads, and the market dividend yield". RLEST's lagged return has a t-statistic above 1.96. The paper says: "For some industries such as retail and commercial real estate, its return this month is positively correlated with the return of the market the next month."
- Tse, Y. (2015). *Do industries lead stock markets? A reexamination.* Journal of Empirical Finance 34, 195–203. Found through a web search and not read here. Its search result says that, with the same kind of data after revisions, the results are less significant, and that its results are consistent with efficient markets. This is the evidence against the thesis.

## The exact rule

- Ticker: `IVV`, the iShares Core S&P 500 ETF, from Yahoo Finance.
- Signal series: VNQ's daily close from Yahoo Finance, read as a series, because VNQ is not held.
- Horizon: weekly. The rule acts once each week.
- Signal: hold IVV when `return(VNQ close, window) > return(IVV close, window)`, with `window: 21`. The paper controls for the market's own lagged return, so the rule compares VNQ with IVV, not with zero.
- Sizing: IVV has the whole book when held. Otherwise the book is in bills.
- Benchmark: the default, IVV bought and held. The harness also compares SPY.
- Source: Hong, Torous and Valkanov (2007), with a sample end of 2001-12-31. VNQ starts in 2004, so the whole backtest is out of sample.

The window is one month of trading days, the paper's horizon, and was not tuned. The closes are price returns, without dividends. A REIT fund pays more of its return as dividends than IVV, so on a month with VNQ's ex-date the comparison is a little biased against VNQ.

## The result expected, and what refutes it

Expected: the rule is in IVV in about half the weeks. Its Sharpe ratio is above IVV's, and its drawdown is smaller, because REITs fell before the market in 2007 and 2008.

Refuted: a Sharpe ratio not above IVV's, or a mean excess over IVV after costs not above zero. The paper's effect is monthly and from a sample before 2002. A null result here agrees with Tse (2015) that the lead does not last.
