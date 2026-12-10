# EEM's US-session overreaction to SPY, faded overnight

Draw `draw-1210064843`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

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
