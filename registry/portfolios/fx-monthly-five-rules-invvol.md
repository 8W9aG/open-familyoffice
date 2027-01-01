# Five currency rules, monthly, under inverse-volatility weights

Draw `draw-1204092530`: an explore draw for a monthly portfolio in the fx market, with `inverse_volatility` weighting suggested and `eurusd-real-value-band` among the suggested strategies. This thesis is committed before any test.

How the members are chosen: one member of each family of strategies that trade only currencies and whose registered horizon is monthly, and the suggested `eurusd-real-value-band`. The rule reads no result. Four families fit:

- `eurusd-carry` (family `eurusd-carry`): its first member, the family's root.
- `g10-fx-carry-high-vix`: the only member of its family.
- `g10-fx-momentum-3m`: the only member of its family.
- `time-series-momentum-long-capped-fx` (family `time-series-momentum`): the only member of that family that trades only currencies. The other members also hold stocks, bonds, commodities or coins.

The suggested `eurusd-real-value-band` acts each quarter. The portfolio rebalances each month, the finest horizon of its members (`schedule.finest`). The draw's other suggestions (`commodity-value`, `football-favourites-best-price`, `gold-real-value-zscore`, `graham-defensive`) don't trade currencies, so they don't join. The weighting is the draw's own.

## In brief

- **Claim:** Currency carry, momentum and value earn at different times, so inverse-volatility weights on five such rules beat the best rule alone.
- **Rule:** Hold `eurusd-carry`, `eurusd-real-value-band`, `g10-fx-carry-high-vix`, `g10-fx-momentum-3m` and `time-series-momentum-long-capped-fx`, each weighted by the inverse of its last 252 days' volatility, set again each month.
- **Result:** Sharpe +0.06 against buy and hold's +0.11 from 1996 to 2026, with a drawdown of 15% against 27%; rejected.

## The claim

Inverse-volatility weights on five currency rules of four different kinds (carry on one pair, carry across seven pairs when the VIX is high, momentum across seven pairs, long-only trend on four pairs, and five-year real value on one pair) give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

Carry, momentum and value in currencies earn at different times. Carry loses in a crash of risk appetite, when high-rate currencies fall fast (Brunnermeier, Nagel and Pedersen 2008). Momentum often earns in those crashes, because the trend has already turned. Value is slow and reverses what momentum follows over five years. Asness, Moskowitz and Pedersen (2013) find value and momentum negatively correlated within and across asset classes, and Kroencke, Schindler and Schrimpf (2014) find that a composite of currency carry, momentum and value adds to the Sharpe ratio of a portfolio of stocks and bonds. With low or negative correlations between the sleeves, the mix has a lower volatility than its members. Inverse-volatility weights give each sleeve about the same risk, so that the most volatile sleeve, the one-pair carry rule at 11% a year, doesn't take the most risk.

Who loses: for carry, investors who hold low-rate currencies to hedge or fund, and pay the rate gap to do so. For momentum, traders who are slow to act on news about rates and growth. For value, those who push a currency far from its purchasing-power parity. In the dollar pairs, central banks and hedgers trade for reasons other than profit, so they can pay these premia.

## The sources

- Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", *Journal of Finance*, reviewed in `docs/literature/value-momentum-everywhere.md`, for the negative correlation of value and momentum, also in currencies.
- Kroencke, Schindler and Schrimpf (2014), "International Diversification Benefits with Foreign Exchange Investment Styles", *Review of Finance* 18(5). I could read only its publisher's page, not its data section, so I can't give its sample end. The spec has no `source`, and the run has no split at a source's date.
- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`, and the repo's `inverse-volatility` portfolio, for weights in inverse proportion to volatility.
- The members' own recorded runs (`backtests/<id>.json`). Their Sharpe ratios over cash are +0.01 (`eurusd-carry`, 2003–2026, volatility 11.1%), −0.11 (`g10-fx-carry-high-vix`, 2003–2026, 5.7%), −0.04 (`g10-fx-momentum-3m`, 1997–2026, 7.9%), −0.22 (`time-series-momentum-long-capped-fx`, 2005–2026, 5.7%) and −0.01 (`eurusd-real-value-band`, 2009–2026, 6.1%). Each member is rejected alone. I didn't compute their correlations before this thesis. This test is not out of sample.

## The exact rule

- Strategies: `eurusd-carry`, `eurusd-real-value-band`, `g10-fx-carry-high-vix`, `g10-fx-momentum-3m` and `time-series-momentum-long-capped-fx`. Each runs with its own parameters.
- Weighting: `inverse_volatility`, each active sleeve's weight in inverse proportion to the standard deviation of its last 252 daily book returns (`window: 252`).
- Rebalance: each month, the finest horizon of the members. Orders are netted across sleeves before costs.
- Benchmark: as the portfolio harness sets it.

## The result expected, and what refutes it

Expected: each member's excess over cash is close to 0 or below it, so a mix can't have a clearly positive mean. Low correlations lower the volatility but don't lift a mean that is close to 0. So the most likely result is a Sharpe ratio over cash between −0.15 and +0.10, a drawdown smaller than the 40% of `eurusd-carry`, and the verdict `rejected`.

Refuted if the Sharpe ratio over cash is at or below +0.01 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `uv run python scripts/backtest_portfolios.py --pull --only fx-monthly-five-rules-invvol`, one run (`backtests/portfolios/fx-monthly-five-rules-invvol.json`). The run has 7,821 daily periods, from 1 November 1996 to 3 December 2026, with each pair's carry, quoted spread and IBKR's FX commission. The Python process crashed with a segmentation fault while it was garbage-collecting at exit, after it had written the record and the summary. That is the machine fault of #1793, not the harness.

| Net | A year | Volatility | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- |
| The portfolio | +2.2% | 6.2% | +0.01 | −19.6% |
| Buy and hold | +5.0% | 11.6% | +0.28 | −33.3% |
| Bills | +2.2% | | | |

Its verdict is **rejected**. The deflated Sharpe ratio is 0.523, against the level of 0.95. StepM does not reject zero alpha. Its mean excess over the benchmark after costs is −0.012% a day. Costs take 29% of its Sharpe ratio before costs.

On average the weights were 50% to `g10-fx-momentum-3m`, 17% to `eurusd-carry`, 17% to `time-series-momentum-long-capped-fx`, 10% to `g10-fx-carry-high-vix` and 7% to `eurusd-real-value-band`. The momentum sleeve has half of the weight because it is the only sleeve that trades before October 2003: Yahoo has bars for USDJPY alone before then, and the other sleeves start in 2003, 2005 and 2009. So the momentum sleeve carried 79% of the portfolio's risk over the run.

**On the shared sample, from 2 January 2009**, when all five sleeves trade (4,667 daily periods, excess over bills):

| | Sharpe over cash | Volatility | Max drawdown |
| --- | --- | --- | --- |
| The portfolio | −0.30 | 3.6% | −19% |
| `eurusd-carry` | −0.01 | 8.6% | −33% |
| `eurusd-real-value-band` | −0.01 | 6.0% | −19% |
| `g10-fx-carry-high-vix` | +0.04 | 5.1% | −13% |
| `g10-fx-momentum-3m` | −0.37 | 5.7% | −26% |
| `time-series-momentum-long-capped-fx` | −0.22 | 5.4% | −22% |

The sleeves' daily excess returns are almost uncorrelated, with a mean pairwise correlation of −0.01. The two carry rules correlate at +0.49. Value correlates at −0.27 with three-month momentum and at −0.23 with one-pair carry, as Asness, Moskowitz and Pedersen (2013) find. The portfolio's volatility, 3.6%, is less than that of every sleeve. But low correlation does not lift a mean that is below 0. From 2009, against bills, `g10-fx-momentum-3m` lost 2.1% a year and `time-series-momentum-long-capped-fx` 1.2%, the other three were within 0.2% of 0, and the mix lost 1.1% a year.

The portfolio lost 4.4% in 2008 and made 5.9% in 2022.

**The thesis did not hold.** The claim was a Sharpe ratio over cash above the best member's, +0.01. Over the whole run, the portfolio's is +0.01 too (+0.010 against `eurusd-carry`'s +0.005). That is not above the threshold, and the gap is far inside one standard error (0.18). On the shared sample from 2009, the portfolio's −0.30 is below three of its sleeves. The expectations held: a Sharpe ratio between −0.15 and +0.10 over the whole run, a drawdown less than `eurusd-carry`'s 40%, and the verdict `rejected`. The diversification is real, but the sleeves have no premium to diversify after costs. There is no `source` in the spec, so the harness has no `after the source` check.

## What it had to do without

- **Seven dollar pairs, not a cross-section of G10 currencies.** The carry and momentum sleeves rank seven pairs. The papers use nine to forty currencies, with NOK and SEK at least, and forward discounts for carry. Here carry is the OECD three-month interbank rate gap.
- **A short shared sample.** Yahoo has the seven pairs from October 2003, and the value sleeve's euro CPI vintages start it in 2009. Before 2003 the portfolio is the momentum sleeve on USDJPY and bills.
- **Rejected members.** Every member was rejected alone, so the portfolio tests diversification of rules with no edge.

## Literature

- Kroencke, Schindler and Schrimpf (2014): #1950, for its sample, its weighting of the composite FX style portfolio and its out-of-sample test.
- Asness, Moskowitz and Pedersen (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.02 to +0.02, the maximum drawdown from 15% to 15%, and the turnover from 2.14% to 2.11% a period. The verdict stays "rejected". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.27% | +2.25% |
| Sharpe ratio, net | +0.023 | +0.020 |
| Maximum drawdown | -14.8% | -14.8% |
| Costs, of capital | 18.1% | 19.0% |
| Deflated Sharpe ratio | 0.550 | 0.544 |

The verdict does not change.
