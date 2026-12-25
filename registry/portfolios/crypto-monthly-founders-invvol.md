# Every monthly crypto family's first rule, by inverse volatility

Draw `draw-1214074302`: an explore draw for a portfolio in the crypto market at the monthly horizon, with `inverse_volatility` weights. This thesis was written before any test.

## In brief

- **Claim:** Inverse-volatility weights over the first rule of each monthly crypto family beat the best member's net Sharpe ratio.
- **Rule:** Hold eleven monthly crypto sleeves at inverse-volatility weights from 365 daily returns, set again each day, with trades netted before costs.
- **Result:** Sharpe +0.81 against buy and hold's +0.77 from 2015 to 2026, with a drawdown of 85% against 92%; candidate.

## The claim

Inverse-volatility weights over the first rule of each monthly crypto family earn a higher net Sharpe ratio than the best of those rules over the same span.

## Why these members

The draw suggested four strategies: `crypto-nasdaq-trend`, `football-match-significance`, `futures-dual-ma-trend` and `kalshi-taker-flow-fade`. This portfolio keeps `crypto-nasdaq-trend`, the draw's crypto pick, which acts monthly. It leaves out the other three. `futures-dual-ma-trend` is daily, so it would make the portfolio daily. The two betting rules make sleeves of bets, not coins, and they are not in the crypto market.

The other ten members come from a rule, not from their results over the portfolio's span. The rule takes each strategy that is the first rule of its family (it has no `family`), acts monthly, holds coins, and is not rejected. Ten strategies pass, with `crypto-nasdaq-trend` the eleventh:

- **Gates on BTC-USD, ETH-USD or both, with bills when the gate is shut:** `bitcoin-attention`, `btc-halving-cycle`, `crypto-faber-10m`, `crypto-junk-rally`, `crypto-momentum-30d`, `crypto-nasdaq-trend` and `crypto-vix-calm`.
- **Always in coins:** `eth-btc-rotation-monthly` (BTC-USD or ETH-USD), and three picks of four from 14 coins, `crypto-52-week-high-monthly`, `crypto-low-volatility-monthly` and `crypto-max-momentum-monthly`.

The rule leaves out `crypto-real-yield-falling`, the only rejected first rule, and every revision, such as `crypto-nasdaq-trend-two-votes`. All eleven members are also in `crypto-weekly-founders-hrp`, which held 20 weekly, monthly and quarterly sleeves under hierarchical risk parity (HRP).

## The mechanism

Each member's own write-up gives its case: trend on the coins or on the Nasdaq-100, calm equity markets, junk stocks that rally, attention, the halving cycle, and the cross-section of coins. Who loses is each member's loser, mostly holders who stay in coins through a crash.

The last two crypto portfolios found that risk-based weights reward low volatility, not a high Sharpe ratio (`crypto-weekly-founders-hrp`, `crypto-monthly-paper-trades-hrp`). Across markets the two went in opposite directions: the calm bond sleeves had the lowest Sharpe ratios. Within crypto they should go in the same direction. A gated sleeve spends part of each year in bills, so its trailing volatility is lower than an always-in sleeve's. In the members' own records, the gates also lifted the Sharpe ratio above holding the coins, because they were in bills during much of each crash. So inverse volatility should move capital from the four always-in sleeves, with 80% or more volatility a year, toward the seven gates. It should move most capital toward a gate that is shut, which keeps the book out of the coins while a crash runs.

Inverse volatility reads each sleeve's own volatility only, not the correlations (`portfolio_weights.inverse_volatility_weights`). So it doesn't make the mistake that HRP's clusters can make, which is to put the many alike BTC and ETH gates into one cluster and give the few cross-section sleeves half the capital.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse-volatility weights are the equal-risk-contribution portfolio when the correlations are all the same, and its volatility is between that of minimum variance and of equal weights.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often lose to equal weights out of sample. Inverse volatility estimates only the volatilities, the most stable input.
- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: the HRP that `crypto-weekly-founders-hrp` used.
- The eleven members' own runs and write-ups. Their labels were known when the rule was written, and the rule takes only those not rejected, so the result is in sample.

