# Hold the ten S&P 100 stocks that are the most profitable and the least levered

Draw `draw-1217220522`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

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
