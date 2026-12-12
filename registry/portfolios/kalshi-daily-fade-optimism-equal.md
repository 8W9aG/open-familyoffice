# Fade a day's Kalshi move, sell yes to takers' optimism as a maker, and hold GDP favourites, with equal weights

Draw `draw-1212002706`: a revise draw for a daily portfolio in the prediction markets market. It revises `kalshi-daily-fade-follow-invvol`, so it is a new trial in that portfolio's family. That portfolio stays published with its verdict, rejected. A portfolio spec has no `family` field yet (#1554), so the harness counts this run as 1 trial. The family has 2 trials: the fade, follow and GDP portfolio, and this one. This thesis is committed before any test.

## In brief

- **Claim:** Equal shares of a Kalshi fade rule, a maker rule that sells yes to takers' optimism, and GDP favourites beat the best member's Sharpe ratio over cash.
- **Rule:** Hold the three rules as sleeves of one bankroll, a third each, set again each day.
- **Result:** Sharpe +0.31 and +5.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.7%; rejected.

## What failed, and what this revision changes

`kalshi-daily-fade-follow-invvol` held `kalshi-daily-reversal`, `kalshi-large-taker-follow` and `kalshi-gdp-favourites` with inverse-volatility weights. It had a Sharpe ratio over cash of −0.43, and it was rejected. Its write-up gives two causes:

1. **The follow rule lost.** `kalshi-large-taker-follow` lost 6.7% a year against cash, and inverse-volatility weights gave it a third of the portfolio's risk. Its premise, that a day's large takers are informed, is the opposite of the fade rule's, that a day's large move is an overreaction. In the same markets the fade rule earned +2.9% a year over cash. So of the two premises the run tested, the fade premise held and the follow premise did not.
2. **The portfolio held almost nothing.** Its mean gross exposure was 0.90%, under the position check's least of 1%. Inverse-volatility weights gave about two thirds of the bankroll to `kalshi-gdp-favourites`, the least volatile sleeve, and that sleeve holds a contract on only about a fifth of the days. So most of the bankroll stayed in bills.

This revision makes one change for each cause:

1. **It replaces the follow rule with `kalshi-macro-yes-optimism-maker`.** That rule also bets against the takers, as the fade and GDP rules do: it sells yes to takers who buy yes too often. It is the one daily-horizon Kalshi rule in a family that the portfolio did not hold (the other daily rules are `kalshi-daily-vwap-reversal`, a revision of the fade rule, and `kalshi-macro-yes-optimism-fade`, the taker form of the same idea). It fills as a maker, at Kalshi's maker fee, so it does not pay the taker fee that the parent's write-up names as a cost of the follow rule.
2. **It gives each sleeve a third of the bankroll** (`weighting: equal`), set again each day. So the idle GDP sleeve holds a third, not two thirds.

## The claim

Equal shares of a daily fade of Kalshi's large moves, a daily maker rule that sells yes to takers' optimism, and the GDP favourites rule give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

All three rules take the other side of takers' errors in Kalshi's macro markets:

- **`kalshi-daily-reversal`** buys against a day's price move of 10c or more in Fed, CPI and payrolls markets. Its premise is that traders overreact (Sung et al. 2019).
- **`kalshi-macro-yes-optimism-maker`** bids for no in mid-priced (30c to 70c) Fed, CPI, payrolls and GDP markets, at the last no price. Its premise is that Kalshi's takers buy yes more often than yes settles, so the makers who sell yes to them earn a YES-optimism tax (Bartlett and O'Hara 2026).
- **`kalshi-gdp-favourites`** buys the 85c to 97c side of GDP markets in their last three weeks. Its premise is the favourite–longshot bias (Bürgi, Deng and Whelan 2025).

The three errors are different, and the rules act on different contracts: the fade rule after a large move, the maker rule at mid prices, and the GDP rule at high prices near the release. So their returns should have low correlations, and a mix of them has a lower volatility than its members.

Who loses: the takers whose errors the rules bet against. These are traders who overreact to a day's news, takers who buy yes because they want an event to happen, and takers who buy longshots.

## The sources

- DeMiguel, Garlappi and Uppal (2009), for 1/N weights, which `kalshi-daily-rules-equal` also cites. The weighting is not from a source about event contracts, so the spec has no `source` and the run has no split at a source's date.
- The members' sources: Sung et al. (2019) and Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, and Bartlett and O'Hara (2026), which `kalshi-macro-yes-optimism-maker` cites.
- The members' own recorded runs (`backtests/<id>.json`), from 2 July 2021 to December 2026:

