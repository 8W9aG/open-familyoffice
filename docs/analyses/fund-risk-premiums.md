# Two risk premiums held through funds: catastrophe bonds and merger arbitrage (2026-12-28)

The best portfolio whose members can all trade is P8, at a monthly Sharpe ratio of +1.87 from 2018. The maintainer asked for the search to go on until 2.0. Most rules in this search fail on costs, or fail after their source was published. This page takes another path: it holds funds that already carry a known risk premium. A fund's returns are after its own fees and trading costs. This page was committed before the funds' prices were pulled.

## The rules, fixed before the test

| Trial | Members, in equal weights | Why it should pay |
| --- | --- | --- |
| R1, catastrophe bonds | SHRIX (Stone Ridge High Yield Reinsurance Risk Premium) and CBYYX (Pioneer CAT Bond) | Investors are paid more than the expected loss to insure hurricanes and earthquakes (Froot, 2001) |
| R2, merger arbitrage | MERFX (The Merger Fund), ARBFX (Arbitrage Fund) and MNA (NYLI Merger Arbitrage ETF) | Investors are paid to carry the risk that a deal fails (Mitchell and Pulvino, 2001) |

- **Joining:** a fund joins on its first price on Yahoo. No fund is dropped or added after the result. Interval funds, which can't be sold on any day, are left out.
- **Trading:** none, except a reset to equal weights each January. There is no signal and no fitted parameter.
- **Returns:** the total return with distributions, less bills.
- **Out of sample:** all years count, because both sources are older than the first price used. Each is judged from 2018, and from its start.
- **Pass:** a monthly Sharpe ratio of +0.4 or more from 2018, and a return above 0 by two standard errors over all its years.
- **P12:** P8 with each trial that passes, sized as the other members are. Each fund is charged its full size to the budget, because a mutual fund can't be bought on margin.

## What was known before the test

This is not a blind test. Catastrophe bonds are widely known to have lost money in 2017 and 2022, and to have had very good years in 2023 and 2024. The funds are ones that still exist in 2026. A pass is weaker evidence than a pass on a rule whose result nobody could guess.

Fund managers mark some catastrophe bonds from few trades. That can smooth the returns and raise the Sharpe ratio. So the result also gives the ratio on quarterly returns, and the first autocorrelation of the monthly ones.

## What would refute it

The goal fails when P12 is under 2.0 on monthly returns from 2018.
