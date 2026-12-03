# Hold the ten S&P 100 stocks whose total assets grew least

Draw `draw-1203101829`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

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
