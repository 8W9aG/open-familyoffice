# Put-writing with a commodity index and bond trend, under hierarchical risk parity

Draw `draw-1224170930`: an explore draw for a weekly portfolio in the options market. This thesis was written before any test.

The draw suggested five strategies and `hrp` weighting. I use the weighting and two of the strategies: `put-write-variance-ratio`, the only one in the options market, and `commodity-futures-equal-weight-index`. The other three are a crypto calendar rule, a Filecoin rule and a stock-news rule. Their records start in 2021 or later, so they would cut the test to a few years. In their place I add one weekly bond rule, `bond-etf-tsmom-12m`. No portfolio in the registry holds a put-writing rule yet.

## The members

- `put-write-variance-ratio` (weekly): holds `CBOE-PUT`, which is Treasury bills with a one-month at-the-money S&P 500 put sold each month, at a share of min(1, VIX² / RV²). RV is `SPY`'s realised volatility over 21 days. The rest is in bills.
- `commodity-futures-equal-weight-index` (monthly): holds 15 commodity futures long in equal shares.
- `bond-etf-tsmom-12m` (weekly): holds, in equal shares, each of `AGG`, `IEF`, `HYG` and `TLT` whose 12-month total return is above that of bills, and bills otherwise.

I chose the third member by what its rule does: it is long bonds only while they rise. Several other weekly bond rules have about the same description, and I did not compare portfolios of them.

**Hindsight.** Each member's own result was known when this thesis was written. The put rule is a candidate, with a Sharpe ratio over bills of +0.54 from 2007. The other two are rejected: +0.13 from 1997 for commodities, and +0.19 from 2003 for bonds. It is also well known that bonds rose in 2008, and that commodities rose and bonds fell in 2021 and 2022. I have not computed any return or correlation of the mix.

## The claim

From the first day that the put rule holds `CBOE-PUT`, the portfolio has a higher net Sharpe ratio over bills than the put rule alone, and less than half of its maximum drawdown.

## The mechanism

Each member is paid for a different risk, by a different group of people:

- **Put-writing sells insurance against a crash in stocks.** Investors who hold stocks pay more for puts than the puts pay back on average. The seller loses when stocks fall fast.
- **Commodity futures take price risk from producers who hedge.** The holder is hurt by a fall in world demand, and is paid when inflation surprises upwards.
- **Bond trend takes the term premium while it is being paid.** When growth fails, yields fall and long bonds rise for months. When inflation rises, bonds fall for months, and the rule goes to bills.

So the three rules should seldom have their worst year together. A growth shock hurts the first two and helps the third. An inflation shock hurts the first, helps the second, and moves the third to bills. Three weakly related sources of return have a higher Sharpe ratio together than the mean of the three.

**Why hierarchical risk parity.** The put rule and the commodity index both fall when world demand fails. HRP can put them in one cluster and give the bond rule its own branch. It does not invert the covariance matrix, so a noisy correlation does not give extreme weights.

**The weak points:**

- Two of the three members have a low Sharpe ratio alone. The mix is better than the put rule only if the correlations are low enough to pay for that.
- HRP weights by variance, not by expected return. Bonds have the lowest variance, so the weakest premium since 2020 can get most of the capital.
- A member in bills gets weight 0, and its capital moves to the other two. So when the bond rule goes to bills, the portfolio holds only the put rule and commodities, at full size. `options-quarterly-trend-switch-bond-hedge-invvol` had its largest drawdown on such days.

## The sources

- Bollerslev, Tauchen and Zhou (2009), reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`: implied variance above realised variance predicts higher stock returns. Their sample ends in December 2007.
- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: an equal-weighted commodity index earned 5.23% a year over bills from 1959 to 2004, with a monthly correlation of 0.05 with stocks. Against the thesis, the authors' follow-up finds a correlation of 0.52 from 2005 to 2014.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the last 12 months' excess return predicts the next month's, in bonds as in other markets. Their sample ends in 2009.
- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

The suggested edges of the build as of 2020-01-01 hold none at all. The reports of `TLT` and `ZC` say that the latest build has no usable edge into either ticker, and so does the report of `NG`. `CBOE-PUT` has no report in `docs/tickers/`. The portfolio uses no graph edge.

## The exact rule

- **Members:** the three strategies above, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`. The covariance is that of the members' book returns over the last 252 daily bars. One year is the window of the bond rule itself. No other window is run.
- **Horizon:** weekly, the finest of the members' horizons.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

The commodity rule can trade from 1997, the bond rule from 2003 and the put rule from February 2007. The claim is judged from the first day that the put rule holds `CBOE-PUT`, on the members' returns in the same run.

I expect these five things:

1. While all three are held, the mean weight of the bond rule is above 0.5.
2. The Sharpe ratio over bills on the claim's span is 0.05 to 0.30 above the put rule's.
3. The maximum drawdown on that span is below 17%, which is half of the put rule's 34%.
4. The return a year is below that of the put rule, because there is no leverage.
5. The Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if, on its span, the Sharpe ratio over bills is not above the put rule's, or if the maximum drawdown is not below half of the put rule's. The rule will not change after the test, whatever the result.
