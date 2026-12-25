# Value and Momentum Everywhere

**Citation.** Clifford S. Asness (AQR Capital Management), Tobias J. Moskowitz (Chicago Booth and NBER, and a consultant to AQR) and Lasse Heje Pedersen (NYU Stern, Copenhagen Business School, AQR, CEPR, FRIC and NBER). "Value and Momentum Everywhere". *Journal of Finance* 68(3), June 2013, pp. 929–985. [doi.org/10.1111/jofi.12021](https://doi.org/10.1111/jofi.12021). The authors' copy is at [docs.lhpedersen.com](http://docs.lhpedersen.com/ValMomEverywhere.pdf). The authors first submitted it on 26 June 2009, and the journal received the final version on 20 December 2012. The editor was Campbell Harvey. The issue's citation is correct. Disclosure: "AQR Capital invests in, among other things, value and momentum strategies." The Internet Appendix holds the deciles, the ex ante volatility scaling and other checks. I did not read it.

**Status.** **Planned.** #425 lists "value and momentum combined" as a candidate strategy, and this page gives its rule. No code in the repo uses it yet.

**Read.** Read on 2026-11-28 from the published PDF on Pedersen's site, 57 pages, extracted with `pdftotext`. Two subagents read the whole text, one half each. I checked 31 of their quotes and table rows against the text, and all of them matched. The figures came through as scattered labels, so I use no number that appears only in a figure. Equations 1 and 2 lost their summation signs, and I rebuilt them from the prose. I did not read the Internet Appendix.

## Summary

**Claim.** Value and momentum earn return premia in eight markets and asset classes. Value strategies correlate with each other across the classes, and so do momentum strategies. Value and momentum correlate negatively with each other, within and across classes. The authors read this as a common global risk, which funding liquidity explains only in part.

**Method.**

- **Markets**, monthly to July 2011:
  - stocks in the US and the UK from 1972, and in continental Europe and Japan from 1974. Each universe is the largest stocks that make up 90% of the market's capitalisation, about the largest 17% of US firms.
  - 18 developed country equity index futures from 1978.
  - 10 currencies from 1979.
  - 10 government bond markets from 1982.
  - 27 commodity futures from 1972.
- **Momentum**, the same in every class: the past 12 months' return, with the most recent month skipped. The authors keep the skip in every class, although momentum outside stocks is stronger without it.
- **Value:**
  - stocks: book to market, with the book value lagged 6 months and the market value current.
  - country indices: the previous month's book to market of the MSCI index.
  - commodities: the log of the average spot price 4.5 to 5.5 years ago over today's price.
  - currencies: the same five-year spot change, less the change in relative CPI. The paper calls it "the 5-year change in purchasing power parity."
  - bonds: the five-year change in the 10-year yield.
- **Portfolios.** Each month, the authors rank the assets in a class on the signal.
  - Three portfolios hold the low, middle and high thirds. Stocks in them are value-weighted, and other assets are equal-weighted. This gives 48 test portfolios.
  - The factor weights each asset by its rank minus the average rank. A scale factor makes it one dollar long and one dollar short.
  - The combination is 0.5 times the value return plus 0.5 times the momentum return.
  - The global portfolios weight each market by the inverse of its volatility over the full sample. The authors say that "ex ante rolling measures of volatility and covariances yields similar results."
- **Tests.** t-statistics of means, and alphas against each class's own market index. Correlations use quarterly returns, with an F-test at 5%. The authors test a three-factor model of the global market, value everywhere and momentum everywhere, with GRS and Fama–MacBeth regressions.

**Findings, as the source reports them.** All returns are gross of costs and in excess of the 1-month T-bill.

| Setting | Measure | Number |
| --- | --- | --- |
| Table I, factor portfolios, Sharpe ratio, value / momentum / 50-50 combination | US stocks | 0.26 / 0.45 / 0.86 |
| The same | UK stocks | 0.38 / 0.48 / 1.07 |
| The same | Europe stocks | 0.54 / 0.75 / 1.20 |
| The same | Japan stocks | 0.77 / 0.13 / 0.88 |
| The same | country indices | 0.60 / 0.63 / 1.00 |
| The same | currencies | 0.44 / 0.32 / 0.69 |
| The same | government bonds | 0.07 / 0.17 / 0.20 |
| The same | commodities | 0.31 / 0.51 / 0.77 |
| The same | all classes together | 0.72 / 0.74 / 1.59 |
| Table I, all classes, factor | mean excess return a year, value / momentum / combination | 4.6% / 5.4% / 6.8% |
| Table I, correlation of value and momentum, factor | US stocks / all classes | −0.65 / −0.60 |
| Table II, quarterly, average correlation of each market with the other markets | stock value / stock momentum | 0.68 / 0.65 |
| The same | nonstock value / nonstock momentum | 0.07, not significant / 0.21 |
| Table I, Panel C, bonds, other value measures, factor Sharpe ratio | real yield / composite of three measures | 0.70 / 1.10 |
| Table VI, three-factor model on the 48 portfolios | GRS F / average absolute alpha a month | 2.66, p = 0.000 / 0.18% |
| The same, the Fama–French four-factor model | GRS F / average absolute alpha a month | 6.70 / 0.35% |
| Table VII, Sharpe ratio, value / momentum / combination | 1972 to 1991 | 0.78 / 0.90 / 1.40 |
| The same | 1992 to 2010 | 0.68 / 0.71 / 1.43 |
| Table VII, average correlation, value with value / momentum with momentum / value with momentum | 1972 to 1991 | 0.31 / 0.46 / −0.44 |
| The same | 1992 to 2010 | 0.71 / 0.77 / −0.63 |

Funding liquidity shocks load negatively on value and positively on momentum. With global measures, the funding factor's coefficient is −0.0094 (t = −4.74) for value and 0.0112 (t = 3.58) for momentum (Table IV, Panel B). The authors say "the 50/50 equal combination of value and momentum is essentially immune to funding shocks." In Fama–MacBeth regressions, a funding liquidity beta earns 24 basis points a month (Table V).

**Costs and shorting.** Section V gives no cost, turnover or capacity figure. The authors write: "Like most academic studies, we focus on gross returns." The strategies "are all naively rebalanced exactly monthly no matter what the expected gain per amount traded." For costs and shorting, they cite other papers.

## Where the claims go beyond the evidence

**Every return is gross.** The paper reports no net Sharpe ratio, no turnover and no capacity. It argues that its large-cap universe and its futures keep costs low, but it measures neither. A monthly rebalance of a rank-weighted portfolio of every name trades a lot.

**The global weights use the whole sample.** Each market's weight is the inverse of its volatility over 1972 to 2011, which no one knew in 1972. The authors say that rolling estimates give similar results, but that check is only in the Internet Appendix.

**The best combination number comes from that weighting.** The all-class combination's Sharpe ratio of 1.59 is the factor version with ex post weights. The text quotes 1.45, and Table I has 1.42 and 1.59. The text and the tables also disagree elsewhere. The three-factor model captures 84% of the covariation in the text and 74% in Table VI. A momentum Sharpe ratio is 0.99 in the text and 0.77 in Table VII.

**Bonds don't work with the stated measure.** Bond value has a Sharpe ratio of 0.07. Other measures raise it to 0.70 and 1.10, but the authors chose those measures after the first one failed. The authors state the weak bond result themselves.

**One choice of universe, after an earlier one.** "A previous version of this paper used a broader and less liquid set of stocks that exhibited significantly stronger value and momentum returns." The published version is the more conservative of the two, which is to the authors' credit. It is still a second look at the same data.

**No correction for the number of tests.** Eight markets, two signals, the combination, the three portfolios and several measures give many t-statistics, with no correction. Most headline t-statistics are well above 3, so the main result would survive one. Japan momentum (t = 0.81) and bonds would not.

**The GRS test rejects the model.** It rejects the three-factor model on every set of test assets, at p = 0.000. The authors state this, and they say that liquidity "leaves much to be explained."

**Nothing after 2011.** The sample ends in July 2011. Table VII's two halves show little decay to 2010, but the paper can't say what happened after its own publication.

## Use in this repo

**The strategy rule, for #425.** A strategy unit (`open_familyoffice/strategies/`) can state the rule as the paper does:

- **Signal:** the 12-month return with the last month skipped. For value, use the class's own measure from the Summary.
- **Universe:** one class at a time, such as US large caps, or a basket of currencies.
- **Rebalance:** at each month end, with a one-month hold.
- **Sizing:** rank minus the mean rank, scaled to equal long and short sides. Combine as 0.5 value plus 0.5 momentum.

`select` in `open_familyoffice/strategies/__init__.py` refuses a target whose absolute weights sum to more than 1. So the repo's version is 50 cents long and 50 cents short, half the paper's size. That halves the return and keeps the Sharpe ratio before costs. The financing charge (#554) then applies the borrow fee to the short half.

**What free data can build.** The registered free datasets cover only part of the eight classes:

- **US stocks, momentum:** Yahoo gives the prices, but its universe has no delisted names (`registry/datasets/yahoo-finance.yaml`). The survivorship check would warn, as for `quantitative-momentum.md`.
- **US stocks, value:** book equity comes from `sec-xbrl`, but only from about 2009. The dataset also has no shares outstanding, so it can't give the market value. A ten-year test can't start before about 2019.
- **Country indices:** Yahoo's country ETFs give momentum from the 1990s. No free dataset gives a country's book to market.
- **Currencies:** FRED should carry daily spot rates and monthly CPIs for most of the ten currencies, which give both signals. The returns also need each country's short rate, which FRED should carry for most of them. This is the most complete free build. The series must be checked before #425 relies on them.
- **Bonds:** FRED should carry the 10-year yields that give the value signal. A bond's return would have to come from yield changes and a duration estimate. Bond ETFs cover few countries.
- **Commodities:** Yahoo's continuous futures give no stated roll. `carry.md` argues that a future's return must come from traded contracts, which Norgate gives on a paid plan (#221).
- **A benchmark:** the French library's `mom` and `ff3.HML` give the US factors from 1926. They are a paper return, not a traded one.

So the first build is a currency strategy from FRED, or US stocks with the survivorship warning. Neither tests "everywhere".

**One bet, not many (#325).** Stock value correlates 0.68 with value in the other stock markets, and stock momentum 0.65. So value strategies in four stock markets are close to one bet, and `independence.py` would count a common factor. A family of such strategies is still as many trials as it tried. #325's rule holds: pass `dsr_trials`, not the factor count, as the DSR's N. Across classes, the correlations are weaker. Nonstock value correlates only 0.07 with itself across classes. A cross-class book diversifies more than a cross-country one.

**A first portfolio (#299).** The combination's correlation of about −0.6 is the reason to hold both. `portfolios.py` can hold a value strategy and a momentum strategy at a weight of 0.5 each, and the nets of their trades would cut the turnover. The tearsheet's contributions to risk would show the hedge directly.

**Compared with Gray and Vogel (#122).** The momentum signal is the same 12-1 return. `quantitative-momentum.md` holds about 50 US stocks, long only, rebalanced each quarter, with a filter for smooth paths. This paper holds every name in the universe, long and short, by rank, each month. It has no filter and no concentration. Its US momentum Sharpe ratio of 0.45 gross is the generic baseline that the book's enhancements must beat.

**Compared with carry.** The same authors' carry paper (`carry.md`) is the third signal for the same markets. This paper doesn't use carry. Its currency value measure strips out the interest differential, so it is a different bet from currency carry. Both papers weight markets by full-sample volatility. A strategy here must use a trailing estimate, as `carry.md` says.

**The benchmark (#261).** The strategy is long-short with no net exposure, so buy-and-hold of the class is the wrong comparison for its return. The paper's comparison is the excess return over the T-bill, and the alpha on the class's market index. The harness's `excess_sharpe` (`open_familyoffice/costs/cash.py`) gives the first. The verdict should report both #261 benchmarks and the excess Sharpe ratio, and say which one the strategy must beat.

**Trials to count (#7).** These choices count as trials in the ledger:

- each market, and each value measure (bonds alone have four).
- skipping the last month or not.
- terciles or rank weights, and equal or value weights.
- full-sample or trailing volatility weights, and the weight of the combination.

The paper chose most of these in advance, but it changed the universe once. A repo run that tries the four bond measures has four trials, not one.

**Decay (#65).** Fama and French published value in 1992, and Jegadeesh and Titman published momentum in 1993. From the first half to the second, 1992 to 2010, value's Sharpe ratio fell from 0.78 to 0.68. Momentum's fell from 0.90 to 0.71. The combination held at 1.43. `post-publication-decay.md` predicts a fall of about 58% in the average published stock signal. A repo run should report the result after 2011 apart, because this paper has no data for it.

**Crashes (#219).** The combination is not crash-proof. `efficiently-inefficient.md` gives a loss of "about 25%" in four days of August 2007 for value and momentum in US large caps, scaled to 6% volatility. The question to add that window to `stress.CRISES` is open on that page. The financial crisis window is already in `stress.CRISES`.

**AQR's factors as a benchmark (#602).** AQR's data library publishes this paper's factor returns, monthly from 1972. Its terms forbid publishing them without AQR's written consent. The maintainer decided on 2026-11-29 to register them with `publish: derived`: the values stay private, and the site shows only results computed from them. The `aqr-data-library` dataset reads them as `vme.VAL`, `vme.MOM` and one column for each market. They are a paper return, gross of costs, built with the same full-sample weights.
