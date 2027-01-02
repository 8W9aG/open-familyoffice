# EEM's US-session overreaction to SPY, faded overnight

Draw `draw-1210064843`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** EEM follows SPY too far during the US session while its Asian markets are closed, and gives the excess back overnight.
- **Rule:** Hold EEM from the 16:00 close to 10:30 against the sign of SPY's return from 10:30 to 16:00, and bills otherwise.
- **Result:** Sharpe −0.23 and −4.6% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 80%; rejected.

## The claim

The iShares MSCI Emerging Markets ETF (`EEM`) holds mostly Asian stocks, and their home markets are closed during the US session. While those markets are closed, `EEM`'s price follows SPY more than the underlying stocks will follow it when their markets open. So after a US session in which SPY rose, `EEM` falls from the US close to the next morning, and after a session in which SPY fell, it rises. Holding `EEM` short overnight after SPY's session rose, and long after it fell, earns more than bills after costs and tax.

## The mechanism

A US-listed fund of closed markets has no live price for its holdings during the US session. Its market makers and holders read the only live signal there is, the US market, and they move the fund's price with it. Levy and Lieberman find that the S&P 500 moves the Asian country ETFs by 89% of its own move during the US session, but moves the underlying indices on their next day by only 49%. At the next US open, the ETF's price adjusts to the net asset value that the home market set overnight, and the excess move goes back. The holders who traded the fund with the US market during the session pay the trader who takes the other side overnight. The arbitrage that closes the gap needs a basket of stocks in closed markets, so it is not free to a market maker during the US session.

## The sources

- Levy, A. and Lieberman, O. (2013). Overreaction of country ETFs to US market returns: Intraday vs. daily horizons and the role of synchronized trading. *Journal of Banking & Finance* 37(5), 1412–1421, doi:10.1016/j.jbankfin.2012.03.024. The working paper (Bar-Ilan University discussion paper 1-13, dated March 18, 2012) was read in full. Its data are iShares country ETFs, their intraday indicative NAVs and SPY "from January 2000 – December 2010"; the Asian funds' samples end on 12/14/2010, so its sample end is 2010-12-14. It was published in 2013. For Asia and Australia: "the effect of the S&P 500 index on country ETF prices ranges from 74% to 130%, with an average effect of 89%", against an average of 49% on the underlying indices' next-day returns, and "This overreaction is then corrected for at the opening of the following US trading day." The paper gives no trading rule and no return net of costs. Its funds are single-country funds (EWA, EWH, EWJ, EWM, EWS, EWT, EWY, FXI, THD), not `EEM`. Open issue #2226 asks for its literature review.

## The dependency graph

The graph (`registry/graphs/all.json`, build of 2026-12-08) is built on daily close-to-close series, and no ticker report in `docs/tickers/` covers `EEM` or `SPY`. This rule reads SPY's return inside the US session and holds `EEM` across the night, a split that daily series can't show. So it uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EEM`, held, and `SPY`, read only. A when-clause that is true only on `EEM` (its price over `EEM`'s is exactly 1) keeps `SPY` out of the book (#1411). Both have hourly bars from Alpha Vantage's regular session back to 2006 (#1360). The bars start at 09:30, 10:30 and so on to 15:30 New York time, 7 bars a day, and each bar is stamped at its start.
- Horizon: hourly.
- Signal: on the bar that starts at 15:30, SPY's return over the last 6 bars, from the close of the 09:30 bar (10:30) to the close of the 15:30 bar (16:00). It leaves out SPY's overnight gap and its first hour, in which the paper finds the fund adjusting to its NAV and not to SPY. Score: 0 minus that return.
- Sizing: `side: sign`, one ticker. `EEM` is held short when SPY's session return is above 0 and long when it is below, from the 16:00 close through the night and the 09:30 to 10:30 bar, and three-month bills otherwise. Yahoo's grid has no bar that ends at the 09:30 open, so the hold includes the first hour.
- Parameters: `close_hour: 15.5`, `session: 6`. These are the only values tried before the test. Early closes put the 6-bar count out of step on the days that follow them.
- Benchmark: cash (the three-month bill rate), since the book is long and short.

## The result expected, and what refutes it

If `EEM` is about 70% Asia and its session beta to SPY carries the paper's 40-point excess, the night after a session holds back about 0.25 times SPY's session return: some 10 to 20 bp on a typical day, against about 2 bp of spread for the two trades. I expect a far smaller edge after the 2010 sample end, as the gap is public.

The thesis is refuted if the book's return a year does not beat bills after costs and tax, or if its Sharpe ratio is not above zero after the source's sample end. It is also refuted if the verdict fails the deflated Sharpe ratio.

## The test

`uv run python scripts/backtest.py eem-overnight-spy-overreaction`, one trial, on Alpha Vantage's hourly bars of `EEM` and `SPY` from 2003-04-14 to 2026-12-09 (41,645 bars). The book holds `EEM` on 14.4% of the bars, one bar a day as the rule says: the night and the first hour. Its record is `backtests/eem-overnight-spy-overreaction.json`.

## The result

**Rejected.** The book returns −0.4% a year with a Sharpe ratio of −0.01 and a drawdown of 61%, against bills' +1.8% a year. It fails the deflated Sharpe ratio (0.478 against 0.95), StepM, and the excess after costs (−0.000001 a bar). Its costs take 88% of its Sharpe ratio before costs. The test of the exposure null ranks it at the 14th percentile (p = 0.86).

The source's date splits the result. Up to the paper's sample end, 2010-12-14, the book's Sharpe ratio is +0.27 over 13,505 bars. After it, the Sharpe ratio is −0.04 over 28,140 bars. So the overreaction that Levy and Lieberman measured left some trace in `EEM` while their sample ran, too little to pay for the trades. After the paper, the trace is gone. The thesis does not hold: the book does not beat bills after costs, and its Sharpe ratio after the source's sample end is below zero.

The book holds short positions, which the tax rules here don't cover, so the result is before tax. A tax would only make it worse.

## What the unit had to do without

- **The paper's funds.** The paper measures single-country funds of Asia and Australia. `EEM` holds Latin American, South African and Middle Eastern stocks too, whose markets are open during part of the US session. These parts dilute the effect. Of the funds in the paper, none has hourly bars here.
- **The open.** Yahoo's grid has no bar that ends at 09:30. So the hold includes the first hour, in which the fund also moves with SPY's new session.
- **The net asset value.** The paper reads the fund's indicative NAV. The rule reads only SPY, so it fades all of the fund's co-movement with SPY, not only the part that its NAV does not share.

## Wanted

- Hourly bars of the paper's single-country funds (`EWY`, `EWT`, `EWH`, `EWJ`, `EWA`), from Alpha Vantage's intraday series. That is the test on the paper's own instruments, with no part of the book in open markets.

## Literature

Levy and Lieberman (2013) is open as #2226. This write-up read its working paper and answers the issue's two questions: the funds and dates are above, and the paper gives no net return. No new issue is opened.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -4.51% to -4.65%, and the daily Sharpe ratio over bills went from -0.221 to -0.228. The figures above, other than those in the summary, are from earlier runs.
