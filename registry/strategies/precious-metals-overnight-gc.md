# Overnight session hold in COMEX gold futures (GC)

Draw `draw-1203104938`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`). This unit is trial 3 of `family: precious-metals-overnight`. `precious-metals-overnight` and `precious-metals-overnight-gld` stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **Trial 1, `precious-metals-overnight`** (`GLD` and `SLV`): rejected. `SLV` cost too much and added volatility. Costs took 43% of the Sharpe ratio before costs.
- **Trial 2, `precious-metals-overnight-gld`** (`GLD` only): rejected. Net Sharpe ratio +0.87, costs 22% of the Sharpe ratio before costs, DSR 0.888 against 0.95. It lost to `GLD` bought and held (the competitor check).
- **A problem in both trials: the "overnight" bar is not overnight.** `GLD` trades only from 09:30 to 16:00 ET. So the held position runs from the 16:00 close to the 10:30 close. It holds the US opening hour, and the 08:30 ET US macro releases go into the opening price. The test can't separate the night from the open.

## The claim

Gold earns its return outside US trading hours. COMEX gold futures (`GC`) trade almost 24 hours a day, so a hold can be put on the real night: from the 17:00 ET close to the 08:00 ET close. This window has the Asian and London sessions, and it stops before the 08:30 ET US releases and the US day. Held only in this window, `GC` beats bills after costs and tax.

## The mechanism

Blose, Gondhalekar and Kort (2018) find that the return of gold and of gold-related assets comes overnight, not in the US day. The proposed causes are physical demand in Asia, the London price auctions, and a premium for holding risk while US markets are shut. In the US day, hedgers sell COMEX futures, and US macro news moves gold both ways. The losers are traders who hold gold only in US hours, and hedgers who pay to move risk in those hours.

A futures contract also lets the hold leave out the US open, which the `GLD` trials could not do. The futures are deeper than the ETF, so a fill should cost less.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. The publisher's page could not be read (it asks for a login), and no open copy was found. So this thesis gives no sample end and no publication day, only the year of the issue. Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`): daily round trips are sensitive to costs.
- `precious-metals-overnight` and `precious-metals-overnight-gld` (this registry): trials 1 and 2 of the family.

## The exact rule

- Family: `precious-metals-overnight` (trial 3).
- Ticker: `GC` (COMEX gold futures, Yahoo's continuous front month `GC=F`). Yahoo's hourly `GC` bars start on the hour, from 18:00 ET to 16:00 ET. There is no bar from 17:00 to 18:00.
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`. The numbers were chosen before any test, from the session times above. They were not fitted.
- Condition (`when`): `clock(America/New_York) >= $open_hour or clock(America/New_York) < $exit_hour`.
  - The rule acts at the 16:00 bar, so it buys at the 17:00 close and holds from the 18:00 reopen.
  - The last bar that it acts on is the 06:00 bar, so it holds the 07:00 bar. At the 07:00 bar the gate is off, so it sells at the 08:00 close.
  - Over a weekend, the Friday 16:00 gate holds the position to the Sunday reopen, as the `GLD` trials did.
- Sizing: `weights: equal`, `side: long`. Out of the window, the capital earns bills.

## The result expected, and what refutes it

Expected: the gross return of `GC` in the held window is larger per bar than in the US-day bars (08:00 to 16:00 ET bars). After costs and UK tax, the net return is more than bills.

Refuted as a mechanism if the gross return per bar in the held window is not more than in the US-day bars. Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if DSR over the family's 3 trials is less than 0.95. Refuted as a revision if its net Sharpe ratio is not more than trial 2's +0.87.

A risk known before the test: `GC` has no quoted spread in `registry/tickers/`, so the harness estimates its spread from the bars' ranges. That estimate is mostly the bar's volatility (#1175). With about 250 round trips a year, the estimated costs can be much more than a real spread of one tick (USD 0.10, less than 1 bp).
