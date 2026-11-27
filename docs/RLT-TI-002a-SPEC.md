# RLT-TI-002a — Measurement Package and Frame Architecture (preliminary specification)

Revision 0.1 — 2026-11-27. Proposed with audit RLT-TI-001a (branch `rlt-ti-001a`). **Specification only — implementation starts in a later, separately approved milestone.**

Leading specification: Carina Nicolosi, *Why True Intelligence*, November 25, 2026 (SHA-256 `9d6978c9…dedf38d0`; registered in `sources/why-true-intelligence.json`), especially printed p.2 ("A wearable that works in real time") and p.3 ("Real time has limits"). Secondary: SSRN 6636339 §14 (A p.7–8). The architecture and its eleven fields are the author's; typing, encodings and rules marked **[proposal]** are ours and remain open for her review.

Provenance tags used below: **[N]** = stated in the November document; **[A]** = stated in the April preprint; **[proposal]** = independent engineering proposal; **[decision]** = open choice to be settled before implementation.

---

## 1. Scope and staging

| Stage | Content | Gate |
|---|---|---|
| **002a** (next milestone) | Package schema, typed validation, unit validation, sequence-gap detection, immutable content-addressed raw store, session and sensor registries, synthetic/physical split, negative tests | all §9 acceptance tests pass; decisions D-1…D-6 settled |
| 002b | Clock correction (delay, drift, uncertainty), fixed-time frame construction, measured / carried-forward / missing states, frame provenance | D-7…D-12 settled |
| 002c | Event labels with confidence; rolling windows with provenance; window-level "undefined" outputs | D-13…D-16 settled; relationship measures specified per pair (audit A-15, A-17) |

Relationship measures (PLV, coherence, S(t), margins, lead time) lie outside 002: the November document leaves S(t) undefined (N p.3), and 002 builds the record they will consume.

## 2. The measurement package — eleven fields [N]

"Every reading from every node arrives as one measurement package with eleven fields" (N p.2). Field names are kept in the author's order and wording; types are proposals.

| # | Author's field [N] | Proposed name | Proposed type [proposal] | Validation [proposal] |
|---|---|---|---|---|
| 1 | session ID | `session_id` | string, registered | exists in session registry |
| 2 | node role | `node_role` | enum `human` · `machine` · `environment` | equals the role registered for `sensor_id` |
| 3 | sensor ID | `sensor_id` | string, registered | exists in sensor registry for the session |
| 4 | sample number | `sample_number` | unsigned 64-bit integer | per (session, sensor): sequence rules §4 |
| 5 | acquisition timestamp | `acquisition_timestamp` | signed 64-bit integer, nanoseconds **in the sensor's own clock domain** | finite; clock domain from sensor registry |
| 6 | measurement type | `measurement_type` | string from a versioned vocabulary | allowed for the sensor; fixes the expected unit and axis |
| 7 | measured value | `measured_value` | decimal string (exact) or IEEE-754 binary64 **[decision D-2]** | finite; NaN and ±∞ rejected |
| 8 | unit | `unit` | SI symbol from a closed vocabulary | dimensionally equal to the unit fixed by `measurement_type` |
| 9 | GPS latitude | `gps_latitude` | decimal degrees, nullable | in [−90, 90] when present |
| 10 | GPS longitude | `gps_longitude` | decimal degrees, nullable | in [−180, 180) when present |
| 11 | GPS fix timestamp | `gps_fix_timestamp` | signed 64-bit ns, nullable, GNSS clock domain | present exactly when latitude and longitude are present |

Units at first light [N p.1]: cardiac voltage in volts (V), device current in amperes (A), magnetic flux density in teslas (T).

**Package identity [proposal].** `package_id = SHA-256(canonical encoding of the eleven fields)`. The canonical encoding is fixed by D-1. Ingest metadata (receive time, transport, ingest software version) is stored **beside** the package, in a separate ingest record that references `package_id`, so that the eleven fields stay exactly as received.

## 3. Registries [proposal]

These carry everything the eleven fields reference and keep the package itself unchanged.

**Session registry**: `session_id`; `record_origin` ∈ {`synthetic`, `bench`, `phantom`, `human`}; for `synthetic`, generator name, version, commit and seed; operator; start and end; consent and ethics reference (required for `human`; **no human sessions are authorized by this specification**); GPS policy (`absent`, `coarse`, `full`).

