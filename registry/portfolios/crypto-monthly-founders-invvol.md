# Every monthly crypto family's first rule, by inverse volatility

Draw `draw-1214074302`: an explore draw for a portfolio in the crypto market at the monthly horizon, with `inverse_volatility` weights. This thesis was written before any test.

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
