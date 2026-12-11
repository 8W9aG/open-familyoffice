## In brief

- **Claim:** The dollar falls against the franc and the yen in the New York afternoon, when neither currency's home market is open.
- **Rule:** Hold CHFUSD and JPYUSD long in equal shares from 11:00 to 17:00 New York time, else bills.
- **Result:** Sharpe -3.15 against buy and hold's -0.70 from 2024 to 2026, with a drawdown of 17% against 11%; rejected.

## The claim

A currency tends to weaken in its own country's trading hours, so the dollar falls in US hours. Against the Swiss franc and the Japanese yen, the cleanest US hours are the New York afternoon: Zurich and London have closed, and Tokyo hasn't opened. Hold CHFUSD and JPYUSD long, in equal shares, from 11:00 to 17:00 New York time, and hold bills the rest of the day. This earns more than holding the two pairs, after costs.

## The mechanism

Local investors and firms are net buyers of foreign currency in their own hours. US importers, funds and hedgers buy francs and yen in the New York afternoon, when they are the main traders left in the market. Swiss and Japanese dealers, who would take the other side at a better price in their own hours, are mostly away. That one-sided order flow pushes the dollar down in those hours, and the move isn't fully reversed overnight. Those who lose to the rule are US traders who buy foreign currency at the time of day their own market is open, without regard to the hour.

The euro version of this rule (`eurusd-us-hours`, `eurusd-us-hours-timed`, `euro-futures-us-hours`) was rejected, but before costs it earned a small positive return (+3.5% over the sample), and its window from 12:00 to 20:00 London time overlaps the European session. This unit asks whether the pattern is clearer for two currencies whose home sessions don't overlap the New York afternoon at all. It is a new family on new tickers, not a revision of the euro unit.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. The source's sample end isn't stated in what this repo has read of it, so this thesis gives none. It was published in 2013. Literature issue #1176, still open, covers it. This run is unattended, so no new reading of the paper was done (#1528).
- `docs/literature/intraday-periodicity.md` and `docs/literature/fx-liquidity.md`, on intraday patterns and FX costs.

## What the dependency graph says

Neither CHFUSD nor JPYUSD has a report in `docs/tickers/`. The draw suggests five edges from the graph built on 2020-01-01. All are daily or monthly: FRED's DEXSZUS and the US three-month interbank rate lead CHFUSD, and gold futures (MGC=F) and Altria (MO) lead JPYUSD, at lags of two to four days or months. None says anything about the hour of the day. This rule uses none of them.

## The exact rule

- Tickers: `CHFUSD` and `JPYUSD`, Yahoo Finance's `CHFUSD=X` and `JPYUSD=X`, hourly bars.
- Horizon: hourly.
- Gate: `clock(America/New_York) >= $start and clock(America/New_York) < $end`, with `start: 10` and `end: 16`. The rule acts on the bars that start from 10:00 to 15:00, fills at each bar's close and holds to the next close. So it holds the pairs from 11:00 to 17:00 New York time, the six hours from about the European close to the New York 17:00 roll. The window is this thesis's choice, chosen before the test and not tuned.
- Sizing: equal shares, long only, in those hours, else bills.
- Benchmark: the default, 1/N of the two pairs bought and held.
- Source: `cite: Breedon and Ranaldo (2013)`, `published: 2013`.

Yahoo keeps hourly FX bars for about two years, so the sample is short (#1360). The draw's note says the same: too few to judge.

## The result expected, and what refutes it

Expected: a small positive mean return before costs in the held hours, with both pairs rising on average, and a Sharpe ratio above the two pairs' bought and held, after costs.

Refuted if the return before costs is at or below zero, or the mean excess over the benchmark after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule opens and closes once a day, and the harness charges half the quoted spread (1 basis point for JPYUSD, 2 for CHFUSD) a fill. Two fills on each of about 260 days a year cost about 2.5 to 5% a year. A drift of that size in six hours a day is small against the pairs' volatility, so a short sample may not tell it from noise either way.

## The result

The test: `scripts/backtest.py chf-jpy-us-afternoon`, on Yahoo's hourly `CHFUSD=X` and `JPYUSD=X` bars from 2024-02-26 to 2026-12-11 (17,239 periods), with idle cash at the three-month bill rate, FX carry from FRED (#1081), and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha, and the mean excess over the benchmark after costs and tax is -0.000009 a period.

| Metric | Strategy, net | The two pairs bought and held |
| --- | --- | --- |
| Total | -16.8% | -3.8% |
| A year | -6.4% | -1.4% |
| Volatility | 3.4% | 7.7% |
| Sharpe ratio | -3.15 | -0.70 |
| Max drawdown | -17.0% | -11.2% |

Mean gross exposure was 25.3%, and turnover 8.5% an hour. Costs came to 30.5% of capital.

**The sign held before costs, and the costs took it.** The net total plus the costs, as shares of capital, is about +13.7% over the sample. So the two pairs rose on average in the held hours, as the thesis expected. The harness's speed check says the costs take 224% of the Sharpe ratio before costs. After costs, every refutation in the thesis applies: the mean excess is below zero, and the deflated Sharpe ratio is 0.

**Most of the cost is the minimum commission, not the spread.** Every fill of a currency pair pays IBKR's spot FX commission, at least USD 2.00 an order (`costs.IBKR_FX_MINIMUM`). The rule rebalances the two pairs to equal shares at each held bar, so it makes about seven fills of each pair a day: one to open, one to close, and about five small ones of a few hundred to a few thousand units. On the harness's USD 100,000 of capital, each USD 2.00 is 0.2 basis point of capital. About 10,000 fills over the sample cost about 20% of capital by themselves, and the quoted spreads cost most of the rest. The thesis counted only the spread at the open and the close, so it put the costs at 2.5 to 5% a year. They were about 11% a year. A rule that opens each pair at 11:00 and holds its units to 17:00, without the hourly rebalance, would pay the commission twice a day, not seven times. The grammar has no way to hold units without a rebalance at each bar, so this rule can't test that here.

**After the source.** The source was published in 2013, and the whole sample is after it. The harness reports a Sharpe ratio of -1.90 against the benchmark's -0.14 after the source, so the edge didn't hold after its date, net of costs.

**The euro family agrees.** The euro version (`eurusd-us-hours`) also had a small positive return before costs and lost after them. Two years of hourly bars can't tell a drift of a few basis points a day from noise, so this doesn't refute Breedon and Ranaldo's pattern. It refutes this rule as a strategy at the harness's capital and costs.

## What it did without

- **A long sample.** Yahoo keeps about two years of hourly FX bars (#1360). The source's own sample is longer, and the draw's note says the sample is too short to judge. The `wanted` entry in the YAML asks for Dukascopy's hourly bars from 2003.
- **No crisis.** The sample covers none of the harness's crisis windows, when the franc and the yen move most as havens.
- **A hold without a rebalance.** The equal-share sizing trades the drift of the two pairs back at each held bar, and each such trade pays the minimum commission.
- **The paper's hours.** The window from 11:00 to 17:00 New York time is this thesis's choice. This unattended run read no new part of the paper (#1528).

## Literature issues opened

None. Issue #1176, still open, covers Breedon and Ranaldo (2013). The other pages that the thesis cites are in `docs/literature/`.

## The harness fix

The first run stopped in UK tax matching: "a sell of 6719956.27 JPYUSD exceeds the units held on 2026-12-10". JPYUSD is priced near 0.006, so a fill is millions of units, and float drift left 3e-8 units over a nearly empty pool. #2682 scales the drift tolerance by the size of the sell. This unit's result comes from the run after that fix.
