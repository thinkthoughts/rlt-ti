# RLT-TI-001 — Cross-Domain Synchronization and Measurement Correspondence
Revision 2.0 — 2026-11-26. Preliminary independent research specification.

Source: Carina Nicolosi, *True Intelligence (TI): A Cross-Domain Synchronization Observability Architecture for Human–Machine–Environment Systems*, SSRN 6636339, DOI 10.2139/ssrn.6636339. See sources/manifest.json. References below use printed pages (PDF page = printed page + 1).

## Mathematical findings

**TI-01 (§6, p.4).** For T>0 and measurable real phases, the unit-modulus complex exponential is integrable on the finite window. The integral triangle inequality bounds the absolute value of its normalized integral by 1; nonnegativity follows from modulus. The finite sampled analogue follows from the triangle inequality. Neither result proves phase extraction or sensor fidelity.

**TI-02 (§6, p.4).** For pairwise PLVs p_i in [0,1] and weights w_i >= 0 summing to 1, 0 <= sum(w_i p_i) <= 1 by termwise inequalities. Normalization alone is insufficient: weights (2,-1,0), PLVs (1,0,0) yield 2. Realization on [0,T]: H and M phases equal zero, E phase 2πt/T; integration over a full turn gives zero for both other pairs. The source lists the bound alongside normalization; this finding identifies an assumption needed to derive it, rather than asserting that the author intended negative weights. If all weights are strictly positive, S=1 implies all three PLVs are 1; zero weights can hide an unsynchronized pair. PLV=0 denotes cancellation of the mean phasor, not necessarily absence of all phase structure.

**TI-03 (§3 pp.2–3, §6 p.4).** Three uncoupled equations dφ_i/dt=ω with arbitrary constant initial phases yield constant phase differences and PLV=1. Synchronization alone cannot establish reciprocal causal influence. The proposed discrete update notation also permits functions that ignore other arguments. Coupling must be independently specified and tested.

**TI-04 (§8 p.5).** M_s=S−Scrit gives M_s>0 iff S>Scrit. This is algebra, not a viability theorem.

**TI-05 (§8 p.5).** Define a model with phases evolving equally and amplitudes fixed at 2, and a safe region requiring amplitude <=1. S=1, Scrit=1/2, M_s=1/2, yet the state is outside the safe region. A correspondence assumption between the threshold and viability is necessary. This is an independent model, not cardiovascular evidence. A scalar threshold is not generally a metric distance to a viability boundary.

**TI-06 (§9 pp.5–6).** The reciprocal-margin corrective-energy relation is explicitly a hypothesis. Specify positive margin, units, proportionality, and a measurable burden before testing. No universal divergence theorem is claimed.

**TI-07 (§10 p.6).** Xp=0, Xd=exp(−t) gives decreasing divergence for t>=0. This refutes monotonicity as a mathematical consequence of the definition, not an empirical tendency in any particular system.

**TI-08 (§14 p.7).** For a pure sinusoidal phase 2πft, timing displacement δ produces unwrapped phase error 2πfδ. Constant phase offsets leave PLV magnitude unchanged. Jitter, drift, aliasing, filtering and timestamp accuracy require distinct specifications; sub-millisecond precision alone supplies no universal phase-error tolerance.

**TI-09 (§15 p.8).** The defined coherent frequency is a spectral centroid, not in general a maximizer. Equal discrete spectral masses at 10 and 30 Hz give centroid 20 Hz, where mass is zero. An analogous continuous counterexample uses equal-width symmetric disjoint bands centered at 10 and 30. A peak estimator would be a different definition. Cross-domain mean power also requires normalization or compatible units.

**TI-10 (§§6,15 pp.4,8–9).** Require T>0, measurable phases, nonzero analytic amplitude wherever phase is used, positive spectral denominators, finite positive total coherent power and finite absolute first moment, nonzero phase delay and nonzero centroid for the characteristic scale. The paper explicitly disclaims literal wave propagation for that scale. Distinguish undefined results from zero.

**TI-11 (§15 p.9).** For N>=2 and each pair value in [0,1], network synchronization is an average of N(N−1)/2 values, hence bounded. A centroid alone does not determine a unique system phase.

**TI-12 (§§16–17 pp.9–10).** For finite event times L=min(t_fail,t_base)−t_S>0 iff t_S precedes both. Specify censoring, missing crossings, false alarms, repeated trials, comparator, threshold selection and uncertainty before claiming predictive benefit. Section 17 requires consistent performance; a single positive lead time is insufficient.

**TI-13 (independent extension; later LinkedIn proposal).** For Y_k=H+βu_k, k=1,2, known distinct inputs and invariant H and β imply unique β=(Y2−Y1)/(u2−u1), H=Y1−βu1. Passive additive measurements alone admit H'=H+g, I'=I−g. Changing transmission timing must actually change the relevant known input; physiological/environmental invariance is an experimental assumption. This is not a transcription of the preprint.

**TI-14 (independent extension).** With additive errors |e_k|<=ε, the two-condition slope estimate differs from β by at most 2ε/|u2−u1|. This bound assumes exact inputs and invariant H and β. It does not cover input uncertainty or confounding.

## Verification boundary
Analytical arguments above are independent mathematical work. Python checks reproduce finite examples and grids, not universal proofs. No Lean execution or RLT kernel certificate has been performed. Physical coupling, clinical performance, hardware safety, magnetometry sensitivity and predictive validity remain open. Later LinkedIn protocol details are separate from this pinned preprint. No human experiment is authorized by this specification.
