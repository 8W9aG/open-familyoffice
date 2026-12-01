# Crypto allocation on US M2 money supply growth

Draw `draw-1201230451`: an explore draw for a quarterly strategy in the crypto market. This thesis is committed before any test.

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
