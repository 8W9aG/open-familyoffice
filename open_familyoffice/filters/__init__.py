"""Causal estimators for strategies to use in place of fixed windows (#3787).

Each one reads only values up to the time of its output. The tests change every later value and
check that no output moves.

- :mod:`~open_familyoffice.filters.kalman`: a regression whose coefficients drift, such as a
  hedge ratio or a market beta. With only a constant, it is an adaptive mean.
- :mod:`~open_familyoffice.filters.shrinkage`: noisy estimates of many units, shrunk toward
  their pooled mean.
- :mod:`~open_familyoffice.filters.har`: a variance forecast from the day, week and month.

``papers/causal-filters/README.md`` compares each with its fixed-window equivalent.
"""
