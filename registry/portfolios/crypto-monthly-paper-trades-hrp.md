# Crypto and slow paper trades from four other markets, under hierarchical risk parity

Draw `draw-1214023722`: an explore draw for a portfolio in the crypto market at the monthly horizon, with `hrp` weights. This thesis was written before any test.

## In brief

- **Claim:** Hierarchical risk parity over four coin sleeves and four slow sleeves from other markets beats its best member's net Sharpe ratio.
- **Rule:** Hold eight monthly or quarterly sleeves at HRP weights from their last 365 daily returns, set again each day, with trades netted before costs.
- **Result:** Sharpe +0.71 against buy and hold's +0.70 from 1962 to 2026, with a drawdown of 18% against 51%; candidate.

## The claim

Hierarchical risk parity (HRP) over eight slow sleeves earns a higher net Sharpe ratio than its best member over the same span. Four sleeves hold coins, and four hold high yield, Treasuries, platinum or S&P 100 stocks.

## Why these members

The draw suggested three strategies: `crypto-beat-bitcoin-quarterly`, `crypto-intraday-momentum-timed` and `soybean-hedging-pressure`. This portfolio keeps the first, the draw's crypto pick, which acts quarterly. It leaves out the other two. `crypto-intraday-momentum-timed` is hourly and `soybean-hedging-pressure` is daily, so either one would make the portfolio hourly or daily, not monthly. Both are also rejected: the hourly rule lost almost all its capital.

The other seven members come from a rule, not from their results over the portfolio's span. The rule takes each strategy that is the first rule of its family (it has no `family`), acts monthly or quarterly, and has the label "paper trade", the highest label the harness gives. Seven strategies pass:

- Crypto: `crypto-low-volatility-monthly`, `crypto-low-skewness-quarterly` and `crypto-vol-managed`.
- Other markets: `hyg-ief-relative-momentum` (HYG or IEF), `platinum-cheap-against-gold` (PL), `accruals-sp100` (S&P 100 stocks) and `vwehx-curve-inversion-exit` (VWEHX).

The last crypto portfolio, `crypto-weekly-founders-hrp`, held 20 sleeves that were all long crypto or in bills. Their median correlation was 0.68, and the book's Sharpe ratio, +0.76, was far below its best member's, +1.47. This portfolio tests the other way: half its sleeves hold no coins, so HRP has clusters that are not alike to split between.

## The mechanism

Each member's own write-up gives its case: calm and less right-skewed coins earn more for their risk, crypto exposure scaled down when volatility is high, coins that beat bitcoin, the stronger of high yield and Treasuries, cheap platinum against gold, stocks with cash earnings, and high yield until the curve inverts. Who loses is each member's loser: holders who chase lottery-like coins, who hold through volatility spikes, or who ignore the curve and accruals.

The coin sleeves and the other four have little in common, so their returns should be close to uncorrelated. HRP clusters the sleeves by the correlation of their daily returns. Its first split should put the four coin sleeves on one side and the rest on the other. It then gives each side capital by inverse variance, so the coin cluster, with about 50% to 90% volatility a year, gets a small share. The coin sleeves then add return with little added risk.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP gives lower out-of-sample variance than inverse-variance and minimum-variance weights, in a Monte Carlo. It doesn't test a Sharpe ratio, or crypto.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often lose to equal weights out of sample.
- The eight members' own runs and write-ups. Their labels were known when the rule was written, and the rule takes only paper trades, so the result is in sample.

No source tests this mix, so the portfolio has no `source`, sample end or publication date, and no "after the source" split.

## What the dependency graph says

No ticker report in `docs/tickers/` covers BTC-USD, ETH-USD, HYG, IEF, PL or VWEHX, and no member names a graph edge. The thesis uses no edge.

## The exact rule

