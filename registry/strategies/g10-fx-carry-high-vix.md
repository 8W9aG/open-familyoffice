# G10 currency carry, held only after the VIX is high

Draw `draw-1203081313`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Carry pays after the VIX is high, so hold the carry book only then.
- **Rule:** Each month, while the VIX is above its 252-day median, hold the two highest-carry dollar pairs long and the two lowest short, else bills.
- **Result:** Sharpe -0.01 against the seven pairs' +0.20 from 2003 to 2026, with a drawdown of 33% against 14%; rejected.

## The claim

Carry earns its premium mostly after equity fear is high. At the start of each month, hold the two highest-carry dollar pairs long and the two lowest short, but only while the VIX is above its median of the last 252 daily values. Otherwise, hold bills. The gated book has a higher Sharpe ratio than the same carry book held with no gate.

## The mechanism

Carry traders are leveraged and their capital is limited. When the VIX rises, their risk tolerance falls and they unwind. Then high-rate currencies fall and low-rate currencies rise, so carry loses in the same weeks as the VIX rises. After the unwind, fewer traders hold the trade, so the price of its crash risk is high, and its later returns are high. Who loses: the traders who must unwind at the bad price, and who are out of the trade when the premium is highest. When the VIX is low, many traders hold carry, its crash risk is cheap, and its later return is low.

## The sources

- Brunnermeier, Nagel and Pedersen (2008), "Carry Trades and Currency Crashes", NBER Working Paper 14473 (November 2008), in *NBER Macroeconomics Annual 2008*, volume 23 (April 2009). Their data are 3-month interbank rates and exchange rates of eight developed currencies against the dollar, from 1986 to 2006. Their finding (vi), as they state it: "a higher level of VIX predicts higher returns for investment currencies and lower returns for funding currencies". Their weekly regressions also show that carry trades lose money "in times of rising VIX". Sample end: 2006. Published: November 2008.
- `g10-fx-carry`: the same carry ranking on the same seven pairs, quarterly and with no gate.
- `aud-calm-filter`, `yen-calm-filter` and its revisions: tests that held one carry currency only while the VIX was **low**. All were rejected. This thesis gates the other way, as the paper's level result says.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates and IBKR's FX commission.
- Horizon: monthly, on daily bars.
- Score: `carry`, each pair's base 3-month rate less its quote 3-month rate, as known at the bar.
- Gate: `series(fred.VIXCLS) > median(series(fred.VIXCLS), window)`, with `window: 252`.
- Sizing: `side: long_short`, `top: 2`, equal weights.
- Benchmark: the default buy-and-hold.
- Source split: the sample ends in 2006, so the out-of-sample check splits there.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0, and above `g10-fx-carry`'s net +0.42 over its whole run, with the book in bills about half the months. The 2008 loss is expected to be partly in the book, since the VIX was above its median from early 2008, before the worst of the unwind.

Refuted if the net Sharpe ratio is at or below 0, or at or below the net Sharpe ratio of `g10-fx-carry`, the ungated book, over the same span.

## The result

The harness says **rejected**. Run on 2003-10-02 to 2026-12-02, 6,028 daily periods, with each pair's carry, quoted spread and IBKR's FX commission. Yahoo has bars for all seven pairs from 2003-10, so the run starts there.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| A year | +1.0% | +3.2% | -1.8% |
| Volatility | 5.7% | 7.2% | — |
| Sharpe ratio | -0.11 | +0.22 | -0.40 |
| Max drawdown | -32.1% | -30.4% | -44.7% |

- The deflated Sharpe ratio is 0.30, against the level 0.95, over 1 trial. StepM doesn't reject zero alpha. Its mean excess over the benchmark is -0.000085 a period.
- The book was in the market 43% of the days, near the half that a median gate gives.
- **Against the ungated book:** `g10-fx-carry`'s record, on the same span from 2003-10-02, has a net Sharpe ratio of +0.10 and +2.3% a year. The gate lowered the Sharpe ratio by 0.21.
- **2008 is the main loss.** The book lost 20.4% in 2008, against 0.2% for the benchmark. The VIX was above its median for most of 2008, so the gate held carry through the unwind, not after it. In 2009, when carry recovered, the book lost 2.7%. Other bad years are 2011 (-6.3%), 2015 (-4.5%) and 2025 (-5.9%).
- **After the source**, whose sample ends in 2006: before the split, 844 periods from 2003-10 to 2006 have a Sharpe ratio of 2.19 (from the record's `out of sample` section). After it, 5,184 periods have a Sharpe ratio of 0.08, against the benchmark's 0.47, and a mean excess below 0. The edge didn't hold after the source's date. The span before the split is the end of the paper's own sample, so it is not an independent test.
- Costs are 18.9% of capital over the run. A monthly rebalance that goes in and out of four pairs at the gate costs more than the quarterly ungated book, whose costs are 4.2% of capital on its record.

**Refuted.** The net Sharpe ratio is below 0 and below the ungated book's. The paper's result is that a high VIX level predicts later carry returns, in quarterly regressions on 1986 to 2006, with no costs. As a monthly gate from 2003, a high VIX mostly put the book in carry during crashes, when the VIX stays high for months, and the losses of 2008 outweighed the gains of the calm years after a spike. The paper's other finding, that carry loses in weeks when the VIX rises, is the stronger one here.

## What it had to do without

- The paper's eight currencies include NOK, which has no pair here. The seven pairs are the ones whose rates are registered.
- The VIX is the equity market's fear gauge. Menkhoff, Sarno, Schmeling and Schrimpf (2012) find that global FX volatility prices carry better. A per-pair or cross-pair FX volatility can't be said in the grammar's `series` gate, and no FX implied volatility index is registered.
- The paper's predictive regressions are quarterly and use the VIX's level in a linear model, not a median gate. The gate's 252-day median is one choice, with no search.

## Datasets that would help

- CBOE's EuroCurrency volatility index (FRED `EVZCLS`, free): an FX implied volatility in place of the equity VIX, recorded under `wanted`.

## Literature issues

- Issue #1612: Brunnermeier, Nagel and Pedersen (2008), "Carry Trades and Currency Crashes".

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.55% | +1.52% |
| Sharpe ratio, net | -0.018 | -0.022 |
| Maximum drawdown | -33.1% | -33.1% |
| Costs, of capital | 4.6% | 5.1% |
| Deflated Sharpe ratio | 0.466 | 0.459 |

The verdict does not change.