**Sensor registry** (per session, versioned): `sensor_id`; `node_role`; allowed `measurement_type` values; nominal sample rate; clock domain; axis and orientation for vector sensors; calibration record reference.

**Calibration records** (versioned, immutable): gain and offset with uncertainty; delay model; drift model; validity interval; how each was measured.

Synthetic and physical records stay apart by construction: `record_origin` lives in the session registry, every downstream frame and window inherits it, and a window mixing origins is refused. Synthetic data is labelled as computational evidence in every report.

## 4. Ingest step 1 — collect and check [N]

"Every package is received and checked for complete fields, valid units, and sequential sample numbers. Gaps are flagged, not hidden." (N p.2)

Each package receives exactly one ingest status [proposal]:

| Status | Condition |
|---|---|
| `accepted` | all field and registry checks pass and the sample number is the expected next value |
| `accepted_after_gap` | as above, with sample number > expected; a gap record is written for the missing range |
| `rejected_incomplete` | any of fields 1–8 absent, or GPS fields partially present |
| `rejected_type` | a field fails its type or range rule |
| `rejected_unit` | `unit` differs from the unit fixed by `measurement_type` / sensor registry |
| `rejected_unregistered` | unknown session, sensor, role or measurement type |
| `duplicate` | identical `package_id` already stored (idempotent re-delivery) |
| `conflict` | same (session, sensor, sample_number) with a different `package_id` |
| `out_of_order` | sample number < expected and no stored package at that number |
| `sequence_reset` | sample number returns to the sensor's initial value **[decision D-4]** |

Rejected packages are stored as received, with their status, and remain excluded from frames. Gap records list (session, sensor, first missing, last missing) and are themselves immutable.

## 5. Immutable originals [N]

"Every frame links back to the raw packages it came from, and those packages are never altered." (N p.2)

[proposal] Append-only, content-addressed store keyed by `package_id`. Writes are idempotent; updates and deletes are unavailable through the API. A per-session Merkle root over package IDs in ingest order is published at session close, so later readers can verify that the stored set is complete and unaltered. Corrections are new records that reference what they correct.

## 6. Clock correction — 002b [N]

"Each timestamp is adjusted for that sensor's known delay and clock drift, so it reflects when the event happened." (N p.2) "Each sensor's delay must be known, or lead and lag values lose their meaning." (N p.3)

[proposal] Affine model per sensor and calibration interval:

  t_ref = a + (1 + r)·t_sensor − d

with offset a, fractional drift r and acquisition delay d, each with standard uncertainty. The corrected time and its uncertainty σ_t are stored in a **derived** record `(package_id, calibration_id, t_ref, σ_t)`; the original timestamp is kept. The inverse map (reference time → sensor time) is required to place frame boundaries in each sensor's clock and must be strictly monotone (1 + r > 0).

Audit link: a constant residual offset is invisible to PLV and S(t) (RLT-TI-001a A-10, Lean `plvDisc_offset_invariant`), so delay and drift are validated against an independent reference (e.g. an injected marker visible to all sensors), never inferred from synchronization outputs.

## 7. Frames — 002b [N]

"The timeline is divided into fixed, equal steps. Each frame holds every node's reading for that moment, marked as measured, carried forward, or missing. No values are invented." (N p.2)

[proposal] Frame k covers the half-open interval [t₀ + kΔ, t₀ + (k+1)Δ) in reference time. For each registered (sensor, measurement type) channel, the frame holds one cell:

| Cell state [N] | Content [proposal] |
|---|---|
| `measured` | the package(s) whose corrected time falls in the interval: value(s), `package_id`(s), t_ref, σ_t |
| `carried_forward` | the most recent earlier measured value, its `package_id`, and its **age** (frame time − its t_ref); allowed only while age ≤ the channel's hold limit |
| `missing` | no value; reason ∈ {`gap`, `beyond_hold_limit`, `before_first_sample`, `rejected_only`} |

Carried-forward values are labelled as such and keep their original package reference; interpolation is outside this specification, consistent with "no values are invented". Frame records list every contributing `package_id`, the calibration IDs used, the frame-builder version, and a frame hash.

