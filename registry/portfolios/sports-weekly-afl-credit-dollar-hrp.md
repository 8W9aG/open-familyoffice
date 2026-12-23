# The two slow AFL rules beside high-yield credit and the dollar, under hierarchical risk parity

Draw `draw-1223202309`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `afl-short-break-fade`, `fund-copy-weighted-hashed`, `fx-dollar-funding-band`, `spy-intraday-momentum-confirm-timed` and `vwehx-lending-standards`, with `hrp` weighting. The weighting is the draw's own.

## The members

The rule that chooses the members does not read their results. It takes each AFL rule that acts weekly or slower and that no portfolio holds, and each suggestion that acts weekly or slower and that has a thesis of its own.

- `afl-weekly-rating-value`, weekly: the AFL side that a weekly margin rating and the opening price together make worth at least 2% more than its odds.
- `afl-conversion-luck`, monthly: the AFL team with the worse luck in front of goal over its last five matches.
- `fx-dollar-funding-band`, quarterly, from the suggestions: four major currencies against the dollar, on large stretches of US financial commercial paper.
- `vwehx-lending-standards`, quarterly, from the suggestions: the high-yield fund VWEHX while US banks ease their lending standards, and bills otherwise.

The other suggestions are left out:

- `afl-short-break-fade` acts daily and `spy-intraday-momentum-confirm-timed` hourly. Either would make the portfolio act at that clock, and the draw's horizon is weekly.
- `fund-copy-weighted-hashed` is a control: it copies funds that a hash chooses, with no skill in the choice. It has no claim to earn a premium, so it is no source of return for a portfolio.

The recorded verdicts were seen before the choice. The two AFL rules and `fx-dollar-funding-band` are rejected alone, and `vwehx-lending-standards` is a candidate. So this portfolio carries that hindsight.

## The claim

Under hierarchical risk parity, two AFL betting rules, a dollar rule and a high-yield credit rule give one bankroll a Sharpe ratio over cash above that of the best member alone on the same calendar.

## The mechanism

- **The sources of return have no common cause.** An Australian football result does not depend on US bank lending or on the dollar. If each sleeve has a small positive premium, the mix keeps the mean and loses part of the risk.
- **Why HRP.** The two AFL rules bet on the same league at the same opening prices, so on some matches they hold the same side or opposite sides. HRP clusters sleeves by correlation, then splits the risk between clusters. So the two AFL rules should share the risk of about one sleeve, and not count as two independent sources. It inverts no covariance matrix, so a noisy correlation does less harm.
- **Who loses.** Bookmakers whose opening prices leave out ratings and luck. Holders who sell high-yield bonds late in a credit squeeze. Holders of foreign currency who do not read the funding of US dealers.

The counter-claim is strong. A weighting makes no edge. Both AFL rules lose to the margin in their own records or earn no more than noise. HRP reads variance and correlation, not the mean, so it gives them weight whether or not they earn it.

## The sources

- López de Prado (2016), `docs/literature/hierarchical-risk-parity.md`: the weighting. Its test is a simulation, so it has no sample end that bears on these data.
- DeMiguel, Garlappi and Uppal (2009), `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often fail to beat equal weights out of sample.
- The members' own sources: Lown and Morgan (2006), issue #1628, for the credit rule, and Adrian, Etula and Shin (2015), issue #2245, for the dollar rule.

No source tests this combination. So the spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

- **VWEHX** has no ticker report. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) has three edges into it: from US consumer prices (monthly, lag 3, negative), and from SPY and IVV (daily, lag 2, positive). None is the lending survey.
- **The currencies.** `docs/tickers/EURUSD.md` says that the latest build has no usable edge into EURUSD. The 2020 build has edges into EURUSD from the euro future and the dollar index, and edges into AUDUSD and NZDUSD from rates, prices and a New Zealand fund. None is financial commercial paper.
- **AFL** has match rows and no daily bars, so the graph has no edge into it.

The thesis uses none of these edges.

## The exact rule

- Strategies: the four members, each run alone with its own parameters.
- Each sleeve is a share of one bankroll. Before its first date and after its last date, a sleeve earns the bill rate.
- The calendar is every time at which a member has a return. The price of VWEHX, the currencies and the matches close at different times, so each has its own rows.
- Weighting: `hrp`, with `window: 600`, on each sleeve's last 600 returns less the bill rate, from times before the rebalance only. A full year of the calendar has about 252 fund days, 260 currency days and 96 match dates, so 600 rows hold about one AFL season. A shorter window would move the weights with the season. No other window is run.
- A sleeve with no excess return in the window gets weight 0. Until the window has filled, the harness's fallback is equal weights.
- Rebalance: at the first time of each ISO week. Between rebalances, the sleeves drift. Money moved in or out of a price sleeve pays the venue's costs.
- Benchmark: cash, the three-month bill rate.

**Known before the run.** The members start at different times: VWEHX in 1990, the currencies in 2004 and AFL in 2013. So the portfolio is the credit sleeve alone for much of its history. The separate rows also make the correlation between the fund and the currencies look like 0, whatever it is.

## The result expected, and what refutes it

Expected: the claim does not hold. The AFL sleeves are several times as volatile as the credit sleeve, so I expect them to have a mean weight below 5% each. The credit sleeve should have the largest weight and most of the return. The dollar sleeve has a small premium, so it should lower the Sharpe ratio a little. If the deflated Sharpe ratio passes, the pass belongs to the credit sleeve, which is already a candidate.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below the best member's on the same calendar.

The span from 2013-03-22, when all four sleeves can trade, is reported too, as a reading and not as a second test.
