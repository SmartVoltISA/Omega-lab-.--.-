# Ω — Sweep of degree-dependent interaction feedback

Date: 2026-12-26

## Question
How does the strength and direction of degree-dependent interaction feedback affect relation distribution under a fixed shared capacity?

## Model
- 30 identical entities; undirected, non-self relations.
- Shared relation capacity K = 75.
- 3,000 steps per run; 30 seeds for each feedback exponent.
- Existing relation strength decays by factor 0.998; relations below 0.015 are removed.
- Repeated interaction strengthens an existing relation by 0.08, capped at 1.
- New relation strength = 0.10.
- At full capacity, a new relation replaces the weakest existing relation if the weakest strength is below 0.10.
- Endpoint selection probability is proportional to (degree + 1)^alpha.

Interpretation of alpha:
- alpha < 0: lower-degree entities receive greater selection probability.
- alpha = 0: uniform selection.
- alpha > 0: higher-degree entities receive greater selection probability.

## Results (30 runs per alpha)

| alpha | Mean degree SD | Mean degree Gini | Mean max degree | Mean isolated entities |
|---:|---:|---:|---:|---:|
| -0.50 | 1.6034 | 0.1772 | 8.60 | 0.00 |
| 0.00 | 1.9240 | 0.2130 | 9.33 | 0.10 |
| 0.25 | 2.2115 | 0.2454 | 10.17 | 0.17 |
| 0.50 | 3.0280 | 0.3349 | 12.20 | 1.30 |
| 0.75 | 4.4830 | 0.4947 | 15.13 | 5.50 |
| 1.00 | 5.2023 | 0.5642 | 15.60 | 9.47 |
| 1.50 | 5.5989 | 0.5813 | 13.03 | 15.03 |
| 2.00 | 5.6890 | 0.5806 | 12.77 | 16.07 |

## Observations
- Degree inequality increases as alpha rises from 0 to 1.5, then changes little between 1.5 and 2.
- The number of isolated entities rises sharply for alpha >= 0.75.
- Negative feedback (alpha = -0.5) produces a more even degree distribution than uniform selection in this model.
- Strong positive feedback concentrates relations among fewer entities, leaving more entities isolated.

## Limits
The feedback law is explicitly imposed. These results do not prove that natural systems use degree-dependent selection or that this is a universal transition. They show the consequences of this rule under the stated finite-capacity model.

## Conclusion
Within this simulation, positive feedback produces a transition toward highly unequal relation distributions, while negative feedback tends to distribute relations more evenly. The strongest positive feedback does not indefinitely increase the maximum degree; instead, more entities become isolated and the system's finite relation budget becomes concentrated.
