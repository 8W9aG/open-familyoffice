# Pinnacle's fair price on goals, handicaps and tennis (2026-12-28)

The headline portfolio P15 has a monthly Sharpe ratio of +1.985 from 2018, and the maintainer asked for the search to go on. W1 of `pinnacle-value-all-outcomes.md` bets where a bookmaker pays more than Pinnacle's price without its margin. It passed on football's match result. The same idea should hold on any event with a Pinnacle price. This page was committed before any result below was computed.

## The rules, fixed before the test

| Trial | Events | Price taken |
| --- | --- | --- |
| W3 | Football, all 22 divisions: over and under 2.5 goals, and both sides of the Asian handicap, from 2019/20 | bet365's pre-match price, the only named one in the files |
| W4 | Men's tennis (ATP), both players, from 2010 | The best closing price of bet365, Unibet, Expekt, Ladbrokes, Stan James and Centrebet |

- **Fair probability:** Pinnacle's two prices for the same market, scaled to sum to 1. A handicap bet uses the one line that the file gives for both sides.
- **Stake, cap and end date:** W1's. That is half the Kelly stake, at most 5% of the bankroll a bet and 100% a day, and no bet from 23 July 2025.
- **Handicap results:** a quarter line is half a bet on each of the two nearest lines, and a push returns the stake.
- **Runs:** one each. The stress takes 2% off each price's profit.
- **Pass:** a monthly Sharpe ratio of +0.4 or more from 2018 to May 2025, and a return above 0 by two standard errors from January 2016, the year after the source, or from the first bet.
- **P16, the headline:** P15 with each of the two that passes. Every member of P15 stays in, convertible arbitrage too.

## Limits known before the test

- W4 reads closing prices, so it must decide at the start of the match, when prices still move.
- Women's tennis is left out. tennis-data.co.uk has it, but its page rules out automated use, and the maintainer has accepted that source for men's tennis only.
- These are trials of W1's family, on years that this search has used before.

## Result: both fail

| Trial | Bets | Return per unit of money staked | Flat stake | Monthly Sharpe ratio, all | From 2016 or the first bet | t | From 2018 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W3, goals and handicaps | 1,994 | +4.4% | +0.6% | +0.44 | +0.44 | 1.1 | +0.44 |
| W4, men's tennis | 9,676 | +3.3% | -1.0% | +0.57 | +0.15 | 0.5 | +0.12 |

- **W3 has too few bets to prove anything.** Only bet365 is named for these markets, so the rule placed about 340 a year.
- **W4 worked before the idea was published and stopped after it.** Closing prices in tennis leave nothing now.
- **P16 is not built.** P15 stands at +1.985.
