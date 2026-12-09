# Buy the side of Kalshi's GDP markets that the last change in banks' lending standards favours

Draw `draw-1209064830`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`polymarket_prices.py`). So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the Federal Reserve's Senior Loan Officer Opinion Survey (FRED's `DRTSCILM`), a registered series that no prediction-market strategy reads yet. The survey comes out once a quarter, as the GDP markets do. This thesis is committed before any code is written and before any backtest is run.

## The claim

When the newest loan officer survey shows a rise of 10 points or more in the net percentage of banks that tightened their standards for business loans, the quarter's real GDP growth is more likely to fall short of Kalshi's thresholds than the GDP markets price. When the survey shows a fall of 10 points or more, growth is more likely to beat them. So buying no after a rise and yes after a fall, in each Kalshi GDP market that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Lending standards lead output.** Lown and Morgan (2006) find that shocks to the survey's lending standards go with changes in banks' business loans and in real output, and that standards explain loans and output far better than loan rates do. When banks tighten, firms that depend on bank credit spend and hire less, and growth slows.
- **The survey is slow, and the market is thin.** The survey is published some weeks after the quarter that it covers, as one number. Kalshi's GDP markets trade little until near the advance estimate (`kalshi-gdp-nowcast` found no later taker trade for 3,020 of 3,138 orders). The thesis is that these prices do not take in all of a change in the survey.
- **Who loses:** Kalshi GDP traders who price a quarter from the recent prints and the nowcasts, and not from the credit that firms can get.

What is new here, against `kalshi-gdp-credit-spread`: that unit read a daily bond-market price, which other traders also see each day. This unit reads a quarterly survey of banks. It is a different measure of credit, with its own timing.

## The sources

- **Main source:** Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. As `hyg-lending-standards` records, only its abstract on IDEAS/RePEc was read (<https://ideas.repec.org/a/mcb/jmoncb/v38y2006i6p1575-1597.html>). The full text is behind a paywall. The abstract says: "shocks to lending standards are significantly correlated with innovations in commercial loans at banks and in real output". **Sample end:** not stated in the abstract, so none is given. **Published:** 2006, the September issue. No day is stated, so the `source` field gives the year. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Literature issue #1628 covers this paper already, so no new issue is needed.
- The other trials of this signal are `hyg-lending-standards`, `vwehx-lending-standards` and `crypto-lending-standards`. They trade funds, not GDP markets, so this unit isn't in their family.

## The exact rule

Each day at the replay's decision time, read `DRTSCILM` as known then (`params["signals"]`). Keep the latest value of each survey date.

- **The change:** the newest survey's value less the value of the survey before it, in net percentage points.
- **The side:** after a rise of `move` = 10 points or more, the side is no. After a fall of 10 points or more, the side is yes. Otherwise, or with fewer than two surveys known, there are no orders.
- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 10`, `low: 0.15`, `high: 0.85`, `stake: 0.03`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, from fewer orders than the daily signals give, as the survey changes only four times a year.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. As for the other Kalshi GDP units, few fills would also leave the test without power: an exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.
