# The two slow AFL rules beside high-yield credit and the dollar, under hierarchical risk parity

Draw `draw-1223202309`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `afl-short-break-fade`, `fund-copy-weighted-hashed`, `fx-dollar-funding-band`, `spy-intraday-momentum-confirm-timed` and `vwehx-lending-standards`, with `hrp` weighting. The weighting is the draw's own.

## In brief

- **Claim:** Under hierarchical risk parity, two AFL rules, a dollar rule and a credit rule beat the best of them alone.
- **Rule:** Hold the four as sleeves of one bankroll, with HRP weights over 600 rows, set again each week.
- **Result:** Sharpe +0.71 and +5.1% a year, against bills' +2.7% a year, from 1990 to 2026, with a drawdown of 9%, capped because the recorded verdicts were seen before the choice (#4253); candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --betting sports-weekly-afl-credit-dollar-hrp`, one run, through the mixed-portfolio harness. The store was a scratch folder with the members' own stored series and the AFL match table, staged on 2026-12-19. The calendar has 15,843 rows from 1990-10-02 to 2026-12-18. The AFL sleeves placed 858 and 1,303 bets, as in their own records. Protocol 15 landed on `main` before the merge, so the unit was run again on the same data. Every return is the same, and it is not a second trial.

**Verdict label: paper trade. The thesis is refuted all the same.** The two answer different questions. The harness asks whether the portfolio beats cash, and it does: the deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial, and the monthly Sharpe ratio over bills passes with p = 0.0002. The thesis asks whether the mix beats its best member, and it does not.

| Sleeve, 1990 to 2026 | A year | Volatility | Sharpe over cash | Max drawdown | Mean weight | Share of the risk |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Portfolio** | **+5.1%** | **3.1%** | **+0.75** | **−9.3%** | | |
| `vwehx-lending-standards` | +5.5% | 2.9% | +0.94 | −9.3% | 79.1% | 60.6% |
| `fx-dollar-funding-band` | +3.4% | 6.0% | +0.14 | −17.5% | 13.8% | 17.0% |
| `afl-conversion-luck` | +2.8% | 7.7% | +0.05 | −27.0% | 4.5% | 17.7% |
| `afl-weekly-rating-value` | +1.7% | 9.6% | −0.05 | −40.7% | 2.7% | 4.7% |
| Bills | +2.7% | | | | | |

Each row is on the portfolio's calendar, where a sleeve holds bills before its first date. The Sharpe ratios are the record's values a row, times the square root of 438 rows a year.

| Sharpe over cash | 1990 to 2003 | 2004 to 21 March 2013 | From 22 March 2013 |
| --- | ---: | ---: | ---: |
| **Portfolio** | **+0.66** | **+1.50** | **+0.32** |
| `vwehx-lending-standards` | +0.92 | +1.73 | +0.31 |
| `fx-dollar-funding-band` | | +0.32 | +0.05 |
| `afl-conversion-luck` | | | +0.09 |
| `afl-weekly-rating-value` | | | −0.09 |

- **The pass belongs to the credit sleeve.** It gives 82% of the portfolio's mean return. It is already a live rule of this registry, so the pass is not new evidence.
- **Betting is a small part of a sports betting portfolio.** The two AFL sleeves have 7% of the mean weight and 9% of the mean return, and they can bet only from 2013. The verdict says nothing about an edge in AFL odds. Both sleeves forecast worse than the closing price, and both have a negative closing line value.
- **From 2013, the mix is level with the credit rule.** Its Sharpe ratio is 0.02 higher there, which is far inside the noise of 14 years. Both are much lower than before.

The expectations were right on four points: the claim failed, each AFL sleeve had a mean weight below 5%, the credit sleeve carried the return, and the pass came from it.

**HRP gave the bankroll to the risky sleeves when the safe one was idle.** This was not expected. A diagnostic read the weights of the same run, week by week:

- The credit rule held bills from January 2022 to January 2024, while banks tightened. As its last returns left the window, its variance fell, and its weight rose to almost 1. In February 2023 its excess return had no spread left, so HRP gave it weight 0. The weight moved to the sleeves that were left. In 2023 the credit sleeve's mean weight was 9%, and the two AFL sleeves together had 47%. From February to May 2023, `afl-conversion-luck` alone held more than half of the bankroll.
- A new sleeve has the same fault with the opposite cause. It has a few returns in a window that is mostly zeros, so its variance looks tiny. The dollar sleeve got up to all of the bankroll in January 2004, and `afl-weekly-rating-value` got up to 77% in the last week of March 2013.

So the weights were the least like risk parity at the moments when a sleeve started or stopped. In 2023 that paid: the portfolio returned +9.9%, against +5.2% for the credit sleeve. It did so on AFL bets and a dollar position with no proven edge, so I read it as luck and not as a merit of the rule. Without 2023, the mix is behind the credit rule from 2013 too: +0.29 against +0.32.

**HRP had little to cluster.** The two AFL sleeves have a correlation of about 0.2 from 2013. Every other pair is near 0, in part because the fund, the currencies and the matches have separate rows. With correlations near 0, HRP is close to inverse-variance weights.

## What it did without

- **A weighting that knows an idle sleeve.** A sleeve in bills should keep its place, or its share should stay in bills. The windowed weightings give it weight 0 and hand its share to the others. A sleeve with a short history should wait until it has enough returns of its own.
- **One clock.** The fund, the currencies and the matches close at different times, so the covariance matrix can't see a move that they share on one day.
- **Four histories of one length.** The portfolio is one or two sleeves until 2013. The equal-weight warm-up, to February 1993, held three quarters of the bankroll in bills.
- **A live test.** The terms of the AFL odds file allow no wagering decision to rest on it. The unit stays `prelive`, whatever the verdict label.

It adds no `wanted` dataset. The members list their own.

## Literature

No new literature issue was opened. The verdict calls for a paper on this unit, which is issue #3997. López de Prado (2016) and DeMiguel, Garlappi and Uppal (2009) are reviewed in `docs/literature/`. Lown and Morgan (2006) is issue #1628, and Adrian, Etula and Shin (2015) is issue #2245.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.1668 to 0.0858, and its one-sided p-value rises from 0.0002 to 0.034, under the level of 0.10. The dollar sleeve held short positions, so it stays before tax. The verdict is still "paper trade". The returns in the record and in the text above stay before tax.

**Note, 2026-12-25 (#4253): verdict capped at `candidate` under protocol version 16.** Because the recorded verdicts were seen before choosing the members (`chosen_by_results: 2026-12-23`), the `member selection` check now caps the verdict at `candidate` (0 periods after 2026-12-23) until post-choice returns pass the paper-trade checks on their own.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +5.09% | +5.09% |
| Sharpe ratio, net | +0.712 | +0.711 |
| Maximum drawdown | -9.3% | -9.3% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

The verdict does not change.
