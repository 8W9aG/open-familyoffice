# G10 currency carry, held only after the VIX is high

Draw `draw-1203081313`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## The claim

Carry earns its premium mostly after equity fear is high. At the start of each month, hold the two highest-carry dollar pairs long and the two lowest short, but only while the VIX is above its median of the last 252 daily values. Otherwise, hold bills. The gated book has a higher Sharpe ratio than the same carry book held with no gate.

## The mechanism

Carry traders are leveraged and their capital is limited. When the VIX rises, their risk tolerance falls and they unwind. Then high-rate currencies fall and low-rate currencies rise, so carry loses in the same weeks as the VIX rises. After the unwind, fewer traders hold the trade, so the price of its crash risk is high, and its later returns are high. Who loses: the traders who must unwind at the bad price, and who are out of the trade when the premium is highest. When the VIX is low, many traders hold carry, its crash risk is cheap, and its later return is low.

## The sources

- Brunnermeier, Nagel and Pedersen (2008), "Carry Trades and Currency Crashes", NBER Working Paper 14473 (November 2008), in *NBER Macroeconomics Annual 2008*, volume 23 (April 2009). Their data are 3-month interbank rates and exchange rates of eight developed currencies against the dollar, from 1986 to 2006. Their finding (vi), as they state it: "a higher level of VIX predicts higher returns for investment currencies and lower returns for funding currencies". Their weekly regressions also show that carry trades lose money "in times of rising VIX". Sample end: 2006. Published: November 2008.
- `g10-fx-carry`: the same carry ranking on the same seven pairs, quarterly and with no gate.
- `aud-calm-filter`, `yen-calm-filter` and its revisions: tests that held one carry currency only while the VIX was **low**. All were rejected. This thesis gates the other way, as the paper's level result says.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates and IBKR's FX commission.
- Horizon: monthly, on daily bars.
- Score: `carry`, each pair's base 3-month rate less its quote 3-month rate, as known at the bar.
- Gate: `series(fred.VIXCLS) > median(series(fred.VIXCLS), window)`, with `window: 252`.
- Sizing: `side: long_short`, `top: 2`, equal weights.
- Benchmark: the default buy-and-hold.
- Source split: the sample ends in 2006, so the out-of-sample check splits there.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0, and above `g10-fx-carry`'s net +0.42 over its whole run, with the book in bills about half the months. The 2008 loss is expected to be partly in the book, since the VIX was above its median from early 2008, before the worst of the unwind.

Refuted if the net Sharpe ratio is at or below 0, or at or below the net Sharpe ratio of `g10-fx-carry`, the ungated book, over the same span.
