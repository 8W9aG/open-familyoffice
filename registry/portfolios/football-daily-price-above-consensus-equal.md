# Three daily football rules that bet above the bookmakers' consensus, with equal weights

Draw `draw-1227051622`: an explore draw for a daily portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `football-cod-overreaction-deciles`, `football-draw-prone-teams-market-blend`, `usdjpy-gotobi-tokyo-fix`, `wdc-hyperscaler-capex-lead` and `wdc-pc-decoupling-spread`, with `equal` weighting. The weighting is the draw's own.

## In brief

- **Claim:** Three daily football rules that bet above the bookmakers' consensus price beat the best of them alone, with equal weights.
- **Rule:** Give each rule a third of one bankroll, set again each match date, and bet 1% of the sleeve on each bet.
- **Result:** Sharpe +0.93 and +4.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 5.9%; candidate.

## The members

The rule that chooses the members does not read their results. It takes the daily football rules that pass each of these conditions:

- The rule bets only when the best price of a bookmaker that the files name is above a fair price from the consensus of the bookmakers.
- The consensus is the only reference. A rule whose reference is Pinnacle's price is out, because football-data says that this price is out of date from 23 July 2025. A rule whose reference is partly a team's own record is out too.
- It bets with bookmakers and not on an exchange.
- It is the newest such rule of its family, so no idea is counted twice.

Three rules pass, one from each of three families:

- `football-odds-dispersion-named-books`: any outcome, on twelve divisions, when the named price beats the consensus by a margin of 0.05 in probability.
- `football-favourites-shin-consensus`: favourites in Italy and Greece, when the named price beats the consensus after Shin's method removes the margin.
- `football-low-scoring-close-draws-fair-price`: the draw in even matches between low-scoring teams, on five divisions, when the named price beats the consensus after the margin is removed.

The draw's suggestions are left out:

- `football-cod-overreaction-deciles` and `football-draw-prone-teams-market-blend` do not use the consensus alone, so they fail the second condition. Each lost its whole bankroll in its own record.
- `usdjpy-gotobi-tokyo-fix` acts hourly, and would make the portfolio hourly. The draw's horizon is daily.
- The two `WDC` rules hold one stock. They share no mechanism with the three rules here.

## The claim

With an equal share of one bankroll each, the three rules together have a Sharpe ratio over cash above that of the best of them alone, on the same calendar.

## The mechanism

- **Why each rule should earn.** The mean of many bookmakers' prices is a good estimate of the true probability. One bookmaker can be slow to move its price, or can set it for its own customers. When its price is above the fair price, the bet has a positive expected value.
- **Who loses.** The bookmaker with the slow or generous price. In practice, it limits the accounts of customers who win this way (Kaunitz, Zhong and Kreiner, 2017).
- **Why the three together.** They bet on different outcomes: mostly long prices, short prices and draws. A result in one match says almost nothing about a result in another. So the risks should cancel in part, while the small premiums add up.
- **Why equal weights.** Each rule seldom bets, so a trailing window holds mostly idle days. A variance from such a window is a poor guide. Equal weights read no variance.

The counter-claim is strong. The three rules share one engine, a stale price in one data file. If the named price and the consensus were not on offer at one time, all three fail together. Equal weights also give a third of the bankroll to the draw rule, which placed only 25 bets in 26 years.

## The sources

- Kaunitz, Zhong and Kreiner (2017), reviewed in `docs/literature/beating-the-bookies.md`: the consensus rule. Its closing-odds backtest ends in 2015.
- Štrumbelj (2014), reviewed in `docs/literature/shin-betting-odds.md`: Shin's method gives better probabilities from football odds than a plain division.
- Angelini and De Angelis (2019), reviewed in `docs/literature/football-betting-efficiency.md`: the leagues and price ranges of the favourites rule. Its data end in 2017.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often fail to beat equal weights out of sample.

No source tests this combination. A portfolio spec has no `source` field, so there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football matches, which have match rows and no daily bars. So the graph has no edge into them, and the thesis uses none.

## The exact rule

- **Members:** the three rules above, each run alone with its own parameters, on its own divisions. Each bet stakes 1% of its sleeve.
- **Weighting:** `equal`, a third of the bankroll to each sleeve, with no window.
- **Rebalance:** each match date, because each member is daily.
- **Calendar:** every date on which a member has a return. A sleeve with no bet earns the bill rate.
- **Benchmark:** cash, the three-month bill rate.

## Hindsight

