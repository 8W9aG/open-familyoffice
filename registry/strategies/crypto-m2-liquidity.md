# Crypto allocation on US M2 money supply growth

Draw `draw-1201230451`: an explore draw for a quarterly strategy in the crypto market. This thesis is committed before any test.

## In brief

- **Claim:** Crypto falls when US money supply contracts, so a filter on M2 growth avoids those losses at low turnover.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD in equal shares while 12-month US M2 growth is above zero, else bills.
- **Result:** Sharpe +1.07 against the benchmark's +1.13 from 2015 to 2026, with a drawdown of 88% against 88%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when trailing 12-month US M2 money stock growth (`fred` `M2SL`) is above zero. Hold three-month Treasury bills otherwise. This macro-liquidity filter avoids monetary-contraction drawdowns while keeping turnover low, earning a higher net Sharpe ratio and shallower maximum drawdown than 1/N buy-and-hold of the two coins.

## The mechanism

Cryptocurrencies pay no cash flows and follow programmatic supply schedules, so their valuations behave as high-beta liquidity assets sensitive to monetary expansion and tightening. Kokabian (2025) reports a long-run cointegrating relationship between US M2 (`M2SL`) and Bitcoin from 2015 to 2025, with an estimated elasticity of 2.65.

When broad money expands, excess liquidity and risk appetite flow into scarce speculative assets. When central-bank tightening causes broad money to contract, leveraged crypto positions unwind sharply. Investors who stay fully invested or leveraged through monetary contractions suffer deep drawdowns, while a quarterly filter based on real-time M2 vintages steps into Treasury bills during contractions and avoids the trading costs that erode daily crypto trend rules (`crypto-trend-ma`).

## The sources

- Kokabian, P. (2025). The M2-Bitcoin elasticity: A cointegration analysis (2015–2025). *Journal of Economics and Social Dynamics* (<https://doi.org/10.63721/25JESD0104>, preprint <https://doi.org/10.20944/preprints202506.1963>). Only its citation, abstract and summary findings were read here. A literature issue will be opened for a full review.
- The 12-month M2 growth window (`return(series(fred.M2SL), 12) > 0`) and quarterly rebalance are un-tuned choices fixed before testing. FRED real-time vintages (ALFRED) supply each month's M2 level strictly as known on the day after publication, with no revision look-ahead.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Datasets: `fred` / `M2SL` (US M2 money stock, monthly real-time vintages).
- Horizon: `quarterly`. The rule acts at the start of each quarter.
- Parameters: `lookback_months: 12`, `zero: 0`.
- Signal (`score`): `price` (equal selection of all available coins whenever `when` holds).
- Condition (`when`): `return(series(fred.M2SL), lookback_months) > $zero`.
- Sizing: `weights: equal`, `side: long` (equal shares of `BTC-USD` and `ETH-USD` when trailing 12-month M2 growth is positive; 100% three-month Treasury bills otherwise).
- Benchmark: the default, 1/N buy-and-hold of `BTC-USD` and `ETH-USD`.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio and shallower maximum drawdown than 1/N buy-and-hold, very low trading costs (well under Carver's one-third limit), and mean gross exposure around 80% to 90% because US M2 grows in most years.

Refuted if the strategy's mean excess return over 1/N buy-and-hold after costs and tax is at or below zero, if its net Sharpe ratio trails 1/N, if its deflated Sharpe ratio fails the harness's 0.95 level, or if 12-month M2 growth lags crypto cycles too slowly (exiting only after a crash has happened and staying out during the subsequent recovery).

## The result

The test: `scripts/backtest.py crypto-m2-liquidity`, on Yahoo Finance daily bars for `BTC-USD` and `ETH-USD` and real-time ALFRED vintages of FRED `M2SL` from 2014-09-18 to 2026-12-01 (4,458 periods, 50 calendar quarters). `ETH-USD` enters in November 2017, so `BTC-USD` trades alone before then. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR costs. The returns are before UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over 1/N buy-and-hold after costs and tax is −0.005563 a period.

| Metric | Strategy, net | 1/N buy and hold |
| --- | --- | --- |
| Total | +7,091.6% | +12,961.3% |
| A year | +42.0% | +49.1% |
| Volatility | 69.1% | 65.8% |
| Sharpe ratio | +0.86 | +0.94 |
| Max drawdown | −87.9% | −83.4% |

Mean gross exposure was 89.4% (inside the 80% to 90% range expected), and turnover was 0.2% a rebalance. Costs summed to 250.1% of capital over 12 years and took 26% of the Sharpe ratio before costs, passing Carver's one-third limit.

**The signal before costs (by quarter).** Separating the 50 calendar quarters into active crypto quarters (44) and Treasury-bill quarters (6) shows exactly why the filter failed:

- After the partial start quarter (`2014-Q3`, before the first quarterly rebalance), real-time 12-month M2 growth turned negative only once: for five consecutive quarters from `2023-Q2` through `2024-Q2`.
- The strategy stayed fully invested through the entire 2018 and 2022 crypto bear markets because 12-month M2 growth remained positive throughout both crashes.
- During the five M2-contraction quarters (`2023-Q2` to `2024-Q2`), 1/N crypto returned +7.0%, −11.5%, +56.7%, +68.8% and −12.1%. Across all six bill quarters, 1/N crypto averaged +15.58% a quarter (50.0% positive), against +21.91% a quarter (52.3% positive) across the 44 active quarters.

**The thesis did not hold.** Every refutation condition triggered: net Sharpe trailed 1/N buy-and-hold (+0.86 vs +0.94), maximum drawdown was deeper (−87.9% vs −83.4%), and mean excess return over 1/N was negative. Trailing 12-month M2 growth is too slow a lagging indicator for crypto cycles: it stayed long through the entire 2022 crash and exited into bills during the 2023–2024 recovery, missing two quarters of +56.7% and +68.8% gains.

## What it did without

- **Global liquidity.** The rule read US `M2SL` alone, not global M2 across the euro area, China and Japan.
- **Rate of change of growth (impulse).** A 12-month level growth filter (`> 0`) stayed positive throughout 2022 even as M2 growth decelerated sharply from its 2020–2021 peak. Testing a shorter window or M2 deceleration would be a new trial in this family.
- **A survivor-free, regulated sample.** `BTC-USD` and `ETH-USD` are the two largest survivors and trade on Yahoo's composite of unregulated exchanges.
- **The full paper.** We read only the citation and summary findings of Kokabian (2025) before testing. #1095 asks for a full review.

## Literature issues opened

- #1095: Kokabian (2025), *Journal of Economics and Social Dynamics*.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-10-02, not 2014-10-02. The Sharpe ratio went from +0.82 to +1.05. The verdict doesn't change: candidate.
