# Every slow crypto family's first rule, under hierarchical risk parity

Draw `draw-1213073359`: a revise draw for a portfolio in the crypto market at the weekly horizon. It revises `crypto-signal-mix`, as a new trial in the same family, after its first revision `crypto-macro-signal-mix`. This thesis was written before any test.

## In brief

- **Claim:** Hierarchical risk parity over the first rule of each of 20 slow crypto families beats its best member's net Sharpe ratio.
- **Rule:** Hold the 20 sleeves at HRP weights from their last 365 daily returns, set again each day, with trades netted before costs.
- **Result:** Sharpe +0.81 against buy and hold's +0.77 from 2015 to 2026, with a drawdown of 79% against 92%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only crypto-weekly-founders-hrp --store <scratch>`, one run of `portfolios.evaluate_portfolio`, with idle cash at FRED's three-month bill rate (`DTB3`) and the UK tax regime. The scratch store was a copy of the local portfolios store, with each member's missing series (the 12 altcoins, `TREAST`, Bitcoin's page views, the halving calendar and AQR's quality factor) copied from that member's own store. Every series ran to 9–11 December 2026, except AQR's monthly factor, to 31 October 2026. The book has 4,162 daily periods from 2015-07-21 to 2026-12-11.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.995 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over its benchmark after costs and tax is −0.000507 a period, so it doesn't beat buy and hold of the coins.

| Metric | Book, net | Buy and hold of the coins |
| --- | --- | --- |
| A year | +30.9% | +33.5% |
| Volatility | 57.7% | 80.3% |
| Sharpe ratio | +0.76 | +0.78 |
| Max drawdown | −79.2% | −92.3% |

Mean gross exposure was 81.6%. Turnover was 1.89% a period, and costs took 20% of the Sharpe ratio before costs, within Carver's limit of a third.

Each member alone over the same span, from the record's `members` series, with the Sharpe ratio over the bills. On that basis the book's own Sharpe ratio is +0.72, a little below the record's +0.76, which the harness computes in its own way. The weight is HRP's on the last day.

| Member | Sharpe ratio | A year | Max drawdown | Last weight |
| --- | --- | --- | --- | --- |
| `crypto-dollar-falling` | +1.47 | +89.0% | −67.5% | 2.4% |
| `btc-halving-cycle` | +1.19 | +57.1% | −59.2% | 3.5% |
| `crypto-vix-calm` | +1.18 | +66.2% | −52.9% | 3.0% |
| `crypto-low-volatility-monthly` | +1.13 | +80.9% | −91.2% | 4.5% |
| `crypto-vol-managed` | +1.08 | +50.6% | −61.0% | 19.3% |
| `crypto-momentum-30d` | +1.03 | +52.5% | −59.3% | 6.7% |
| `crypto-mayer-multiple` | +1.02 | +63.6% | −88.0% | 6.0% |
| `crypto-m2-liquidity` | +1.02 | +64.1% | −88.0% | 4.3% |
| `crypto-nasdaq-trend` | +1.01 | +60.2% | −74.9% | 4.3% |
| `bitcoin-attention` | +0.90 | +38.0% | −64.9% | 2.8% |
| `eth-btc-rotation-monthly` | +0.89 | +50.9% | −89.6% | 7.0% |
| `crypto-faber-10m` | +0.85 | +39.8% | −81.3% | 8.5% |
| `crypto-low-skewness-quarterly` | +0.80 | +39.8% | −90.9% | 3.2% |
| `crypto-fed-holdings-growth` | +0.78 | +34.1% | −86.4% | 2.5% |
| `crypto-junk-rally` | +0.76 | +31.5% | −58.6% | 2.3% |
| `crypto-lending-standards` | +0.75 | +33.9% | −89.1% | 2.7% |
| `crypto-reversal-quarterly` | +0.64 | +22.9% | −94.7% | 3.1% |
| `crypto-52-week-high-monthly` | +0.64 | +24.4% | −88.8% | 5.9% |
| `crypto-beat-bitcoin-quarterly` | +0.63 | +22.9% | −90.6% | 5.0% |
| `crypto-max-momentum-monthly` | +0.50 | +7.9% | −99.0% | 2.8% |

The members' daily returns are correlated from 0.35 (`crypto-dollar-falling` with `crypto-junk-rally`) to 0.94 (`crypto-mayer-multiple` with `crypto-vol-managed`), with a median of 0.68.

**The thesis did not hold.** It named a net Sharpe ratio at or below the best member's as a refutation. The book's +0.76 is below `crypto-dollar-falling`'s +1.47 over the same span. On the members' basis (+0.72), it is below 16 of its 20 members'. It is also below `crypto-macro-signal-mix`'s recorded +1.09. The drawdown, −79.2%, is smaller than 12 of the 20 members', so "smaller than most members'" only just held. The costs held: they took 20% of the Sharpe ratio before costs, against the limit of a third.

**Why it fell short.** A plain average of the 20 members' daily returns has a Sharpe ratio of +1.04 on the same basis, so the members were good enough, and the book lost about 0.3 between that average and its own result. This run doesn't split that loss. Three parts are likely, and none is measured here:

- **The weights.** HRP gave the least weight to the calmest-correlated, best sleeve, `crypto-dollar-falling` (2.4% on the last day), and the most to `crypto-vol-managed` (19.3%), the low-volatility sleeve that is most like the others. Inverse variance rewards low volatility, not a high Sharpe ratio, and in this pool the two don't go together.
- **Costs and tax.** The book trades between 20 sleeves as the weights and the coins move, and it pays UK tax on what it sells. Each member's series is that member alone.
- **Like members.** A median correlation of 0.68 leaves HRP little to split. Every sleeve is long crypto or in bills, so in 2018 and 2022 most of them fell together.

Across the family's three trials, the four hand-picked slow members of `crypto-macro-signal-mix` did best. That mix was chosen with its members' results known, and this one by a rule, so the gap between them is partly the selection.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial, not the family's 3.
- **Quoted spreads for crypto.** The coins are on the range estimate (#1175).
- **Less correlated members.** No crypto strategy here is short, or holds an asset other than coins and bills.
- **A fresh pull.** The run used the local stores, not the network, through 11 December 2026. The portfolios store held no altcoins, so they came from the members' own stores.
- **A source with a sample end.** No source tests this mix, so there is no out-of-sample span after a source.

## Literature issues opened

None. Its outside sources, López de Prado (2016) and DeMiguel, Garlappi and Uppal (2009), are reviewed already.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.75 to +0.83, the maximum drawdown from 79% to 78%, and the turnover from 1.90% to 1.01% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.83 to +0.82, the maximum drawdown from 78% to 79%, and the turnover from 1.01% to 0.99% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.
