# Five currency rules, monthly, under inverse-volatility weights

Draw `draw-1204092530`: an explore draw for a monthly portfolio in the fx market, with `inverse_volatility` weighting suggested and `eurusd-real-value-band` among the suggested strategies. This thesis is committed before any test.

How the members are chosen: one member of each family of strategies that trade only currencies and whose registered horizon is monthly, and the suggested `eurusd-real-value-band`. The rule reads no result. Four families fit:

- `eurusd-carry` (family `eurusd-carry`): its first member, the family's root.
- `g10-fx-carry-high-vix`: the only member of its family.
- `g10-fx-momentum-3m`: the only member of its family.
- `time-series-momentum-long-capped-fx` (family `time-series-momentum`): the only member of that family that trades only currencies. The other members also hold stocks, bonds, commodities or coins.

The suggested `eurusd-real-value-band` acts each quarter. The portfolio rebalances each month, the finest horizon of its members (`schedule.finest`). The draw's other suggestions (`commodity-value`, `football-favourites-best-price`, `gold-real-value-zscore`, `graham-defensive`) don't trade currencies, so they don't join. The weighting is the draw's own.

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
