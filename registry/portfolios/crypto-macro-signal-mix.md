# Four slow crypto signals in equal shares

Draw `draw-1204081709`: a revise draw for a daily portfolio in the crypto market. It revises `crypto-signal-mix`, as a new trial in the same family. This thesis was written before any test.

## In brief

- **Claim:** Four slow crypto signals that read trend, M2, the dollar and the VIX are less alike than three, so their equal-share mix beats its best member's net Sharpe ratio.
- **Rule:** Hold `crypto-momentum-180d`, `crypto-m2-liquidity`, `crypto-dollar-falling` and `crypto-vix-calm` at a quarter of the capital each, with trades netted before costs.
- **Result:** Sharpe +1.31 against buy and hold's +1.05 from 2015 to 2026, with a drawdown of 58% against 88%; candidate.

## The claim

Four crypto timing signals that read different information, and that change at most once a month or once a quarter, are less alike than `crypto-signal-mix`'s three. So an equal-share mix of the four earns a higher net Sharpe ratio than `crypto-signal-mix`, and a higher one than its best member.

## What failed in `crypto-signal-mix`

- **Costs.** Its turnover was 6.07% a period, and costs took 93% of the Sharpe ratio before costs. Most of that turnover came from `crypto-trend-ma`, which trades each day on a 20-day average (17% turnover a period alone). That member is now rejected, with a net Sharpe ratio below 0.
- **Like members.** The volatility fell only from 52.8% to 50.6%. Two of its three members were price trends on the same coins, so they were in and out of the market at about the same times.

## The mechanism

Each member holds BTC-USD and ETH-USD in equal shares, or three-month bills. They differ only in when they hold the coins:

- `crypto-momentum-180d` (weekly): the coin's own return over 180 days is above 0. This is the price trend, the latest revision in `bitcoin-momentum-180d`'s family.
- `crypto-m2-liquidity` (quarterly): US M2 grew over the last 12 months.
- `crypto-dollar-falling` (quarterly): the Fed's broad dollar index fell over its last 63 values.
- `crypto-vix-calm` (monthly): the VIX is below its median of the last 252 values.

Only one of the four reads the coins' prices. The other three read money supply, the dollar and equity fear, which can change before a crypto price falls or after it. So the four are out of the market at different times, and the mix's exposure moves in quarters of the book, not all at once. The slowest member acts once a quarter and the fastest once a week, so the members' own turnover is low. The cost that is left is the daily rebalance between the sleeves as the coins move.

Who loses: holders who buy and sell crypto on liquidity and risk appetite with a delay. The members' own write-ups give each signal's case.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: equal weights are hard to beat out of sample. No source tests this mix, so the portfolio has no `source`, sample end or publication date, and no "after the source" split.
- The four members' own runs and write-ups. The members were chosen with their results known: each is the candidate of its signal type with the highest net Sharpe ratio in the registry. That is selection on the same sample, so the result is in sample. The deflated Sharpe ratio should count this family's trials, but it can't yet (#1554).

## The exact rule

