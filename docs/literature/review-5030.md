# What Is an Information Projection?

## Citation

Frank Nielsen, École Polytechnique and Sony Computer Science Laboratories. Notices of the American Mathematical Society 65(3), March 2018. DOI 10.1090/noti1647. [What Is an Information Projection?](https://franknielsen.github.io/papers/rnoti-p321.pdf).

## Status

**planned**. #2921 reviews e-values. This geometry clarifies the direction of the reverse projection.

## Read

An AI assistant read the author-hosted Notices PDF, including geometry, examples and references on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** The direction of a divergence matters when projecting distributions onto constraints.

**Method.** Nielsen contrasts Euclidean distance with Kullback–Leibler divergence. For an exponential family the divergence equals the Bregman divergence of the log partition function with reversed natural parameters.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Affine Euclidean subspace | Unique orthogonal projection |
| Centre onto a sphere | Every boundary point minimizes distance |
| Maximum entropy under moment constraints | Projection of the uniform distribution onto the moment manifold in the stated setting |
| Likelihood in the example | Dual geometry gives a moment matching projection |

## Where the claims go beyond the evidence

**Scope.** This is mathematical exposition without trading experiments. Existence and uniqueness require assumptions on the constraint set. The bibliography lists Bauschke and Lucet, Cover and Thomas, and Goodfellow and colleagues.

## Use in this repo

**Connection.** Entropy pooling minimizes KL of new scenario weights relative to prior weights subject to views. Reverse projection for an e-value changes which argument varies. Check direction and support before transferring a formula.

**Test.** Compare prior and adjusted probabilities using `open_familyoffice/evaluation/stats/scoring.py` on future events. Enforce normalization and observable market constraints. Option prices yield risk-neutral probabilities, so evaluate those separately from physical frequencies.
