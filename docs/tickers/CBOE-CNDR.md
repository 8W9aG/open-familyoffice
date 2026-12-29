---
ticker: CBOE-CNDR
written: 2026-12-29T07:38:11Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  The Cboe S&P 500 Iron Condor Index holds Treasury bills, sells a put and a call on the S&P 500
  each month, and buys a further put and call that cap the loss. Most of its long record is Cboe's
  back-test, and nearly all of its gain came before 2008. From 2008 to 2014 it lost money, and
  since Cboe launched it in 2015 it has returned 1.47% a year before the cost of copying it.
sources:
  - https://cdn.cboe.com/resources/indices/governance/CNDR_Methodology.pdf
  - https://www.cboe.com/us/indices/benchmark_indices/
  - https://www.alphavantage.co/documentation/#historical-options
  - "Registry dataset cboe-indices, series CNDR (daily closes, 1986-06-20 to 2026-12-28)"
  - "Registry dataset yahoo-finance, series SPY (daily bars with adjusted closes, 1993-02-01 to 2026-12-28)"
  - "Registry dataset macro-calendar, series fomc.statement (the FOMC's statements)"
  - registry/tickers/CBOE-CNDR.yaml
  - scripts/option_index_costs.py
  - open_familyoffice/data/markets/options/cboe_indices.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/costs/matching.py
---

## 1. What it is

`CBOE-CNDR` stands for the Cboe S&P 500 Iron Condor Index (symbol CNDR), copied with listed options. No one can buy the index itself. So the ticker is the index's rule, and the project charges the cost of trading it (#3925).