- Strategies: `crypto-momentum-180d`, `crypto-m2-liquidity`, `crypto-dollar-falling` and `crypto-vix-calm`, one from each of four families.
- Weighting: `equal`, a quarter each, rebalanced each day, with trades netted across the four before costs (`portfolios.combined`).
- Family: `crypto-signal-mix`, in words only. A portfolio spec has no `family` field yet (#1554), so the spec can't name it, and the deflated Sharpe ratio counts 1 trial. (This line first gave the family as a spec field. It was changed before the test, when the spec refused it.)

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `crypto-signal-mix`'s and above the best member's, a drawdown smaller than every member's, and costs that take less than half the Sharpe ratio before costs.

Refuted if the net Sharpe ratio is at or below the best member's, as the harness measures them over the same span. It is also refuted if costs still take more than half the Sharpe ratio before costs. All four members hold the same two coins, so in a long crypto bear market all four may be in at its start, and the drawdown may stay deep.

## The result

The test: `scripts/backtest_portfolios.py --only crypto-macro-signal-mix --only crypto-signal-mix --pull`, one run of `portfolios.evaluate_portfolio` for each, with idle cash at FRED's three-month bill rate (`DTB3`) and the UK tax regime. The mix has 4,154 daily periods from 2015-07-21 to 2026-12-03. The members' columns are each member alone over the same span, from the record's `members` series, with the Sharpe ratio over the bills.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over its benchmark after costs and tax is −0.000447 a period, so it does not beat buy and hold of the coins after tax.

| Metric | Mix, net | `crypto-momentum-180d` | `crypto-m2-liquidity` | `crypto-dollar-falling` | `crypto-vix-calm` | Buy and hold |
| --- | --- | --- | --- | --- | --- | --- |
| A year | +56.0% | +59.6% | +65.8% | +82.0% | +59.9% | +58.5% |
| Volatility | 50.8% | 61.4% | 71.7% | 52.3% | 50.4% | 66.4% |
| Sharpe ratio | +1.09 | +1.04 | +1.04 | +1.37 | +1.14 | +0.99 |
| Max drawdown | −61.1% | −86.0% | −88.0% | −75.7% | −52.9% | −83.8% |

Mean gross exposure was 63.2%. Turnover was 1.51% a period, and costs took 13% of the Sharpe ratio before costs, within Carver's limit of a third.

The members' daily returns are correlated from 0.53 (`crypto-dollar-falling` with `crypto-vix-calm`) to 0.80 (`crypto-momentum-180d` with `crypto-m2-liquidity`).

In the same run, `crypto-signal-mix` earned a Sharpe ratio of +0.54 over the bills, with a drawdown of −90.2% and turnover of 6.75% a period. Its costs took 56% of its Sharpe ratio before costs. Its record was not changed by this PR.

**The thesis did not hold.** It named a net Sharpe ratio at or below the best member's as a refutation. The mix's +1.09 is below `crypto-dollar-falling`'s +1.37 over the same span, and below `crypto-vix-calm`'s +1.14. Its drawdown, −61.1%, is deeper than `crypto-vix-calm`'s −52.9%, so the expected drawdown below every member's did not come either.

**What the revision fixed.** The two failures it addressed did improve:

- **Costs.** Turnover fell from 6.75% to 1.51% a period, and costs' share of the Sharpe ratio fell from 56% to 13%. That part of the thesis held.
- **Like members.** Against `crypto-signal-mix` in the same run, the Sharpe ratio rose from +0.54 to +1.09 and the drawdown from −90.2% to −61.1%. The mix's volatility, 50.8%, is close to its two calmest members' and well below the two price-like members'.

The mix still averages a strong member with weaker ones. Equal weights pay for the diversification with the best member's lead. The four members hold the same two coins, with correlations of 0.53 to 0.80, so the gain from mixing is too small to close that gap. The members were also chosen with their results known (see the sources), so even this result is in sample.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial, and not `crypto-signal-mix`'s trial too.
- **Quoted spreads for crypto.** BTC-USD and ETH-USD are on the range estimate (#1175).
- **Less correlated members.** No crypto strategy here is short, or holds another asset than BTC-USD, ETH-USD and bills.
- **A source with a sample end.** No source tests this mix, so there is no out-of-sample span after a source.

## Literature issues opened

None. Its one outside source, DeMiguel, Garlappi and Uppal (2009), is reviewed already.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the portfolio's Sharpe ratio beats its benchmark's by 0.0013 a period, and its mean excess is −0.000592 a period. The verdict moves from "candidate" to "paper trade".

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +1.15 to +1.31, the maximum drawdown from 63% to 58%, and the turnover from 1.34% to 1.00% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +1.31 to +1.33, the maximum drawdown from 58% to 58%, and the turnover from 1.00% to 0.92% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.
