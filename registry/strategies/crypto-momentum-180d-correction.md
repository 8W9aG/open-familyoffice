# Crypto 180-day momentum on BTC and ETH, at half size in a correction

Draw `draw-1208220426`: a revise draw for `crypto-momentum-180d` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## What failed in `crypto-momentum-180d`

It holds BTC-USD and ETH-USD each week where the coin's 180-day return is above zero, in equal shares, and bills otherwise. It is a candidate, with a Sharpe ratio of +1.06 against +0.98 for its benchmark, BTC-USD held. But:

- **Its drawdown was 86%**, against the benchmark's 84%. The trend rule gave no protection, which is the main reason to hold one.
- **The fall ran from 2018-01-13 to 2020-04-21**, by the daily returns in its record. It lost 48% in the first quarter of 2018 and 53% in the first quarter of 2020, when BTC-USD lost 10%.
- **A 180-day return is slow to turn.** After a coin has risen several times over, it can fall by half and still be above its price of 180 days before. So the rule holds a full position through the first part of the fall.

## The claim

Halving a coin's share while its 30-day return is below zero cuts the drawdown of the 180-day rule, and raises its Sharpe ratio after costs.

## The mechanism

A slow trend signal has little noise but reacts late to a turn. A fast one reacts early but gives false alarms. When the slow signal is up and the fast one is down, the trend may be turning, so the evidence for a full position is weaker. Goulding, Harvey and Mazzoleni (2023) call this state a Correction. In US stocks, returns after it had more volatility and severe losses. Who loses to it: holders who keep a full position into a turn, because their signal still reads the old rise.

**The evidence against it.** In the same paper, the average return after a Correction was still above zero: it added 1.59 points a year to the stock market's excess return of 5.91. Their case for the blend of the two speeds is less risk, not more return. Also, this family's 7-day rule was rejected, so fast signals on these coins have been costly. The halving can therefore sell into dips that recover, and pay to trade for it.

## The sources

- Goulding, Harvey and Mazzoleni (2023), "Momentum turning points", *Journal of Financial Economics* 149(3), 378–406, doi:10.1016/j.jfineco.2023.05.007. The authors' [open copy](https://people.duke.edu/~charvey/Research/Published_Papers/P158_Momentum_turning_points.pdf) was read in part: the introduction, the definitions of the states, and Table 3. The main results are for the US stock market from January 1969 to December 2018, so the sample ends on 2018-12-31. The paper has no crypto. Crossref shows no retraction.
- Liu and Tsyvinski (2021), for momentum in crypto, as `crypto-momentum-180d` cites it (#1158).
- `crypto-momentum-180d`'s record. The dates of its drawdown were read before this rule was chosen, so the part of the test before 2020 is not independent of the choice.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is `crypto-momentum-180d`'s rule, unchanged.
- **Share:** the coins held split the book equally, as before. So one coin alone has the whole book.
- **Correction:** if the coin's return over the last 30 daily bars is below zero, its share is halved. The rest is in three-month bills.

The paper's signals are 12 months and 1 month, long or short. Its middle speed is the mean of the two positions. For a rule that is only long or flat, that mean is one half in a Correction. 30 bars is one month of a market that trades each day. Neither number was tuned: one value of each is tested, once.

The paper's middle speed also changes its position in a Rebound, when the slow signal is down and the fast one is up. A long or flat blend would hold half there. This rule doesn't, because the fault to fix is a late exit, and one change can be judged by itself.

The benchmark is the same as `crypto-momentum-180d`'s.

## The result expected, and what refutes it

Expected: a drawdown under 75%, a Sharpe ratio after costs above `crypto-momentum-180d`'s on the same data, and a lower return a year. Turnover rises.

Refuted if the Sharpe ratio after costs isn't above `crypto-momentum-180d`'s on the same data, or if the drawdown is 75% or more. The deflated Sharpe ratio now counts 8 trials, and the family's candidates pass it by less than 0.01, so a label of rejected is possible even if the thesis holds.
