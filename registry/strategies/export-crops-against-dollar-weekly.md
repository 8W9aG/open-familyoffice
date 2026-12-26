# US export crops against the dollar's last quarter, weekly

Draw `draw-1226200738`: an explore draw for a weekly strategy in the futures market. Its suggestions name cotton (`CT`) among the tickers. This thesis was written before any test.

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