| Member | Return a year | Volatility | Sharpe over cash | Mean gross exposure | Time in market |
| --- | --- | --- | --- | --- | --- |
| `kalshi-daily-reversal` | +6.6% | 11.2% | +0.30 | 1.34% | 77% |
| `kalshi-macro-yes-optimism-maker` | +4.4% | 6.0% | +0.14 | 1.29% | 98% |
| `kalshi-gdp-favourites` | +3.6% | 2.3% | −0.05 | 0.49% | 22% |

Each member is rejected alone.

## What the dependency graph says

The members trade Kalshi contracts, which are not series in the dependency graph, and no ticker report covers them. So the thesis uses no graph edge.

## The exact rule

- Strategies: `kalshi-daily-reversal`, `kalshi-macro-yes-optimism-maker` and `kalshi-gdp-favourites`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `equal`, a third to each sleeve.
- Rebalance: each day, the finest horizon of the members (`schedule.finest`).
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: with bills at about 3.7% a year, the members' excess returns over cash are about +2.9%, +0.7% and −0.1% a year. A third of each gives an excess of about +1.2% a year. If the members' returns are uncorrelated, the portfolio's volatility is about a third of the root of the sum of their squared volatilities, about 4.3% a year, and its Sharpe ratio over cash is about +0.27. That is close to the best member's +0.30, and below it. The mean gross exposure should be about a third of the members' sum, about 1.04%, so the position check should pass, but only just. One trial can't give a deflated Sharpe ratio near 0.95 with a Sharpe ratio near +0.3 over five years. So the most likely verdict is `rejected`, with a Sharpe ratio over cash above the parent's −0.43.

Refuted if the Sharpe ratio over cash is at or below +0.30 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0. The revision's two changes are judged apart: the swap held if the portfolio's excess over cash is above 0, and the equal weights held if the mean gross exposure is at or above 1%.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-daily-fade-optimism-equal --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store was a copy of the parent's store: the stored Kalshi pull that the members read, and FRED's three-month bill rate (DTB3). The run has 1,990 daily periods, from 2 July 2021 to 12 December 2026, and 811 bets in all. Each sleeve had a third of the bankroll.

| | Sharpe over cash | Excess a year | Share of the portfolio's risk |
| --- | --- | --- | --- |
| The portfolio | +0.31 | +1.3% | |
| `kalshi-daily-reversal` | +0.30 | +3.3% | 76% |
| `kalshi-macro-yes-optimism-maker` | +0.14 | +0.8% | 23% |
| `kalshi-gdp-favourites` | −0.05 | −0.1% | 0.5% |

The portfolio returned +5.03% a year against bills' +3.73%, with a volatility of 4.4% a year and a drawdown of 5.7%. Its verdict is **rejected**:

- The deflated Sharpe ratio is 0.77, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is above 0, and the check passes.
- The position check passes: the mean gross exposure is 1.04%, at the least of 1% or above it.

**The thesis held, but only by a margin that is noise.** The Sharpe ratio over cash, +0.306, is above the best member's +0.295 by 0.01. Over five years, that difference is far smaller than the error of either number. The result is close to the one that the thesis expected: a Sharpe ratio of about +0.27, an excess of about +1.2% a year, a volatility of about 4.3% a year, and an exposure of about 1.04%. The correlations of the members' daily excess returns were low: +0.11 between the fade and maker rules, −0.04 between the fade and GDP rules, and −0.25 between the maker and GDP rules.

**What the revision fixed.** Both changes did what they were for:

1. **The swap.** The excess over cash changed from −1.2% a year to +1.3% a year, and the Sharpe ratio over cash from −0.43 to +0.31. The maker rule earns a small excess where the follow rule lost 6.7% a year.
2. **The equal weights.** The mean gross exposure changed from 0.90% to 1.04%, so the position check passes. But it passes only just, because each member holds about 1% of its sleeve or less.

**What it did not fix.** Equal shares of the bankroll are not equal shares of the risk. The fade rule, the most volatile sleeve, takes three quarters of the portfolio's risk, and the GDP sleeve takes almost none. So the portfolio is mostly the fade rule with less volatility, and its Sharpe ratio is close to the fade rule's. A mix can't have a deflated Sharpe ratio much above that of its best member when one member takes most of the risk.

## What it had to do without

- **A source date.** No `source`, so there is no split after a source's date.
- **A family count.** A portfolio spec has no `family` field yet (#1554), so the deflated Sharpe ratio counts 1 trial, not the family's 2. With 2 trials it would be lower.
- **Order books.** Each member reads last trades, not quotes. The fade rule fills at a later taker trade on its side, and the maker rule fills only when a taker trades through its bid. Many orders find no fill, so each sleeve holds less than its rule asks. See `wanted` in the spec.

## Literature issues

None opened. Sung et al. (2019) has #1743, and Bartlett and O'Hara (2026) has #1782. DeMiguel, Garlappi and Uppal (2009) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`.
