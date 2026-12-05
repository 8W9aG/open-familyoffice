# Intermediate Treasuries while speculators in 10-year note futures are longer than usual

## Thesis

**Claim.** IEF (iShares 7-10 year Treasury bond ETF) earns more than its buy-and-hold return when it is held only in the weeks after speculators' net long position in 10-year Treasury note futures, as a share of open interest, is above its mean of the last year. In the other weeks, three-month bills are held.

**Mechanism.** Hedgers pay speculators a premium to take on the risk that the hedgers sell off. This is the theory of normal backwardation (Keynes 1930, Hicks 1939). When hedgers are shorter than usual, speculators must be longer than usual to take the other side. To make them take it, the futures price must be low against its expected value, so its expected return is high. De Roon, Nijman and Veld (2000) test this "hedging pressure" across futures markets. In 10-year note futures, the hedgers are dealers, banks and asset managers who hedge bond books and new issues. When they sell futures to hedge more than usual, the futures and the cash bonds that they hedge are cheap. The hedgers lose the premium to the speculators. A bond fund that holds the cash bonds in those weeks earns it too.

The opposite view is also in the literature: speculators who crowd into one side give a contrarian signal. If that view is correct, this rule loses to buy and hold, and the test refutes the thesis.

**Sources.**

- de Roon, Nijman and Veld (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3). Published 2000. The publisher's page refused the fetch, so this thesis states no sample end, and claims nothing about the paper's results for Treasury futures. A literature issue asks for the text.
- The CFTC's legacy Commitments of Traders report for 10-year note futures (`cftc-cot`, `legacy.ZN`), from 1991. Each report is read only from its release, which is usually on the Friday after its Tuesday.

**Rule.** At the start of each week:

1. Take the speculators' (non-commercial traders') net position in 10-year note futures, over the open interest: `noncomm_net / open_interest`, from the latest released report.
2. Take the z-score of that share over the last 52 reports.
3. Hold IEF, with its dividends reinvested, when the z-score is above 0. Hold three-month bills when it is not.

Parameters: `year: 52` (reports), `zero: 0`. No parameter was tuned. The benchmark is IEF bought and held.

**Result expected.** A Sharpe ratio above IEF's buy-and-hold Sharpe ratio over the same span, with a smaller drawdown, since the rule is out of IEF about half the time.

**Result that refutes it.** A Sharpe ratio at or below IEF's, or a mean excess return over IEF below 0. A Sharpe ratio well below IEF's would support the contrarian view.
