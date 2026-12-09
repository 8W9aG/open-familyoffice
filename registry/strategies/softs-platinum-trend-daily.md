# Cocoa, sugar and platinum on a daily 16/64-day trend, forecast-sized

## In brief

- **Claim:** Cocoa, sugar and platinum futures trend, so a daily 16/64-day crossover beats bills after costs.
- **Rule:** Each day, hold CC, SB and PL long or short by their 16-day over 64-day mean, sized as Carver forecasts at a 20% volatility target.
- **Result:** -5.5% a year against bills' +2.1% from 1998 to 2026, with a Sharpe of -0.43 and a drawdown of 92%; rejected.

## The claim

Cocoa (`CC`), sugar (`SB`) and platinum (`PL`) futures trend: a position that follows the sign and strength of the gap between the 16-day and 64-day mean prices, sized each day by Carver's forecast method, earns more than bills after costs.

## The mechanism

Supply of these three responds slowly to price. A cocoa tree bears fruit only after three to five years, and West Africa grows most of the crop, so a crop disease or a dry season cuts supply for more than one season (2023–2024 is the clearest case). Sugar cane is planted on a cycle of several years, and Brazil's mills change the share of cane that they crush for sugar or ethanol only from one season to the next. Platinum comes mostly from a few mines in South Africa, whose output changes with power cuts and strikes over months. A shock to one of these markets so moves the price over weeks or months, not in one day. Traders who anchor to the old price and hedgers who must trade whatever the price (Hurst, Ooi and Pedersen's account of trend) leave part of the move to the trend follower. The loser is the side that buys or sells at a fixed time against the trend: producers who hedge a fixed share of a crop forward, and consumers that buy on a fixed schedule.

None of the three is held by any trend strategy in the registry yet. The registry's earlier futures trend units used grains, livestock, metals and financials, at quarterly, monthly or weekly horizons, and were rejected. This one tests the softs and platinum at the daily horizon, which is where Carver's rules act.

## The sources

- **Carver (2023), *Advanced Futures Trading Strategies*** (`docs/literature/advanced-futures-trading-strategies.md`, not reviewed yet). Its first strategies are an exponentially weighted crossover of fast and slow means (EWMAC), with the 16/64 pair among its standard speeds, and positions sized by a forecast capped at ±20 with an average absolute value of 10. Its sample covers many instruments to about 2022. The book states no exact sample end, so the spec gives only its year of publication, 2023.
- **Hurst, Ooi and Pedersen (2017), *A Century of Evidence on Trend-Following Investing*** (`docs/literature/century-of-trend-following.md`), for the mechanism.

## The exact rule

- **Universe:** `CC`, `SB` and `PL`, Yahoo's continuous front months, with no roll adjustment. Lean hogs (`HE`), which the draw also suggested, are left out: their curve has a strong season, so an unadjusted roll from one contract to the next makes a jump of several percent, mostly in one direction at the same time each year, which a trend rule would read as a trend. Micro gold (`MGC`) is left out because it is a copy of `GC`, which other units trade.
- **Signal:** the score is the 16-day simple mean of the close divided by its 64-day simple mean, less 1. The book uses exponential means. The grammar has only simple means, so this is the simple-mean version, decided before the test.
- **Sizing:** `weights: forecast` with `side: sign`. Each day the score is divided by the mean of its absolute value over the past 250 days, and capped at ±2 (Carver's ±20 over 10). Each ticker's unit is a 20% yearly volatility target over its own 250-day volatility, divided by the three slots. Gross exposure is capped at 2 (`leverage`). A 10% buffer skips small changes in weight.
- **Rebalance:** daily, at the close.
- **Benchmark:** cash (the bill rate).
- All parameters are fixed before the test: 16 and 64 from the book, the others from the registry's earlier Carver-sized units. None is searched.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio between 0.2 and 0.5, near what single trend rules earn on single commodities, with a smaller largest loss than any of the three held alone.
- **Refuted** if the net Sharpe ratio is not above zero, or if the harness's deflated Sharpe ratio rejects it. The unadjusted roll jumps of all three series add noise that a real trader would not pay or earn, and platinum's Yahoo series has holes from 2006 to 2009.

## The result

`scripts/backtest.py softs-platinum-trend-daily` ran on daily bars from 1998-10-30 to 2026-12-09: 7,058 periods, all in the market.

| | Net |
| --- | ---: |
| Return a year | −5.5% (bills +2.1%) |
| Volatility a year | 15.4% |
| Sharpe ratio | −0.43 |
| Largest loss | −91.5% |
| Mean gross exposure | 0.66 |
| Turnover | 4.0% of the book a day |
| Costs, summed over the run | 99% of the book |
| Deflated Sharpe ratio | 0.011 (1 trial), against 0.95 |

**Verdict: rejected.** It failed the deflated Sharpe ratio, StepM and the excess after costs. Its in-market return was −0.026% a period, below every draw of the exposure null (p = 1.00). The harness warns that costs take 1,799% of the Sharpe ratio before costs, so the Sharpe ratio before costs was only about +0.03: the trend earned almost nothing, and costs of about 3.5% a year made the loss.

**After the source.** The split is at Carver's publication, the end of 2023. Before it, the Sharpe ratio was −0.37 over 6,317 periods. After it, it was +0.28 over 741 periods. Three years are too short to show that the edge came back.

**Did the thesis hold?** No. The expected Sharpe ratio of 0.2 to 0.5 was not near: before costs it was close to zero. Slow supply did not leave a daily trend that a 16/64-day crossover could take on these three series over 28 years.

## What it had to do without

- **Back-adjusted series.** All three are Yahoo's continuous front months with unadjusted rolls. The harness's roll warning applies: each roll is a price jump that no one could trade, and a trend rule reads part of it as trend. Sugar's large moves on the first trading day of March, July and October in many years are likely such rolls.
- **Clean platinum data.** `PL` misses 974 expected days, with a gap of 55, and has moves of +37% and −43% on 25–26 April 2000 and of +23% and −39% in 2008 that the bad-tick check flags. These are data errors that the rule traded.
- **Quoted spreads.** None of the three has a quoted spread in the registry, so each fill pays the spread that Abdi and Ranaldo's estimator gives from the daily range, which overstates the cost of a liquid future. With a Sharpe ratio before costs near zero, a smaller cost would not change the verdict.
- **Exponential means.** The grammar has only simple means, so this is not Carver's exact EWMAC.

The wanted datasets are in the spec. No new literature issue: both sources already have pages in `docs/literature/`.
