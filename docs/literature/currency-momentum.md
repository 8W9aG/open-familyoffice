# Currency Momentum Strategies

**Citation.** Lukas Menkhoff (Leibniz Universität Hannover), Lucio Sarno (Cass Business School, City University London, and CEPR), Maik Schmeling (Hannover) and Andreas Schrimpf (Bank for International Settlements). "Currency momentum strategies". *Journal of Financial Economics* 106(3), 2012, pp. 660–684. [doi.org/10.1016/j.jfineco.2012.06.009](https://doi.org/10.1016/j.jfineco.2012.06.009). The journal details come from Crossref. A longer working version, which the authors say a shorter *JFE* version comes from, is in [City's open repository](https://openaccess.city.ac.uk/id/eprint/3296/). Spot and forward rates with bid and ask quotes come from BBI and Reuters through Datastream, and country risk from the ICRG. The authors thank the ESRC, the DFG and CREATES for funding. No code or data is shared.

**Status.** **Planned.** A currency momentum strategy needs the FX spot rates and short rates that #656 would register, and an FX venue in the cost model. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the working version in City's repository, 88 pages with appendices, which may differ from the shorter published version. I extracted its text and read Sections 3, 4.1 to 4.4, 5.1 and 5.3 to 5.5. I read Tables 1, 4, 5, 8, 9 and A.12 to A.14 in full. I didn't read Sections 4.5, 5.2 and 6 closely, and didn't see the figures.

## Summary

**Claim.** Currencies with high returns over the last 1 to 12 months beat those with low returns over the next month. The gap is up to 10% a year before costs. The strategy is nearly uncorrelated with carry. But the gain is concentrated in minor currencies with high costs, high idiosyncratic volatility and high country risk. So limits to arbitrage keep it from being easily exploited.

**Method.**

- **Data.** End-of-month spot and 1-month forward rates against the US dollar, with bid and ask quotes, for 48 currencies, January 1976 to January 2010. At most 40 are in the sample at once, and the 16 longest go back to 1976.
- **Portfolios.** At the end of each month, currencies are sorted on their excess return over the past $f$ months into six equal-weighted portfolios. Each is held for $h$ months, with $f$ and $h$ each 1, 3, 6, 9 or 12. The strategy, MOM(f,h), is long the top sixth and short the bottom sixth, so it is dollar-neutral.
- **Costs.** The full quoted bid-ask spread, charged on entry and exit, and also 75% and 50% of it. The authors say quoted spreads are "too high" against effective spreads, so the full spread gives a lower bound.
- **Tests.**
  - selection among 144 strategies on their own lagged returns.
  - comparisons with moving-average rules and with carry.
  - double sorts on idiosyncratic volatility and on country risk.
  - a subsample of 15 developed currencies.

**Findings, as the source reports them.** Annualised, January 1976 to January 2010.

| Setting | Number | Value |
| --- | --- | --- |
| MOM(1,1), all currencies, before costs (Table 1) | excess return, t-statistic | 9.46%, 5.31 |
| MOM(1,1), before costs | Sharpe ratio | 0.95 |
| MOM(12,1), before costs | excess return | 6.16% |
| MOM(1,1), full quoted spread (Table 8) | net excess return, t-statistic | 3.92%, 2.20 |
| MOM(1,1), 50% of the quoted spread (Table 9) | net excess return | 6.64% |
| MOM(12,1), full quoted spread | net excess return, t-statistic | 1.40%, 0.74 |
| MOM(1,1) | turnover a month | over 70% |
| MOM(1,1) and carry, long-short portfolios (Table 5) | correlation | 0.04 |
| MOM(1,1) and carry (Table 4) | skewness | 0.06 and −0.69 |
| July 2007 to June 2009 | MOM(1,1) and carry, mean a month | 0.80% and −0.05% |
| MOM(1,1), low and high idiosyncratic volatility | excess return | 3.97% and 8.09% |
| MOM(1,1), 15 developed currencies, before costs (Table A.12) | excess return, t-statistic | 3.83%, 2.72 |
| MOM(1,1), 15 developed currencies, full quoted spread (Table A.13) | net excess return, t-statistic | 0.79%, 0.44 |
| MOM(1,1), developed currencies, 1992–2010, before costs (Table A.14) | excess return, t-statistic | 1.56%, 1.04 |

## Where the claims go beyond the evidence

**The headline is gross, and the best cell is chosen.** The "up to 10%" is the best of 25 strategies before costs. The authors' own selection test, ranking 144 strategies on their past returns, gives 7.67% before costs. After the full quoted spread, most strategies with holds of 3 months or more aren't significant.

**The paper's own summary is two-sided.** Section 4.2 concludes that "it should have been possible for an investor to exploit momentum strategies in real time". Section 5.5 concludes that the developed-currency returns are "basically non-existent after transaction costs". Both hold, for different universes: the first is all 48 currencies, the second the liquid ones.

**Minor currencies carry other risks.** The gain comes from high-risk countries, where capital controls and non-convertibility are possible. The authors check this in Section 6.1, by dropping currencies with capital controls (Table 12). A backtest on quoted prices can't show a currency that couldn't be traded at that price.

**Credit.** The authors report the full table of strategies, the results after costs, the developed-currency subsample in which the effect disappears, and the turnover. Their title result is a lower bound only for costs, and they say so.

## Use in this repo

**Where the return comes from (point 1).** It comes from currencies with high idiosyncratic volatility and high country risk. Momentum among low-risk currencies isn't significant (Table 11). The registry's free FX data are the two Yahoo pairs and, if #656 lands, FRED's developed currencies. That is the universe in which the paper finds the least.

**What is left on liquid pairs (point 2).** On the 15 developed currencies, MOM(1,1) earns 3.83% before costs and 0.79% after the full quoted spread, with a t-statistic of 0.44 (Table A.13). From 1992, it earns 1.56% before costs, which isn't significant. `fx-liquidity.md` adds that interdealer spreads on liquid pairs are smaller than quoted spreads. But a broker's spread for this project is wider, and crisis spreads are about twenty times wider. So for the project, the honest prior for currency momentum on liquid pairs is close to zero after costs.

**A separate bet from carry (point 3).** The long-short portfolios have a correlation of 0.04, and carry has negative skew where momentum has none. In 2007 to 2009, momentum gained while carry lost. So the two are different bets on returns. But the two hold the same currencies, and their matching single portfolios are correlated 0.63 to 0.87 (Table 5). The independence code (`open_familyoffice/evaluation/stats/independence.py`, #325) counts common factors, so it can tell two long-short bets apart while they share their legs. The pool score's crash tests (`crash.py`) then show whether they also lose together.

**Decay after publication (point 4).** The sample ends in January 2010, before the paper was published. The paper can't show its own decay. The two decay reviews in this repo give a prior:

- **`post-publication-decay.md`** (McLean & Pontiff): US stock predictors earn 58% less after publication.
- **`strategy-decay.md`** (Falck et al.): about half of their Sharpe ratio, and more for papers published later.

Both are for equities, so applying them to currency momentum is my step, not theirs. A strategy here should halve the paper's net return before it is the expected return in a verdict.

**No strategy issue yet.** On the evidence in Table A.13, a currency momentum strategy on the repo's free developed-currency data would likely fail the verdict after costs. So I haven't opened an issue for one. If #656 registers the data, the same harness run that tests carry can test MOM(1,1) as a second trial, at little extra cost.
