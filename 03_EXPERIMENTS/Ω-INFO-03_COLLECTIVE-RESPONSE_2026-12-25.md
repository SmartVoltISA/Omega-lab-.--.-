# Ω-INFO-03 — Collective response of a coupled network to periodic probes

- Date: 2026-12-25
- Status: **COMPUTATIONAL OBSERVATION — TOY MODEL ONLY**
- Code: `03_EXPERIMENTS/omega_info_03.py`
- Raw output: generated locally as `omega_info_03_raw.csv` by running the script; not committed in this snapshot.
- Repetitions: 30 seeds per condition (12000–12029)
- This is a nonlinear network model with abstract channels, not a model of atomic spectra or real material response.

## Question

Can interactions between elements change the aggregate input-output response of a group to an external periodic probe, compared with the uncoupled baseline?

## Protocol

- 40 nodes, 4 abstract channels.
- Undirected random graph with edge probability 0.12; adjacency rows normalized by degree.
- Node gains independently sampled from Uniform(0.7, 1.3).
- State update uses a saturating nonlinearity `tanh`.
- External sinusoidal probe is applied to channel 0 only, amplitude 0.2.
- Coupling strengths: 0, 0.15, 0.35, 0.60.
- Probe frequencies: 0.02, 0.05, 0.10, 0.20 cycles per step.
- 1200 time steps; first 400 discarded as transient.
- Aggregate response is the mean channel-0 state across nodes.
- Response amplitude is estimated by projection onto sine and cosine at the probe frequency.
- 30 independent graph/gain seeds per condition.

## Results

Mean response amplitude (30 seeds):

| Coupling | 0.02 | 0.05 | 0.10 | 0.20 |
|---:|---:|---:|---:|---:|
| 0.00 | 0.4684 | 0.4186 | 0.3165 | 0.1962 |
| 0.15 | 0.6023 | 0.4992 | 0.3290 | 0.1856 |
| 0.35 | 0.7779 | 0.5738 | 0.3178 | 0.1694 |
| 0.60 | 0.8875 | 0.3807 | 0.1810 | 0.1024 |

Mean absolute aggregate response:

| Coupling | 0.02 | 0.05 | 0.10 | 0.20 |
|---:|---:|---:|---:|---:|
| 0.00 | 0.3021 | 0.2691 | 0.1967 | 0.1217 |
| 0.15 | 0.3916 | 0.3199 | 0.2131 | 0.1187 |
| 0.35 | 0.5150 | 0.3692 | 0.1984 | 0.1097 |
| 0.60 | 0.5947 | 0.4878 | 0.6489 | 0.6863 |

## Interpretation

1. Coupling changes the aggregate response; the effect depends strongly on probe frequency.
2. At low probe frequency, stronger coupling increases measured response amplitude.
3. At higher probe frequencies, stronger coupling can reduce the periodic component even while mean absolute response becomes large.
4. This divergence at coupling 0.60 is a warning: the system may be entering a nonlinear/saturated or biased-response regime. Amplitude alone is insufficient.
5. The model demonstrates that interactions can alter a group's response profile. It does **not** establish that a group has a stable emergent identity or that this mechanism describes matter.

## Limitations and controls still required

- The model is abstract and dimensionless.
- The update is nonlinear and phenomenological.
- A full isolated-node baseline with identical node gains must be computed explicitly, not inferred only from coupling=0.
- Need compare graph topology against degree-preserving rewiring and shuffled node gains.
- Need inspect mean signed output, phase lag, transient decay, stability and channel cross-talk.
- Need vary probe amplitude to distinguish linear response from saturation.
- No physical energy accounting is implemented; no conservation claim is made.

## Decision

**Narrowly supported in this toy model:** network coupling changes the aggregate frequency-dependent response of the group.

**Not established:** a collective response that is robust, uniquely attributable to organization, or physically equivalent to an atom's spectrum.

## Next

Ω-INFO-04: add matched uncoupled-node and degree-preserving shuffled-graph controls; measure gain, phase, mean offset, harmonics, cross-channel response and stability across probe amplitudes. Define in advance what counts as a collective response beyond the sum of individual responses.