- Strategies: `accruals-sp100`, `crypto-beat-bitcoin-quarterly`, `crypto-low-skewness-quarterly`, `crypto-low-volatility-monthly`, `crypto-vol-managed`, `hyg-ief-relative-momentum`, `platinum-cheap-against-gold` and `vwehx-curve-inversion-exit`.
- Weighting: `hrp` over each sleeve's last 365 daily book returns, set again each period, with trades netted across the sleeves before costs. The coins trade every day, so 365 daily periods is about a year.
- No `family`: this is a new portfolio, not a revision.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best member's over the same span, a volatility below 20% a year, a drawdown below every coin sleeve's, and costs that take less than a third of the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below the best member's over the same span, or if costs take more than a third of the Sharpe ratio before costs. A likely way to fail: HRP gives most of the capital to the calm bond sleeves, whose Sharpe ratios are below those of the best coin sleeves. Then the book is close to a bond book with a little crypto, and its Sharpe ratio is near the bond sleeves', not above the best member's.

## The result

The test: `scripts/backtest_portfolios.py --only crypto-monthly-paper-trades-hrp --store <scratch>`, one run of `portfolios.evaluate_portfolio`, with idle cash at FRED's three-month bill rate (`DTB3`) and the UK tax regime. The scratch store was a copy of the local portfolios store, with each member's series copied from that member's own store where the portfolios store had none. Every series ran to 11 or 12 December 2026. The record has 17,644 daily periods from 1962-01-03 to 2026-12-12. The book holds only bills until 1983-04-05, when `vwehx-curve-inversion-exit` starts. The last member to start, `crypto-low-volatility-monthly`, starts on 2016-02-02.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over its benchmark after costs and tax is −0.000329 a period, so it doesn't beat buy and hold of the members' assets.

| Metric | Book, net | Buy and hold |
| --- | --- | --- |
| A year | +7.9% | +17.1% |
| Volatility | 4.2% | 17.5% |
| Sharpe ratio | +0.72 | +0.70 |
| Max drawdown | −20.8% | −50.6% |

Mean gross exposure was 62.7%. Turnover was 0.42% a period, and costs took 2% of the Sharpe ratio before costs. The market beta was 0.05.

**The span when all eight members are live,** from 2016-02-02 to 2026-12-12 (3,967 periods), is the fair test of the claim. The record's full-span figures include 21 years of bills and 33 years with no coin sleeve. This table uses the record's `series` and `members`, with the Sharpe ratio over the bills. The weight is HRP's on the last day.

| Series | Sharpe ratio | A year | Volatility | Max drawdown | Last weight |
| --- | --- | --- | --- | --- | --- |
| The book, net | +0.99 | +10.0% | 7.5% | −18.4% | |
| `crypto-low-volatility-monthly` | +1.14 | +86.5% | 81.6% | −91.1% | 4.8% |
| `crypto-vol-managed` | +1.11 | +54.2% | 46.5% | −61.0% | 5.2% |
| `accruals-sp100` | +1.05 | +24.6% | 20.8% | −32.5% | 6.7% |
| `crypto-low-skewness-quarterly` | +0.79 | +38.9% | 89.3% | −90.8% | 4.7% |
| `crypto-beat-bitcoin-quarterly` | +0.68 | +27.3% | 80.6% | −90.0% | 4.8% |
| `platinum-cheap-against-gold` | +0.39 | +9.4% | 25.3% | −47.4% | 6.0% |
| `vwehx-curve-inversion-exit` | +0.27 | +3.2% | 3.0% | −14.4% | 44.3% |
| `hyg-ief-relative-momentum` | +0.09 | +2.7% | 6.4% | −25.0% | 23.5% |
| A plain average of the eight | +1.04 | +39.9% | 36.3% | −58.0% | |

The four coin sleeves are correlated from 0.78 to 0.88. Each coin sleeve's correlation with each of the other four sleeves is from 0.03 to 0.16, and those four sleeves are correlated with each other from 0.08 to 0.19. The median of all 28 pairs is 0.12.

