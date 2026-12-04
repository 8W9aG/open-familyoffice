# Dual momentum between US and non-US stocks, read each day

Draw `draw-1204071743`: an explore draw for a daily strategy in the equity market. This thesis was written before any test.

## In brief

- **Claim:** Antonacci's dual momentum on US and non-US stocks, read each day, earns more per unit of risk than the S&P 500.
- **Rule:** Each day, when IVV's 252-day return is above 0, hold the better of IVV and EFA over 252 days, else bills.
- **Result:** Sharpe +0.51 against IVV's +0.44 from 2001 to 2026, with a drawdown of 26% against 55%; candidate.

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

## The test

`uv run python scripts/backtest.py us-intl-dual-momentum-daily`, one trial, on Yahoo's daily closes of IVV and EFA from 2001-05-23 to 2026-12-03 (6,421 days). EFA's issuer-quoted spread of 1 bp (iShares' 30-day median, read on 2026-12-04) holds from 2024-01-01, as for GLD and HYG. Before then, both funds pay the harness's estimate from daily ranges.

## The result

The verdict is **candidate** (`backtests/us-intl-dual-momentum-daily.json`).

| | The rule | IVV bought and held |
| --- | --- | --- |
| Return a year | +8.0% | +8.7% |
| Volatility | 13.4% | 18.8% |
| Sharpe ratio | +0.51 | +0.44 |
| Maximum drawdown | −25.9% | −55.4% |

- It holds stocks 77% of the days, and its beta to IVV is 0.45. Costs take 19% of its Sharpe ratio before costs, within Carver's limit of a third.
- The deflated Sharpe ratio is 0.994 over 1 trial, and StepM rejects a zero alpha.
- Its mean excess over IVV after costs and tax is below 0 (−0.0098% a day): it earns less than IVV, with much less risk. So the "excess after costs and tax" check fails, as does the excess over SPY, a warning.

**The thesis held over the whole sample:** the Sharpe ratio is above IVV's and the drawdown is under half of IVV's.

**It did not hold after the source.** Split at the end of 2014, the year the book was published:

| | Sharpe, the rule | Sharpe, IVV | Mean excess a day |
| --- | --- | --- | --- |
| 2001–2014 (3,423 days) | +0.71 | +0.35 | +0.0098% |
| 2015–2026 (2,998 days) | +0.57 | +0.77 | −0.0236% |

Before 2015, leaving stocks in 2008 and holding EFA in the mid-2000s doubled IVV's Sharpe ratio. After it, US stocks led almost throughout, so the relative leg mostly held IVV, and the absolute filter cost more in the sharp falls that recovered (2018, 2020, 2022, 2025) than it saved. This is the refutation that the thesis named: the edge after the source is below 0.

## What it did without

- **EFA in place of the MSCI ACWI ex-US.** EFA has no emerging markets and no Canada. ACWX (from 2008) or VEU (from 2007) would track GEM's index, but would cut the sample by six years.
- **Bills in place of aggregate bonds** when the filter is off. GEM holds bonds, which gained in 2008 and 2020 and lost in 2022.
- **A filter against 0, not against bills.** The grammar can't read bills' cumulative return over 252 days as a series.
- **Range-estimated spreads before 2024** for EFA and before 2001-04-09 for IVV.
- **No month-end variant was run** in this draw, so how much the daily read gains or loses against GEM's monthly one isn't measured.

## Datasets wanted

Recorded under `wanted` in the YAML: MSCI ACWI ex-US index history, for GEM's own non-US leg back before 2001.

## Literature

- Issue #1927: review Antonacci (2014) and (2017) from open sources.
