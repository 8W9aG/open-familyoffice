# Betting Against Beta

**Citation.** Andrea Frazzini (AQR Capital Management) and Lasse Heje Pedersen (Copenhagen Business School, NYU and NBER), as the working paper gives them. "Betting against beta". *Journal of Financial Economics* 111(1), 2014, pp. 1–25. [doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005). Working paper: [NBER w16601](https://www.nber.org/papers/w16601), December 2010, revised in December 2011 and December 2013. The journal details come from Crossref. The front page states that "the authors are affiliated with AQR Capital Management". It adds that the firm "may apply some of the principles discussed in this research in some of its investment products". The data come from CRSP, Compustat Xpressfeed Global, Barclays Capital and Credit Suisse. The futures come from "the internal pricing data maintained by AQR". All of these need licences or are private. No code is shared, and no funding is stated.

**Status.** **Planned.** #588 would build a BAB strategy and put it through the harness, after financing and borrow fees. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-28 from the NBER working paper of December 2010, 71 pages. A subagent read only the NBER abstract page, so I extracted the PDF's text and read it myself. I read the introduction, Sections II to VI, Tables I to IX, and Appendix Tables B5 to B7 in the source's own text. The model's equations came through garbled, so I have the propositions only as the text states them. I didn't read the figures, Tables X and XI in detail, or Tables B1 to B4 and B8 to B9. I didn't read the 2014 journal version. Its beta estimator and its numbers differ, so every number below is the 2010 working paper's.

## Summary

**Claim.** Some investors can't use leverage, and others face margin limits. So investors who want more risk buy high-beta assets instead of levering low-beta ones. High-beta assets then earn less per unit of risk. A factor that is long levered low-beta assets and short de-levered high-beta assets (BAB) earns a positive risk-adjusted return in every asset class studied. When funding tightens, betas compress toward 1 and BAB loses.

**Method.**

- **Beta.** A rolling regression of an asset's excess return on the market's, on one year of daily data with at least 200 days. Monthly data use three years, with at least 12 months. Following Dimson (1979), beta is the sum of the slopes on the current market return and five daily lags (one monthly lag).
- **Shrinkage.** The estimate is shrunk halfway toward 1: $\hat\beta_i = 0.5\,\hat\beta_i^{TS} + 0.5$. "The common shrinkage does not change the ranks", but it sets the hedge ratios.
- **The factor.** Each month, rank the assets by beta, within each country for stocks. Split them into a low-beta and a high-beta half. Weight each half by the ranked betas, and rescale each to a beta of 1 at formation. BAB is long the low half and short the high half, with positions in the risk-free asset to make it zero-cost.
- **Its size.** "On average the U.S. stock BAB factor is long \$1.5 worth of low-beta stocks … and short \$0.7 worth of high-beta stocks".
- **The data.**
  - US stocks: all CRSP common stocks, 1926–2009.
  - Global stocks: 19 other MSCI developed markets, 1984–2009, against local MSCI indices.
  - Treasuries: the CRSP Fama bond portfolios, 1952–2009.
  - Credit: Barclays credit indices from 1973.
  - Futures and forwards: AQR's own data from 1963.
  - Excess returns: over the one-month T-bill.
- **The tests.** Alphas against the CAPM and against three-, four- and five-factor models. The fifth factor is Pástor and Stambaugh's liquidity factor, available only from 1968 to 2008. Funding conditions are proxied by the TED spread, from 1984.

**Findings, as the source reports them.** Monthly percent, before any cost, with t-statistics in brackets. Sharpe ratios and volatilities are annual.

| Setting | Number | Value |
| --- | --- | --- |
| US stocks, BAB, 1926–2009 (Table III) | excess return, volatility, Sharpe ratio | 0.71 [6.76], 11.5%, 0.75 |
| The same | CAPM, 3-, 4-, 5-factor alpha | 0.69 [6.55], 0.66 [6.28], 0.55 [5.12], 0.46 [2.93] |
| The same, beta deciles | Sharpe ratio, lowest to highest beta | 0.65 to 0.31 |
| Global stocks, BAB, 1984–2009 (Table IV) | excess return, Sharpe ratio | 0.72 [3.79], 0.79 |
| The same | 4-factor alpha | 0.45 [2.47] |
| By country (Table V) | positive Sharpe ratio, significant | 18 of 19, 9 of 19 |
| US Treasuries, BAB, 1952–2009 (Table VI) | alpha, Sharpe ratio | 0.16 [6.27], 0.85 |
| US credit indices, BAB (Table VII) | alpha, Sharpe ratio | 0.13 [4.91], 0.88 |
| Equity index futures, BAB (Table IX) | excess return, Sharpe ratio | 0.78 [2.90], 0.51 |
| Country bonds, FX, commodities (Table IX) | Sharpe ratio | 0.22, 0.31, 0.22 |
| All assets, equal risk at 10% volatility (Table IX) | alpha, Sharpe ratio | 0.73 [8.84], 0.95 |
| US BAB, largest-size decile (Table B5) | excess return, 4-factor alpha | 0.13 [1.01], 0.15 [1.24] |
| US BAB, smallest-size decile (Table B5) | excess return, 4-factor alpha | 1.91 [5.65], 1.32 [4.57] |
| US BAB, 1986–2009 (Table B6) | excess return, 4-factor alpha | 0.90 [3.26], 0.33 [1.39] |
| US BAB, financed at LIBOR, not T-bills (Table B7) | excess return, Sharpe ratio | 0.67 [6.38], 0.70 |

The US factor's realised market loading is 0.03. When the TED spread is in its top third, the loading rises to 0.30, and the cross-sectional spread of betas falls from 0.47 to 0.35.

## Where the claims go beyond the evidence

**No costs at all.** The paper charges no trading cost, no borrow fee, no margin spread and no rebate. It reports no turnover. Monthly rebalancing of a rank-weighted book of every CRSP stock trades many small stocks. The only funding check, Table B7, raises the financing rate to LIBOR on the whole book, which costs about 0.04% a month.

**The effect lives in small stocks.** The weights depend on the beta rank only, so a tiny stock weighs as much as a large one. Within size deciles, the US BAB excess return falls from 1.91% a month for the smallest to 0.13% for the largest. The largest decile's alpha isn't significant. The paper reports these numbers but doesn't discuss them.

**The last sub-period is weak.** The text says BAB earns "a significant positive return in each of the four 20-year sub-periods". That holds for the excess return. The four-factor alpha for 1986–2009 is 0.33% a month with t = 1.39, which isn't significant.

**No correction for the search, and an unstated standard error.** The paper tests many asset classes, beta windows, estimators and factor models, with no multiple-testing correction. It says how the panel regressions' standard errors are computed, clustered by date. It doesn't say how the portfolio t-statistics are computed. The authors argue that consistency across markets makes "data-mining" unlikely. That argument is fair, but it isn't a correction.

**Inconsistencies.**

- The US four-factor alpha is 0.55% a month in Table III, and 0.67% with T-bills in Table B7, for the same factors.
- Table B6's US panel labels its last column "Excess Return". Its values, such as 1.22 for 1946–1965, are Sharpe ratios.
- The lagged TED spread predicts BAB returns with the sign that the model doesn't predict. The authors say so, and offer a second reading of the spread.

**Credit.** The authors state the AQR affiliation on the front page. They report the size-decile and sub-period tables that show the limits above. They test their own model's time-series prediction and report where it fails.

## Use in this repo

**#588: a BAB strategy, priced after costs.** The rule is fully stated, and it needs prices only. The beta uses one year of daily excess returns, and the market and the bill rate come from the French library (#330: `ff3.Mkt-RF` and `ff3.RF`). So it is point-in-time if the betas use data to the end of the month before. The universe is the problem. Yahoo has no delisted stocks, so a US stock BAB would carry a survivorship bias (`efficiently-inefficient.md`). The registry holds one single stock, AAPL, and some ETFs. The large stocks that Yahoo serves are the ones where the paper's own alpha isn't significant. A BAB on liquid ETFs is closer to the paper's equity-index BAB, which has a Sharpe ratio of 0.51 before costs.

**What the cost model must price (#9, #554).** `CostModel.carry` already prices a margin spread and a borrow fee. The IBKR model charges 1.5% over the benchmark on borrowed cash, and 0.20% a year to borrow an easy stock (`costs.py`). A BAB backtest needs four things from it:

- **The margin spread** on the levered long leg, which is about \$1.5 per \$1 of capital for US stocks.
- **A borrow fee for each stock** on the short leg. High-beta stocks are more often hard to borrow, so the 0.20% default can understate the fee.
- **The rebate** on short proceeds, below the bill rate.
- **The monthly turnover**, at the spread estimate (#255).

The Treasury BAB is the sharpest case. By my own estimate, its alpha of 0.16% a month is about 1.9% a year. Its long leg needs about 2.7 to 4.8 times the capital, by the paper's own pension-fund example. At a 1.5% spread on that loan, the financing could exceed the alpha. That is my estimate, not the paper's.

**Each construction choice is a trial (#7).** The paper and its appendix vary these choices:

- the beta window (1, 3 or 5 years).
- the Dimson lags (5).
- the shrinkage weight (0.5) and its target (1).
- OLS or Scholes–Williams betas.
- the market index (local or global).
- the risk-free rate.
- rank weights or deciles.
- conditioning on size or idiosyncratic volatility.

A run that tries several of them must record each in the ledger, and the deflated Sharpe ratio counts them. The working paper's rule should be fixed before the first run. The journal version changed the estimator, and choosing between the two after seeing results would be one more trial. Novy-Marx and Velikov (2022) title their paper "Betting against betting against beta". This page doesn't review it. #586 does, before #588 runs, and #588 is blocked by it.

**How the harness's benchmark judges BAB (#261) is a question for the maintainer.** The verdict needs two things (`verdict.py`). The mean return after costs must beat buy-and-hold of the universe. And StepM must find an alpha against that benchmark. BAB is built to have a beta near 0. So its alpha is close to its raw return, and StepM would judge it fairly. The first test compares a market-neutral return with the equity premium. Jensen, Kelly and Pedersen make the same point (`jkp-replication-crisis.md`): low-risk factors can fail on raw return and still have a positive alpha. Under the current rule, a BAB with a large alpha and a return below the market's fails. The question: should a market-neutral strategy face buy-and-hold, cash, or a benchmark scaled to its own beta? That changes the decision rule, so it needs a `PROTOCOL_VERSION` bump (`docs/PROTOCOL.md` §6).

**After publication (#587).** The sample ends in December 2009. AQR's free data library publishes an "updated and extended version" of the BAB factors each month. #587 added it to the dataset `aqr-data-library`, as `bab.<country>`, to measure BAB after its paper (`post-publication-decay.md`). AQR revises the whole history, so it can serve as a check, not as an input.

**Other numbers in the repo.** `efficiently-inefficient.md` and `backtesting-haircut-sharpe.md` quote a US BAB Sharpe ratio of 0.78. That is probably the journal version's. This page gives the working paper's 0.75, for 1926–2009.
