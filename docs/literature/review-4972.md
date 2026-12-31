# The Limits of AI Trading

## Citation

Winston Wei Dou and Itay Goldstein, University of Pennsylvania, and Zigang Li and Liyan Yang, University of Toronto. [NBER Working Paper 36170](https://www.nber.org/papers/w36170), December 2026. [The Limits of AI Trading](https://www.aeaweb.org/conference/2027/program/paper/fF49z6ST#page=1).

## Status

**planned**. #5060 examines shared information across strategies.

## Read

An AI assistant read the NBER abstract and the 31 October 2026 conference manuscript, including propositions 3–5. The NBER PDF returned HTTP 403. Version differences remain possible on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** A learner can infer equilibrium prices correctly and still earn less than a naive investor who observes private information.

**Method.** Atomistic learners use stateless tabular Q-learning with Boltzmann exploration. Actions map prices and signals to demand. Reward equals quantity times excess payoff less a quadratic trading cost. Aggregate demand clears random supply against humans with different reasoning depths.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Convergence under the model assumptions | Average demand approaches the rational benchmark despite learning differences. Individual trades can differ |
| Propositions 4–5 assumptions | No private AI signal, equal cost coefficient γ and sophisticated human reasoning depth tending to infinity |
| Supply standard deviation above ψσᵥ/(2γ) | Naive humans outperform at every positive human signal noise level. ψ denotes total human mass and σᵥ payoff volatility |
| Supply standard deviation below ψ_cσᵥ/(2γ) | AI beats naive humans only between two human signal noise thresholds. ψ_c denotes naive human mass |

## Where the claims go beyond the evidence

**Conditional results.** These sufficient regimes leave intermediate supply volatility unresolved by those propositions. The proof does not imply identical orders, measurable crash risk or universal losses on market data.

## Use in this repo

**Connection.** `docs/soundness.md` motivates separating strategy evidence from shared market exposure. Similar prices can produce correlated strategies even when training seeds differ.

**Test.** Compare price-only learners with a matched benchmark and a learner receiving an independently dated signal. Report residual correlation, simultaneous exits and net returns across seeds. Keep simulated signal precision separate from observed market volatility.
