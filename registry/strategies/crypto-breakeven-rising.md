# BTC and ETH in quarters after expected inflation rises

Draw `draw-1223153600`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis was written before any test.

## In brief

- **Claim:** Crypto earns more in a quarter after the bond market raises its forecast of inflation, so holding it only then beats holding it always.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD in equal shares while the 10-year breakeven rate has risen over 63 values, else bills.
- **Result:** Sharpe +0.77 against +1.14 for BTC-USD and ETH-USD reset each quarter, from 2015 to 2026, with a drawdown of 93% against 88%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-breakeven-rising`, on Coinbase Exchange's daily bars and FRED's `T10YIE` as known at each bar, from 2015-10-02 to 2026-12-22 (4,100 periods, 45 calendar quarters). `ETH-USD` lists in 2016, so `BTC-USD` trades alone before then. Idle cash earns the three-month bill rate (`DTB3`), and fills pay the venue's costs. The returns are before UK tax.

| Metric | Strategy, net | Both coins, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +33.8% | +72.7% | +59.7% |
| Volatility | 61.2% | 74.3% | |
| Sharpe ratio | +0.78 | +1.14 | +1.04 |
| Sortino ratio | +1.15 | +1.69 | |
| Max drawdown | −93.3% | −88.0% | −88.7% |

**Verdict label: candidate, but the thesis did not hold.** The deflated Sharpe ratio passes (0.996 against 0.95, over 1 trial), and that gives the label. It measures the coins' own return over bills, not an edge from the gate. StepM does not reject a zero alpha. After costs and tax, the monthly Sharpe ratio is 0.093 below the benchmark's, and the mean excess is −0.000968 a period. The drawdown is over the cap of 50%. The thesis named a Sharpe ratio at or below 1/N's as a refutation, and +0.78 is below both versions of 1/N.

**The gate chose no better than chance.** The rule was in the coins for 60% of the periods. The harness compares it with random spells of the same total length, and the rule sits at the 41st percentile (p-value 0.59). Its return in the market, 0.218% a day over bills, is the same as the benchmark's on those days, so the days it left out were as good as the days it kept.

**The split by quarter.** These are the benchmark's returns, compounded by calendar quarter from the record's daily returns:

| Quarters | Count | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| After expected inflation rose (held) | 27 | +36.7% | +3.7% | 14 |
| After it fell (bills) | 18 | +20.0% | +18.6% | 11 |

The mean is higher in the held quarters, as the thesis expected, so the second refutation did not occur. But that rests on three quarters of 2017 (+264%, +286% and +181%). Without them, the mean of the held quarters is about +11%, below the quarters in bills. The median is lower in the held quarters, and the share of rising quarters is too: 14 of 27 against 11 of 18.

**It kept the bear markets.** The thesis expected the rule to miss part of the falls of 2018 and 2022. It did not:

- **2018.** The gate was open in all four quarters, and the coins fell in three of them (−49%, −23% and −44%).
- **2022.** It was open in the second quarter, when the coins fell 62%. The breakeven rate had risen with oil and food prices, and the Federal Reserve was raising rates against that inflation. It closed only for the second half of the year.
- **2025 to 2026.** It was open in the first and last quarters of 2025, and in the second and fourth of 2026. The coins fell in all four.
- **The rallies it missed.** It held bills in the second quarter of 2020 (+56%), the first of 2023 (+62%), the first of 2024 (+64%) and the third of 2026 (+57%). In each, crypto rose after a quarter of falling expected inflation.

So its largest loss runs from 2021-05-11 to 2026-12-05 and is deeper than the benchmark's. A likely reason, not tested here, is that a rise in expected inflation brings tighter money, and tighter money hurts crypto more than fear of inflation helps it. `crypto-dollar-falling` fits that reading: its gate on the dollar was closed for all of 2022. The opposite sign is not a finding: it comes from this sample, so testing it would be a new trial in this family, and only new data could support it.

Costs are not the cause. They take 8% of the Sharpe ratio before costs.

## What it had to do without

- **A clean measure of expected inflation.** The breakeven rate also holds a premium for inflation risk and one for the poor trading of inflation-linked bonds. It moves with oil too.
- **Quarters.** The rule decides 45 times. With so few, a real but small effect could not be told from none.
- **The papers.** They were not read, so no date of theirs splits the sample.

No dataset is recorded as wanted: the gate failed by keeping the wrong quarters, and a finer measure of the same forecast would still have been high in 2018 and in early 2022.

## Literature issues

Issue #3966 asks for a review of Choi and Shin (2022), and #3967 for one of Blau, Griffith and Whitby (2021).
