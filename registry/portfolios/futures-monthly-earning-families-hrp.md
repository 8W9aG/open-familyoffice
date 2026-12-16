# Four monthly futures families that earn alone, under hierarchical risk parity

Draw `draw-1216051505`: a revise draw of the portfolio `hierarchical-risk-parity`, in the futures market, at the monthly horizon. This is a new trial in the family of `hierarchical-risk-parity`, not a replacement of it. A portfolio can't name its family in its spec yet (#1554), so this write-up names it. This thesis is committed before any test of this portfolio.

## What failed in `hierarchical-risk-parity`

`hierarchical-risk-parity` held six multi-asset strategies under hierarchical risk parity (HRP) over 120 daily bars. It cut SPY beta and drawdown, but its net Sharpe ratio (+0.44 over cash) was below both `1/N` (+0.60) and `inverse-volatility` (+0.62) of the same six sleeves. Its write-up gives the cause: HRP reads only variances and correlations, with no estimate of return. So it moved capital out of the correlated SPY sleeves into `bond-risk-premia`, a quiet `rejected` sleeve that earned about +1.9% a year. The write-up's own fix is a pool of sleeves that each earn, so that de-concentrating moves capital into a sleeve that pays for it.

The revision makes two changes, and only these:

1. **Every sleeve earns alone.** The pool holds only strategies whose family has a recorded positive return over cash. The quiet low-return sleeve that took the first trial's capital has no place here.
2. **The market and horizon of the draw.** The sleeves are the registry's monthly futures rules, so the book rebalances each month, and the window is 252 daily bars (one year), not 120, so that sleeves that are often in bills give a stable correlation estimate.

## The claim

HRP weights over one member of each monthly futures family that earns alone give a higher net Sharpe ratio over cash than the best of the four sleeves alone, on the days that all four trade.

## The members, and a selection to declare

The registry has 14 monthly strategies that trade futures, in five families (by `family`, or by id when a strategy has none). I take the member with the highest recorded net Sharpe ratio (`strategy, net` in `backtests/<id>.json`) of each family whose best member's mean return is above bills:

