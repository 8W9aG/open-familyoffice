# Hold the ten S&P 100 stocks with the highest gross profits over assets

Draw `draw-1204040255`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## The claim

Companies with high gross profits over total assets earn more afterwards than companies with low ones. Each quarter, hold in equal shares the ten S&P 100 members with the highest gross profitability, as filed by then. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source was published.

## The mechanism

Gross profit is revenue less the cost of goods sold. It is the cleanest measure of a firm's economic profit, because it comes before the items that accounting charges as costs but that are really investments: selling, general and administrative costs, research and development, and advertising. Net income subtracts these, so a firm that invests heavily in its future looks less profitable than it is. Investors who price on earnings or on book value pay too little for these firms. Profitable firms also tend to look expensive on book-to-market, so a value investor sells them to the investor who buys on gross profitability. The losers are the investors who hold low-margin firms because they look cheap.

## The sources

- Novy-Marx (2013), "The other side of value: The gross profitability premium", *Journal of Financial Economics* 108(1), 1–28. This is the main source. Its NBER abstract says that "profitability, as measured by gross profits-to-assets, has roughly the same power as book-to-market" in predicting the cross-section of average returns. Published: 2013, the year that NBER and the author's page give for the journal. It first appeared as NBER Working Paper 15940, dated April 2010. Its sample end wasn't read, so none is given here.
- The paper's text wasn't read either: the author's page links only to the publisher's paywalled copy. So the measure below, gross profits over total assets, is the measure that the abstract names, and its exact timing is this unit's own.
- Asness, Frazzini and Pedersen's "Quality minus junk" (`docs/literature/quality-minus-junk.md`) uses gross profits over assets as one of its profitability measures.

## The exact rule

- Universe: the 140 tickers of `asset-growth-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Gross profitability: the latest annual revenue (`filed(revenue)`) less the latest annual cost of goods sold (`filed(cogs)`), over total assets (`filed(assets)`), each as filed by then.
- A ticker that files no cost of goods sold, as most banks and insurers do, has no score and isn't held. Novy-Marx also leaves out financial firms.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio above 1/N's and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. Among the largest companies, the high gross-profit firms are often large technology and consumer brands. Their run since 2010 may give the book a lead that comes from the sector, not from profitability. The write-up will say which names it held most.
