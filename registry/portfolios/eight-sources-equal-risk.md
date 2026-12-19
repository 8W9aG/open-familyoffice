# Eight sources of return at equal risk

Issue #3575. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** Eight sources of return that move little with each other, at equal risk in one pool of capital, beat the best of them alone.
- **Rule:** Hold one strategy from each source, sized to 2% volatility a year, or two-thirds of that for the three that overlap, with no leverage.
- **Result:** Not tested yet.

## The claim

Each source pays a modest return for its own reason. Their bad weeks fall at different times. So the pool's Sharpe ratio over bills is above the best member's on the same periods.

## The mechanism

- **Little overlap.** In the records, the weekly returns from 2016 of sports bets, prediction markets and Fed days have correlations with every other source between -0.07 and +0.07. The largest overlaps are company quality with futures (0.58) and futures with gold (0.57).
- **Overlap persists, and past returns don't.** Over the 84 passing strategies with enough data, a strategy's correlation with the pool in 2016 to 2021 predicts the same figure in 2021 to 2026 (0.80). Its Sharpe ratio does not (-0.27). So the members are sized by risk, not by past return.
- **Shared capital.** Fed days, sports bets and prediction markets hold little capital most of the time. The pool lends that capital to the other members.

## The exact rule

- One strategy from each source, by its own spec: `crypto-dollar-falling`, `kalshi-gdp-stock-quarter`, `football-odds-dispersion-named-books`, `gross-profitability-sp100`, `pre-fomc-drift-hourly`, `vwehx-lending-standards`, `futures-risk-parity-commodities-vol-target` and `gold-real-yield-shock-exit`.
- A member's size is 2% divided by the yearly volatility in its own record. Company quality, futures and gold get two-thirds of that, so the three together hold two shares of the risk.
- The members share a budget of 100% of the capital. When they ask for more, each is scaled down pro rata. Idle capital is in bills.
- There are no regime gates.

## Hindsight

- **The members were chosen with their records known.** Each was a candidate or a paper trade. The search states 100 trials, the number of strategies that were not rejected, with the variance of their Sharpe ratios.
- **A first look came before this thesis.** On weekly returns at equal risk, with no shared pool and no limit on overlap, the same eight gave a Sharpe ratio of 1.46 from 2016. So this is not a blind test.
- **The sizes know the future volatility.** Each size reads the strategy's whole record.

## The result expected, and what refutes it

Expected: a Sharpe ratio from 2016 a little below 1.46, and a volatility of 5% to 7% a year once every member has data. Crypto starts in 2015 and the Kalshi contracts start in 2021, so the early years hold fewer sources.

The claim is refuted if the pool's Sharpe ratio is not above its best member's on the same periods. The mechanism is refuted if one member gives more than a third of the pool's risk. The portfolio is not a candidate unless it passes the deflated Sharpe ratio check. The rules don't change after the test, whatever the result.

## The result

Not tested yet.
