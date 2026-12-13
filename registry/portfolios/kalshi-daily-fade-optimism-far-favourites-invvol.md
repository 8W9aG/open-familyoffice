# Fade a day's Kalshi move, buy no against takers' optimism, and hold far Fed favourites, under inverse-volatility weights

Draw `draw-1213010736`: a revise draw for a daily portfolio in the prediction markets market, on `kalshi-daily-fade-follow-invvol`. This thesis is committed before any test. It is a new trial in the parent's line of work: the parent's result stays published. Portfolios have no `family` field (`units.Portfolio`), so the spec names the parent in its description, as `kalshi-daily-fade-optimism-equal` does.

## What failed, and what this revision changes

`kalshi-daily-fade-follow-invvol` held `kalshi-daily-reversal`, `kalshi-large-taker-follow` and `kalshi-gdp-favourites` with inverse-volatility weights. Its Sharpe ratio over cash was −0.43, and it was rejected. Its write-up gives two causes:

1. **The follow rule lost** 6.7% a year against cash, and took a third of the portfolio's risk.
2. **The portfolio held almost nothing.** Its mean gross exposure was 0.90%, under the position check's least of 1%. Inverse-volatility weights gave about two thirds of the bankroll to `kalshi-gdp-favourites`, the least volatile sleeve, and that sleeve holds a contract on only about a fifth of the days (its own mean gross exposure is 0.49%).

An earlier revision, `kalshi-daily-fade-optimism-equal`, swapped the follow rule for a maker rule and changed the weights to equal shares. Its write-up says what that did not fix: equal capital is not equal risk, and the fade rule took three quarters of the risk. So this revision keeps the parent's inverse-volatility weights, which give each sleeve about the same risk, and changes the two sleeves that failed:

1. **The follow rule goes, and `kalshi-macro-yes-optimism-fade` joins.** It bets against the takers, as the fade rule does, where the follow rule bets with them. It is the root of its family. The earlier revision took the family's maker form; this one takes the root, the rule as its thesis first stated it.
2. **The GDP favourites sleeve goes, and `kalshi-fed-far-favourites` joins.** The low-volatility sleeve takes most of the bankroll under inverse-volatility weights, so it must hold a contract on most days. Of the four favourite–longshot rules that are the roots of their families (`kalshi-fed-far-favourites`, `kalshi-fed-final-week-favourites`, `kalshi-macro-favourites` and `kalshi-gdp-favourites`), it is the one whose mean gross exposure alone passes the position check: 4.35%, against 0.17%, 0.74% and 0.49%. The choice reads exposure, not returns.

`kalshi-daily-reversal` stays.

## The claim

Inverse-volatility weights on three Kalshi rules that each bet against a different error of the crowd give a Sharpe ratio over cash above that of the best member alone, and hold enough to pass the position check.

## The mechanism

- **`kalshi-daily-reversal`** buys against a day's price move of 10c or more in Fed, CPI and payrolls markets. Its premise is that traders overreact (Sung et al. 2019). The losers are the traders who chase a move.
- **`kalshi-macro-yes-optimism-fade`** buys no in Fed, CPI, payrolls and GDP markets priced 30c to 70c in their last 30 days. Its premise is that Kalshi's takers buy yes more often than yes settles (Bartlett and O'Hara 2026). The losers are the yes takers.
- **`kalshi-fed-far-favourites`** buys the 80c to 95c side of Fed decision markets 30 to 100 days before they close. Its premise is that a prediction market underprices favourites far from expiry, because traders won't tie up money for months (Page and Clemen 2013). The losers are the longshot buyers far from the meeting.

The three bet on different errors, at different times to expiry, and partly in different markets. So their returns should correlate little, and a mix should be less volatile than its members. Inverse-volatility weights give each sleeve about the same risk, so the most volatile sleeve, the fade rule, doesn't take most of it, as it did under equal weights.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`, for weights in inverse proportion to volatility. No source of this weighting is about event contracts, so the spec has no `source` and the run has no split at a source's date.
- The members' sources: Sung et al. (2019) and Bartlett and O'Hara (2026), reviewed in `docs/literature/kalshi-makers-takers.md` and in the members' write-ups, and Page and Clemen (2013), reviewed in `docs/literature/prediction-market-calibration.md`.
- The members' own recorded runs (`backtests/<id>.json`), from July 2021 to 12 December 2026. Their returns and volatilities, against bills' +3.73% a year: `kalshi-daily-reversal` +2.66% a year with a volatility of 9.0%, `kalshi-macro-yes-optimism-fade` +6.71% with 7.0%, and `kalshi-fed-far-favourites` +3.83% with 2.1%. Each member is rejected alone. Their Sharpe ratios over cash are about −0.12, +0.43 and +0.04.

## What the dependency graph says

The members trade Kalshi contracts, which are not series in the dependency graph, and no ticker report covers them. So the thesis uses no graph edge.

## The exact rule

- Strategies: `kalshi-daily-reversal`, `kalshi-macro-yes-optimism-fade` and `kalshi-fed-far-favourites`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, each sleeve's weight in inverse proportion to the standard deviation of its last 250 daily returns less the bill rate (`window: 250`, the parent's).
- Rebalance: each day, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: with the members' full-sample volatilities, the weights are about 15% to the fade rule, 20% to the optimism rule and 65% to the far favourites rule. With their excess returns over cash (−1.1%, +3.0% and +0.1% a year), that gives an excess of about +0.5% a year. If the members are uncorrelated, each sleeve adds about 1.4% a year of volatility, so the portfolio's is about 2.4% a year, and its Sharpe ratio over cash is about +0.2. That is below the best member's +0.43. The mean gross exposure should be about 0.15 × 1.15% + 0.20 × 2.05% + 0.65 × 4.35%, about 3.4%, so the position check should pass. One trial can't give a deflated Sharpe ratio near 0.95 with a Sharpe ratio near +0.2. So the most likely verdict is `rejected`, with a Sharpe ratio over cash above the parent's −0.43.

Refuted if the Sharpe ratio over cash is at or below +0.43 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0. The two changes are judged apart: the swap of the follow rule held if the excess over cash is above 0, and the swap of the GDP sleeve held if the mean gross exposure is at or above 1%.
