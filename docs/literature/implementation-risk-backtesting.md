# Implementation Risk in Portfolio Backtesting

**Citation.** Don Yin (Department of Clinical Neurosciences, University of Cambridge), Takeshi Miki (Saltkeep), Vladislav Lesnichenko (no affiliation given) and Vasyl Gural (independent researcher). "Implementation Risk in Portfolio Backtesting: A Previously Unquantified Source of Error". arXiv 2603.20319 [q-fin.PM], v1, 19 March 2026. [arxiv.org/abs/2603.20319](https://arxiv.org/abs/2603.20319). Preprint, "Submitted to Financial Innovation", with no acceptance shown. The abstract page lists the first author as "Dong Yin", and the paper as "Don Yin". The code (github.com/don-yin/backtest-engine) and derived data (Zenodo) are promised "upon acceptance". Funding: "Not applicable". The authors declare no competing interests, and the text I read gives no AI disclosure.

**Status.** **Planned.** #869 checks the repo's harness against an independent reference engine, as the paper recommends. #614's portfolios rest on this review, among others.

**Read.** Read on 2026-11-30, through a reading agent, from the arXiv HTML of v1 in three passes. The text came back verbatim for the abstract, Sections 1 to 12, the declarations and Appendix L. The figures, which are images, and the end of the bibliography were not readable, and the PDF was not fetched. I checked the numbers below against the agent's verbatim quotes.

## Summary

**Claim.** Two backtest engines given the same strategy, data and costs can report different results. The paper calls this "implementation risk". It is zero without costs, and grows with how much a strategy trades and what each trade costs.

**Method.**

- **Engines:** the authors' own reference implementation, plus bt 1.1.0, vectorbt 0.26.2, Backtrader 1.9.78 and cvxportfolio 1.3.0. Zipline-Reloaded, NautilusTrader and QuantConnect Lean failed their quality checks.
- **Conventions:** market orders at the close on adjusted daily closes, fractional shares, and costs deducted before reallocation. Costs are proportional only: 0, 18, 36 or 60 bps a trade.
- **Strategies:** 15, in five groups:
  - simple: equal weight, buy and hold, inverse volatility.
  - signal: a 200-day moving-average filter, and 12-1 momentum.
  - machine learning: walk-forward models.
  - rotation: monthly full rotations.
  - a zero-cost daily switch, as a control.
- **Data:** 180 S&P 500 stocks with complete histories, in 30 buckets of six, matched on volatility, correlation and return. Yahoo Finance, backtested from January 2020 to December 2024 (1,258 days).
- **Tests:** one t-test for each pair of engines on each strategy, 150 in all, with Benjamini–Hochberg at q = 0.05. Also Wilcoxon, sign-flip permutation, equivalence (TOST) and cluster-bootstrap checks, and a power analysis.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Divergence at zero cost | Daily switch, 10 engine pairs | "exactly 0.0000%" |
| Mean / max pairwise divergence in total return | Simple strategies, 18 bps | about 0.11% / 0.18% |
| The same | Signal strategies, 18 bps | 0.19–0.20% / 0.28–0.30% |
| The same | Machine-learning strategies, 18 bps | 0.25–0.30% / 0.41–0.49% |
| The same | Monthly full rotation, 18 bps (BM03) | 2.30% / 3.61% |
| The same | Monthly full rotation, 36 bps (BM04) | 2.44% / 3.71% |
| Cost intensity against divergence | Cost a trade × annual turnover, 15 strategies | Pearson r = 0.68, Spearman ρ = 0.93 |
| Engines disagreeing on a Sharpe ratio's sign | All 15 strategies | none |
| Defects found in the engines | Code audit | seven, for example Backtrader's daily switch diverging 97.08% before fixes |
| A 0.10% divergence in annual return | A $1 billion portfolio | "approximately $1 M per year" |

## Where the claims go beyond the evidence

**One market, five years, survivors.** The data is 180 large US stocks that all had complete prices from 2018 to 2024, so every stock survived. It covers one period, mostly of rising prices. The authors note that strategies near a Sharpe ratio of zero "deserve separate study". Theirs were far from it.

**Simple costs only.** The authors say so themselves: they "tested only proportional cost models", and "fixed-cost, tiered, and market-impact models may differ". All trades are market orders at the close.

**Inconsistent reporting.** The abstract page and the body name the paper's measures differently, and they disagree on the sign of the stability index. Section 7.1 calls a 3.71% divergence a Sharpe ratio's, but Table 3 gives it for total return. The bootstrap intervals that Section 5.5.4 places in an appendix are not in the text read.

**No public pre-registration, and no code yet.** The plan was "specified in full before any engine outputs were compared", but not registered publicly. The code and data await acceptance.

**Credit.** The zero-cost control isolates costs as the source of divergence, and the audit traced each gap to a defect or a convention. The paper reports its tests, its power, and the strategies where the engines agree.

## Use in this repo

**One engine, and its defects.** The harness (`harness.simulate`) is the repo's only engine. On 2026-11-29, backtests for #843 found three defects in it:

- a sale after dividends sold units the run never bought (#843).
- daily bars from different markets had no shared time (#847).
- the tax step rematched every trade on every trade day (#860).

Each was found only because a real backtest failed. That agrees with the paper: an engine's errors show up when its results are checked. #869 adds the paper's zero-cost identity test and a check against an independent reference, as its "two independent validators" advice suggests.

**Where the harness differs from the paper's conventions.**

- **Costs:** the IBKR model is a fee a share plus half a spread, not a proportion. The spread comes from the daily range or, for liquid funds, a quoted spread (#841, #858). So the paper's finding for proportional costs is a guide, not a bound.
- **Dividends and units:** the harness reinvests dividends and records each reinvestment as a buy (#843). The paper's engines use adjusted closes, which fold dividends into the price.
- **Rebalancing:** the harness acts once in each period of the strategy's horizon (#836). The paper rebalances monthly or daily.

**Cost intensity as a warning.** The paper's best predictor of engine sensitivity is cost a trade times turnover. Each backtest record already holds its costs and turnover. #869 adds the product, so a reader can see which results depend most on how costs are modelled. Of the ten records, `spy-intraday-momentum` and `pre-fomc-drift` trade most often, and their verdicts are the most cost-dependent (#841).

**For #614's portfolios.** Rotations diverged most across engines. A portfolio that rebalances its strategies often, with full turnover, is the paper's riskiest case, so its result should carry the cost-intensity score. The paper nets trades within each asset at each rebalance, as `portfolios.combined` does across strategies.

**For the maintainer.** None. The paper suggests no change to the decision rule.
