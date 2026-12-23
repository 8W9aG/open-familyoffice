# High-yield bonds, except in a slump of the crude oil price

Draw `draw-1223055542`: an explore draw for a daily strategy in the bonds market. This thesis was written before any test.

## The claim

HYG (the iShares high-yield corporate bond ETF) loses money while crude oil is far below its recent level. A rule that holds HYG at all other times, and bills in an oil slump, has a higher Sharpe ratio and a smaller largest loss than HYG bought and held, after costs.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). Oil and gas producers, and the companies that serve them, are a large group of high-yield issuers. The oil price sets the value of their assets.

The put gives the rule its form. A small fall in oil changes the value of a put that is far out of the money by little. A large fall moves many producers near default together. So the rule acts only on a slump, and not on each fall below an average.

The loss must also come late, or the rule cannot earn from it. Three things can delay it:

- **Hedges and credit lines end later.** Many producers sell part of their output in advance, and banks reset the credit lines against reserves at intervals. So a low oil price reaches a producer's cash over some quarters.
- **Bonds trade seldom.** High-yield bonds trade over the counter, and their prices adjust slowly to other markets.
- **Attention is limited.** Cohen and Frazzini (2008) report that news about a firm's customers reaches the firm's own share price with a delay. The step from linked shares to oil and bonds is this thesis's own claim, not theirs.

The side that loses is the holder of high-yield credit that keeps its bonds until the defaults and the downgrades arrive.

## The sources

- Cohen, L. and Frazzini, A. (2008). Economic Links and Predictable Returns. *Journal of Finance* 63(4), August 2008. `docs/literature/economic-links-predictable-returns.md` reviews its abstract and public summaries. The review could not check the end of the sample, so this thesis gives none.
- Merton (1974), for the bond as a safe bond less a put. `hyg-small-cap-calm` cites it for the same purpose.

This run is unattended, so no new source was read.

**Hindsight.** The author of this thesis knows that oil and high-yield bonds both fell in 2008, in 2014 to 2016 and in 2020. No return of this rule, or of HYG in an oil slump, was computed before the test. But the idea is not blind to those years, and a good result in them is weak evidence.

## What the dependency graph says

`docs/tickers/` has no report on HYG. The draw suggested two edges into HYG from the build of 2020-01-01: from the euro area's three-month rate (monthly, lag 4) and from `VWEHX` (daily, lag 5). `hyg-euro-rate-easing` and `hyg-follows-vwehx-weekly` already tested rules on them, and both were rejected. This thesis uses no edge from the graph, and the spec names none.

## The exact rule

- **Universe:** `HYG`. The rule reads `CL` (the front WTI crude oil future, Yahoo's `CL=F`) and never holds it.
- **Signal:** the ratio of `CL`'s close to the mean of its last 200 daily closes.
- **Gate:** hold `HYG` while the ratio is at or above 0.8. Else hold three-month Treasury bills.
- **Horizon:** daily.
- **Parameters:** `window: 200` is the average that the repo's other trend rules on HYG use. `floor: 0.8` is the usual line for a bear market, a fall of 20%. Both were fixed before the test, and no other value was tried.
- **Sizing:** the whole book in `HYG` while the gate is open.
- **Benchmark:** `HYG` bought and held.
- **Family:** its own. No earlier unit reads oil for a bond.

The mean falls after the slump, so the gate opens again when oil stops falling, even if its price stays low.

## The result expected, and what refutes it

Expected: the rule is out of HYG for 10% to 20% of the days, mostly in 2008 to 2009, 2014 to 2016 and 2020. It switches a few times a year at most, so costs are small. Its largest loss is well below HYG's, and its Sharpe ratio is higher by 0.1 to 0.2. It gives no protection in 2022, when rates and not credit moved HYG and oil was high.

Refuted if any of these is true:

- The net Sharpe ratio is not above HYG's.
- The deflated Sharpe ratio is below the harness's level.
- HYG earns more than bills, on average, on the days when the gate is closed. That would refute the mechanism, whatever the verdict.
