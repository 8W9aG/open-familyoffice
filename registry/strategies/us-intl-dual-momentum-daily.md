# Dual momentum between US and non-US stocks, read each day

Draw `draw-1204071743`: an explore draw for a daily strategy in the equity market. This thesis was written before any test.

## The claim

Antonacci's dual momentum on US and non-US stocks earns more per unit of risk than the S&P 500 bought and held. Each day, when IVV's return over the last 252 trading days is above 0, hold the one of IVV (the S&P 500) and EFA (MSCI EAFE) with the higher 252-day return. Else hold three-month bills. The rule's Sharpe ratio is above IVV's, and its drawdown is much smaller.

## The mechanism

- **Relative momentum.** US and non-US stocks take turns to lead for years at a time, mostly with the dollar: when the dollar is strong, US stocks tend to beat non-US stocks. Returns of whole equity markets have positive serial correlation over 6 to 12 months (time-series momentum, as in Moskowitz, Ooi and Pedersen 2012 and Asness, Moskowitz and Pedersen 2013). So holding the market that led over the last year earns more than a fixed split, which holds the laggard too.
- **Absolute momentum.** A bear market in stocks usually starts with a fall that lasts months, so a negative 12-month return of the S&P 500 marks the start of most deep drawdowns. Leaving stocks then cuts the drawdown, at the cost of whipsaws in sharp V-shaped falls, such as 2020's.
- **Who loses:** investors who hold a fixed split and rebalance into the laggard, and the investors who sell late into a bear market. Underreaction to slow news and herding into recent winners are the behavioural accounts.
- **Why each day:** Antonacci's rule is read at each month's end. Reading the same 12-month signal each day leaves a falling market up to a month sooner. The cost is more whipsaw trades when the 12-month return is near 0. This is the explore part of the draw: the horizon is daily.

## The sources

- Antonacci (2014), *Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk*, McGraw-Hill Education. Published in 2014. Its Global Equities Momentum (GEM) holds the S&P 500 or the MSCI ACWI ex-US, whichever had the higher 12-month return, when the S&P 500's 12-month return beat bills', and US aggregate bonds otherwise, rebalanced monthly. The book is paywalled, and its sample end could not be read, so the split for the out-of-sample check is at its publication year, 2014.
- Antonacci, "Risk Premia Harvesting Through Dual Momentum", Journal of Management & Entrepreneurship 11(1), 27–55 (2017), first posted on SSRN in 2012 (abstract 2042750). SSRN, Alpha Architect and the journal's repository all refused the fetch, so its text was not read.
- The rule above was read from a secondary source that could be read: Fuchsloch, *A time-series and cross-sectional momentum strategy: Dual momentum applied from a South African perspective*, University of Cape Town dissertation. It states that GEM "first analyses absolute momentum to see whether the investor wants to be invested in stocks or bonds; if the investor is going to be in stocks, then he uses relative momentum to tell whether to be in U.S stocks (i.e., S&P 500) or non-U. S stocks (i.e., MSCI ACWI ex U.S)", with a 12-month look-back, "re-evaluated monthly".
- Related units here: `etf-momentum` (monthly, top 2 of five ETFs by 252-day return, no absolute filter) and `bond-etf-risk-adj-momentum`. No unit here holds EFA on a momentum rule.

## The exact rule

- Tickers: IVV and EFA, both held. EFA (MSCI EAFE, developed markets outside North America, from 2001) is the proxy for the MSCI ACWI ex-US, which also holds emerging markets and Canada.
- Each day, the rule reads each ticker's return over the last `lookback` = 252 daily bars.
- When IVV's 252-day return is above `zero` = 0, it holds the `holdings` = 1 ticker with the higher 252-day return, all in.
- Else it holds nothing, so the book earns the bill rate.
- Benchmark: IVV bought and held.
- Source: `cite: Antonacci (2014)`, `published: 2014`.

Two changes from GEM, both because the grammar or the draw needs them:

- The absolute filter compares IVV's return with 0, not with bills' 12-month return. With bill rates near 0 from 2009 to 2021, the two differ little. When bills paid 5%, as in 2007 and 2023, the filter here is looser.
- The risk-off asset is bills, not aggregate bonds. The draw is in equities, and bills keep the test on the equity signal alone.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above IVV's from 2002 to 2026, with a maximum drawdown under half of IVV's (about 55% in 2008–2009). The edge comes mostly from leaving stocks in 2008. Non-US leadership from 2003 to 2007 adds a little.
- **Refuted:** a Sharpe ratio at or below IVV's, or a drawdown not much smaller than IVV's. Also refuted if the gain after 2014 is not above 0: US stocks led for most of 2010–2024, so the relative leg may add nothing, and whipsaws in 2018, 2020 and 2022 may cost more than the falls they avoided.
