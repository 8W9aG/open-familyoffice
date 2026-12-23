# BTC and ETH in quarters after expected inflation rises

Draw `draw-1223153600`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis was written before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares while the 10-year breakeven inflation rate has risen over the last 63 daily values, and three-month Treasury bills otherwise. The claim is that crypto earns more in the quarter after expected inflation rises than in the quarter after it falls, by enough to beat 1/N of the two coins after costs and tax.

No unit in the registry gates crypto on expected inflation. The nearest units gate the two coins on the 10-year real yield (`crypto-real-yield-falling` and its family), the broad dollar (`crypto-dollar-falling`) and US M2 (`crypto-m2-liquidity`).

## The mechanism

- **The hedge account.** Bitcoin's supply is fixed by its code. Buyers who fear that a currency will lose value buy it in place of cash and bonds. When the bond market raises its forecast of inflation, more of them buy.
- **The reflation account.** The breakeven rate also rises when the market expects growth and easy money, and it falls hard in a rush for cash, as in 2008 and March 2020. Crypto is held by risk-seeking buyers, so it should rise and fall with the same mood.
- **Why it could last a quarter.** Both accounts explain a move in the same weeks. For the rule to earn money, the buyers must be slow: they must add to their crypto over the months after the bond market moves. The ones who lose are the holders who keep crypto through a fall in expected inflation.

The two accounts give the same sign, so this test can't tell them apart.

## The sources

This run was unattended and read no web page. The two papers below come from memory and were not read, so the spec sets no `source`, and the backtest has no split at a source's date.

- **Choi and Shin (2022)**, "Bitcoin: An inflation hedge but not a safe haven", *Finance Research Letters*. As I recall, bitcoin rises after a shock to expected inflation. That supports the sign.
- **Blau, Griffith and Whitby (2021)**, "Inflation and Bitcoin: A descriptive time-series analysis", *Economics Letters*. As I recall, bitcoin's changes lead changes in the forward inflation rate. That is evidence against this rule: if bitcoin moves first, then the breakeven rate says nothing new about it.
- `commodities-breakeven-trend` gave this rule its signal and its window. It held five commodity ETFs while the breakeven rate had risen over 63 values, and it was rejected. That result was known before this thesis, and it lowers what to expect here.

## What the dependency graph says

The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) suggests no edge that touches a coin or `T10YIE`. The latest build has `BTC-USD`, `ETH-USD` and `T10YIE` among its members, but I did not read its edges between them. No report in `docs/tickers/` covers `BTC-USD`, `ETH-USD` or `T10YIE`. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- **Dataset:** `fred` / `T10YIE`, read at each bar as its last value visible then.
- **Horizon:** quarterly.
- **Signal:** hold while `difference(series(fred.T10YIE), lag(series(fred.T10YIE), window)) > $zero`, with `window: 63` (about one quarter of business days) and `zero: 0`.
- **Sizing:** equal shares, long only. Bills when the gate is closed.
- **Benchmark:** the default, 1/N of the two coins.
- One window and one threshold are tried. No other is.

## The result expected, and what refutes it

- **Expected:** the gate is open in about half of the quarters. The two coins' mean quarterly return is higher in open quarters than in closed ones. The net Sharpe ratio is above 1/N's, and the drawdown is smaller. The breakeven rate fell in the second half of 2018 and in 2022, so the rule should miss part of both falls.
- **Refuted:** a net Sharpe ratio at or below 1/N's, or a mean return in open quarters no higher than in closed quarters.
- **A limit known now:** there are about 45 quarters, and a few of them hold most of crypto's return. Even a good result would be weak evidence.