## 8. Event labels and windows — 002c [N]

Event labels [N p.2, step 4; p.2 level 2]: source ∈ {`heart`, `device`, `environment`, a stated combination, `unresolved`}, with a confidence and "the device's running estimate of its own contribution". [proposal] Each label records method name and version, the frames it was computed from, the confidence definition it uses, and the measured device current it relied on. `unresolved` is a first-class result (audit A-14).

Rolling windows [N p.2, step 5]: "Over rolling windows of recent frames, relationship measures are calculated and attached to the current frame." [proposal] A window record lists its frame range, length, step, the fraction of cells per channel in each state, and the measure definitions and versions. When a measure's definedness conditions fail (too few measured cells, zero amplitude, single segment for coherence, N < 2), the output is `undefined` with a reason — a state distinct from 0 (audit A-07, A-15).

Every output carries its uncertainty [N p.3].

## 9. Acceptance tests for 002a [proposal]

Positive: valid synthetic sessions for all three node roles ingest as `accepted`; re-ingesting the same bytes yields `duplicate` with the store unchanged; the session Merkle root reproduces from the stored packages.

Negative (each must produce the named status and leave the store's accepted set unchanged):

1. each of fields 1–8 missing → `rejected_incomplete` (8 tests);
2. latitude without longitude, or GPS position without fix time → `rejected_incomplete`;
3. `unit` = `mT` where the vocabulary requires `T`, and `V` on a current channel → `rejected_unit` (D-3 decides whether prefixed units are canonicalized or rejected);
4. NaN, +∞, −∞ measured values → `rejected_type`;
5. latitude 90.000001, longitude 180 → `rejected_type`;
6. unknown sensor, and a sensor registered as `machine` sending `node_role = human` → `rejected_unregistered`;
7. sample numbers 1, 2, 4 → third is `accepted_after_gap` with gap record [3, 3];
8. sample numbers 1, 2, 2 with different content → `conflict`;
9. sample numbers 1, 3, 2 → `out_of_order` for 2 after the gap record for 2 exists (D-5 decides whether a late arrival closes the gap);
10. attempt to modify or delete a stored package through the API → refused;
11. a byte-level edit of a stored package on disk → detected by hash verification;
12. a window mixing `synthetic` and `bench` sessions → refused;
13. run under `python -O` (if Python) → the test suite fails closed (audit A-03).

## 10. Decisions required before implementation

| ID | Decision | Who |
|---|---|---|
| D-1 | Canonical encoding for hashing (canonical JSON with fixed number formatting, or deterministic CBOR) | engineering |
| D-2 | Measured value representation: exact decimal string or binary64 | engineering, with author |
| D-3 | Unit vocabulary: SI base symbols only, or prefixed units with canonical conversion | author + engineering |
| D-4 | Sample-number semantics: start value, wrap-around, reset on reboot | author (device behaviour) |
| D-5 | Late arrivals: accept into a closed gap or keep as `out_of_order` | engineering |
| D-6 | Vector magnetometer: one package per axis via `measurement_type` (keeps eleven fields), or a vector value (changes the field definition) | **author** |
| D-7 | Reference clock and how sensor clocks are compared to it | author + engineering |
| D-8 | Delay and drift models and their measurement procedure | engineering, bench |
| D-9 | Frame step Δ and t₀ | author (research question) |
| D-10 | Several packages from one channel in one frame: keep all, or select one by a stated rule | author |
| D-11 | Hold limit per channel for `carried_forward` | author |
| D-12 | GPS fix timestamp clock domain and its relation to the reference clock | engineering |
| D-13 | Attribution confidence: definition and calibration | author + magnetometry collaborator |
| D-14 | Window lengths and steps per measure | author (research question) |
| D-15 | Per-pair relationship measure, band and locking ratio (audit A-17) | author |
| D-16 | Uncertainty representation (standard uncertainty, intervals, or distributions) | engineering |

## 11. Boundaries

The schema and software establish a traceable record. They establish neither attribution performance, synchronization meaning, viability nor clinical value. Physical validation follows the gates in audit §7. GPS data is optional in bench design and protected in any real deployment. Carina Nicolosi remains the author of the TI architecture and of the eleven-field package and frame algorithm specified here.
