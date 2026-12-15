# Fade a quiet-hour price jump in Polymarket's monthly Bitcoin hit-price markets

Draw `draw-1215062405`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side that the contract replay cannot fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). The next suggestion is `POLYMARKET-BTC-MONTHLY`, Polymarket's monthly Bitcoin hit-price series. All seven earlier units on `POLYMARKET-BTC-MONTHLY` are monthly or weekly; none is hourly. This unit trades `POLYMARKET-BTC-MONTHLY` at the hourly horizon, conditioned on Coinbase's hourly Bitcoin spot closes (`coinbase-exchange`, `BTC-USD`). This thesis is committed before any code is written and before any backtest is run. Only the specs and summaries of related units and the project's literature reviews were read first, never a trade price or payout of this test.

## The claim

When a Polymarket monthly Bitcoin hit-price contract moves by 10 cents or more within an hour while Bitcoin's spot price on Coinbase barely moved over the same span, the jump is an overreaction to order flow rather than news. Buying the side that fell, at a price from 15c to 85c, as a taker within the next hour and holding it to resolution earns more than its cost and Polymarket's fee, and beats three-month bills.

## The mechanism

Each `POLYMARKET-BTC-MONTHLY` market asks whether Bitcoin will touch a given price strike during a calendar month ("What price will Bitcoin hit in March?"). It is a one-touch binary barrier option on Bitcoin's spot price. Over a single hour — or a few hours out of a roughly 720-hour month — time decay is small, so a strike's fair touch probability moves sharply only when Bitcoin's spot price moves materially or when Bitcoin's implied volatility reprices.

- **Who loses:** Individual strike books on Polymarket are far thinner than Coinbase's spot `BTC-USD` market. An impatient taker who crosses a thin strike book — chasing a narrative or dumping a position for immediacy — pushes the contract price away from its barrier value. Fading a jump of 10 cents or more only when Coinbase's `BTC-USD` stayed within half a volatility-scaled standard deviation over the exact span of the jump filters out moves driven by Bitcoin spot repricing and targets pure liquidity impact.
- **Why it may fail:**
  - A sharp move during a flat Bitcoin hour can still carry real information: a surge in implied volatility before a macro release (such as FOMC or CPI) raises touch probabilities on both upside and downside strikes even when spot is unchanged.
  - Because the rule enters as a taker within the next hour (`contract_fills.fill`), a fill requires a later taker trade on the **same** side (the side that just fell) within that hour, after Polymarket's on-chain revert haircut and taker fees (from March 2026). After a sharp jump, flow may remain one-sided on the other side, leaving many orders unfilled or filling only when the jump continues.
  - Bixhili (2026) finds that unconditional contrarian rules on Kalshi lose money, and `kalshi-hourly-jump-fade` earned only the bill rate on Kalshi's macro markets, while `polymarket-btc-daily-quiet-flow-fade` tested a quiet-Bitcoin flow fade on daily Bitcoin markets. Whether conditioning an hourly price jump on quiet spot Bitcoin overcomes fees and adverse selection on monthly barrier contracts is an open empirical question.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004, pp. 107–126 (`docs/literature/prediction-markets-survey.md`). The survey states no sample end and gives the publication year `2004` (read by the harness as `2004-12-31`), so the entire Polymarket sample is out of sample after the source. It notes that thin prediction markets suffer from liquidity frictions and lag relative to deeper financial markets.