**The rule** (`registry/tickers/CBOE-CNDR.yaml`, from Cboe's methodology). The index holds Treasury bills. Each month it does four trades in one-month S&P 500 options:

- It sells a put and a call, each with a delta of 20.
- It buys a put and a call further out, each with a delta of 5.

The seller keeps the premium when the S&P 500 stays between the two sold strikes until expiry. It loses when the index moves past one of them. The bought options cap that loss.

**The size.** The index holds bills worth ten times the options' worst payoff (`scripts/option_index_costs.py`). So one month's options, held to expiry, can cost about a tenth of the index. The daily value can move by more than that when option prices jump, as it did in October 1987.

**The roll.** The old options expire into cash on the third Friday, and the new ones open then. So a roll is one fill for each new option, and not two (`open_familyoffice/fees/rolls.py`).

**Venue and hours.** The registry names the Cboe Options Exchange, a regulated venue, and prices in US dollars. Cboe posts each day's close of the index at about 22:30 UTC.

**Costs.** Cboe prices each new option at the mid quote. So the index leaves out the half-spread and the commission. The project measured both on `SPY`'s option chains at 228 monthly rolls (#3925):

| Span | Cost of one roll, basis points |
| --- | ---: |
| 2008 to 2012 | 9.78 |
| 2013 to 2019 | 5.76 |
| 2020 to 2026 | 2.02 |
| All, as the harness charges it | 4.9 |

Twelve rolls at 4.9 basis points are about 0.6% a year. The spread for a switch in and out is 9.8 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/costs/matching.py`). These are the project's models, and not advice.

- **US (2026):** an option on a broad index falls under section 1256, which splits each gain 60/40 between the long-term and the short-term rate.
- **UK (2026/27):** a net gain above the GBP 3,000 exemption pays the capital gains rate, 24% in the default profile. The recorded verdicts use this regime.
- **Australia (2026-27):** gains match first in, first out. A one-month option never reaches the 12 months that the 50% discount needs.
- **New Zealand (2026-27):** the default profile taxes gains at 33%.
- **UAE (2026):** no personal income tax.

## 2. Who runs it

Cboe Global Indices calculates and publishes the index, and Cboe's methodology document fixes its rule. It has no portfolio manager, because the rule makes every choice. Cboe also runs the exchange that lists the options. Officers and Form 4 trades don't apply to an index.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `cboe-indices` | One close a day, from 1986-06-20 to 2026-12-28 | No open, high, low or quotes, and no strikes or premiums |
| `gdelt` | Nothing | It has no series for this index |

- **History:** 10,203 bars and 10,202 returns. No gap is longer than 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17.
- **Terms:** Cboe allows one copy for personal use and forbids publishing the values. So this report gives returns, and no index level.
- **Timing:** each day's close is public about 22:30 UTC, after the US session. A rule can't trade on it at the same close.

**Hindsight.** Cboe launched the index in 2015. Every value before then is a back-test that Cboe chose to publish, from a rule chosen with that history in view. That is 29 of the 41 calendar years in the series.

**Costs before 2008.** No option quote in our data is older than 2008. The harness charges the mean of 2008 to 2026 on the earlier years too. Spreads were at their widest in the first span that we measured, so the charge is probably too low before 2008. That flatters the best years.

**Costs in a crisis.** One mean cost applies to every roll. It is too low for a roll in a month such as October 2008 or March 2020.

- **Suspect prices:** the harness flags 20 suspect moves, the first on 1987-10-19. The series fell 8.47% on 1987-10-19, rose 15.24% on 1987-10-21 and fell 10.21% on 1987-10-22. Those three days are back-tested marks on option prices in a crash, so nobody should treat them as returns that a trader could have earned.

**What our copy cannot show, and better sources.** The strategies on this ticker record these under `wanted`:

- **S&P 500 option quotes from before 2008** (Cboe DataShop, paid, medium): the bid and ask of the four options at each roll. They would price the years in which the index earned its return.
- **Daily S&P 500 option chains** (OptionMetrics or Cboe DataShop, paid, high): real spreads in a crisis, and the strikes that the index held.

## 4. How it behaves

The figures come from `scripts/ticker_profile.py CBOE-CNDR`, through 2026-12-28, unless the text says otherwise. They describe the index before the cost of copying it.

- **Return and risk:** 5.31% a year at a volatility of 8.02%. The Sharpe ratio over three-month bills is 0.30 ± 0.16.
- **Largest loss:** 19.82%, from 1987-07-28 to 1987-10-19, recovered in 304 days.
- **Shape:** the kurtosis is 121.53, against 3 for a normal distribution. The skew is +0.42, but one back-tested day, 1987-10-21, probably makes it positive. The Hill tail exponents are 1.78 ± 0.08 below and 1.95 ± 0.09 above. An exponent below 2 means that the variance itself is not stable, so the Sharpe ratio's standard error is too small.
- **Autocorrelation:** −0.096 at one day, −0.039 at five and 0.012 at 21. The absolute returns cluster: 0.423 at one day, 0.186 at five and 0.028 at 21.
- **Days of the week:** Monday has the highest mean (0.051% ± 0.011%) and Thursday the lowest (−0.004% ± 0.013%). Option prices lose value over a weekend, which could explain Monday. This report did not test that.
- **Months:** December (0.045% ± 0.012%) and April (0.041% ± 0.017%) lead, and November (0.001% ± 0.013%) trails.
- **Market conditions (`VIXCLS` and `T10Y2Y`):** the four conditions' means run from 0.015% to 0.025% a day. They differ more in risk than in return: the daily standard deviation is 0.333% in condition 1, and 0.495% to 0.531% in the others.
- **Benchmarks:** the correlation with `SPY` is 0.350, with a beta of 0.14 ± 0.01. It is −0.061 with `AGG`, −0.041 with `GLD` and 0.061 with `BTC-USD`.
- **Dependency graph:** the latest build has no usable edge for this ticker.

**The return stopped in 2008.** These are sums of the store's daily returns, made for this report. They are not in the profile.

| Span | Return a year | Volatility | What the values are |
| --- | ---: | ---: | --- |
| 1986 to 2007 | +9.58% | 8.37% | Cboe's back-test |
| 2008 to 2014 | −0.67% | 8.14% | Cboe's back-test |
| 2015 to 2026 | +1.47% | 7.27% | Mostly the live index |

Eleven calendar years lost money, and nine of them are among the 19 years from 2008. The rate on bills also fell, so part of the drop in return is the collateral's and not the options'. From 2010-03-04 to 2020-06-26 the index lost 19.72%, almost as much as in 1987 but over ten years.

**It loses more in falls than in rises.** The rule sells both sides, but its days are not symmetric. This table groups the days since 1993 by `SPY`'s return on the same day.

| `SPY` that day | Days | Mean return of `CBOE-CNDR` |
| --- | ---: | ---: |
| Below −3% | 105 | −1.292% |
| −3% to −1% | 965 | −0.256% |
| −1% to +1% | 6,274 | +0.051% |
| +1% to +3% | 1,085 | +0.146% |
| Above +3% | 102 | +0.513% |

A fall usually raises implied volatility, which raises the cost of the options that the index sold. A rise usually lowers it. So a rise of one day helps, and a long climb through the sold call is what hurts on that side.

**The largest moves outside 1987.** The worst days were 1986-09-11 (−4.97%), 2010-05-20 (−4.51%), 2008-09-17 (−4.42%), 2011-08-18 (−4.24%) and 2007-03-13 (−4.13%). `SPY` fell on each one that it covers. The best were 2025-04-09 (+5.05%, with `SPY` up 10.50%) and 2000-10-19 (+4.40%).

## 5. What drives it

1. **The variance risk premium.** Option prices build in more variance than stocks then deliver, and the seller earns the gap. Carr and Wu measure it on the S&P 500, from 1996 to February 2003. The mean variance swap rate was 6.81, against a realised variance of 4.07 ([Variance Risk Premiums](../literature/variance-risk-premiums.md)). That sample ends before the years in which this index stopped paying.
2. **What the wings cost.** Far puts are dear relative to near ones, because an equity index has a steep volatility skew ([The Volatility Smile](../literature/volatility-smile.md)). The index sells the 20-delta put and buys the 5-delta one, which has the higher implied volatility. So it gives back part of the premium for its cap on the loss.
3. **Equity timing that it isn't paid for.** Israelov and Nielsen split a covered call into equity, short volatility and equity timing ([Covered Calls Uncovered](../literature/covered-calls-uncovered.md)). The timing comes from the option's changing delta, and it adds risk with no reliable return. The condor's delta changes in the same way, and nothing in the rule hedges it. A sold put gains delta as the market falls. This fits the asymmetry in section 4.
4. **The level of the premium.** Bollerslev, Tauchen and Zhou find that a wide premium predicts higher stock returns over the next quarter. The review is [Expected Stock Returns and Variance Risk Premia](../literature/expected-stock-returns-variance-risk-premia.md). That is a result about stocks. The project's own tests did not find that a wider premium pays the condor more (section 6).
5. **Credit stress.** The two credit rules in section 6 rest on Gilchrist and Zakrajšek (2012), whose review is still open (#1896).
6. **The bill rate.** Most of the capital sits in bills, so `DTB3` sets the floor of the return. In years of low rates the options had to earn nearly all of it.

An open review, #2870, covers a condor with other strikes and a claimed win rate of 92%. A high win rate is what this payoff gives by design, so it says little about the return.

## 6. What the project knows

Six strategies hold `CBOE-CNDR`, in two families. No portfolio in the registry holds the ticker or one of these strategies. The figures come from each unit's `In brief` lines and record. They are net of costs and before UK tax.

| Strategy | When it holds the condor | Span | Net result | Compared with | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `iron-condor-baa-turn` | The Baa spread is calm or tightening | 1986 to 2026 | Sharpe +0.37 | the condor held, +0.24 | **candidate** |
| `iron-condor-calm-credit` | The high-yield spread is below its half-year mean | 2024 to 2026 | Sharpe +0.15 | the condor held, +0.26 | **rejected** |
| `cboe-cndr-variance-premium` | The VIX is above realised volatility, each quarter | 1993 to 2026 | Sharpe +0.23 | the condor held, +0.19 | **rejected** |
| `iron-condor-when-options-dear` | The same, each month | 1993 to 2026 | +3.8% a year | bills, +2.6% | **rejected** |
| `iron-condor-premium-above-normal` | The premium is above its five-year median | 1998 to 2026 | Sharpe +0.02 | the condor held, +0.08 | **rejected** |
| `iron-condor-dear-in-contango` | Options are dear and the VIX curve slopes up | 2008 to 2026 | +0.9% a year | bills, +1.5% | **rejected** |

**The lessons so far:**

- **A filter cuts the loss more easily than it adds return.** The four variance-premium rules held smaller drawdowns than the condor, whose own was 24.5% after costs. None passed the deflated Sharpe ratio, which now counts eight trials in that family.
- **A wider premium did not pay more.** In `iron-condor-premium-above-normal`, the condor returned less over bills on the days with a premium above its median than on the other days. The gap is well inside its error.
- **The candidate is not proven.** `iron-condor-baa-turn` passes the deflated Sharpe ratio, at 0.968 over two trials. It fails the test of its monthly Sharpe ratio against the condor held (p = 0.5563). It also narrowly misses the shared pool (p = 0.052). Its sample goes back to 1986, so it includes the good years of Cboe's back-test.
- **Copying costs matter here.** The contango rule's costs took 35% of its gross Sharpe ratio, above the harness's limit of a third.

**Related units.** Four more trials in the variance-premium family moved to other Cboe indices: `option-side-variance-premium`, `put-write-or-half-stocks`, `sell-calls-ordinary-premium` and `covered-call-premium-over-variance`. The harness rejected all four. It also rejected the two rules on the sister index `CBOE-BFLY`, `iron-butterfly-when-wings-are-wide` and `iron-butterfly-wide-wings-rich-vol`.

**Earlier draws.** `draw-1229071033` is the first draw to choose this ticker itself. From 2026-12-24, draws for the options market listed it as a suggestion. Seven later draws revised a unit in the two families, and one of them gave the candidate.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-28 the index returned −1.13%, against −2.84% for `SPY`. For 2026 to that date it returned +6.15%, against +9.5%. It set its last high on 2026-11-11, and closed the period 2.80% below it.

The index has no company news. What moves it is the size of the S&P 500's swings, and November had large ones. The returns below come from `scripts/ticker_news.py`.

| Session | `CBOE-CNDR` | Less `SPY` | What our data shows |
| --- | ---: | ---: | --- |
| 2026-10-16 | −0.13% | +0.97% | October's roll |
| 2026-10-28 | +0.10% | −0.25% | FOMC statement, during the session |
| 2026-11-05 | −1.95% | +2.46% | `SPY` fell 4.41% |
| 2026-11-09 | +1.45% | −0.92% | `SPY` rose 2.37% |
| 2026-11-19 | −2.39% | −0.43% | The quarter's worst day, one day before the roll |
| 2026-11-20 | −0.90% | +2.74% | November's roll. `SPY` fell 3.64% |
| 2026-11-23 | +0.55% | −4.16% | `SPY` rose 4.71% |
| 2026-12-09 | +0.08% | +0.02% | FOMC statement, during the session |
| 2026-12-10 | +0.00% | +2.93% | `SPY` fell 2.93% |
| 2026-12-18 | +0.18% | −1.29% | December's roll |

- **The worst day was not the market's worst day.** On 2026-11-19 `SPY` fell 1.96%, less than half its fall of 2026-11-05, yet the condor lost more. The options had one day left. Near expiry, an option close to its strike changes value fastest. That is the likely reason, but our copy has no strikes to confirm it.
- **The same size of fall did nothing in December.** `SPY` fell 2.93% on 2026-12-10 and the index did not move. Where the market stands between the strikes matters as much as the day's move.
- **The FOMC days were quiet.** Both statements came out at 14:00 Eastern Time, and the index moved by 0.10% or less.
- **The cause of the market's falls:** this run read no news source, so it names none.

**Sentiment:** not applicable. `gdelt` has no mention of this ticker.

### Ahead

From 2026-12-29 to the end of 2027Q1 (2027-03-31):

- **Rolls:** 2027-01-15, 2027-02-19 and 2027-03-19, the third Fridays. The harness charges a holder 4.9 basis points at each.
- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 Eastern Time (`macro-calendar`, [DTB3](DTB3.md)). The March one comes two days before a roll, when the options are close to expiry.
- **CPI:** 2027-01-13, 2027-02-11 and 2027-03-10, before the open ([DTB3](DTB3.md)). The January release is also two days before a roll.
- **The index itself:** our data gives no planned change to the rule.

## 8. Ideas

None of these is evidence of an edge. Each comes from a read of the full history, so a test of one counts as a trial in its family and splits at `data_through`.

- **Leave before expiry week.** Hold the condor from each third Friday until about five sessions before the next, then hold bills. The source is the loss of 2026-11-19 in section 7, and the timing risk in [Covered Calls Uncovered](../literature/covered-calls-uncovered.md). It would add a switch each month at 9.8 basis points. Refuted if the net Sharpe ratio is not above that of `CBOE-CNDR` held. Also refuted if the condor's mean excess over bills is as high in expiry week as in other weeks. `data_through: 2026-12-28`.
- **Hedge the condor's equity exposure.** Hold `CBOE-CNDR` with a short position in `SPY` sized by a trailing beta, to leave the short volatility alone. The source is the hedged covered call in [Covered Calls Uncovered](../literature/covered-calls-uncovered.md), and the beta of 0.14 in section 4. Refuted if the net return over bills is at or below zero after 2008, or if the hedge doesn't cut the drawdown. `data_through: 2026-12-28`.
- **Size by the condor's own volatility.** Scale the position down after a run of large daily moves. The source is [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md), and the absolute autocorrelation of 0.423 at one day. The clustering is almost gone after 21 days, so a monthly rule would probably be too slow. Refuted if the net Sharpe ratio is not above that of the condor held at the same mean exposure. `data_through: 2026-12-28`.
- **Test the candidate on the live years alone.** Run the rule of `iron-condor-baa-turn` from 2015, when Cboe launched the index. The source is that unit's record and the split in section 4. Refuted if its net return over bills since 2015 is at or below zero. `data_through: 2026-12-28`.
