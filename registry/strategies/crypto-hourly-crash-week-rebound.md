# Crypto: hold for a week after an hourly crash of 5% or more

Draw `draw-1225135313`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-deep-crash-rebound`, so it is a new trial in the family of `crypto-hourly-shock-rebound`, its fourth. This thesis was written before any test.

## In brief

- **Claim:** After an hourly crash of 5% or more, bitcoin and ether keep recovering for a week, so one round trip's fees buy more of the rebound.
- **Rule:** Hold BTC-USD and ETH-USD long for the 168 hours after an hourly fall of 5% that is also below −4 standard deviations, else bills.
- **Result:** Sharpe −0.01 against 1/N's +0.81 from 2015 to 2026, with a drawdown of 96% against 90%; rejected.

## The claim

After an hour in which a coin falls by 5% or more, and also by more than 4 standard deviations of its last 720 hourly returns, the coin keeps recovering for a week, not only for a day. So hold BTC-USD and ETH-USD long, in equal shares, for the 168 hours after such a crash in that coin, and hold bills otherwise. One round trip then pays for up to seven days of recovery. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the unit that this revises

`crypto-hourly-deep-crash-rebound` held a coin for 24 hours after the same crash hour. It was rejected. Its write-up says that the return before fees was about 1.9% over a 24-hour hold, and that a round trip pays about 1.8% in fees at Coinbase's Intro tier. So the fees took the rebound.

The fee is paid for each trade, not for each hour held. A rule can beat it in three ways:

- **Pay a lower fee.** That needs a trader with more volume, so it isn't a change to the rule.
- **Choose crashes with a larger rebound.** `crypto-hourly-uptrend-crash-rebound` tried that, with a 90-day trend. It was rejected too. Its net return in the hours held was below that of 1/N in the same hours.
- **Hold each trade for longer.** No member of the family has tried it. This revision does so, and changes nothing else.

## The mechanism

A crash of 5% in one hour is mostly forced selling: leveraged longs liquidated on perpetual-swap venues, and stop-loss orders that fire one after another. The price recovers when buyers with capital take the coins. The first part of that is fast, and the predecessor held it. The rest should be slow. The traders who were liquidated have lost their margin, market makers have cut their risk, and money from outside takes days to come in. Until it does, a holder of the coin is paid for the risk that others can't carry. The traders who lose to the rule are the forced sellers, and those who wait for calm before they buy back.

There is a plain reason for doubt. A coin's mean return over any week was large in this sample. So a longer hold earns more of the coins' own drift, with no rebound at all. The test must therefore compare the rule with 1/N in the same hours, and with random books of the same exposure.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. As the first unit's thesis records, its abstract finds "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event". That speaks for the crash signal, and against a longer hold: it puts the largest effect inside the first day. Its full text wasn't read (#1790). It gives no sample end. The spec uses the publication year, 2022, as the other members do.
- Lehmann (1988), `docs/literature/weekly-reversal-lehmann.md`: stocks that fell most in one week rose in the next. It covers US stocks from 1962 to 1986, sorted against each other, not coins after a crash. It gives the week as a plain horizon for a reversal, and this rule doesn't rest on its numbers.
- The family's own write-ups, for the return before fees. The week was chosen from them and from the fee, so it carries hindsight on the first day's rebound. No return after hour 24 was looked at before this thesis.

## What the dependency graph says

No ticker report covers BTC-USD or ETH-USD (`docs/tickers/`). The thesis uses no edge from the graph.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, with hourly bars from Coinbase Exchange.
- Horizon: hourly. The rule acts on each hourly bar.
- Crash hour, unchanged: `ratio(return(price, 1), volatility(price, 720)) < −4 and return(price, 1) < −0.05`.
- Hold: a coin is held long while any of its last 168 hours was a crash hour: `mean(crash, 168) > 0`. A new crash in the week starts the week again.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `window: 720`, `entry_low: −4`, `drop: −0.05`, `hold: 168`, `none: 0`. Only `hold` changes, from 24. No other length is tried.

## The result expected, and what refutes it

Expected: fewer trades than the predecessor's, because crashes come in clusters, and a coin held in perhaps 10% to 20% of hours. Costs for each hour held should fall to a quarter or less of the predecessor's. The Sharpe ratio after costs should be above zero and above the predecessor's.

Refuted if any of these holds:

- The mean return after costs in the hours held is at or below that of 1/N in the same hours. Then the week holds only the coins' drift.
- Random books with the same exposure do as well: a null p-value above 0.05.
- The deflated Sharpe ratio, over the family's four trials, is below the harness's level.

The main risk is a crash that starts a longer fall, as in March 2020, May 2022 and November 2022. A week's hold takes far more of that fall than a day's does.

## The result

The test: `scripts/backtest.py crypto-hourly-crash-week-rebound --family`, on Coinbase Exchange's hourly bars from 2015-02-07 to 2026-12-25 (104,150 hours), with idle cash at FRED's three-month bill rate. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's excess and Sharpe gap over the benchmark are after UK tax. The run was stopped at a time limit of two hours, in the last member's second pass. `scripts/rejudge.py` then judged all four members again from their recorded runs.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against the level 0.95, over the family's 4 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%. The drawdown is over the cap of 50%.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Total | −78.2% | +21,017% | not recorded |
| A year | −12.0% | +56.9% | +38.8% |
| Volatility | 53.7% | 77.7% | not recorded |
| Sharpe ratio | −0.01 | +0.97 | +0.81 |
| Max drawdown | −96.0% | −90.7% | −90.4% |

**The longer hold cut the fees, as planned.** The rule made 86 trades, against the predecessor's 125, and was in a coin in 18.6% of hours. The book turned over about 230 times. At a taker fee of 0.9%, that is about 0.011% for each hour held, against about 0.064% for the predecessor: a sixth.

**But the rebound didn't last the week.** In the 19,369 hours held, the mean net return over bills was −0.0004% an hour, and 1/N's was +0.0108%. Adding the fees back gives the rule about +0.010% an hour, which is about what 1/N earned in the same hours. The same sum gives the predecessor about +0.045% an hour. So the days after the first one seem to hold little more than the coins' own drift. These figures before fees are estimates from the turnover, not separate runs, and they leave out the spread.

**Random timing did better.** The exposure null's p-value is 0.94: about 94% of random books with the same exposure beat the rule. The total loss is larger than the predecessor's, −78% against −70%, because the rule held through falls. Most of the loss came in 2018 and 2022.

**After the source.** The record splits at the paper's publication year, 2022. Before it, the Sharpe ratio was −0.10 against the benchmark's +1.17. After it, over 34,911 hours, it was +0.78 against +0.54, but the mean excess over the benchmark was still negative, −0.0014% an hour. Only 16 of the 86 trades began after the split, so this is thin evidence.

**The thesis did not hold.** All three tests refute it: the rule earned less than 1/N in the same hours, random books did better, and the deflated Sharpe ratio is far below the level. The fees did fall by more than the thesis asked, and the Sharpe ratio rose from −0.18 to −0.01, but it isn't above zero.

**The family.** This is the family's fourth trial. The records of the three earlier members now count 4 trials, and their verdicts stay rejected. A day's hold doesn't pay the fees, a trend filter adds little, and a week's hold loses the rebound. At this fee, another change to the hold or the filter is unlikely to help.

## A fault in the 2015 bars

Before 20 July 2015, Coinbase's hourly candles for BTC-USD are mostly empty, and the trades of many days sit in one candle. So a move over days looks like a crash of one hour. Of the 24 BTC-USD crash hours in 2015, 14 have no volume in that hour or in the hour before. This was found after the test, from the harness's bad-tick warnings, and the rule wasn't changed for it.

It doesn't change the conclusion. In the recorded returns from September 2015 on, with 77 trades, the Sharpe ratio is about 0.00 and the total is −75%. That is a cut of the same run, not a new trial. The other three members' Sharpe ratios also move by less than 0.05. The fault is in issue #4300.

## What it did without

- **Clean hourly prices in early 2015**, as above.
- **A lower fee tier.** The harness charges the Intro tier of Coinbase Advanced. Even with no fee, this rule would only about match 1/N in the hours held.
- **A measure of forced selling.** Funding rates, open interest and liquidations of perpetual swaps would show which crashes were forced. `crypto-hourly-uptrend-crash-rebound` already lists that dataset under `wanted`.
- **The paper's full text** (#1790).
- **Survivors.** BTC and ETH are the two coins that survived and grew most.

## Literature

- Miralles-Quirós and Miralles-Quirós (2022): #1790, already open.
- Lehmann (1988): already reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- This unit cites no new source, so it opens no literature issue.
