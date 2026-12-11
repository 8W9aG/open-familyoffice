# Illiquid minus liquid currencies, by volatility, weekly

## The claim

Among seven G10 currencies against the US dollar, the currencies whose prices move the most each day are the least liquid. A weekly book that holds the two most volatile long and the two least volatile short earns a liquidity premium over cash.

## The mechanism

Mancini, Ranaldo and Wrampelmeyer (2013, `docs/literature/fx-liquidity.md`) find that FX liquidity falls together across pairs in a crisis. High-rate currencies such as AUD and NZD lose the most liquidity then, and low-rate currencies such as JPY and CHF hedge it. Their factor IML holds the two least liquid currencies long and the two most liquid short. They write that the result suggests "that liquidity risk is priced in currency returns". An investor who holds IML takes the risk that the long side falls and costs more to sell when every dealer wants out. The investor is paid by those who pay for the hedge: holders of yen and francs who accept a lower return for the insurance.

One of the paper's liquidity measures is price dispersion, from realised volatility. Yahoo's FX bars have no high or low after 2010-08-04, and no spreads, so this rule ranks the currencies on the volatility of their daily closes. That is a proxy for illiquidity, not the paper's measure from one-second EBS data.

## The sources

- **The main source.** Mancini, Ranaldo and Wrampelmeyer, "Liquidity in the Foreign Exchange Market", *The Journal of Finance* 68(5), 2013. Its data run from January 2007 to December 2009, so its sample end is 2009-12-31. It was published in 2013; the literature page gives the volume and year, not the day. The spec sets `sample_end: 2009-12-31` and `published: 2013`.
- **What the review warns.** The paper never estimates IML's mean return or its Sharpe ratio. IML correlates 0.92 with the carry factor, so this sort may be carry under another name. Its sample holds one crisis.

## What the dependency graph says

No ticker report exists for these seven pairs in `docs/tickers/`. The draw suggested five edges from the build as of 2020-01-01: USDCHF, DEXSZUS and the US three-month interbank rate lead CHFUSD, and micro gold futures and MO lead JPYUSD. Each is a lead of one pair's own return. This rule ranks pairs on their volatility, so it uses none of these edges, and none agrees or disagrees with it.

## The rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. Each is the price of one foreign currency in US dollars, so a long position is long that currency.
- **Score:** the volatility of the daily closes over the last `window: 63` bars.
- **Sizing:** each week, the two currencies with the highest score long and the two with the lowest short, at equal weights (`top: 2`, `side: long_short`).
- Each pair earns or pays its OECD three-month carry, and pays its spread and IBKR's FX commission. The benchmark is cash.
- One trial. The window of 63 bars and the two currencies on each side are fixed before the test. The paper uses two on each side of nine.

## The result expected, and what refutes it

I expect a small positive mean over cash, with a Sharpe ratio from 0 to 0.3, and large losses in 2008 and in March 2020, as for carry. The thesis is refuted if the book's mean return is not above cash's over the full sample, or if its mean excess after 2009 is not above 0.
