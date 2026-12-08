# BTC and ETH while banks ease their lending standards

Draw `draw-1208172038`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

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