No source tests this mix, so the portfolio has no `source`, sample end or publication date, and no "after the source" split.

## What the dependency graph says

No ticker report in `docs/tickers/` covers BTC-USD, ETH-USD or the other 12 coins, and no member names a graph edge. The thesis uses no edge.

## The exact rule

- Strategies: `bitcoin-attention`, `btc-halving-cycle`, `crypto-52-week-high-monthly`, `crypto-faber-10m`, `crypto-junk-rally`, `crypto-low-volatility-monthly`, `crypto-max-momentum-monthly`, `crypto-momentum-30d`, `crypto-nasdaq-trend`, `crypto-vix-calm` and `eth-btc-rotation-monthly`.
- Weighting: `inverse_volatility` over each sleeve's last 365 daily book returns, set again each period, with trades netted across the sleeves before costs. The coins trade every day, so 365 daily periods is about a year, the window of `crypto-weekly-founders-hrp`.
- No `family`: this is a new portfolio with its own member rule and weighting.

## The result expected, and what refutes it

Expected: over the span when all eleven members are live, a net Sharpe ratio above the best member's, a drawdown below every always-in sleeve's, and costs that take less than a third of the Sharpe ratio before costs. On most days, the seven gates should have more of the capital than the four always-in sleeves.

Refuted if the net Sharpe ratio is at or below the best member's over that span, or if costs take more than a third of the Sharpe ratio before costs. Two likely ways to fail:

- The members are all long BTC and ETH or bills, so they are highly correlated. Then no weighting lifts the book above its best member, as in `crypto-weekly-founders-hrp`, whose +0.76 was far below its best member's +1.47.
- A gate that has been shut for almost the whole window has the volatility of bills, close to 0. Then it takes almost all the capital, and the book sits in bills until that gate's window fills with coin returns again, after the rally has started.

## The result

The test: `scripts/backtest_portfolios.py --only crypto-monthly-founders-invvol --store <scratch>`, one run of `portfolios.evaluate_portfolio`, with idle cash at FRED's three-month bill rate (`DTB3`) and the UK tax regime. The scratch store was a copy of the local portfolios store, with each member's series copied from that member's own store where the portfolios store had none. The coins ran to 12 December 2026. The record has 4,163 daily periods from 2015-07-21 to 2026-12-12. The last members to start, `btc-halving-cycle` and `crypto-52-week-high-monthly`, start on 2016-08-02.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997 against the level 0.95, over 1 trial. StepM does not reject a zero alpha at a family-wise error of 10%. Its Sharpe ratio over bills beats buy and hold's, but its mean excess over buy and hold after costs and tax is −0.000248 a period.

| Metric | Book, net | Buy and hold |
| --- | --- | --- |
| A year | +37.5% | +33.4% |
| Volatility | 65.8% | 80.3% |
| Sharpe ratio | +0.83 | +0.77 |
| Max drawdown | −85.3% | −92.3% |

Mean gross exposure was 89.7%, and the book held coins in 99.7% of the periods. Turnover was 1.1% a period, and costs took 11% of the Sharpe ratio before costs. The market beta was 0.91.

**The span when all eleven members are live,** from 2016-08-02 to 2026-12-12 (3,785 periods), is the fair test of the claim. This table uses the record's `series` and `members`, with the Sharpe ratio over the bills. The weight is the record's weight on the last day.

