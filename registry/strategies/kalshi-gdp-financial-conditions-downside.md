# Buy no in Kalshi's GDP markets after a month's tightening of US financial conditions

Draw `draw-1214020600`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`polymarket_prices.py`). The Polymarket Bitcoin series have no strike in a contract, so a barrier model can't price them (`event_contracts.Contract`). So this unit trades `KALSHI-GDP`, one of the draw's suggested tickers, whose thresholds are in the market ids. Its signal is the Chicago Fed's National Financial Conditions Index (FRED `NFCI`), a registered weekly series that no prediction-market strategy reads yet. The index comes out once a week, which suits the weekly horizon. This thesis is committed before any code is written and before any backtest is run.

## The claim

When the NFCI has risen by 0.10 or more over the last 4 weeks, as known then, the quarter's real GDP growth is more likely to fall short of Kalshi's thresholds than the GDP markets price. So buying no in each Kalshi GDP market that closes within 90 days, at a no price of 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

The rule is one-sided. A loosening buys nothing.

## The mechanism

- **Financial conditions move the low end of growth.** Adrian, Boyarchenko and Giannone (2019) find that the NFCI predicts the lower quantiles of future US GDP growth strongly, and the median and upper quantiles only a little. A tightening adds to the chance of weak growth. A loosening does not add much to the chance of strong growth. So the rule buys only no, after a tightening.
- **The index is wide, and the market is thin.** The NFCI is a weighted mean of about a hundred measures of risk, credit and leverage. It comes out each Wednesday for the week that ended the Friday before. Kalshi's GDP markets trade little until near the advance estimate (`kalshi-gdp-nowcast` found no later taker trade for 3,020 of 3,138 orders). Wolfers and Zitzewitz (2004, `docs/literature/prediction-markets-survey.md`) list some lag on thin markets among a prediction market's faults. The thesis is that these prices do not take in all of a tightening.
- **Who loses:** Kalshi GDP traders who buy yes from the recent prints and the nowcasts while credit, funding and equity risk are getting worse.

What is new here, against the other units in the GDP markets: `kalshi-gdp-credit-spread` read one daily bond spread and bought both sides. `kalshi-gdp-lending-standards` read a quarterly survey of banks and bought both sides. This unit reads a weekly index of the whole financial system, and it trades only the downside that its source finds. A tightening of the NFCI usually comes with wider credit spreads, so this unit's orders will partly overlap `kalshi-gdp-credit-spread`'s no orders. It is a new family, not a revision, because its signal and its one-sided rule are new.

## The sources

- **Main source:** Adrian, T., Boyarchenko, N. and Giannone, D. (2019). Vulnerable growth. *American Economic Review* 109(4), 1263–1289. This is an unattended run that reads no outside pages, so the citation and the finding above are from memory, and must be checked. **Sample end:** not read, so none is given. **Published:** not read, so none is given, and the spec sets no `source`. Kalshi's GDP markets start in 2021, and the paper came out before that, so all of the backtest is very likely after the source in any case.
- Wolfers, J. and Zitzewitz, E. (2004). Prediction markets. Reviewed in `docs/literature/prediction-markets-survey.md`, for the lag on thin markets.
- A literature issue is opened for Adrian, Boyarchenko and Giannone (2019): `docs/literature/` doesn't review it, and no open issue covers it.

**Hindsight.** I know that the advance estimates of GDP were negative for the first two quarters of 2022, when financial conditions tightened, and strong for the second and third quarters of 2025, after the tightening of April 2025. I chose the one-sided rule from the source's finding on quantiles, not from these quarters. The parameters copy the 4-week window of `commodity-etfs-financial-conditions` and the 90-day window, 15c to 85c band and 3% stake of `kalshi-gdp-credit-spread`. The only new choice is the move of 0.10, a tenth of the index's standard deviation (the index is scaled to a standard deviation of 1 since 1971).

## What the dependency graph says

No ticker research report covers `KALSHI-GDP` (`docs/tickers/` has none), and the graph's suggested edges from the build as of 2020-01-01 name no prediction-market series, which start in 2021. So the thesis uses no edge of the graph, and none disagrees with it.

## The exact rule

Each day at the replay's decision time (00:00 UTC), read `NFCI` as known then (`params["signals"]`, the newest vintage of each week).

- **The change:** the newest weekly value less the newest value at least `lookback` = 28 days before it (`kalshi_fed_bill_lead.change`).
- **The side:** after a rise of `move` = 0.10 or more, the side is no. Otherwise, or with too short a history, there are no orders.
- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The order:** when the no side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on no. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `lookback: 28`, `move: 0.10`, `low: 0.15`, `high: 0.85`, `stake: 0.03`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, from a few tightenings: the NFCI rose fast only in a few months of 2021 to 2026.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. As for the other Kalshi GDP units, few fills would also leave the test without power. An exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.
