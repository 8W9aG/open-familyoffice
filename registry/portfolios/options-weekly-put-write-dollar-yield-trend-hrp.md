# Put-writing, with gold or the dollar on trend and the dollar on the two-year yield, under hierarchical risk parity

Draw `draw-1231120750`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested two strategies and `hrp` weighting. I use the weighting. I leave out both strategies, because each is rejected and adds no source of return:

- `iron-condor-when-options-dear` has lost to bills since 2010. It sells the same S&P 500 options as the put rule below.
- `fx-havens-fed-holdings-growth` returned 1.2% a year, below bills, and its timing was no better than a random one.

In their place I use three weekly rules that no portfolio holds yet.

## The claim

Two rules that can go long or short the dollar give a put-writing rule other sources of return. At hierarchical risk parity weights, the three have a higher net Sharpe ratio over bills than the put-writing rule alone, and less than two thirds of its maximum drawdown.

## The mechanism

- **The put rule is paid for bearing stock crashes.** `put-write-carry-pair-volatility` sells a one-month put on the S&P 500 each month, and sells less while the Australian dollar is turbulent in yen. The buyers of puts pay for insurance. The rule loses when stocks fall fast.
- **The gold rule follows two trends.** `gold-dollar-trend-dollar-basket` holds `GLD`, unless the dollar index is above its 126-day mean and gold is at or below its own. Then it is long the dollar against five currencies.
- **The yield rule follows the Federal Reserve.** `fx-dollar-two-year-yield-trend` is long the dollar after the two-year Treasury yield has risen for a year, and short the dollar after it has fallen.
- **Why these and not Treasuries.** `options-weekly-overlay-claims-gold-hrp` held Treasuries beside its option rule, and its largest drawdown was in 2022, when stocks and Treasuries fell together. A rise in rates that hurts both should help a position that is long the dollar.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks offset each other.

**Why hierarchical risk parity.** The gold rule and the yield rule can both be long the dollar at the same time. HRP reads the correlation and can put the two in one cluster, so that one bet doesn't get two shares.

**Why a buffer.** `options-weekly-put-write-commodities-bond-trend-hrp` had weights that moved each week, and its costs were high. A position here stays when its target is within a quarter of its size.

**The weak points:**

- In a rush for cash the dollar rises while US yields fall. Then the yield rule is short the dollar and loses together with the put rule, as in the autumn of 2008.
- HRP weights by variance and doesn't read returns. The yield rule has the lowest volatility of the three, so it can get the most capital while it earns the least.
- A member in bills has weight 0, and the others take its capital.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: trend rules had their best returns in extreme markets. That is when a seller of puts loses.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: the source of the put rule's scale.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I read the results of all three members before I chose them. The put rule has a Sharpe ratio of +0.73 before bills are taken off, and a drawdown of 22%. The gold rule has +0.55 and 47%. The yield rule has +0.19 over bills and 22%, and it is rejected. I know that the yield rule gained 9.3% in 2022 and lost 6.3% in 2008. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

The reports on `GLD` and `CADUSD` in `docs/tickers/` say that the latest build has no usable edge into either. `CBOE-PUT` has no report. The suggested edges of the build as of 2020-01-01 are an empty list. The portfolio uses no edge.

## The exact rule

- **Members:** `put-write-carry-pair-volatility`, `gold-dollar-trend-dollar-basket` and `fx-dollar-two-year-yield-trend`, all weekly, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`, the window that the other option portfolios use. No other window is run.
- **Buffer:** 0.25, the value that the other buffered option portfolios use. No other value is run.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The members start in different years: the yield rule in 1996, the gold rule in 2005 and the put rule in 2008. So I judge the claim on the **shared span**: from the first day that the put rule is in the market, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.00 to 0.20 above the put rule's.
2. Its maximum drawdown is below two thirds of the put rule's.
3. Its return a year is below the put rule's.
4. Its return from 2022-01-03 to 2022-10-12 is above the put rule's.
5. Its Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if the Sharpe ratio is not above the put rule's, or if the maximum drawdown is not below two thirds of the put rule's. The rule will not change after the test, whatever the result.