| Series | Sharpe ratio | A year | Volatility | Max drawdown | Last weight |
| --- | --- | --- | --- | --- | --- |
| The book, net | +0.78 | +38.0% | 68.5% | −85.3% | |
| `btc-halving-cycle` | +1.25 | +64.2% | 46.3% | −59.2% | 6.2% |
| `crypto-vix-calm` | +1.24 | +71.6% | 52.9% | −52.9% | 6.1% |
| `crypto-low-volatility-monthly` | +1.13 | +83.0% | 79.6% | −91.2% | 10.7% |
| `crypto-nasdaq-trend` | +1.08 | +68.5% | 67.1% | −74.9% | 10.2% |
| `crypto-momentum-30d` | +1.02 | +53.8% | 53.9% | −59.3% | 9.1% |
| `bitcoin-attention` | +0.98 | +44.4% | 45.3% | −64.9% | 4.8% |
| `crypto-faber-10m` | +0.88 | +43.5% | 55.8% | −81.3% | 11.8% |
| `crypto-junk-rally` | +0.84 | +37.5% | 49.7% | −58.6% | 5.5% |
| `eth-btc-rotation-monthly` | +0.82 | +43.5% | 81.9% | −89.6% | 14.2% |
| `crypto-52-week-high-monthly` | +0.67 | +26.5% | 81.7% | −88.8% | 14.5% |
| `crypto-max-momentum-monthly` | +0.41 | −1.6% | 90.9% | −99.0% | 6.9% |
| A plain average of the eleven | +1.07 | +57.6% | 54.2% | −69.6% | |
| Buy and hold | +0.70 | +29.8% | 81.9% | −92.3% | |

The members' daily returns are correlated from 0.44 to 0.88, with a median of 0.66 over the 55 pairs.

**The thesis did not hold.** It named a net Sharpe ratio at or below the best member's as a refutation. Over the span when all members are live, the book's +0.78 is below that of nine of the eleven members, and far below the best, `btc-halving-cycle`'s +1.25. It is also below the plain average of the eleven, +1.07. The other two expectations held. The book's drawdown, −85.3%, was shallower than each always-in sleeve's, from −88.8% to −99.0%, but deeper than each gate's. Costs took 11% of the Sharpe ratio before costs, within a third.

**Why it failed: the mechanism was wrong about the harness.** The thesis said that a shut gate, in bills, would have a low volatility and so take more capital. The harness doesn't weigh a sleeve by its past returns. It weighs each sleeve by the volatility over the window of the shares that the sleeve holds now (`portfolio_weights.book_returns`). A sleeve that holds nothing now has no spread, and it gets weight 0 (`portfolios.weights`). So a shut gate gives its capital to the sleeves that are still in coins, and the book stays in coins. Its gross exposure was 89.7%, and it held coins in 99.7% of the periods, while each gate is in bills for much of each crash. The gates earned their Sharpe ratios by stepping aside. The book takes that away: in a crash, when most gates shut, the capital goes to the always-in sleeves, the most volatile and the least Sharpe of the eleven. That is why the book's volatility, 68.5%, was above the plain average's, 54.2%, and its drawdown, −85.3%, was far deeper than the average's, −69.6%.

The first likely way to fail, high correlation, also held (median 0.66), but the weighting, not the correlation, made the book worse than its plain average.

## What it did without

- **A weighting that keeps a shut gate's share in bills.** No registered weighting does this. Each windowed weighting gives a sleeve with no holdings weight 0. Equal weights with no `weighting` keep each sleeve's share, so the plain average in the table above is the book that the thesis expected. Inverse volatility over each sleeve's own past book returns, bills included, would need a new weighting in `portfolio_weights.py`.
- **A fair choice of members.** The rule takes only members that are not rejected, whose labels were known, so the result is in sample.
- **Quoted spreads for crypto.** The coins are on the range estimate (#1175).
- **Survivors among the 14 coins.** The three cross-section sleeves read 14 coins that Coinbase listed by 2019 and still lists.
- **A source with a sample end.** No source tests this mix, so there is no span after a source.

## Literature issues opened

None. Its outside sources, Maillard, Roncalli and Teïletche (2010), DeMiguel, Garlappi and Uppal (2009) and López de Prado (2016), are reviewed already.
