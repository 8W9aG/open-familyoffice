# Hold the ten S&P 100 stocks with the lowest accruals

Draw `draw-1209135541`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## The claim

Companies whose earnings come mostly from cash, not from accruals, earn more afterwards than companies whose earnings come mostly from accruals. Each quarter, hold in equal shares the ten S&P 100 members with the lowest accruals over total assets, as filed by then. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source was published.

## The mechanism

Earnings are cash from operations plus accruals. Accruals, such as a rise in receivables or inventory, are estimates, and they reverse. So earnings that come from accruals persist less than earnings that come from cash. Investors who price on the earnings number alone treat both parts the same. They pay too much for firms with high accruals and too little for firms with low accruals, and they are surprised when the accruals reverse in later earnings. The losers are the investors who buy on reported earnings without reading the cash flow statement.

There is a reason to expect a weak result. The S&P 100 is the most followed set of stocks, and its analysts read cash flow statements. The anomaly has been public since 1996, and later work reports that it weakened after that.

## The sources

- Sloan (1996), "Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?", *The Accounting Review* 71(3) (DOI 10.2308/tar-9608042309). This is the main source. Published: July 1996, the date that Crossref gives. The paper's text wasn't read: JSTOR refused the automated read, and no open copy was found. So its sample end isn't given here.
- Because the paper wasn't read, the measure below is the cash-flow form of accruals, net income less cash from operations. Its scaling by total assets at the latest filing, and its timing, are this unit's own.
- `piotroski-f-score-sp100` uses one accrual test, cash from operations above net income, as one of its nine signals. This unit uses that measure alone, as a rank and not as a pass or fail.

## The exact rule

- Universe: the 140 tickers of `asset-growth-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Score: the latest annual cash from operations (`filed(operating_cash_flow)`) less the latest annual net income (`filed(net_income)`), over total assets (`filed(assets)`), each as filed by then. A high score is low accruals.
- A ticker with any of the three fields missing has no score and isn't held.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio a little above 1/N's and a verdict better than `rejected`. The edge may be small, because the anomaly is old and the universe is the largest stocks.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. Low accruals in this universe can also mean heavy depreciation, as in telecoms, utilities and energy. The write-up will say which names it held most, so that a sector lead isn't read as the accrual effect.
