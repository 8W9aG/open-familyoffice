# Hold the ten S&P 100 stocks whose total assets grew least

Draw `draw-1203101829`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks whose total assets grew least over the past year beat the whole universe.
- **Rule:** Each quarter, hold in equal shares the ten S&P 100 members with the lowest year-on-year growth in total assets, as filed by then.
- **Result:** Sharpe +0.64 against buy-and-hold's +0.83 from 2010 to 2026, with a drawdown of 39% against 31%; candidate.

## The claim

Companies that grow their total assets slowly earn more afterwards than companies that grow them fast. Each quarter, hold in equal shares the ten S&P 100 members with the lowest year-on-year growth in total assets, as filed by then. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source was published.

## The mechanism

Fast asset growth comes from acquisitions, share and debt issues and heavy capital spending. Investors extrapolate the growth that came before such expansion and pay too much for it. Then the returns on the new assets fall back, and the price falls with them. The investment-based view says the same thing from the other side: a firm invests more when its cost of capital is low, so high investment comes before low expected returns. The ones who lose are the investors who buy the expanding firms at high prices. The low-growth firms are the ones they sold.

## The sources

- Cooper, Gulen and Schill (2008), "Asset Growth and the Cross-Section of Stock Returns", *Journal of Finance* 63(4), 1609–1651. This is the main source. Its abstract, as EconPapers gives it, says: "Asset growth rates are strong predictors of future abnormal returns", and "Asset growth retains its forecasting ability even on large capitalization stocks." Published: 2008, the year of the journal issue. Sample end: not given here. SSRN and the journal's page refused the fetch, so the paper's own text wasn't read, and no sample end is guessed. The backtest is split at the publication, 2008, so all of it is after the source.
- The paper's rule as it states it (its exact measure, formation date and holding period) wasn't read either, for the same reason. So the rule below is this unit's own, and it is named here as such: the year-on-year change in total assets, which is the measure that the paper's title names.

## The exact rule

- Universe: the 140 tickers of `graham-defensive-count`. A ticker can be held only while it is a member of the S&P 100 as known then.
- Asset growth: the ticker's total assets (`filed(assets)`, the XBRL `Assets` balance as filed by then) over its value four filed values before, which is about one year before, because each 10-Q and 10-K files a balance sheet.
- The score is the negative of the asset growth, so the lowest growth scores highest.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- A ticker with no filed assets, or fewer than five filed values, has no score and isn't held.
- Parameters: `values_a_year: 4`, `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio above 1/N's and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. The asset-growth effect is known to be weaker among large companies than among small ones, and the period from 2016 favoured fast-growing large companies, so the ten slowest growers may lag 1/N. That would refute the claim.

## The result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 8.8% of the starting capital, against 61.5% before. The Sharpe ratio is +0.64, against +0.60, and the return a year is 13.1%, against 12.1%. Buy-and-hold has a Sharpe ratio of +0.83. The DSR is 0.996 over 1 trial, against 0.993. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py asset-growth-sp100`, from 2010-01-05 to 2026-12-02 (4,254 periods): **`candidate`**. The deflated Sharpe ratio is 0.997 over 1 trial, against the level of 0.95.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| asset-growth-sp100, net | +13.7% | +0.68 | −35.2% |
| 1/N of the universe | +12.6% | +0.76 | −38.0% |
| buy and hold | +17.4% | +0.85 | −31.7% |

- **The thesis didn't hold.** The claim was a Sharpe ratio above 1/N's. It was 0.68 against 0.76. The return a year was 1.1 points above 1/N's, but with more risk. The mean excess over the benchmark after costs and tax was −0.021% a period, so the `excess after costs and tax` check failed. StepM doesn't reject a zero alpha at a family-wise error of 10%. The `competitor` warning says that it also trailed SPY a little.
- **After the source.** All 4,254 periods are after the publication (2008). The `after the source` check gives a Sharpe ratio of +0.76 against the benchmark's +0.93, so the edge that the claim needs isn't there.
- **Why the verdict is `candidate` anyway.** The verdict gates on the deflated Sharpe ratio of the unit's excess over bills, which is high over a long, rising market. It doesn't need a lead over 1/N. So the label passes a unit whose claim, as this thesis stated it, is refuted. The label isn't an endorsement (#598).
- **The reading.** The book was invested all the time, with a beta of 0.76 to the benchmark, and turned over 1.3% a period. Among the 100 largest US companies, the slowest growers earned about the market's return with slightly more drawdown. So the abstract's claim that the effect holds among large companies didn't hold here, in this universe and period.
- **The measure.** The balance sheet is filed each quarter, so four filed values back is one year. In the store, 8,325 of 8,491 four-value spans since 2008 (98%) were 350 to 380 days. The rest span a missing or extra filing.

## What it did without

- The paper's own text. SSRN and the journal refused the fetch, so its exact measure, holding period and sample end weren't read (#1653). The rule is the plain year-on-year change in total assets.
- History before 2010. XBRL filing began in about 2009, and the rule needs five filed values.
- The universe is survivor-biased (#830): members that were delisted or whose symbol now names another company aren't in it. The `wanted` entry names the data for this gap.
- Small companies. The registry has no broad universe of small US stocks with filings, so the effect was tested only among the largest.

## Literature issues

- Cooper, Gulen and Schill (2008), in #1653.
