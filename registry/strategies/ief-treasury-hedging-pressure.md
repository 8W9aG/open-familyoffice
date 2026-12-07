# Intermediate Treasuries while speculators in 10-year note futures are longer than usual

## In brief

- **Claim:** When speculators in 10-year Treasury note futures are longer than usual, hedgers pay them a premium, so intermediate Treasuries beat bills over the next week.
- **Rule:** Each week, hold IEF while the speculators' net share of 10-year note futures' open interest is above its 52-report mean, else bills.
- **Result:** Sharpe +0.14 against IEF's +0.19 from 2002 to 2026, with a drawdown of 12% against 25%; rejected.

## Thesis

**Claim.** IEF (iShares 7-10 year Treasury bond ETF) earns more than its buy-and-hold return when it is held only in the weeks after speculators' net long position in 10-year Treasury note futures, as a share of open interest, is above its mean of the last year. In the other weeks, three-month bills are held.

**Mechanism.** Hedgers pay speculators a premium to take on the risk that the hedgers sell off. This is the theory of normal backwardation (Keynes 1930, Hicks 1939). When hedgers are shorter than usual, speculators must be longer than usual to take the other side. To make them take it, the futures price must be low against its expected value, so its expected return is high. De Roon, Nijman and Veld (2000) test this "hedging pressure" across futures markets. In 10-year note futures, the hedgers are dealers, banks and asset managers who hedge bond books and new issues. When they sell futures to hedge more than usual, the futures and the cash bonds that they hedge are cheap. The hedgers lose the premium to the speculators. A bond fund that holds the cash bonds in those weeks earns it too.

The opposite view is also in the literature: speculators who crowd into one side give a contrarian signal. If that view is correct, this rule loses to buy and hold, and the test refutes the thesis.

**Sources.**

- de Roon, Nijman and Veld (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3). Published 2000. The publisher's page refused the fetch, so this thesis states no sample end, and claims nothing about the paper's results for Treasury futures. Issue #1630 asks for its review.
- The CFTC's legacy Commitments of Traders report for 10-year note futures (`cftc-cot`, `legacy.ZN`), from 1991. Each report is read only from its release, which is usually on the Friday after its Tuesday.

**Rule.** At the start of each week:

1. Take the speculators' (non-commercial traders') net position in 10-year note futures, over the open interest: `noncomm_net / open_interest`, from the latest released report.
2. Take the z-score of that share over the last 52 reports.
3. Hold IEF, with its dividends reinvested, when the z-score is above 0. Hold three-month bills when it is not.

Parameters: `year: 52` (reports), `zero: 0`. No parameter was tuned. The benchmark is IEF bought and held.

**Result expected.** A Sharpe ratio above IEF's buy-and-hold Sharpe ratio over the same span, with a smaller drawdown, since the rule is out of IEF about half the time.

**Result that refutes it.** A Sharpe ratio at or below IEF's, or a mean excess return over IEF below 0. A Sharpe ratio well below IEF's would support the contrarian view.

## The result

**Rejected.** Run on 2002-08-06 to 2026-12-04, 6,123 daily periods, from IEF's first bar. One trial in the family.

| Metric | Strategy, net | IEF bought and held |
| --- | --- | --- |
| A year | +2.3% | +2.9% |
| Volatility | 4.1% | 6.8% |
| Sharpe ratio | +0.14 | +0.19 |
| Max drawdown | -11.7% | -24.5% |

- It held IEF 48% of the time. Its beta to IEF is 0.37.
- Deflated Sharpe ratio 0.76, below the level of 0.95. StepM does not reject a zero alpha. Its mean excess over IEF after costs and tax is below 0 (-0.0015% a period), so the excess check fails.
- Costs take 21% of its Sharpe ratio before costs, within Carver's limit of a third.
- **After the source:** the whole test is after the source's publication in 2000. The harness's split gives a Sharpe ratio of +0.57 against IEF's +0.45 on its own basis, but the mean excess over IEF is below 0 (-0.003% a period). So the check fails.

**The thesis did not hold.** Its Sharpe ratio is below IEF's, and its mean excess over IEF is below 0. Both refute the thesis as it was written. The Sharpe ratio is not far below IEF's, so the test does not support the contrarian view either.

The years split in two. From 2002 to 2015 the rule trailed IEF in 10 of 14 years, and it missed most of the rallies of 2007, 2008, 2010, 2011 and 2014. From 2016 to 2026 it beat IEF in 6 of 11 years, and by most in 2022 (+4.8% against IEF's -15.4%), 2023 (+10.7% against +3.2%) and 2024 (+6.4% against -1.2%). From about 2018, leveraged funds held a large short in Treasury futures against long cash bonds (the basis trade), and asset managers held much of the long side. The legacy report's "non-commercial" group mixes such traders, so in those years the signal may measure the basis trade more than hedging pressure. The later years are one regime, and the rule was not chosen for them. So they are not evidence of an edge.

## What the unit had to do without

- The source's text. The publisher's page refused the fetch, so the thesis uses only the mechanism of hedging pressure and states no sample end. Issue #1630 asks for the review.
- The source's measure. De Roon, Nijman and Veld measure hedging pressure from the hedgers' (commercial traders') positions. This unit uses the speculators' net position over open interest, which is near the negative of the same thing, but it also counts spreads and small traders differently.
- A split of the traders by type before 2010. The CFTC's Traders in Financial Futures report separates dealers, asset managers and leveraged funds, but it is known only from December 2010. The legacy report starts in 1991, so the unit reads it.
- A Treasury return before 2002. IEF starts in 2002, so 1991 to 2002 of the report is not used.
