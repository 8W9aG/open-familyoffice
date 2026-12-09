# Gold held overnight only after a US daytime selloff

Draw `draw-1209184623`: a revise draw for an hourly strategy in the commodities market. It revises `precious-metals-overnight` as trial 5 of its family. This thesis is committed before any test.

## In brief

- **Claim:** Gold's night return comes after US daytime selling, so GLD held overnight only after a US-day drop beats bills.
- **Rule:** Hold GLD from the 16:00 close to the 10:30 close after a 10:30–15:30 drop of more than one hourly volatility, else bills.
- **Result:** Sharpe -0.39 and -1.0% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 54%; rejected.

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

## The result

The test: `scripts/backtest.py precious-metals-overnight-gld-selloff`, on Alpha Vantage's hourly `GLD` bars from 2004-12-17 to 2026-12-08 (38,663 hourly periods, 22 years). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR's US stock costs. The spread is the range estimate before 2024 and the quoted 1 bp from 2024-01-01. UK tax applies.

**Verdict label: rejected.** The look-ahead oracle, position (mean gross exposure 2.6%), UK tax and regulated venues passed. These failed: **deflated Sharpe ratio** (DSR 0.000 against 0.95, over 5 trials), **StepM** (it does not reject zero alpha at a family-wise error of 10%), and **excess after costs and tax** (−0.000015 a period over bills). Warnings: **trading speed** (costs take 122% of the Sharpe ratio before costs, over Carver's third), the **competitor** check (it loses to `GLD` bought and held), and 51 suspect moves in the bars.

| Metric | Strategy, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total | −19.9% | +49.4% |
| A year | −1.0% | +1.8% |
| Volatility | 6.7% | 0.2% |
| Sharpe ratio | −0.39 | — |
| Max drawdown | −53.6% | 0.0% |

The filter held `GLD` on 1,014 nights out of about 5,500, one night in five or six, not one in three as the thesis expected. The 140-bar volatility includes the 09:30 bar, which carries the night's gap, so the hourly standard deviation is larger than a US-day hour's, and the condition is true less often. Costs took 75% of capital over those 1,014 round trips, against 124% for trial 2's 5,500.

**The `after the source` check.** Before the split (2018-12-31), the net Sharpe ratio was −0.51. After it, +0.56, with a mean excess over bills of +0.0000055 a period. The table below shows that most of the gain after the split comes from 2024 to 2026.

**The signal before costs.** Each night's return is from the 16:00 close (the close of the 15:30 bar) to the 10:30 close (the close of the 09:30 bar), from the same bars, with no costs. "Held" is the nights that the filter chose. "All" is every night, as trial 2 held them.

| Span | Held nights | Mean a night, held | `t`, held | Mean a night, all nights | `t`, all nights |
| --- | --- | --- | --- | --- | --- |
| 2004–2018 | 651 | +2.20 bps | +0.58 | +2.51 bps (3,517 nights) | +1.64 |
| 2019–2023 | 245 | +3.79 bps | +0.70 | +3.80 bps (1,257 nights) | +1.69 |
| 2024–2026 | 118 | +20.68 bps | +1.78 | +7.50 bps (736 nights) | +1.67 |
| All | 1,014 | +4.73 bps | +1.53 | +3.47 bps (5,510 nights) | +2.76 |

**Did the thesis hold? No.** Before 2024, the nights after a US-day selloff earned no more than every other night (+2.20 against +2.51 bps, and +3.79 against +3.80 bps). So the mechanism is refuted on 19 of the 22 years. Only 2024 to 2026 shows the effect (+20.7 against +7.5 bps), on 118 nights, in the same gold bull market as trial 4. Its net Sharpe ratio (−0.39) is more than trial 2's (−7.47), so as a revision it improves on trial 2, but only because it trades less, not because the filter chooses better nights. Net of costs, it lost to bills.

One more finding: over the whole sample, every night in `GLD` earned +3.47 bps before costs (`t` +2.76, hit rate 53%). So the unconditional night return in `GLD` is positive before costs from 2004. It is too small to pay for the range estimate of the spread, about 7 bps a round trip on average here. The comment that closed #1703 says that the long-span rejections come from returns before costs that are not positive. This table reads the price alone, with no bills and no costs, so the two measures are not the same. For `GLD`'s nights, the price return before costs is positive.

## The family, rerun over 5 trials

`scripts/backtest.py precious-metals-overnight-gld-selloff --family` reran each member so that each counts 5 trials. No verdict changed. The records of trials 1 to 4 changed only by the newest bars.

| Member | Sample | Net Sharpe ratio | Costs (share of capital) | DSR over 5 trials | Verdict |
| --- | --- | --- | --- | --- | --- |
| `precious-metals-overnight` (`GLD`, `SLV`) | 2004–2026 | −11.67 | 129.7% | 0.000 | rejected |
| `precious-metals-overnight-gld` (`GLD`) | 2004–2026 | −7.48 | 124.0% | 0.000 | rejected |
| `precious-metals-overnight-gc` (`GC`) | 2024–2026 | −0.19 | 76.7% | 0.000 | rejected |
| `precious-metals-overnight-mgc` (`MGC`) | 2024–2026 | +1.27 | 10.1% | 0.000 | rejected |
| `precious-metals-overnight-gld-selloff` (`GLD`) | 2004–2026 | −0.39 | 75.4% | 0.000 | rejected |

## What it did without

- **A measured spread before 2024.** `GLD`'s quoted 1 bp holds from 2024-01-01. Before that, the harness charges the range estimate of the spread, which on hourly bars is mostly volatility (#1175). With the quoted spread over the whole sample, costs would be smaller. But the held nights earn no more than other nights before 2024, so the filter would still add nothing. `polygon-us-etf-quotes` is recorded under `wanted`.
- **A threshold for gold.** The filter's parameters come from `equity-etf-overnight-daytime-selloff` and were not tuned. A threshold tuned on these bars would be a new trial and would carry the hindsight of this table.
- **A pure night.** `GLD` trades only from 09:30 to 16:00, so the hold includes the 09:30 to 10:30 bar and the 08:30 US releases, as in trials 1 and 2.
- **The full paper.** #1165 asks for a full review of Blose, Gondhalekar and Kort (2018).

## Literature issues opened

None. #1165 already covers Blose, Gondhalekar and Kort (2018), and Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.
