# BTC and ETH while banks ease their lending standards

Draw `draw-1208172038`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** Crypto earns more in a quarter after banks ease their business-loan standards, so holding it only then beats holding it always.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD while the Fed survey's net tightening fell, else bills.
- **Result:** Sharpe +0.76 against 1/N's +0.97 from 2015 to 2026, with a drawdown of 89% against 89%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the net share of US banks that tighten their standards on business loans is lower than in the survey before. Hold three-month Treasury bills otherwise. The claim is that crypto earns more in the quarter after credit standards start to ease than in the quarter after they tighten more, by enough to beat `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry gates crypto on bank credit supply. `crypto-baa-calm`, `crypto-baa-regime` and `crypto-credit-calm` read the price of credit, a bond spread. `crypto-m2-liquidity` and `crypto-m2-liquidity-3m` read the quantity of money. This rule reads banks' own answers on whether they will lend.

## The mechanism

The Federal Reserve's Senior Loan Officer Opinion Survey asks banks each quarter whether they tightened or eased their standards for business loans. Lown and Morgan (2006) find that shocks to these standards go with changes in banks' business loans and in real output, and that standards explain both far better than loan rates do.

Crypto has no cash flows, so its price rests on how much risk its buyers want and can finance. When banks tighten more each quarter, credit and income growth slow, and investors cut their riskiest positions first. When the tightening stops growing, the reverse happens. The survey comes out once a quarter and describes loans to firms, so few crypto traders read it. The losers are holders who stay in crypto through a credit squeeze, and those who return only after credit is easy again.

The rule reads the change, not the level, for the reason that `hyg-lending-standards` gives: the level is still high just after a crisis, when risky assets are cheap.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. `hyg-lending-standards` read its abstract only. It is about loans and output, and it predates bitcoin. The step to crypto is this thesis's own. So the spec gets no `source`: a split at 2006 would call every bar out of sample, though the gate was chosen with crypto's history known.
- `hyg-lending-standards` and `vwehx-lending-standards`: the same gate on high-yield bonds. Both are `paper trade`, and both found that most of the edge came from 2007–2009, before crypto traded. The gate and its one-survey change are taken from them unchanged.

## What was known before the test

This isn't a blind test. The gate was picked after it worked on bonds, and the registry already holds many macro gates on the same two coins. It is also known that banks tightened through 2022, when crypto fell. The deflated Sharpe ratio counts one trial for this new family, so it understates that search. A good result must be read with this in mind.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DRTSCILM`, the net percentage of banks that tightened standards on commercial and industrial loans to large and middle-market firms, read as it was public at each bar.
- Horizon: `quarterly`.
- Parameters: `surveys: 1`, with no sweep.
- Score: `price` (every coin with a price is held when the gate is open).
- When: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: the gate is open in about half of the quarters. The mean quarterly return of `1/N` in open quarters is above that in closed quarters. The rule's net Sharpe ratio is above `1/N`'s, and its maximum drawdown is smaller.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, if the net Sharpe ratio isn't above `1/N`'s, or if `1/N`'s mean return in open quarters is no higher than in closed quarters.

## The test

`uv run python scripts/backtest.py crypto-lending-standards`, on Coinbase Exchange's daily bars for `BTC-USD` and `ETH-USD` and FRED's `DRTSCILM` as public at each bar. It ran from 2015-10-02 to 2026-12-07 (4,085 periods, 45 calendar quarters, the last one not complete). It is the only trial of this family. The same spec was run a second time after `wanted` was added, with the same result. Idle cash earns the three-month bill rate (`DTB3`), and the result is after costs and before UK tax.

## The result

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (0.995 against 0.95, over 1 trial) and the position check (53.0% mean gross exposure) passed. **StepM failed**: it doesn't reject a zero alpha at a 10% family-wise error rate. **Excess after costs and tax failed**: the mean excess over the benchmark is −0.0764% a period.

| | The rule, net | `BTC-USD` bought and held | 1/N |
| --- | --- | --- | --- |
| Return a year | +34.7% | +60.4% | +58.3% |
| Volatility | 58.9% | 66.9% | |
| Sharpe ratio | +0.76 | +1.01 | +0.97 |
| Max drawdown | −89.1% | −83.8% | −88.7% |

The harness's buy and hold is `BTC-USD` alone, because `ETH-USD` lists later. `1/N` holds each coin from its listing. Costs took 6% of the Sharpe ratio before costs, so costs don't explain the failure.

**The signal by quarter.** This is my own computation from the stored closes, not a harness check. `1/N` is the mean of the two coins' daily returns, before costs, compounded over each quarter:

| Quarters | Count | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| Gate open (held) | 24 | +33.4% | +2.4% | 13 |
| Gate closed (bills) | 21 | +22.7% | +10.3% | 13 |

The mean is higher in open quarters only because of 2017, when the gate was open all year. Without 2017's four quarters, the open quarters' mean is +5.4% and their median is −11.3%. That split was made after the result was seen, so it describes the result and doesn't test anything.

The gate did what the thesis expected in 2022: it was closed all year while bitcoin fell. But it was also closed through 2023, when banks still tightened more at each survey and `1/N` rose 62% in the first quarter and 47% in the fourth. It was closed in 2020Q4 (+137%), because the newest survey public on 1 October was July's, at the peak of the tightening. It was open through all of 2018, when banks eased and `1/N` fell in three of the four quarters. That gave the worst drawdown, from January 2018 to September 2019. It was open again for 2025Q4, 2026Q1, 2026Q2 and 2026Q4, and the rule lost money in each.

**Did the thesis hold?** No. Two of its three refutations were met: the mean excess after costs and tax is below zero, and the net Sharpe ratio is below `1/N`'s. The third wasn't met, since the mean in open quarters is higher, but 2017 alone carries that. The drawdown isn't smaller either. The label `candidate` comes from the deflated Sharpe ratio, which asks if the rule's own Sharpe ratio is above zero. A rule that is long crypto half of the time passes that easily in this sample. It isn't evidence for the gate.

The likely reason is that crypto turns before banks do. The survey that is public at the start of a quarter is about two months old, and crypto's 2020 and 2023 recoveries were under way while banks still tightened. The bond units found their edge in 2007–2009, a crisis of bank credit. Crypto's sample holds no such crisis.

## What it had to do without

- **A long sample.** 45 quarters gave 45 decisions and 16 switches, and one year, 2017, carries the mean.
- **More coins.** Both coins are survivors, and they move together.
- **A source on crypto.** No paper read here tests lending standards on crypto, so there is no `source` and no split by one.
- **A measure of credit inside crypto.** The survey covers loans to firms, not the dollars that finance crypto positions.

## Datasets that would make it better

Recorded under `wanted` in the YAML: the supply of dollar stablecoins, which is closer to the money that finances crypto positions than bank loans to firms are.

## Literature

Lown and Morgan (2006) has an open literature issue already, #1628. The thesis cites no other paper, so no new issue was opened.
