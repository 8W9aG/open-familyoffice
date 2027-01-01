# When Charts Help and Mislead — Visual Peer Effects in Stock Markets

## Citation

Jie Cao and Qiruo Zhang (Hong Kong Polytechnic), Amit Goyal (Lausanne and SFI), Ruijing Yang (Macau) and Xintong Zhan (Fudan). 11 December 2026. [SSRN preprint](https://doi.org/10.2139/ssrn.7812722). [When Charts Help and Mislead — Visual Peer Effects in Stock Markets](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7812722).

## Status

**planned**. #5056 will compare peer definitions and controls on a common panel.

## Read

On 2026-12-31, AI read the supplied SSRN PDF’s sample, chart construction, portfolio sorts and mechanism tests. It did not rerun the encoder.

## Summary

At each month-end a frozen ResNet-50 converts 20 trading days of adjusted prices and volume into 2,048 features. The authors center features across stocks and select 100 neighbors by cosine similarity. They average current excess returns equally and regress that average on the focal stock’s own return. The residual predicts next month’s return. They compare numerical chart vectors and industry links.

| Setting | Finding |
| --- | --- |
| July 1963 through December 2024 | US common stocks at $1 or above, including delisting adjustments |
| High minus low peer-return deciles | −0.51% monthly with equal weights, t = −5.36. Value weights give −0.34% |
| Six-factor monthly alpha | −0.55% equal weighted and −0.46% value weighted |
| Matched groups, joint regression | Visual only −0.123, t = −7.50. Industry only +0.157, t = 7.04 |

## Where the claims go beyond the evidence

**Visual similarity may capture another transformation.** The numerical benchmark predicts continuation. Scaling and removing the common component can change neighbors without proving an attention mechanism. The authors find opposite signs even in separate subperiods.

**The spread is gross.** Reversing the value-weighted sort leaves 34 basis points before turnover, impact and borrow. The 46 basis points are alpha. They do not increase the cash budget for execution.

## Use in this repo

**Check feasibility.** A universe of 100 firms cannot supply 100 other names. Use a larger dated panel or count a smaller peer count as a new specification. `registry/datasets/yahoo-finance.yaml` alone cannot reproduce CRSP exits.

**Test the contrast.** Freeze the encoder and compare visual-only reversal with industry-only continuation using the same liquidity filter. Include a one-day delay and borrow charges. A strategy ticket needs evidence that the comparison survives costs.