| Family | Member taken | Recorded verdict | Recorded net Sharpe | Volatility | What it holds |
| --- | --- | --- | --- | --- | --- |
| `time-series-momentum` | `time-series-momentum-futures-slots` | rejected | +0.66 | 6.5% | Long-only twelve-month trend in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`), 1/8 slots |
| `es-gold-platinum` | `es-gold-platinum` | candidate | +0.37 | 16.5% | `ES` while the gold-to-platinum ratio is above its three-year mean |
| `platinum-cheap-against-gold` | `platinum-cheap-against-gold` | paper trade | +0.42 | 22.1% | `PL` while the same ratio is above its three-year mean |
| `volatility-managed-softs-metals` | `volatility-managed-softs-metals` | rejected | +0.17 | 17.5% | Softs, `PL` and `MGC` scaled to 15% volatility |

The fifth family, `commodity-futures-same-month` (four seasonal books), loses to bills in every member (net Sharpe −0.47 to −1.02), so it is out. That is the sleeve type that hurt `futures-monthly-four-sources-invvol`, which held `commodity-futures-same-season-broad`.

**This selection reads recorded results.** I chose the members by their full-sample records, which this test then uses again. So the test is not out of sample, and the selection is a trial of its own. It is the same kind of selection as `futures-weekly-three-families-minvar` made. Three of the four sleeves are also in `futures-monthly-four-sources-invvol` (net Sharpe over cash +0.47, rejected), so this book is close to that one with the seasonal sleeve swapped for `platinum-cheap-against-gold` and inverse volatility swapped for HRP.

**Two sleeves share one gate.** `es-gold-platinum` and `platinum-cheap-against-gold` both hold while the gold-to-platinum ratio is above its 756-bar mean. So they are in the market on the same days, and their returns correlate through `ES` and `PL`. That is the case HRP is for: the clustering should put the two in one branch, so the shared gate gets about one branch's risk, not two sleeves' risk. With four sleeves, HRP's bisection splits the ordered list 2 and 2, so a pair that clusters stays in one branch (with three sleeves, the split is 1 and 2 and can cut a pair).

## The mechanism

- **HRP's flaw is harmless when every sleeve earns.** HRP gives more capital to sleeves with lower variance and lower correlation to the rest (López de Prado 2016). That costs return only when the quiet sleeves earn less. Here the quietest sleeve, `time-series-momentum-futures-slots` (6.5% volatility), also has the highest recorded Sharpe ratio. So HRP's tilt goes to the best sleeve, not away from it.
- **Different sources, different losers.** Trend earns from slow reaction to news, then over-reaction (Moskowitz, Ooi and Pedersen 2012). The gold-platinum gate holds risk when the price of crash risk is high, and is paid that premium (Huang and Kilic 2019). Volatility timing earns because high variance predicts more variance but not more return (Moreira and Muir 2017). Low correlation between them lets a mix have less volatility than the mean of its sleeves', with about their mean return.
- **Correlation, not only variance.** Inverse volatility (as in `futures-monthly-four-sources-invvol`) would count the two gold-platinum sleeves as two independent risks. HRP sees their correlation and gives the pair about one branch of capital, which is the diversification claim the first trial could not test with a weak sleeve in the pool.

## The sources

- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management* 42(4) (`docs/literature/hierarchical-risk-parity.md`). The weighting.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`).
- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3) (#2216, open).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios (`docs/literature/volatility-managed-portfolios.md`).
- Raffinot, T. (2018). The hierarchical equal risk contribution portfolio (#1037, open). Its cut of the dendrogram would not split a pair in any pool size; here four sleeves avoid the split.

Each member's spec splits its own backtest at its own source's date. No source gives a rule for this mix, so the portfolio's spec has no `source`, and its backtest has no split.

## What the dependency graph says

No member names an edge in `edges`, and the portfolio rests on none. `docs/tickers/` has no report for `ES`, `PL`, `GC` or the softs, so there is no section 4 to read. The claim is about how four sleeves' returns move together, so the graph neither supports nor refutes it.

## The exact rule

- Holdings: `time-series-momentum-futures-slots`, `es-gold-platinum`, `platinum-cheap-against-gold` and `volatility-managed-softs-metals`, each with the parameters of its registered spec.
- Weighting: `hrp`, over each sleeve's last 252 daily book returns, read only up to now: single-linkage clustering on the distance √(½(1 − ρ)), then recursive bisection by inverse cluster variance (`portfolio_weights.hrp_from_covariance`). A sleeve with no spread yet gets weight 0.
- Horizon: `monthly`, the horizon of every holding.
- Venue and tax: the harness's defaults (`ibkr-us-stocks` costs, UK tax, `DTB3` bills). Orders on a contract that two sleeves hold (`PL`) net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each sleeve alone on the same days.

## The result expected, and what refutes it

Expected: the two gold-platinum sleeves have the highest pairwise correlation of daily net returns (about +0.3 to +0.5), and HRP puts them in one branch. The slots sleeve takes the largest mean weight (above 0.4). Annual volatility of 6% to 9%. A net Sharpe ratio over cash of +0.50 to +0.65 from 2004-01-06, when all four trade, and a drawdown smaller than every sleeve's alone except the slots sleeve's. The verdict is likely `candidate`: the excess over buy-and-hold of 22 unadjusted futures series is likely below 0.

Refuted if, from the first day on which all four sleeves trade, the portfolio's net Sharpe ratio over cash is not higher than that of the best sleeve alone on the same days. The fix to the first trial is refuted if the book's net Sharpe ratio over cash is below that of `futures-monthly-four-sources-invvol` (+0.47 on the full run), which held a sleeve that loses to bills.