- **The members' records were read before this thesis.** The conditions above do not read results, but I wrote them with the results known. `football-odds-dispersion-named-books` has the verdict "paper trade", and the other two are rejected. So the spec sets `chosen_by_results: 2026-12-27`, and the verdict can't be better than "candidate" today (#4253).
- **A near relative exists.** `football-price-beats-reference-equal` holds an earlier rule of the consensus family beside a Pinnacle rule. A portfolio spec can't name its family (#1554), so the deflated Sharpe ratio counts one trial here. That is too few.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash near +0.9 a year, a little above that of `football-odds-dispersion-named-books` alone. I expect that rule to carry more than 80% of the risk. I expect the draw rule to change almost nothing.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's on the same calendar. I also report the span from 2023, when the files name fewer bookmakers and the rules seldom bet. That span is a reading and not a second test. The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting football-daily-price-above-consensus-equal`, one run, through the betting-portfolio harness. The store was a private folder. Its match tables came from the Modal Volume on 27 December 2026. The calendar has 6,251 match dates from 2000-08-11 to 2026-12-23, about 237 a year. The portfolio placed 1,345 bets. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax.

**Verdict label: candidate. The claim held, by a gap that noise can explain.** The Sharpe ratio over cash is +0.95 a year, against +0.87 for the best member. Only the member selection check stops a "paper trade", because no period ends after the choice of members. The deflated Sharpe ratio is 1.000 against the level 0.95, over one trial.

| Sleeve, on the portfolio's calendar | A year | Volatility | Sharpe over cash | Max drawdown | Bets | Return per unit staked | Share of the risk |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Portfolio** | **+4.8%** | **3.0%** | **+0.95** | **5.9%** | **1,345** | | |
| `football-odds-dispersion-named-books` | +9.0% | 8.2% | +0.87 | 13.7% | 859 | +21.8% | 82.9% |
| `football-favourites-shin-consensus` | +3.0% | 3.0% | +0.37 | 10.9% | 461 | +6.5% | 13.4% |
| `football-low-scoring-close-draws-fair-price` | +2.3% | 1.7% | +0.26 | 2.0% | 25 | +45.6% | 3.7% |
| Bills | +1.9% | | | | | | |

The ratios in these tables are the mean daily excess over bills, divided by its standard deviation, times the square root of 237 match dates a year. The record's own yearly figure, in the summary above, is +0.93. It uses a slightly different formula, and no conclusion depends on the difference.

- **The gap is inside the noise.** A paired block bootstrap, with blocks of 63 match dates, gives the gap a 95% interval of −0.06 to +0.23. In 12% of the draws, the portfolio is not ahead.
- **The mix gives up return.** It earns about half of what the best member earns, because two thirds of the bankroll sits in rules that bet little. Its gain is a lower risk, not a higher return.
- **The risks do cancel.** The sleeves' excess returns have correlations between −0.02 and +0.10. The consensus rule shares 57 bets with the favourites rule and one with the draw rule.
- **The draw rule adds a little.** Without it, equal weights on the other two give +0.92. It rests on 25 bets.

### The prices may not have been on offer

This is the main doubt, and the paper on `football-odds-dispersion-named-books` raised it first. A named price above the market's maximum price in the same file suggests two quotes from different times. After the test, I read each bet again with that maximum. These rows are a diagnostic and not new trials. They change the recorded daily returns by each bet's difference in profit.

| Prices | Portfolio's Sharpe over cash | Consensus rule | Favourites rule | Draw rule |
| --- | ---: | ---: | ---: | ---: |
| As recorded | +0.95 | +0.87 | +0.37 | +0.26 |
| Each price cut to the file's maximum | +0.59 | +0.48 | +0.32 | +0.26 |
| Bets above the maximum left out | +0.47 | +0.31 | +0.26 | +0.31 |

Of the 1,345 bets, 659 are above the maximum: 553 of the consensus rule's, 104 of the favourites rule's and 2 of the draw rule's. So the fair reading of the Sharpe ratio is nearer to +0.5 than to +0.95. The portfolio stays ahead of its best member in each row.

### The engine has almost stopped

| Sharpe over cash | July 2005 to 2015 | 2016 to 2019 | From 2020 | From 2023 |
| --- | ---: | ---: | ---: | ---: |
| **Portfolio** | **+1.30** | **+1.09** | **+0.54** | **−0.62** |
| `football-odds-dispersion-named-books` | +1.17 | +1.03 | +0.57 | −0.61 |
| `football-favourites-shin-consensus` | +0.67 | +0.43 | −0.13 | −0.30 |
| `football-low-scoring-close-draws-fair-price` | +0.33 | +0.30 | +0.30 | −0.14 |

- **Few bets.** From 2023 the three rules placed 80 bets in about four years: 25, 51 and 4. All three lost per unit staked. Eighty bets are too few to show that the edge is gone.
- **No diversification in time.** From 2020 the portfolio is a little behind its best member. All three members have a negative ratio from 2023. That fits the counter-claim, that they share one engine, but the sample can't prove it.
- **No bets before July 2005.** The files hold no consensus price for the two larger rules before then, and the draw rule found no price that qualified. So the first five years are bills only, and they lower each ratio.

**The expectations.** I expected a ratio near +0.9, a little above the consensus rule's, with that rule at more than 80% of the risk. Each was right. The thesis said that the consensus rule bets mostly at long prices. That was wrong: its median price is 2.38. The favourites rule's is 1.53, and the draw rule's is 3.30.

**Other checks.** The look-ahead oracle, StepM, the drawdown and the position checks pass. After UK tax, the monthly Sharpe ratio beats that of bills by 0.253, with a one-sided p-value of 0.0002. Each rule beats the closing line: by 10.0%, 1.7% and 6.2% on average, for the consensus, favourites and draw rules. Each forecasts worse than the closing odds. That is expected, because a consensus taken days before a match knows less.

**What the result is worth.** It says that spreading a bankroll over three consensus rules lowers the risk at little cost in Sharpe ratio. It adds no evidence for the edge itself. The best member was known to be a "paper trade" when I chose it, and it gives 63% of the return over bills.

## What it did without

- **Prices with a time.** The files give no time for a quote, so the main doubt can't be settled. The consensus member's `wanted` entry asks for the odds of each bookmaker with the time of each quote.
- **Portfolio families (#1554).** The deflated Sharpe ratio counts one trial. It leaves out `football-price-beats-reference-equal`, and the trials behind each member.
- **Account limits.** The backtest takes each price in full. Bookmakers limit customers who win this way (Kaunitz, Zhong and Kreiner, 2017).
- **Idle capital put to work.** Equal weights hold two thirds of the bankroll in rules that seldom bet. A shared pool would lend it to the rule that bets, but the draw's weighting is `equal`.

It adds no `wanted` dataset. The members list their own.

## Literature

No new literature issue was opened. Each source is reviewed in `docs/literature/`.
