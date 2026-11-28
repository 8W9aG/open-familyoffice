# Expected Returns

**Citation.** Antti Ilmanen, who describes himself as formerly of the Bank of Finland, Salomon Brothers and Citigroup, and Brevan Howard. *Expected Returns: An Investor's Guide to Harvesting Market Rewards*. Wiley, 2011. ISBN 978-1-119-99072-7. A foreword by Cliff Asness of AQR Capital Management. A survey of the long-run evidence on about a dozen premia, and on how to forecast and combine them. **A disclosure that bears on it:** Ilmanen was a hedge-fund trader and strategist at Brevan Howard, a firm that harvests these premia.

**Status.** **Planned.** Its fully stated rules for currency carry, trend following and value are candidates for #425. Its warning about crash-risk premia shows a gap in the stress report, which #557 closes.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, a reflowed ebook of 1,010 pages with a text layer. Four subagents read the whole text, one quarter each. I checked the key quotes and every number in the findings against the text. Almost every table and figure came through as a caption only, so their values weren't read. That includes Table 2.1, the book's summary of all premia. The numbers below are those the prose repeats. Equations came through garbled. I ran one check by computation, described below.

## Summary

**Claim.** Investors should harvest excess returns from many sources, not the equity premium alone. Value, carry, momentum, illiquidity and volatility selling "have enhanced long-run returns in the past", and should keep doing so "in a time-varying fashion".

**Method.** A survey, with Ilmanen's own simulations on monthly data, mostly from 1990 to 2009, and longer histories where they exist.

- **Part I.** Historical returns, and the rational and behavioural theories of expected returns. It covers bad-times risk, co-skewness, limits to arbitrage and the peso problem.
- **Part II, twelve cases.** The equity, bond, credit and alternative premia. Then four styles: value, currency carry, commodity momentum and trend, and volatility selling. Then four factors: growth, inflation, liquidity and tail risk.
- **Part III.** Forward-looking measures, the meaning of carry, surveys, tactical forecasting, seasonal and cyclical patterns, secular trends, and how to combine premia.
- **Appendix B.** The rules of the style proxies:
  - **Value:** book-to-price and three other ratios.
  - **Momentum:** the past year, excluding the last month.
  - **Currency carry:** each week, buy the three G10 currencies with the highest short rates and sell the three lowest, weighted 50/30/20.
  - **Trend:** long or short each future as its price is above or below its 12-month moving average.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| G10 currency carry, weekly, 1983–2009, before costs | excess return, volatility, Sharpe ratio | 6.1%, 10.5%, 0.61 |
| The same | drawdowns | −36% in 2008, −28% in 1993, −26% in 1986 |
| US value premium (HML), 1926–2009 | compound premium, Sharpe ratio | 4.1%, 0.39, the equity premium's Sharpe ratio |
| Commodity trend, nine futures, 12-month moving average, 1990–2009, before costs | excess return, volatility, Sharpe ratio | 11%, 14%, 0.8 |
| Index volatility selling, mid-2007 to end of 2009 | long-run Sharpe ratio | "sunk from 1.3 to 0.4" |
| Global equities, 1900–2009 | real compound return | 5.4%, 3.7% above long bonds |
| Investment-grade credit over Treasuries, longest histories | premium | 0.2% to 0.5% a year |
| Hedge funds, TASS 1995–2009, live funds against all funds after backfill | return | 14.3% against 7.6% |
| Four style composites, 1990–2009, paper returns | Sharpe ratio | 1.2, against their average of 0.6 |
| Carry and trend in the 15 worst equity months since 1985 | months with a gain | carry lost in 11, trend gained in 13 |

## Where the claims go beyond the evidence

**Most style returns are paper returns, and the book disagrees with itself on their costs.** A note in Chapter 28 says that "Estimated trading costs, but not fees, have been subtracted from returns on style proxies". Appendix B says that "no trading costs have been subtracted from any of the strategy style returns". The Sharpe ratio of 1.2 for the style composite, and the "SRs near one" for carry and trend, depend on which is true.

**Every predictive correlation is in sample.** Ilmanen says so himself: his correlations are "based on an in-sample fit and arguably overstate the investment value". He cites Welch and Goyal (2008) once, in a note, as "a skeptical view", beside Campbell and Thompson's more positive one. He reports no out-of-sample test of his own, and declines to quantify timing gains "because overfitting and uncertain trading costs make any estimates highly uncertain". But his summary answers "Timing? Yes".

