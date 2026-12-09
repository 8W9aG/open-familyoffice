# Gold held overnight only after a US daytime selloff

Draw `draw-1209184623`: a revise draw for an hourly strategy in the commodities market. It revises `precious-metals-overnight` as trial 5 of its family. This thesis is committed before any test.

## What failed in the family

- **Trials 1 and 2, `precious-metals-overnight` (`GLD`, `SLV`) and `precious-metals-overnight-gld` (`GLD`):** rejected. They held every night from the 16:00 close to the 10:30 close. On Alpha Vantage's hourly bars from 2004 they lost all of their capital (net Sharpe ratios −11.7 and −7.5). A round trip every day, about 250 a year, paid the range estimate of the spread before 2024 (`GLD` has its quoted 1 bp only from 2024-01-01). #1703 also found that their return before costs over the long span was not positive. So an unconditional night in `GLD` earned nothing from 2004 to 2023.
- **Trial 3, `precious-metals-overnight-gc` (`GC`, 17:00 to 08:00 ET):** rejected on costs. The night bars beat the US day before costs, but the range estimate of the spread took all of it.
- **Trial 4, `precious-metals-overnight-mgc` (`MGC`, the same window, 1 bp quoted spread):** rejected only by the DSR (0.000 over 4 trials) and StepM. Its net Sharpe ratio was +1.09 against bills, but on 2.4 years of bars, all in a gold bull market. The test has little power, and nothing says that the night return holds outside 2024 to 2026.

So two things failed. The long sample says that the unconditional night return in gold is not positive before costs. The short sample says that it is, in a bull market. And each night costs a round trip. This trial addresses both: it holds the night only when a reason for a night rebound is present, and it tests that on the long sample (2004 to 2026), with about a third of the round trips.

## The claim

Gold's night return is concentrated after US daytime selling. Held from the 16:00 close to the 10:30 close only after a large drop in `GLD` from 10:30 to 15:30 New York time, and in three-month bills otherwise, `GLD` earns more than bills after costs and UK tax, from 2004 to 2026.

## The mechanism

- **The two sessions trade different flows.** Blose, Gondhalekar and Kort (2018) find that gold's return comes overnight, while US hours earn zero or less. The proposed cause is that physical demand (Asia, the London auctions) arrives outside US hours, while US hours carry paper flows: COMEX hedging, US macro releases, and fund rebalancing. A large US-day drop in `GLD` is a paper flow that the next night's physical buyers need not share. So the drop should partly reverse overnight.
- **Liquidity provision.** Lou, Polk and Skouras (2019) show that intraday returns reverse overnight, and that short-term reversal earns its return overnight. Who loses: the US-hours sellers who need to exit at once pay the holder who carries the night's gap risk.
- **Fewer round trips.** The filter holds about one night in three, so the costs fall to about a third of trials 1 and 2. This matters most before 2024, where `GLD` pays the range estimate of the spread.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy was found, so this thesis gives no sample end and no publication day, only the year of the issue. Literature issue #1165 asks for a full review. This is the spec's `source`.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.
- `equity-etf-overnight-daytime-selloff` (this registry): the same filter on `IWM` and `EEM`. Its parameters are used here without a change, so they are not fitted to gold. That unit was rejected (Sharpe −0.08 from 2000 to 2026). Equities and gold have different night flows, so its result does not decide this one, but it is a reason for low expectations.
- `precious-metals-overnight` and its revisions `-gld`, `-gc` and `-mgc` (this registry): trials 1 to 4 of the family.

No web search was done for this trial. The family's sources already give the mechanism.

## The exact rule

- Family: `precious-metals-overnight` (trial 5).
- Ticker: `GLD`, with Alpha Vantage's hourly bars from 2004 (the ticker's `hourly` source).
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters, the same as `equity-etf-overnight-daytime-selloff`: `close_hour: 15.5`, `day_bars: 5`, `vol_window: 140` (20 sessions of 7 bars), `threshold: -1`.
- Condition (`when`): `clock(America/New_York) >= $close_hour and ratio(return(price, day_bars), volatility(price, vol_window)) < $threshold`. The rule acts on the 15:30 bar. It reads the bars closed at 15:30, so `return(price, 5)` is the return from the 10:30 close to the 15:30 close. The condition is true when that return is less than minus one standard deviation of the last 140 hourly returns.
- When the condition is true, the rule buys `GLD` at the 16:00 close. It holds over the night and the 09:30 bar, and it sells at the 10:30 close, as in trial 2.
- Sizing: `weights: equal`, `side: long` (all of the capital in `GLD`). Out of the window, the capital earns bills.

## The result expected, and what refutes it

Expected: the condition is true on about a third of days. Before costs, the held nights earn more a night than trial 2's unconditional nights. After costs, the result is near bills. The range estimate of the spread before 2024 is about 10 bps a side on hourly bars (#1175), so a night must earn more than about 15 bps to pay for itself. That is more than the family has seen. So the most likely verdict is `rejected`, with costs over a third of the Sharpe ratio before costs.

Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if the DSR over the family's 5 trials is less than 0.95. Refuted as a mechanism if the held nights do not earn more before costs, a night, than all nights in trial 2 over the same sample. Refuted as a revision if its net Sharpe ratio is not more than trial 2's (−7.47 on the long sample).
