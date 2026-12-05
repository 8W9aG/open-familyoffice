# The S&P 500 after REITs beat it

Draw `draw-1204235025`: an explore draw for a weekly strategy in the equities market. No strategy uses a REIT fund's return as a signal for the broad market yet. This thesis was written before any test.

## In brief

- **Claim:** A month in which REITs beat the S&P 500 is followed by a better market, because news in property prices reaches the index late.
- **Rule:** Each week, hold IVV when VNQ beat IVV over the last 21 days, else bills.
- **Result:** Sharpe +0.23 against IVV's +0.53 from 2004 to 2026, with a drawdown of 37% against 55%; rejected.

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

## The test

`uv run python scripts/backtest.py reits-lead-sp500-weekly`, from 2004-11-02 to 2026-12-03 (5,557 daily periods), with the rule acting once each week. The record is `backtests/reits-lead-sp500-weekly.json`.

| | The rule, net | IVV bought and held |
| --- | --- | --- |
| Return a year | +4.0% | +10.6% |
| Volatility | 13.2% | 18.7% |
| Sharpe ratio | +0.23 | +0.53 |
| Maximum drawdown | −37.3% | −55.4% |

The rule held IVV 47% of the time, with a beta of 0.50 to it. Its costs were 3.1% of the book over the whole run. Its mean excess over IVV after costs and tax is −0.028% a period, so it fails the excess check. The deflated Sharpe ratio is 0.856 against the level of 0.95, and StepM does not reject a zero alpha. The verdict is **rejected**.

The whole backtest is after the source's sample end (2001-12-31). The `after the source` check gives a Sharpe ratio of +0.37 against IVV's +0.63 over the same span, with a mean excess below zero, so the edge did not hold after the source's date.

## Did the thesis hold?

No. The rule's Sharpe ratio is less than half of IVV's. Its smaller drawdown comes only from being out of the market about half the time, which a rule with no signal would also give. The expected result needed a Sharpe ratio above IVV's, and the refutation was a Sharpe ratio not above it. So the thesis is refuted at this horizon and in this period. The result agrees with Tse (2015), who found the lead weaker on revised data.

## What the unit did without

- VNQ stands in for the NAREIT index that the paper used. VNQ starts in 2004, so the test has no data from the paper's period, and no in-sample span to compare.
- The paper's signal is a regression coefficient with controls (the market's own lag, inflation, the term and default spreads, and the dividend yield). The rule is only the sign of VNQ's return less IVV's, so it is a simpler and weaker form.
- Both returns are price returns. VNQ pays more of its return as dividends, so its one-month return is a little low on a month with an ex-date.
- The paper's horizon is one month, and the draw's horizon is one week. The rule reads a one-month window but acts each week, so it trades more than a monthly rule would.

No dataset would change the verdict much: a REIT total-return index from 1972 would add an in-sample span, but the out-of-sample result is the one that matters here.

## Literature issues opened

- Issue #2056: Hong, Torous and Valkanov (2007), with Tse (2015)'s reexamination.
