# A Taxonomy of Anomalies and Their Trading Costs

**Citation.** Robert Novy-Marx (Simon Business School, University of Rochester, and NBER) and Mihail Velikov (University of Rochester in 2014, then the Federal Reserve Bank of Richmond). "A Taxonomy of Anomalies and Their Trading Costs". *The Review of Financial Studies* 29(1), 2016, pp. 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063). Working paper: [NBER w20721](https://www.nber.org/papers/w20721), December 2014. The data are CRSP and Compustat, and TAQ for the capacity estimates. The paper releases no code, and it points to Hasbrouck's SAS code for the spread estimates. The NBER version states: "Professor Novy-Marx currently consults with Dimensional Fund Advisors." The paper cites that firm for the buy/hold spread. Velikov's views are not the Richmond Fed's.

**Status.** **Planned.** `open_familyoffice/costs/costs.py` (#9) takes a stock's spread from the data, and the repo's stock data has no bid and ask. #255 adds a spread estimate per stock and month, as this paper argues for. #87 charges it.

**Read.** Read on 2026-11-27 through a subagent, from two open versions. They are the NBER paper (December 2014) and the authors' draft of August 2015, which thanks the referees. The journal's copy is closed, and Table 3's numbers are the same in both. The subagent read the NBER paper's sections 1 to 8 and Tables 1 to 13 in the authors' words. It read the 2015 draft's introduction, Table 3, section 6 on capacity and the conclusion. It skimmed the signal definitions and the 2015 appendices. Figures 1 to 7 did not survive extraction. I checked the quotes and the headline numbers below against the extracted text.

## Summary

**Claim.** Trading costs remove most of the excess return of anomalies that turn over more than about half their portfolio a month. Most anomalies that trade less survive costs, especially with a simple buy/hold spread.

**Method.**

- **The cost.** Hasbrouck's (2009) effective bid–ask spread, from a Gibbs sampler on a generalised Roll model of daily prices. It correlates 96.5% with spreads from actual trades in TAQ.
- **Missing spreads.** A stock with too short a record takes the spread of its nearest match in size and idiosyncratic volatility ranks. That fills 29% of observations but under 4% of market value.
- **No linear model.** Costs are persistent, rise with idiosyncratic volatility and are convex in size. A model fitted on large stocks misstates small stocks' costs.
- **The strategies.** 23 anomalies as value-weighted long/short decile sorts on NYSE breakpoints, July 1963 to December 2012. They fall into three groups by turnover: under once a year, one to five times a year, and over five times a year.
- **The measure.** Net returns, and a "generalized alpha" that measures what the strategy adds to the factors after costs.
- **Cost mitigation.** A universe of low-cost stocks, staggered quarterly rebalancing, and a buy/hold spread, alone and combined.

**Findings, as the source reports them.** Monthly, in percent, value-weighted, with t-statistics in brackets (Table 3).

| Setting | Number | Value |
| --- | --- | --- |
| Gross Profitability (low turnover) | turnover, cost, net return | 1.96, 0.03, 0.37 [2.74] |
| Piotroski F-score (low) | turnover, cost, net return | 7.24, 0.11, 0.09 [0.45] |
| Momentum (mid) | gross, cost, net return | 1.33, 0.65, 0.68 [2.45] |
| Idiosyncratic volatility (mid) | gross, cost, net return | 0.63, 0.52, 0.11 [0.37] |
| Short-run reversals (high) | gross, cost, net return | 0.37, 1.65, −1.28 [−6.02] |
| UMD, the momentum factor | turnover, cost | 24.64, 0.48 |
| SMB and HML | cost | 0.057 and 0.055 |
| Buy/hold spread, 23 anomalies (Table 8) | fall in turnover, and in cost | 41%, 42% |
| Momentum with a buy/hold spread | net return | 0.85 [3.35] |
| Capacity, 2015 draft | momentum, and value | about $5 billion, about $50 billion |

Round trips for typical value-weighted strategies average "in excess of 50 bps". Equal-weighted strategies cost "two to three times as high". For high-turnover strategies the cost "always exceeds 1% per month".

**On other estimates.** Frazzini, Israel and Moskowitz (2018) say actual costs are "less than a tenth" of earlier estimates. The authors reply that those data are proprietary, short and limited to larger stocks. On capacity, their momentum estimate is "an order of magnitude smaller" than FIM's $52 billion.

## Where the claims go beyond the evidence

**The spread is only part of the cost.** The spread is the cost of a small trade at market. It leaves out price impact, shorting costs and borrow fees. The 2015 draft adds capacity from Kyle's λ, for 1993 to 2012 only. Shorting costs appear nowhere.

**The cost is an upper bound for an institution.** The measure assumes market orders, and the authors call it "conservative (i.e., an upper-bound)". A trader who works orders pays less, as FIM's data suggest. The two papers' gap rests on this, and neither settles it.

**The mitigation rules were tuned on the same sample.** The buy/hold thresholds (10%/20% and 10%/50%) and the tertile cut were chosen on 1963 to 2012 and reported on it. There is no holdout.

**Plain t-statistics, many strategies.** The paper tests 23 anomalies and several mitigations of each, with no correction for multiple tests. It notes that "far fewer" pass t > 3 than t > 2.

**No break-even cost per anomaly.** The paper gives turnover and cost, but not the cost at which each strategy's net return reaches zero.

**Credit.** The authors state that the spread overstates an institution's cost and leaves out impact. They check the spread estimates against TAQ, and the filled values against direct estimates. They report the strategies that fail after costs as well as those that survive.

## Use in this repo

**#9's cost model has no stock spread to use.** `costs.py` takes the spread from the data's bid and ask, and never assumes one. `registry/datasets/yahoo-finance.yaml` has daily prices but no quotes. So a stock backtest today charges only IBKR's commission, which understates the cost by the whole spread. The paper's per-stock round trips of over 50 basis points are far larger than IBKR's USD 0.005 a share. #255 adds an effective-spread estimate from daily prices, per stock and month, lagged so that it has no look-ahead.

**O12's warning has a rule of thumb.** `docs/soundness.md` O12 warns of an edge within its round-trip costs. This paper puts the line at about 50% one-sided turnover a month. A strategy above it rarely survives, so #87 should report turnover beside the gross and net results.

**Charge more for small stocks, and don't extrapolate.** Costs are convex in size and rise with volatility. A flat cost per trade, or one fitted on large stocks, flatters small-cap strategies. This matches the soundness checklist on microcaps (*Equities*). Microcaps are 61% of firms and 3.28% of market value, and they carry most of the published edges.

**A buy/hold spread is a strategy parameter.** It cut costs by 42% on average. When a strategy in `registry/strategies/` uses one, its thresholds are parameters, and each value tried is a trial for #7.

**Capacity limits the verdict.** Momentum's capacity of about $5 billion bounds what a paper result can scale to. The verdict (#12) should not scale a result past a strategy's capacity, as for a venue's stake limits (`beating-the-bookies.md`).

**Costs depend on the period.** Spreads fell sharply after 2000 and spike in crises (1973, 2001, 2008). A backtest should charge each month its own cost, not today's.
