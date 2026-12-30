# Speculators' spread positions in commodities

**Status:** the rule was written on 2026-12-30, before any price was read for this test.

## Idea

Gong, Gozluklu and Kim ("Speculator Spreading Pressure and the Commodity Futures Risk Premium") find that commodities in which speculators hold many calendar spreads earn less later. A draft of 2022 gives a Sharpe ratio of 0.61 after costs, for 26 commodities from 1992 to 2020. One uncorrelated source with that ratio would help the portfolio, though it wouldn't reach 2.0 alone.

## Rule SP1

- **Signal:** the spread positions of non-commercial traders over all open interest, from the CFTC's weekly report on futures only. The mean of the last 52 reports. It is the paper's definition.
- **Funds in place of futures,** as their prices are free: `USO`, `UNG`, `UGA`, `UHN`, `GLD`, `SLV`, `CPER`, `PPLT`, `PALL`, `CORN`, `WEAT`, `SOYB`, `CANE`, `JO`, `NIB` and `BAL`. A fund counts once it has 20 sessions, until its last price.
- **Rule:** at the last close of each month, use the reports dated four days or more before. Buy the three commodities with the lowest signal, and sell short the three with the highest. Equal shares, 100% on each side. At least nine funds must have a signal.
- **Costs:** 10 basis points for each trade, and 3% a year to borrow the short side.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.61 or more, the paper's own, and above 0 before 2018. One run. A pass leads to a check of what it adds to the portfolio.
- **Limits known now:** 16 commodities and not 26. Agricultural funds hold later contracts, not the nearest one.