**Simulations beat live records by a wide margin.** His commodity trend strategy has a Sharpe ratio of 0.6 to 0.8, while trend-follower indices "reveal much lower SRs (below 0.5)". The Mount Lucas index has 0.3 over the same years. Net-of-fee CTA indices have 0.2 to 0.5. The hedge-fund evidence shows the same gap: 14.3% for live funds falls to 7.6% once dead funds and backfill are counted.

**Small errors.**

- The commodity trend Sharpe ratio is 0.8 in the text but "my strategy's 0.6" in a note, over the same years.
- "Doubling your money takes… 16 years at 4%" should be 18 by the rule of 72, or 17.7 exactly.
- A figure caption gives the Hallowe'en halves as "November–May and April–October", where the text gives November–April and May–October.

**Credit.** The book is plain about its limits.

- It names the peso problem for volatility selling and carry.
- It says Sharpe ratios mislead for strategies that sell crash insurance.
- It says simulated returns "likely overstate future prospects".
- It adjusts the past for the windfall of falling yields: US Treasuries' Sharpe ratio falls from 0.53 to 0.32.

## Use in this repo

**My check: currency carry on free data, before and after the book.** I ran the book's G10 rule on FRED's 3-month interbank rates and monthly-average exchange rates. It ranks the ten currencies at each month end, then goes long the top three and short the bottom three, weighted 50/30/20.

- **1983–2009:** a Sharpe ratio of 0.69 and a worst drawdown of −32%. The book has 0.61 and −36%. My volatility is lower, 7.5% against 10.5%, because monthly averages smooth the rates.
- **2010 to September 2026:** the Sharpe ratio fell to 0.36, with a return of 2.0% a year and a worst drawdown of −17%.
- **Caveats:** the yen's and franc's rates start late in FRED, so 241 months ranked fewer than ten currencies. No cost is charged.

The premium held up after publication, at about half its earlier Sharpe ratio. That is the decay `post-publication-decay.md` expects.

**Which premia the repo can build now, monthly or quarterly.**

- **The equity, term and credit premia:** from ETFs on Yahoo (SPY, TLT, LQD, HYG) and FRED's yields and spreads. The French library gives the market factor.
- **Currency carry:** from FRED's rates and exchange rates, as my check shows. Forwards would remove the gap between interbank rates and the forward points.
- **Trend:** the 12-month moving-average rule on ETFs for equities, bonds, gold and commodities.
- **Value and momentum:** the French library's US factors as benchmarks. A traded version would come from Yahoo's stocks, with its survivorship bias, and value needs fundamentals (#473).
- **Volatility selling:** only where optionsDX has chains.
- **Not yet:** the commodity roll, which needs the futures curve (Norgate or Databento, both paid), and illiquid alternatives.

**Crash-risk premia and the harness's downside metrics.** Ilmanen's point is that volatility selling, carry and credit earn their premium by losing in bad times. A Sharpe ratio measured between crashes overstates them: volatility selling went from 1.3 to 0.4 in one autumn. `metrics.py` has the Sortino ratio, CVaR and the maximum drawdown with their errors. These see a crash only if the sample holds one. The stress report shows the 1998, 2008–09 and 2020 windows, but it skips any window outside the backtest without saying so. #557 makes the record say which windows a backtest covers. Then a crash-risk strategy tested from 2010 to 2019 can't look safe without a warning.

**Timing, against Welch and Goyal.** The book agrees with `welch-goyal-equity-premium.md` more than its summary suggests. Its predictors are in sample, it calls timing "not easy", and it advises "moderation". #551's prevailing-mean baseline and out-of-sample R² are the test that its timing signals never got.

**What it adds to the pages already here.**

- **`carry.md`:** the cross-asset composite, and the point that carry pays across countries more than within one.
- **`quantitative-momentum.md`:** the cross-asset trend rule, and evidence that trend gains in bad times.
- **`goldman-roll.md`:** the roll as commodity carry. The S&P GSCI's roll took 8% a year in the 2000s.
- **Credit:** most of the credit spread leaks away from index investors, who are forced to sell fallen angels.
- **`optimal-versus-naive-diversification.md`:** an equal-volatility mix of uncorrelated styles doubles the Sharpe ratio of its parts on paper. That is the fundamental law, so it holds only if the parts' paper returns are real.
