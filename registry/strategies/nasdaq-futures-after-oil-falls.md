# Nasdaq-100 futures in the weeks after crude oil fell

## The claim

US stocks earn more in the weeks after a fall in the price of crude oil than after a rise. A rule that holds E-mini Nasdaq-100 futures (NQ) long when WTI crude oil futures (CL) fell over a month that ended a week ago, and bills otherwise, earns more than NQ bought and held, for each unit of risk.

## The mechanism

Driesprong, Jacobsen and Maat (2008) find that changes in oil prices predict stock market returns, with a negative sign: "A rise in oil prices drastically lowers future stock returns." They read it as an underreaction: "Investors seem to underreact to information in the price of oil." An oil shock changes the costs and the demand of most firms, but investors take time to put that into stock prices. So the stock market moves in the direction of the oil news over the weeks after it, not on the day. The people who lose to the rule are the investors who hold stocks through the slow fall after a rise in oil, and who sell before the slow recovery after a fall.

The paper also finds that "the relation between monthly stock returns and lagged monthly oil price changes strengthens once we introduce lags of several trading days." So the rule reads the oil change over a month that ended a week ago, not the newest month.

It is an `explore` draw on weekly `futures`. No strategy reads crude oil to time an equity future yet. NQ and CL are two of the draw's suggested tickers.

## The sources

- Driesprong, G., Jacobsen, B. and Maat, B. (2008). Striking oil: Another puzzle? *Journal of Financial Economics* 89(2), 307–327, August 2008. Only the abstract was read, on IDEAS and EconPapers, through `web-fetch`. SSRN and ScienceDirect returned 403. The abstract doesn't state the sample end, so the spec gives only the year of publication, 2008, and the harness splits the backtest there. Yahoo's NQ and CL series start in 2000, so most of the sample is after the source.

## The exact rule

- Tickers: `NQ` (traded) and `CL` (read only), Yahoo Finance's `NQ=F` and `CL=F`, daily bars. CL is listed only so that the rule can read it. A when-clause that is true only on NQ (its price over NQ's is exactly 1) keeps CL out of the book, as in `copper-gold-treasuries` (#1411).
- Horizon: weekly.
- Signal: `lag(return(ticker(CL), lookback), delay)`, the return of CL over `lookback: 21` daily bars (about a month), ending `delay: 5` bars (about a week) before the newest bar.
- Gate: hold NQ when that signal is below `zero: 0`, else bills.
- Sizing: all of the book in NQ when the gate is open.
- Benchmark: NQ bought and held.
- The month and the week of lag come from the abstract's "monthly" changes and "several trading days". They were chosen before the test and are not tuned.

## The result expected, and what refutes it

Expected: NQ is held in about half the weeks. The rule has a Sharpe ratio above NQ's and a smaller drawdown, because the large equity falls of 2008 and 2022 came after rises in oil. Its total return can be below NQ's, because it is in bills half the time.

Refuted: a Sharpe ratio not above NQ bought and held, or a mean return of NQ in the weeks held that is not above its mean in the weeks out. A result that holds before 2008 and not after it says the market learned the pattern after the paper.
