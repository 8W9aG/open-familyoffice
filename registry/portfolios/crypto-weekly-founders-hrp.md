# Every slow crypto family's first rule, under hierarchical risk parity

Draw `draw-1213073359`: a revise draw for a portfolio in the crypto market at the weekly horizon. It revises `crypto-signal-mix`, as a new trial in the same family, after its first revision `crypto-macro-signal-mix`. This thesis was written before any test.

## The claim

Hierarchical risk parity (HRP) across the first rule of every crypto family that acts weekly or slower and that passed the harness, 20 sleeves in all, earns a higher net Sharpe ratio than its best member over the same span. It also earns a higher one than `crypto-macro-signal-mix`, the family's last trial.

## What failed in the family

- **`crypto-signal-mix`** (three members, equal weights): costs took most of its Sharpe ratio, because one member traded each day, and its two price-trend members were in and out of the market together.
- **`crypto-macro-signal-mix`** (four slow members, equal weights): the costs were fixed (13% of the Sharpe ratio before costs), but its net Sharpe ratio, +1.09, was below its best member's, `crypto-dollar-falling` at +1.37. Its members' daily returns were correlated from 0.53 to 0.80. Equal weights gave each correlated member a full share, and the four members were chosen with their results known, so even that result was in sample.

This revision changes two things:

1. **The members come from a rule, not from their results.** It takes each crypto family's first rule (the unit with no `family`), when that rule is a candidate or a paper trade and acts weekly, monthly or quarterly. It doesn't take the best revision of a family, so the choice doesn't read which revision did best. Daily and hourly families are out, because their turnover took the first mix's return. The rule gives 20 sleeves, in place of four.
2. **The weights read the members' correlation.** HRP (López de Prado, 2016) clusters the sleeves by the correlation of their daily returns, and splits the capital between clusters by inverse variance. So a group of like sleeves, such as the many that hold BTC-USD and ETH-USD on a macro signal, shares the weight of about one sleeve. A sleeve unlike the rest, such as an altcoin cross-section or the ETH-against-BTC rotation, keeps a weight of its own.

## The mechanism

Every sleeve holds coins or bills, and none is short. They differ in what they read before they hold the coins: the coins' own trend or 52-week high, the halving cycle, attention, money supply, the dollar, the Fed's holdings, bank lending standards, junk-stock rallies, the Nasdaq's trend, the VIX, realised volatility, and, across 14 coins, low volatility, low skewness, MAX momentum, reversal and coins that beat bitcoin. A signal that is wrong at one time is often not wrong with the rest. HRP keeps the large cluster of macro timing rules from taking most of the risk, and the cross-sectional sleeves hold different coins, so the book's volatility should fall more than equal weights let it.

Who loses: holders who buy and sell crypto on liquidity, risk appetite and recent prices with a delay. The members' own write-ups give each signal's case.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP gives lower out-of-sample variance than inverse-variance and minimum-variance weights, in a Monte Carlo of 10 series. It doesn't test a Sharpe ratio, or crypto. The portfolio has no `source`, so there is no sample end, publication date or "after the source" split.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often lose to equal weights out of sample. HRP inverts no matrix, which is why it is the windowed weighting tried here.
- The 20 members' own runs and write-ups. Their verdicts were known when the rule was written, and the rule takes only members that passed, so the result is in sample.

## What the dependency graph says

No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`, and no member of this portfolio names a graph edge. The thesis uses no edge.

## The exact rule

- Strategies, the first rule of each family, each a candidate or paper trade, each weekly or slower: `bitcoin-attention`, `btc-halving-cycle`, `crypto-52-week-high-monthly`, `crypto-beat-bitcoin-quarterly`, `crypto-dollar-falling`, `crypto-faber-10m`, `crypto-fed-holdings-growth`, `crypto-junk-rally`, `crypto-lending-standards`, `crypto-low-skewness-quarterly`, `crypto-low-volatility-monthly`, `crypto-m2-liquidity`, `crypto-max-momentum-monthly`, `crypto-mayer-multiple`, `crypto-momentum-30d`, `crypto-nasdaq-trend`, `crypto-reversal-quarterly`, `crypto-vix-calm`, `crypto-vol-managed` and `eth-btc-rotation-monthly`.
- Left out by the rule: `crypto-range-breakout` (daily); every hourly family; every family whose first rule is rejected, such as `crypto-momentum` and `crypto-real-yield-falling`, though some of their revisions are candidates.
- Weighting: `hrp` over each sleeve's last 365 daily book returns (a year of crypto's seven-day weeks), set again each period, with trades netted across the sleeves before costs (`portfolios.combined`).
- Family: `crypto-signal-mix`, in words only. A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best member's over the same span and above `crypto-macro-signal-mix`'s +1.09, a drawdown smaller than that of most members, and costs that take less than a third of the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below the best member's over the same span. It is also refuted if costs take more than a third of the Sharpe ratio before costs. Every sleeve is long crypto or in bills, so in a long bear market most sleeves fall together, and HRP may only spread the same risk thinner. The best member alone, likely `crypto-dollar-falling`, may still lead, as it did against equal weights.
