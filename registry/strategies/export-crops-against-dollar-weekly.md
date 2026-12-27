# US export crops against the dollar's last quarter, weekly

Draw `draw-1226200738`: an explore draw for a weekly strategy in the futures market. Its suggestions name cotton (`CT`) among the tickers. This thesis was written before any test.

## In brief

- **Claim:** The prices of the crops that the United States exports follow the broad dollar with a lag.
- **Rule:** Each week, hold corn, soybean, wheat and cotton futures long if the dollar fell over the last quarter, and short if it rose.
- **Result:** Return -4.3% a year against bills' +1.7% from 2006 to 2026, Sharpe -0.20, with a drawdown of 87%; rejected.

## The claim

The dollar prices of the crops that the United States exports follow the broad dollar with a lag. After a quarter in which the dollar fell, corn, soybeans, wheat and cotton futures rise. After a quarter in which it rose, they fall. A rule that holds the four long after a fall and short after a rise earns a net Sharpe ratio above zero.

## The mechanism

The four crops are priced in dollars, and the United States is a large exporter of each. When the dollar falls, a foreign mill pays less in its own currency, so it can buy more. Rival exporters, such as Brazil, get less in their own currency for each dollar, so they hold back sales. Both effects raise the dollar price.

The lag is the claim that can fail. Mills buy ahead and work through their stocks, and farmers change their area once a year. So the change in trade can take months to show in the export reports. A futures market that prices the dollar at once leaves nothing to earn.

Who loses: hedgers and traders who wait for the change in exports to show in the reports before they move the price.

## The sources

- Akram, Q. F. (2008). Commodity prices, interest rates and the dollar. Norges Bank Working Paper 12/2008. Sample end: 2007-12-31. Published: 2008-08-21. Both dates come from `commodity-etfs-dollar-falling-quarter`, whose author read the abstract. This run read no outside page. The abstract says that "a decline in the dollar leads to a surge in commodity prices." It states no lag. The weekly step, the four crops and the short side are this test's choices, not the paper's. Literature issue #2373 is open for it.
- `commodity-etfs-dollar-falling-quarter` tested the paper on five commodity ETFs, held long or in bills, once a quarter. It was rejected. This unit has other assets (four crops, in place of a mix of energy, metals and farm funds), a weekly step and a short side. It shares that unit's signal, so its result was known in part before this test. The prior is weak.
- `brl-leads-coffee-sugar-weekly` read one exporter's currency over five days for coffee and sugar. It was rejected, and it turned over about one full reversal in every two weeks. A quarter's change should flip far less often.

## What the dependency graph says

The report on `ZC` says that the latest build has no usable edge for corn. `CT`, `ZS` and `ZW` have no report, so their edges were not read. The list of suggested edges is empty. The rule uses no graph edge.

## The exact rule

- **Tickers:** `ZC` (corn), `ZS` (soybeans), `ZW` (wheat) and `CT` (cotton No. 2), Yahoo's continuous front months, back-adjusted by ratio at each roll.
- **Signal:** FRED's nominal broad dollar index, `DTWEXBGS`, as each value was public then. The rule reads its change over its last `lookback: 63` values, which is one quarter.
- **Score:** zero less that change. It is positive after the dollar fell and negative after it rose.
- **Sizing:** each week, all four by the sign of the score, a quarter of the book each. Gross exposure is 1.
- **Benchmark:** three-month Treasury bills, because the rule is long and short.
- **Parameters:** one, `lookback: 63`. It is the earlier unit's value, and it is not tuned.

## The result expected, and what refutes it

Expected: a small net Sharpe ratio above zero, over the whole sample and after 2008-08-21.

Refuted if the net Sharpe ratio is not above zero over the whole sample, or not above zero after 2008-08-21. Also refuted if the harness rejects the rule, as when it fails the deflated Sharpe ratio.

## The result

`uv run python scripts/backtest.py export-crops-against-dollar-weekly`, one trial, from 2006-04-11 to 2026-12-23 (5,211 daily periods, rebalanced weekly). The figures are net of costs and before UK tax:

| | The rule | Bills |
| --- | ---: | ---: |
| Return a year | -4.2% | +1.7% |
| Sharpe ratio | -0.19 | n/a |
| Volatility | 20.4% | 0.2% |
| Largest drawdown | -86.7% | 0.0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.192 against the level 0.95. StepM does not reject a zero alpha. The largest drawdown is over the cap of 50%. The rule held a position in every period.

**The thesis did not hold.** The net Sharpe ratio is below zero over the whole sample, which is the first condition that refutes it.

**After the source.** The harness splits at the paper's sample end, 2007-12-31. The Sharpe ratio was +1.24 in the 435 periods before it, and -0.22 in the 4,776 periods after it. The first part is under two years, so it says little.

**Costs turn a small gain into a loss.** Costs took about 8.7% of capital a year. The rule traded about 13 times its capital a year, so it paid about 65 bp for each unit traded. None of the four tickers has a quoted `spread`, so each pays the harness's estimate from the daily range. That is probably far more than these contracts cost to trade. This run did not measure the real spread.

A lower cost would not make this a finding. Add all the costs back, and the Sharpe ratio is about +0.23, about 1.1 standard errors from zero. That is worked out from the record, and it is not a second backtest. So the data do not show that the crops follow the dollar, and they do not rule out a small effect.

## What it had to do without

- **A quoted spread** for each contract, as above.
- **Export sales.** The mechanism goes through foreign orders, and the rule does not read them.
- **A longer dollar series.** `DTWEXBGS` starts in 2006, so the test misses the dollar's long fall before then.
- **A tax figure.** The rule holds shorts, which the harness's tax rules don't cover, so its verdict is before tax.

## Literature

Akram (2008) already has an open literature issue, #2373, so this run opened none.
