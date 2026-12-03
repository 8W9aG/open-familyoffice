# Long-term Treasuries while the Federal Reserve buys them

## The claim

Long-term Treasuries earn more than bills in the weeks when the Federal Reserve is buying Treasuries fast. So hold TLT, the iShares 20+ year Treasury ETF, at the start of each week when the Federal Reserve's holdings of Treasury securities (FRED's TREAST, the Wednesday level of the H.4.1 release, as known then) grew by more than 1% over the last 4 weekly values. Otherwise hold three-month bills. The rule earns more per unit of risk than TLT bought and held, after costs.

## The mechanism

When the Federal Reserve buys Treasuries, it takes duration out of the market. Investors who hold the remaining bonds must be paid less term premium, so yields fall and prices rise. D'Amico and King find a "flow" effect: each purchase operation of the 2009 programme lowered yields in the sector purchased by about 3.5 basis points on the day it occurred, on top of the "stock" effect at the announcement. If the flow effect is real and the market does not price all of a programme's purchases at its announcement, long bonds earn more than bills while the purchases run. The ones who lose are the sellers to the Federal Reserve, who sell below what the bonds pay after the purchases, and investors who stay short duration while the central bank buys.

A growth of 1% in four weeks separates active purchase programmes from the slow growth of holdings before 2008, which followed the demand for currency at about 5% a year, or about 0.4% in four weeks. The programmes of 2009 (QE1), 2010-2011 (QE2), 2012-2014 (QE3), the bill purchases of 2019-2020 and the purchases of 2020-2022 each grew the holdings by more than 1% a month. In the reductions of 2017-2019 and from 2022, the holdings fell, so the rule holds bills.

No unit in the registry reads the Federal Reserve's balance sheet. `fomc-window-tlt` and its relatives test the days around announcements, which is the stock effect. This unit tests the flow.

## The sources

- D'Amico and King (2013), "Flow and stock effects of large-scale treasury purchases: Evidence on the importance of local supply", Journal of Financial Economics 108(2), 425-448. It was first the Federal Reserve's FEDS working paper 2010-52, dated September 2010. Its data are "daily observations on the universe of outstanding nominal Treasury coupon securities from March 25 through October 30, 2009", so the sample end is 2009-10-30. The journal article's page could not be read, so the publication is given as the working paper's year, 2010. The backtest is split at the sample end.

## The exact rule

- Ticker traded: TLT.
- Series read: FRED's TREAST, the Federal Reserve's holdings of US Treasury securities held outright, Wednesday level, weekly from December 2002, read as known at each bar from its ALFRED vintages. It is registered as the untradable ticker `TREAST`.
- Horizon: weekly, on TLT's daily bars.
- Signal: hold while `return(series(fred.TREAST), weeks) > $growth`, with `weeks: 4` weekly values and `growth: 0.01`. Both were chosen before the test, from the size of the programmes and the growth before 2008, and were not searched.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held, set with `benchmark: TLT`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, because the rule holds TLT in 2009, 2010-2014 and 2020-2021 and is out in the rising-rate years of reductions, 2018 and 2022-2023.

Refuted if the net Sharpe ratio over TLT's span is at or below TLT's, or the deflated Sharpe ratio is below the harness's level, or the mean excess over TLT after 2009-10-30 isn't above 0. A known risk: yields rose during much of QE1, QE2 and QE3 as the economy recovered (Krishnamurthy and Vissing-Jorgensen), so the flow effect may be too small to show over a week.
