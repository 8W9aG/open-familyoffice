# Euro–dollar carry in calm currency markets

Draw `draw-1203092617`: a revise draw of `eurusd-carry` for a monthly strategy in the fx market. This is a new trial in `eurusd-carry`'s family, not a replacement. This thesis was written before any test.

## The claim

The carry on EURUSD pays in calm currency markets and loses its gains when FX volatility rises. So hold `eurusd-carry`'s side of the pair only while EURUSD's own one-month volatility is below its median of the last year, and hold bills otherwise. The gated rule earns more than bills after costs, and has a higher Sharpe ratio and a smaller drawdown than `eurusd-carry`.

## What failed in `eurusd-carry`

`eurusd-carry` held the high-rate side of EURUSD every month. It earned a Sharpe ratio of +0.14 net, the same as holding EURUSD, with a drawdown of 43% against 33%, and was rejected. Its thesis cited Menkhoff, Sarno, Schmeling and Schrimpf (2012) for where carry loses, in jumps of FX volatility, but the rule did nothing about it. This revision acts on that risk. It doesn't add pairs, because the grammar can read each pair's own carry now, but the draw is to revise the one-pair unit.

## The mechanism

Uncovered interest parity says the high-rate currency should fall by the rate gap. On average it falls by less, and the investor who holds it is paid for crash risk: carry positions unwind when FX volatility jumps, and the high-rate currency then falls fast (Menkhoff et al. 2012). Those losses cluster in volatile spells. If volatility persists, as it does at a horizon of weeks, then a month that starts in a calm market is less likely to hold an unwind, and a month that starts in a volatile market is more likely. Out of the market in volatile spells, the rule gives up some carry and avoids most of the crash. The ones who lose to it are carry holders who stay in through the unwind, and the ones who pay the premium in calm months are hedgers into the low-rate currency.

Earlier calm filters on single carry currencies (`aud-calm-filter`, `yen-calm-filter`) gated on the VIX, equity volatility, and were rejected. This rule gates on the volatility of the currency pair itself, which is the factor that the paper names (global FX volatility), here read on the one pair held.

## The sources

- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718. Reviewed in `docs/literature/carry-fx-volatility.md`. Innovations in global FX volatility explain more than 90% of the spread in returns across five carry portfolios. Sample end: August 2009 (their data run from November 1983 to August 2009). Published: 2012.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), *Carry*, reviewed in `docs/literature/carry.md`: `eurusd-carry`'s source for the signal.

## The exact rule

- Ticker: EURUSD. A held pair earns the euro rate less the dollar rate each day, and a short pays it (#1081).
- Horizon: monthly, on daily bars.
- Score: `carry`, the euro area's 3-month rate less the US's, as known at the bar (`IR3TIB01EZM156N` less `IR3TIB01USM156N`, the same series as `eurusd-carry`). Long when above zero, short when below (`side: sign`).
- Gate: `volatility(price, vol_window) < median(volatility(price, vol_window), regime_window)`, with `vol_window: 21` and `regime_window: 252`. That is: the standard deviation of EURUSD's last 21 daily changes is below its median over the last 252 days. When the gate is shut, the book is in bills.
- Sizing: `weights: equal`, `side: sign`.
- Benchmark: the default, EURUSD bought and held.
- Source split: at the paper's sample end, 2009-08-31.

## The result expected, and what refutes it

Expected: the book in bills about half the months, a net Sharpe ratio above `eurusd-carry`'s +0.14, a maximum drawdown well below its 43%, and a mean excess over bills above zero.

Refuted if the mean excess over bills after costs is at or below zero, or the net Sharpe ratio is at or below `eurusd-carry`'s +0.14, or the deflated Sharpe ratio is below the harness's level.