**The thesis did not hold.** It named a net Sharpe ratio at or below the best member's as a refutation. Over the span when all members are live, the book's +0.99 is below `crypto-low-volatility-monthly`'s +1.14, `crypto-vol-managed`'s +1.11 and `accruals-sp100`'s +1.05. It is also below the plain average of the eight, +1.04. The other expectations held: the volatility, 7.5%, was below 20%. The drawdown, −18.4%, was below every coin sleeve's. The costs took 2% of the Sharpe ratio before costs, far within a third.

**Why it fell short.** The clusters formed as the thesis said: the coin sleeves in one, the rest apart. But the failure that the thesis named came true. Inverse variance gave the two calm bond sleeves 68% of the capital on the last day, and over 2016–2026 those two sleeves had the lowest Sharpe ratios of the eight (+0.27 and +0.09). The four coin sleeves together got about 20%. So the book was mostly a high-yield and Treasury book. Its low correlation with the coins lifted its Sharpe ratio far above the bond sleeves', but not above the best coin sleeves'. As in `crypto-weekly-founders-hrp`, HRP rewards low volatility, not a high Sharpe ratio. Here the two go in opposite directions.

The book's case is its risk: it kept most of the best members' Sharpe ratio with a drawdown of 18% in place of 61% to 91% for the coin sleeves.

## What it did without

- **A fair choice of members.** The rule takes only paper trades, whose labels were known, so the result is in sample.
- **A common start.** The record starts in 1962, with bills until the first member starts, so its full-span Sharpe ratio, +0.72, mixes three different books. The fair span is in the second table above.
- **Quoted spreads for crypto.** The coins are on the range estimate (#1175).
- **Delisted stocks.** `accruals-sp100` reads Yahoo prices, which drop delisted assets (the survivorship warning).
- **A source with a sample end.** No source tests this mix, so there is no span after a source.

## Literature issues opened

None. Its outside sources, López de Prado (2016) and DeMiguel, Garlappi and Uppal (2009), are reviewed already.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.72 to +0.71, the maximum drawdown from 21% to 17%, and the turnover from 0.42% to 0.41% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun on the present series (2026-12-30, #4885)

#4329 and #4333 moved Merck (`MRK`) to windowed `sec-xbrl` symbols (`64978@..2009-11-02` and `310158@filed-2009-11-03..`). The 2026-12-27 portfolio rerun read a store without those files, so its `accruals-sp100` sleeve never scored `MRK`. It missed `MRK` in the two rebalance years `MRK` made the top 10: April 2011 to March 2012 (holding `XRX` instead) and April 2024 to March 2025 (holding `WMT` instead).

This rerun uses the same run time (`2026-12-16`) on the strategies' present series. The `accruals-sp100` sleeve changed on those 447 days (171 in 2011, 58 in 2012, 160 in 2024 and 58 in 2025) and now agrees with a replay on the portfolio's clock. `platinum-cheap-against-gold` moved on one day (`2026-12-15`). No other sleeve moved by more than 0.02 points on any day, including the four crypto sleeves.

| Metric | Before | After |
| --- | --- | --- |
| Verdict | candidate | candidate |
| Return a year, net | +7.80% | +7.79% |
| Volatility a year | 4.09% | 4.09% |
| Sharpe ratio, net | +0.707 | +0.705 |
| Maximum drawdown | −17.5% | −17.5% |
| Turnover a period | 0.416% | 0.416% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

Over the all-eight-live span (`2016-02-02` to `2026-12-15`, 3,970 periods), the book's net Sharpe ratio moves from +0.97 to +0.96 (+9.4% a year, 7.2% volatility, −17.1% max drawdown). `accruals-sp100` moves from +1.04 to +1.03, and `platinum-cheap-against-gold` moves from +0.27 to +0.29. The verdict stays "candidate", and the thesis stays refuted.

## Rerun without the values that a company stopped filing (2027-01-02, #5136)

The rule input `filed` now gives no value once a field is more than 456 days older than the company's newest balance sheet. This changed the `accruals-sp100` sleeve, and no other. At the same run time (`2026-12-16`), the net Sharpe ratio is +0.706, against +0.705, and the return a year is the same, +7.8%. No check changed, and the portfolio is still a candidate. The numbers above are from the earlier runs.
