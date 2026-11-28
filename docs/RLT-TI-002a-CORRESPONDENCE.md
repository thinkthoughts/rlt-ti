# RLT-TI-002a — Updated measurement foundation correspondence

2026-11-28. Documentation-only update to [TI-SRC-004](../sources/TI-SRC-004.md), in relation to the earlier TI-SRC-003 architecture mapping and the reported RLT-TI-001d baseline at bd06011aa5b562f8fe759064fa5f94cfc91cae2a. This is not author approval or new mathematical verification.

| Printed page | Source requirement | RLT-FRO correspondence |
|---|---|---|
| 1–3 | Shared clock, calibrated readings, characterize buffering and delays | Proposed TI-002 record with acquisition time, uncertainty, sensor geometry, units, missing data and provenance |
| 3–4 | Wearable-specific stop rule and unresolved events | TI-003–005 conditional identifiability, common-source counterexamples and physical bench gate; acceptance criteria open |
| 4 | Vary current pulses on bench and freeze calibration | Existing TI-13 model y=H+kI+e with invariant intercept, distinct exactly known currents and bounded errors. Coupling error ≤2ε/abs(I₂−I₁); separation ≥2ε/τ sufficient for ε≥0 and τ>0. Conditional mathematics, not validation of adaptive cancellation or hardware |
| 4 | Preserve mixture, estimate and residual; separately validate amplitudes | Proposed immutable provenance and calibration ID, uncertainty and residual; source labels alone cannot validate cardiac amplitude |
| 5 | S(t) unspecified; candidate margin | Earlier weighted PLV is a candidate, not current fixed definition; preserve scoped theorems |
| 5–6 | Held-out warning comparison against strongest single and two-node baselines | Proposed comparisons of HME vs best H/M/E and HM/HE/ME at comparable false-alarm rates; separately test incremental magnetic features beyond ECG, motion and timing |
| 6 | Intervention success judged independently | Future control experiments with independent failure and tolerance criteria; no efficacy result |

The stop rule applies to the proposed wearable, not every timing relationship: ECG and cue-response timing can be studied independently of magnetic attribution. Bench prerequisites include controlled excitation, reference measurements, frozen calibration, intended operating conditions, attribution/uncertainty criteria and amplitude validation. No human experiment is authorized or being commissioned.

Maintain source correspondence and public documentation as authors publish. Substantial new TI engineering and formalization deferred pending engagement, funding or explicit prioritization. RLT remains primary. No new Lean statements, RLT certificates, experiments, acceptance artifacts or Claude tasks. No new outreach sent.
