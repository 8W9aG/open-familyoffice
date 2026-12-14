# Crypto and slow paper trades from four other markets, under hierarchical risk parity

Draw `draw-1214023722`: an explore draw for a portfolio in the crypto market at the monthly horizon, with `hrp` weights. This thesis was written before any test.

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
