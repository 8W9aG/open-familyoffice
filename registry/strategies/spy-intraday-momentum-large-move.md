# SPY intraday momentum on large morning moves

## In brief

- **Claim:** SPY's last half-hour follows a large morning move that a later hour confirms, by enough to beat bills after costs.
- **Rule:** Hold SPY from 15:30 to 16:00, long when the move to 10:30 exceeds one hourly standard deviation and 13:30 to 14:30 is up, short in the mirror case, else bills.
- **Result:** Sharpe -0.16 and +1.4% a year, against bills' +2.0% a year, from 2000 to 2026, with a drawdown of 17%; rejected.

## What failed in `spy-intraday-momentum-confirm-timed`

It read its first-bar signal from the right bar, and its return before costs was positive. But it earned +0.7% a year against bills' +4.4% a year from 2024 to 2026. Costs came to 4.6% of capital, 70% of its Sharpe ratio before costs. It traded on every day whose two signals agreed in sign, however small the morning move was. A small move pays the full spread for a small expected gain.

## The claim

When the morning move is large against SPY's recent hourly volatility, and the 13:30 to 14:30 hour agrees with it, SPY's last half-hour follows it by enough to pay the spread. Trading only those days earns more than bills after costs.

## The mechanism

As in `spy-intraday-momentum`: Gao, Han, Li and Zhou find that the return from the previous close to the first half-hour predicts the last half-hour. Hedgers of leveraged ETFs and options rebalance late in the day in the direction of the day's move, and informed traders who trade late add to it. The traders who supply that late liquidity lose to the rule. A large morning move makes the hedgers' late rebalancing larger, so the late move is larger too. The paper finds the predictability stronger on volatile days and weak on calm days. A rule that trades fewer, larger days pays the spread less often, on the days with the larger expected move.

## The sources

- Gao, Han, Li and Zhou (2018), "Market intraday momentum", *Journal of Financial Economics*, reviewed in `docs/literature/market-intraday-momentum.md`. Its sample runs from 1993 to 2013 (sample end 2013), and it was published in 2018. It splits its sample by volatility and finds the effect stronger on volatile days.
- `spy-intraday-momentum-confirm-timed`'s run: costs took 70% of a positive Sharpe ratio before costs.

## The exact rule

`spy-intraday-momentum-confirm-timed`'s rule with one change: the first-bar signal must exceed SPY's hourly volatility, not zero.

- At the 14:30 New York decision, `r1` is `return(lag(price, 4), 1)`, the return from the previous close to 10:30. `r2` is `return(price, 1)`, the hour from 13:30 to 14:30.
- `sigma` is `volatility(price, 140)`, the standard deviation of SPY's last 140 one-hour returns, about 20 trading days of 7 bars.
- Hold SPY long from 15:30 to 16:00 when `r1 > sigma` and `r2 > 0`. Hold it short when `r1 < -sigma` and `r2 < 0`. Hold bills otherwise.
- `family: spy-intraday-momentum`. The benchmark is cash.

`r1` includes the overnight return, so it is larger than a typical hour. A threshold of one hourly standard deviation keeps the days with a large morning move, by my estimate under half of all days. The threshold and the window are set here before the test and are not tuned.

## The result expected, and what refutes it

Expected: a mean excess return over bills after costs above zero, and costs that take a smaller share of the Sharpe ratio before costs than the 70% of `spy-intraday-momentum-confirm-timed`.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py spy-intraday-momentum-large-move`, on SPY's hourly bars from 2000-02-01 to 2026-12-03 (47,208 periods), with SPY's quoted spread, idle cash at the three-month bill rate, and the cash benchmark. The hourly feed now reaches back to 2000, so this test has far more power than the two years of Yahoo bars that `spy-intraday-momentum-confirm-timed`'s write-up used. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 5 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000003 a period.

| Metric | Strategy, net | Cash |
| --- | --- | --- |
| Total | +46.7% | +69.8% |
| A year | +1.4% | +2.0% |
| Volatility | 3.1% | 0.2% |
| Sharpe ratio, over bills | −0.16 | |
| Max drawdown | −16.6% | 0.0% |

The book was in SPY 4.0% of the hours. Costs came to 49% of capital over the run.

The family, rerun on the same feed with 5 trials each:

| Unit | A year | Sharpe ratio, over bills | Max drawdown | Costs | Time in SPY |
| --- | --- | --- | --- | --- | --- |
| `spy-intraday-momentum` | −7.2% | −1.69 | −86.9% | 79% | 14.1% |
| `spy-intraday-momentum-timed` | +0.3% | −0.28 | −36.0% | 159% | 14.2% |
| `spy-intraday-momentum-confirm` | −2.6% | −1.17 | −55.3% | 56% | 7.0% |
| `spy-intraday-momentum-confirm-timed` | +0.7% | −0.29 | −24.2% | 86% | 7.3% |
| `spy-intraday-momentum-large-move` | +1.4% | −0.16 | −16.6% | 49% | 4.0% |

Every member stays rejected, so no earlier write-up needs a note.

**After the source.** Before Gao, Han, Li and Zhou's sample end, from 2000 to 2013, the rule's Sharpe ratio was 0.84 and its mean excess over cash was positive. After it, from 2014 to 2026, the Sharpe ratio was 0.03 and the mean excess was negative. The edge did not hold after the source's date.

**The thesis did not hold.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations, and both apply. Its secondary expectation held: against `spy-intraday-momentum-confirm-timed` on the same 27 years, the filter halved the time in SPY, cut costs from 86% to 49% of capital, and raised the return from +0.7% to +1.4% a year with a smaller drawdown. So the large-move days carry more of the signal per trade than the small ones. But what is left doesn't pay for the spread after 2013, when the paper's effect was published.

## What it did without

- **The paper's half-hour bars.** The first signal runs to 10:30, not 10:00, and the confirming hour is 13:30 to 14:30, not the twelfth half-hour, which closes after the decision.
- **An open-to-close split of the first signal.** The paper finds most of the prediction in the overnight return. The rule reads the return to 10:30 as one number.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its source is reviewed already in `docs/literature/market-intraday-momentum.md`. Baltussen, Da, Lammers and Martens (2021), on hedging demand after large moves, is open as #1070.
