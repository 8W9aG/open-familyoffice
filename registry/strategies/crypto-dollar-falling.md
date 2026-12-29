# BTC and ETH in quarters after the broad dollar falls

Draw `draw-1203072012`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** Crypto earns more in a quarter after the broad dollar falls, so holding it only then beats holding it always.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD when FRED's broad dollar index fell over its last 63 values, else bills.
- **Result:** Sharpe +1.51 against BTC-USD's +1.13 from 2015 to 2026, with a drawdown of 68% against 88%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the Federal Reserve's nominal broad US dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values (about one quarter of business days), as known then. Hold three-month Treasury bills otherwise. The claim is that crypto earns more in the quarter after a falling dollar than in the quarter after a rising dollar, by enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry gates crypto on the dollar. `gold-dollar-trend` and `ief-macro-momentum` read the dollar for gold and bonds.

## The mechanism

A strong dollar tightens global financing conditions. Non-US borrowers owe dollars, so a rising dollar weakens their balance sheets, and banks lend and take risk less (Avdjiev, Du, Koch and Shin, 2019). The dollar is then a barometer of risk appetite across markets. Crypto has no cash flows and is held mainly by leveraged, risk-seeking buyers, so it should be among the first assets that they sell when dollar funding tightens, and among the first that they buy when it eases.

The losers are buyers who hold crypto through a dollar squeeze. The gain to the rule comes from the bills that it holds in those quarters, if crypto falls then.

The dollar trends at quarterly horizons (time-series momentum in currencies, Moskowitz, Ooi and Pedersen, 2012), so the last quarter's move says something about the next quarter's conditions.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The mechanism: the dollar as a gauge of global bank leverage and risk-taking. It tests no crypto rule, so the spec gets no `source` and the backtest no split by it.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. The persistence of currency trends.
- Practitioners' posts (Cointelegraph, KuCoin's blog) report a negative correlation between the dollar index and bitcoin in some spans, and say themselves that it isn't a rule to trade. They aren't evidence here.
- The 63-value window is fixed before the test to match one quarter, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then (ALFRED vintages, with FRED's estimated first releases before them).
- Horizon: `quarterly`.
- Parameters: `window: 63`, `zero: 0`.
- Score: `price` (every coin with a price is held when the gate is open).
- When: `return(series(fred.DTWEXBGS), window) < $zero`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: the gate is open in about half of the quarters. The mean quarterly return of `1/N` in open quarters is above that in closed quarters. The rule's net Sharpe ratio is above `1/N`'s, and its maximum drawdown is smaller.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if `1/N`'s mean return in quarters after a falling dollar is no higher than in quarters after a rising dollar.

## The result

The test: `scripts/backtest.py crypto-dollar-falling`, on Yahoo Finance daily bars for `BTC-USD` and `ETH-USD` and FRED's `DTWEXBGS` as known at each bar, from 2014-10-02 to 2026-12-03 (4,446 periods, 49 calendar quarters). `ETH-USD` enters in November 2017, so `BTC-USD` trades alone before then. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay the venue's costs. The returns are before UK tax.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a 10% family-wise error rate), position (46.6% mean gross exposure) and UK tax passed. **Excess after costs and tax failed**: the mean excess over the benchmark was −0.000015 a period. The competitor check (`BTC-USD`) gives the same figure.

| Metric | Strategy, net | `BTC-USD` buy and hold | 1/N |
| --- | --- | --- | --- |
| A year | +77.8% | +51.1% | +46.2% |
| Volatility | 50.3% | 65.8% | |
| Sharpe ratio | +1.36 | +0.93 | +0.90 |
| Sortino ratio | +2.08 | +1.36 | |
| Max drawdown | −75.3% | −83.4% | −88.6% |

The growth rate is higher and the per-period excess is below zero. These two results don't conflict. The rule holds crypto about half the time, so it gets about half of crypto's high arithmetic mean a day. But it avoids much of crypto's volatility drag, so it compounds faster. The excess check measures the arithmetic mean, so it fails.

**The signal by quarter.** The rule held the coins in 23 of the 49 quarters. The benchmark's quarterly return was:

| Quarters | Count | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| After a falling dollar (held) | 23 | +49.0% | +29.8% | 16 |
| After a rising dollar (bills) | 26 | −2.1% | −6.3% | 10 |

The gate held through 2017's three best quarters. It was out for all of 2022 (−57%, −15% and two −2% quarters), when the dollar rose with the Fed's hikes. It also missed some strong quarters, such as 2015-Q4 (+82%), 2020-Q2 (+42%), 2023-Q4 (+57%) and 2026-Q3 (+43%).

**Did the thesis hold?** In part. The split by quarter is what the thesis expects: the benchmark's mean in held quarters is far above its mean in bill quarters. Net Sharpe and drawdown beat buy-and-hold. But the mean excess after costs and tax isn't above zero, which is the first refutation the thesis set. The unit has no `source`, so the harness makes no out-of-sample split. All 49 quarters are in sample for the gate, which was chosen with knowledge of 2022's dollar rally.

## What it did without

- **A small sample.** 49 quarters is 49 decisions, and a few quarters (2017-Q4 +226%, 2020-Q4 +169%, 2019-Q2 +163%) carry much of the held mean. A ten-year rerun would need a longer crypto history than two coins have.
- **Survivors on unregulated venues.** Both coins are survivors, and their Yahoo prices come from unregulated exchanges.
- **Estimated spreads.** The trading-speed warning says that costs take 96% of the Sharpe ratio before costs, although the rule switches at most four times a year. Yahoo's spread estimate from each bar's range is mostly volatility. Quoted spreads are listed under `wanted`.
- **No crypto source.** No paper tests a dollar gate on crypto. The window is one quarter, chosen before the test and not swept.

## Literature issues opened

- Issue #1604: Avdjiev, Du, Koch and Shin (2019), the mechanism.
- Moskowitz, Ooi and Pedersen (2012) is reviewed already (`docs/literature/time-series-momentum.md`).

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-10-02, not 2014-10-02. The Sharpe ratio went from +1.36 to +1.39. The verdict doesn't change: candidate.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0128 a period, and its mean excess is -0.000266 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".

## Note, 2026-12-30: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held up to 102% of its capital. Now the purchase waits for the sale (#4243). The reruns of #4271 missed this record, and #4883 found it. The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +1.506 to +1.508, and the largest drawdown goes from 68.1% to 67.9%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