- Constantin Bürgi, Wanying Deng and Karl Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19 (`docs/literature/kalshi-makers-takers.md`). On Kalshi from 2021 to April 2025, takers lose substantially more than makers after fees.
- Cyril Dujava (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, 17 April 2026 (`docs/literature/polymarket-mean-reversion.md`, sample to 1 January 2026). Documents short-horizon mean reversion on Polymarket binary contracts, while showing that execution costs decide whether the edge survives.
- Joshua Mitts and Moran Ofir (2026), "From Iran to Taylor Swift: informed trading in prediction markets", working paper (`docs/literature/informed-trading-prediction-markets.md`). Warns that fading informed flow in thin Polymarket markets creates severe adverse selection, motivating the Coinbase spot quiet filter here.
- Cristina Bixhili (2026), "Contract-Level Informational Efficiency in Prediction Markets", SSRN 7673098 (`docs/literature/kalshi-contract-efficiency.md`). Counter-evidence: naive contrarian rules on 244 Kalshi markets lose money gross and net of fees.

## Dependency graph

`POLYMARKET-BTC-MONTHLY` has no report in `docs/tickers/` and no edges in `registry/graphs/all.json`, because its stored series records contract membership rather than a price series. This thesis uses no dependency-graph edges.

## The exact rule

- **Series:** `POLYMARKET-BTC-MONTHLY` (`polymarket`, `series:bitcoin-hit-price-monthly`).
- **Signal:** Coinbase hourly `BTC-USD` closes (`coinbase-exchange`, `BTC-USD`), read strictly point in time via `event_contracts.SignalFeed` (each hourly bar is known 1 hour after its start).
- **Horizon:** Hourly, on the hour (UTC), for each open market closing within `days_to_close = 30` days. The replay buys each market at most once.
- **Jump signal:** Using the same hourly jump definition as `kalshi-hourly-jump-fade`, a market must have a last trade within the last `fresh = 1` hour and a prior trade strictly before `at - fresh` and within the last `base = 24` hours. Let `p_now` be the last trade's yes price and `p_base` be the latest trade's yes price strictly before `at - fresh` (at time `t_base`). Rounding prices to whole cents, if `p_now - p_base <= -move` with `move = 0.10`, the side that fell is `yes`; if `p_now - p_base >= +move`, the side that fell is `no`.
- **Bitcoin quiet filter:** From the last `days = 7` days (`168` consecutive hourly log returns) of Coinbase `BTC-USD` hourly closes ending at `at`, compute the mean squared hourly log return `variance` (requiring no missing hours and `variance > 0`), matching `polymarket-btc-daily-quiet-flow-fade`. Let `span` be the whole-hour count from `floor_hour(t_base)` to `at` (`1 <= span <= base`), which covers the entire interval from the base trade to the decision. Require `|ln(BTC_at / BTC_{at - span})| <= quiet * sqrt(variance * span)` with `quiet = 0.5`.
- **Price band:** The chosen side's last traded price (rounded to the cent) must lie in `[low, high] = [0.15, 0.85]`.
- **Execution and sizing:** Buy the chosen side with `stake = 0.02` (2% of the bankroll) as a taker within the next hour, paying Polymarket's fee (from the fee start date) and on-chain revert haircut, and hold to resolution.
- **Benchmark:** `cash` (three-month US Treasury bills). Idle cash earns the bill rate.

All parameters (`days_to_close: 30`, `fresh: 1`, `base: 24`, `move: 0.10`, `days: 7`, `quiet: 0.5`, `low: 0.15`, `high: 0.85`, `stake: 0.02`) are fixed a priori from the prior jump-fade and quiet-Bitcoin conventions and are not tuned.

## Expected result and what refutes it

- **Expected:** Fading quiet-hour 10c jumps on monthly Bitcoin hit-price contracts should win more often than the filled price implies, yielding a positive mean return per dollar staked after fees and a positive Sharpe ratio over three-month bills. Because `days = 7`, `quiet = 0.5`, and `move = 0.10` are strict filters and taker fills require a matching taker trade within one hour, fill count and mean gross exposure may be modest.
- **Refuted if:** Mean excess return over bills after Polymarket's fees and revert haircut is at or below zero, or the return per dollar staked is at or below zero, or the deflated Sharpe ratio fails the harness's threshold, or too few positions fill to judge (or mean gross exposure stays below the harness's minimum).
