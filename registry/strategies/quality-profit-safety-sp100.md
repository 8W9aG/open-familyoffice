# Hold the ten S&P 100 stocks that are the most profitable and the least levered

Draw `draw-1217220522`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks that are both profitable and lightly levered beat the whole universe, as quality minus junk predicts.
- **Rule:** Each quarter, hold in equal shares the ten S&P 100 members with the highest return-on-assets percentile less leverage percentile, as filed by then.
- **Result:** Sharpe +0.82 against buy-and-hold's +0.98 from 2009 to 2026, with a drawdown of 45% against 36%; candidate.

## The claim

Companies that are both profitable and safe earn more afterwards than the market prices in. Each quarter, rank the S&P 100 members by their return on assets and, separately, by their leverage, as filed by then. Hold in equal shares the ten members with the highest profitability rank less leverage rank. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source's sample end.

## The mechanism

Asness, Frazzini and Pedersen's valuation model says that a stock with higher profits and lower risk should trade at a higher price. Their finding is that the price is higher, but by too little, so quality stocks earn a positive alpha and junk stocks a negative one. One reading is that investors who like lottery-like, levered or unprofitable stocks pay too much for them, and pay too little for dull, profitable, safe stocks. The losers are the buyers of junk.

There is a reason to expect a weak result. The S&P 100 holds the largest US companies, and few of them are junk in the paper's sense. The paper's own US excess return from 2006 to 2016 was not significant (`docs/literature/quality-minus-junk.md`). And this unit is long only, so it can only show the quality side, not the junk side.

## The sources

- Asness, Frazzini and Pedersen (2019), "Quality minus junk", *Review of Accounting Studies* 24(1), reviewed in `docs/literature/quality-minus-junk.md`. This is the main source. Sample end: December 2016 (the US sample is June 1957 to December 2016). Published online: 5 November 2018. Both dates are as the review gives them.
- The paper's score has 16 inputs in three parts: profitability, growth and safety. This unit uses one input from each of two parts: return on assets (net income over total assets) from profitability, and leverage from safety. It leaves out growth, beta, the bankruptcy scores and the volatility of ROE. That is this unit's simplification, not the paper's rule.
- Leverage here is total assets less stockholders' equity, over total assets. The paper's leverage counts debt, minority interest and preferred stock over assets. Few filers tag total liabilities in XBRL, and most tag equity and assets. So this unit uses one minus the equity ratio, which also counts non-debt liabilities such as payables.
- Related units: `gross-profitability-sp100` (Novy-Marx, 2013) ranks on one profitability input alone, and `piotroski-f-score-sp100` uses ROA and leverage as two of nine pass-or-fail tests. This unit combines a profitability rank with a safety rank, which no unit does yet.

## What the dependency graph says

The rule reads only each member's own filings, not any other series. So it uses none of the graph's edges, and it doesn't agree or disagree with them.

## The exact rule

- Universe: the 157 tickers of `gross-profitability-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Profitability: the latest annual net income (`filed(net_income)`) over the latest total assets (`filed(assets)`), as filed by then.
- Leverage: total assets less stockholders' equity (`filed(equity)`), over total assets, as filed by then.
- Score: the percentile of profitability across the universe, less the percentile of leverage across the universe. A ticker with any of the three fields missing has no score and isn't held.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio a little above 1/N's, a drawdown no larger than 1/N's, and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. Banks have a low ROA and high leverage, so they are never held. The write-up will say which names the book held most, so that a sector lead, such as one in large technology firms, isn't read as the quality effect.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. The change is small. Most of it is BKNG, whose net income ended in 2015. At the same date, the Sharpe ratio is +0.817, against +0.820 before. The return a year is +16.9%, against +16.9%, and the largest fall is 44.8%, against 44.8%. The DSR is 1.000, against 1.000. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py quality-profit-safety-sp100`, from 2009-10-02 to 2026-12-16 (4,328 periods): **`candidate`**. The deflated Sharpe ratio is 0.999 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The check "excess after costs and tax" fails: the rule's Sharpe ratio over the bills trails its benchmark's by 0.013 a period.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| quality-profit-safety-sp100, net | +17.0% | +0.79 | −45.8% |
| buy and hold of the universe | +17.6% | +0.97 | −36.2% |
| 1/N of the universe | +13.4% | +0.79 | −38.1% |

- **The thesis is refuted.** The thesis asked for a Sharpe ratio above 1/N's. The rule's Sharpe ratio was +0.7875, and 1/N's was +0.7895. Buy-and-hold, the benchmark, had +0.97. The drawdown was 46%, about 8 points larger than 1/N's, not smaller. The rule's return a year was above 1/N's, but its volatility was higher too (23% against buy-and-hold's 18%).
- **After the source.** The split is at the sample end, 2016-12-31. Before it (1,825 periods), the Sharpe ratio was +1.04 against the benchmark's +1.13. After it (2,503 periods), it was +0.72 against +1.03, and the mean excess over the benchmark was negative. So the rule trailed its benchmark on both sides, and more after the source.
- **The factors.** Against Fama and French's five factors and momentum, the alpha was +2.6% a year, with a standard error of 2.8%, so it is not different from zero. The loadings were 1.09 on the market, −0.17 on size, −0.27 on value, +0.10 on profitability (RMW), −0.31 on investment (CMA) and −0.02 on momentum. The book is a high-beta growth book, not a defensive one. Its small RMW loading says that the score caught only a little of the profitability factor.
- **The reading.** The book was invested all the time, with a beta of 0.98 to the benchmark. It turned over 0.6% a period.
- **The names it held.** A count from the cached filings and memberships, at the first close of each of the 69 quarters, gives these names most often: GOOG in 64 books, TXN in 54, INTC in 46, MSFT in 42, META in 41, GOOGL in 37, NKE in 34, BIIB in 31, NVDA in 30 and QCOM in 28. These are mostly large technology firms, which have a high ROA and little debt. So the score is close to a sector bet. In the S&P 100, "safe" by the equity ratio means a firm that holds cash, not a firm with a low beta. The paper's safety part also reads beta and the volatility of ROE. This unit left those out, and that may be why its book was riskier than the universe.
- **The first quarter.** On 2009-10-02, only 1 member had all three fields filed. From 2010-01 the book held 9 or 10 names.
- **Two share classes.** GOOG and GOOGL are both in the universe, so the book often held Alphabet twice. This doubles the weight of one company. It is a fault of the universe, not of this rule.

**Note (2026-12-26, #4282):** The old exposure null shifted an almost constant gross exposure, so it only said whether the rule beat its benchmark's mean (p = 0.001). Circular shifts of the weights put the rule's timing at the 25th percentile (p = 0.753). So the pool-candidate check changes from pass to fail. The verdict stays `candidate`.

## What it did without

- Most of the paper's score. The paper has 16 inputs. This unit uses two: ROA and one minus the equity ratio. It has no growth part, no beta, no O-score or Z-score, and no volatility of ROE. A revision that adds a low-beta rank, as the paper's safety part does, would be a new trial in this family.
- The paper's leverage. Total liabilities are rarely tagged in XBRL, so leverage here counts every liability, not only debt, minority interest and preferred stock.
- The short side. The paper's factor is long quality and short junk. This unit is long only, and the S&P 100 holds few junk stocks.
- History before 2009. XBRL filing began in about 2009.
- The universe is survivor-biased (#830). The `wanted` entry names the data for this gap.

## Literature issues

- None new. Asness, Frazzini and Pedersen (2019) is reviewed in `docs/literature/quality-minus-junk.md` (#399).
