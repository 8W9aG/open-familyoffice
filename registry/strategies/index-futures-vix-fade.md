# Equity index futures as a VIX spike fades

Draw `draw-1211002330`: a weekly futures revision of [`index-futures-vix-spike`](index-futures-vix-spike.md), a new trial in its family.

## Thesis

**What failed before.** `index-futures-vix-spike` held ES and NQ in each week that VIX was more than one standard deviation above its mean of the past year. It was rejected: its Sharpe ratio was +0.12 against buy and hold's +0.26. The weeks it held earned about as much as bills. It bought *into* the spike, and it lost 43% in 2008, when VIX stayed high for months while the index kept falling. Its write-up also said that a one-week hold may be too short for a claim about 30- and 60-day returns.

**The claim.** The premium after a VIX spike is earned once the fear starts to go away, not while it still grows. So in the weeks after a recent VIX spike in which VIX has already fallen far from its peak, ES and NQ earn more than in other weeks. A rule that holds them only then earns a better risk-adjusted return than holding them all the time, and better than the parent rule.

**The mechanism.** Investors who must sell into a spike, such as volatility-targeting funds, risk-parity books and leveraged traders who meet margin calls, sell as volatility rises. Harvey et al. (2018) show that volatility targeting cuts a position after losses, when volatility rises. They also buy back as volatility falls, with a lag. So the forced selling stops when VIX turns down, and the buying back starts then. Those who bought from them during the spike earn the premium. A rule that waits for the turn gives up the first part of the rebound. In return, it avoids most of the weeks in which VIX still rises and prices still fall, which is where the parent lost.

**The sources.**

- Banerjee, Doran and Peterson (2007), "Implied volatility and future portfolio returns", *Journal of Banking & Finance* 31(10). They report that high VIX comes before high 30- and 60-day returns of US stock portfolios. As in the parent, the text could not be read, so the spec gives only the publication year of the citation, 2007, and no sample end. It is the main source, so the split stays where the parent's was, for a comparison.
- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *Journal of Portfolio Management* 45(1) ([review](../../docs/literature/impact-of-volatility-targeting.md)). It gives the mechanism: volatility-targeted books de-lever as volatility rises and re-lever as it falls. It states no rule for timing an index after a spike.
- Niederhoffer and Kenner, *Practical Speculation* ([review](../../docs/literature/practical-speculation.md)), give a VIX rule that buys above 30 and sells below 25, chosen on 12 trades. It is not evidence, but it is a second rule that enters on a high VIX and exits on a lower one.

**What the dependency graph says.** The graph build of 2026-12-08 has `fred/VIXCLS` as a member, but not ES or NQ (`registry/graphs/all.json`), and `docs/tickers/` has no report on either one. So the graph says nothing on these tickers, and the rule rests on no edge.

**The exact rule.** At the start of each week, read FRED's VIXCLS as it was known then. Hold ES and NQ long in equal halves for the week when both of these are true. Otherwise hold three-month Treasury bills.

1. **A recent spike:** the largest z-score of VIX in its last 20 daily values is above 1. Each z-score is (VIX − mean) / standard deviation over the last 252 daily values.
2. **The spike fades:** VIX is below 0.8 of its highest value in its last 20 daily values, so it has fallen at least 20% from its peak of the past month.

The parameters:

- `window: 252`, the past year of VIX values, as in the parent.
- `entry: 1`, one standard deviation, as in the parent.
- `recent: 20`, about a month of trading days. This is the span in which a spike counts as recent, and in which its peak is read. It also lets one spike keep the position for up to about four weeks, nearer the 30-day horizon of the main source.
- `fade: 0.8`, a fall of 20% from the peak.

These four values are set here, before the test, and no other value will be tried in this trial.

**The result expected.** The rule holds the futures less often than the parent, about one week in ten. Its Sharpe ratio is above the benchmark's (1/N of ES and NQ held all the time), and above the parent's +0.12. Its mean return in the weeks it holds is above the benchmark's mean weekly return. Its loss in 2008 is smaller than the parent's 43%.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean excess over the benchmark at or below 0 after costs. Also a loss in 2008 as large as the parent's: in October and November 2008, VIX fell more than 20% from its peak more than once before the index made its low in March 2009. If those entries lose more than the gains after short spikes, the claim fails.
