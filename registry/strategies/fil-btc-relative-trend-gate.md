# Filecoin while bitcoin trends up and Filecoin beats bitcoin

Draw `draw-1215190943`: a revise draw for a daily strategy in the crypto market. It drew `fil-btc-trend-gate`, so this unit is a new trial in its family. This thesis was written before any test.

## The claim

Each day, hold FIL-USD while BTC-USD's close is above the mean of its last 50 daily closes, and the ratio of FIL-USD's close to BTC-USD's close is above the mean of its last 50 values. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, and more than `fil-btc-trend-gate`, because it holds Filecoin only in a crypto rally that Filecoin takes part in.

## What failed in the unit it revises

`fil-btc-trend-gate` held FIL-USD while bitcoin closed above its 50-day mean. Its Sharpe ratio was +0.15 against the coin's -0.10, its drawdown was 98% against 99.8%, and it was rejected. Its write-up gives the cause: Filecoin fell through many of bitcoin's rallies after 2021, so a gate on bitcoin's trend kept the book in a coin with its own long decline. Its excess over BTC-USD was negative.

The family's two other trials did not fix this. `fil-btc-own-trend-gate` added Filecoin's own trend (its close above its 50-day mean). The coin's close crossed its mean often, costs took 80% of its Sharpe ratio, and its drawdown stayed at 97%. `fil-btc-efficient-trend-gate` added Kaufman's efficiency ratio. It cut the drawdown to 67% by holding bills on 95% of days, but on its days in the coin it earned less than the coin, and a random holding of the same size did as well.

Neither gate asked the question that the root's failure raises: in this bitcoin rally, does Filecoin go up with bitcoin, or does it fall against it? This revision reads that directly, from the FIL/BTC ratio. The ratio removes the market's common move, so its trend is Filecoin's own trend against the market. A gate on it stays out of the coin when bitcoin rises and Filecoin lags.

## The mechanism

Liu, Tsyvinski and Wu (2022) find one crypto market factor that carries much of the variation of coin returns, and a momentum factor across coins: coins that did better than others in recent weeks keep doing better. Filecoin's price is the market's move times Filecoin's move against the market. The root's gate reads the first part. The FIL/BTC ratio is the second part, measured against bitcoin, which is most of the market. A rule that needs both to trend up holds the coin only when the market and the coin's relative strength agree.

Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which holders of an asset with hard-to-value fundamentals learn its value slowly from past prices, so that the price over its moving average forecasts returns, and find this for bitcoin. Filecoin has no cash flows either. If its holders also learn slowly, a coin that keeps losing ground against bitcoin keeps doing so, and the holders who buy it in a market rally lose to the rule.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source of the family's trend gates, and stays the main source here. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there, as for the units it revises.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It gives the market factor and coin momentum that the two parts of the gate read. It ranks many coins over weeks. It does not test a gate on one coin's ratio to bitcoin.

## What the dependency graph says

FIL-USD is not a member of the dependency graph (build of 2026-12-08), and neither FIL-USD nor BTC-USD has a ticker report in `docs/tickers/`. So the thesis uses no graph edges.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, and FIL-USD's close divided by BTC-USD's close is above the mean of the last 50 values of that ratio, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`, kept from the revised units, not tuned.
- Family: `fil-btc-trend-gate`. This is its fourth trial.
- Benchmark: buy and hold FIL-USD, as for the family.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above FIL-USD's (about -0.10) and above `fil-btc-trend-gate`'s +0.15, and a largest drawdown clearly smaller than the root's 98%. The rule should be in the coin on fewer days than the root's 52%.

Refuted if the rule's Sharpe ratio after costs isn't above `fil-btc-trend-gate`'s +0.15, or if its largest drawdown isn't below 90%. If it passes those but its days in the coin earn less than the coin on the same days, the gate's choice of days didn't hold, as for `fil-btc-efficient-trend-gate`.
