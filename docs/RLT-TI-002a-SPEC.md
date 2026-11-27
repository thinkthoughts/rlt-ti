# RLT-TI-002a — Measurement Record Architecture (preliminary specification)

Revision 0.2 — 2026-11-27 (RLT-TI-001b). Revision 0.1 was proposed with audit RLT-TI-001a. **Specification only; measurement software implementation starts in a later, separately approved milestone.**

Leading specification: Carina Nicolosi, *Why True Intelligence*, November 25, 2026 (SHA-256 `9d6978c95329a32243e09f78f8df8de14c26c34807301bf339c5c4e9dedf38d0`; `sources/why-true-intelligence.json`), printed pp.2–3 (PDF pp.3–4). Secondary: SSRN 6636339 §14 (printed pp.7–8). The architecture, the eleven-field measurement package and the six-step frame algorithm are the author's. Every typing, encoding, storage and identity rule marked **[proposal]** is an independent engineering proposal awaiting her review; none carries her approval.

Tags: **[N]** stated in the November document · **[A]** stated in the April preprint · **[proposal]** independent proposal · **[decision]** open choice.

### Changes from revision 0.1
- Separates five record layers: received bytes, ingest events, parse outcomes, canonical validated packages, derived records (§3).
- Retains rejected and malformed deliveries without requiring canonicalization (§4.3).
- Distinguishes repeated delivery of identical bytes, equivalent re-encodings, and conflicting content (§5).
- Separates prevention of modification from tamper evidence, and adds independently retained session commitments (§6).
- Requires explicit version references to registries and calibration records in every record that depends on them (§7).
- Adds an eleven-field traceability matrix across all layers (§8).
- Marks D-6 and D-11 as provisional engineering proposals pending author review (§12).

---

## 1. Scope and staging

| Stage | Content | Gate |
|---|---|---|
| **002a** | Record layers L0–L3, ingest outcomes, canonical packages, append-only store with tamper evidence, session commitments, registries with version references, synthetic/physical separation, acceptance tests | §11 tests pass; decisions D-1…D-6 settled |
| 002b | Clock correction (delay, drift, uncertainty), fixed-time frames, measured / carried-forward / missing states, frame provenance | D-7…D-12 settled |
| 002c | Event labels with confidence and `unresolved`; rolling windows; outputs with `undefined` state and uncertainty | D-13…D-16 settled; per-pair measures specified (TI-16) |

Relationship measures (PLV, coherence, S(t), margins, lead time) lie outside 002. The November document leaves S(t) undefined (N p.3); 002 builds the record they will consume.

## 2. The eleven source-defined fields [N]

"Every reading from every node arrives as one measurement package with eleven fields: session ID, node role, sensor ID, sample number, acquisition timestamp, measurement type, measured value, unit, GPS latitude, GPS longitude, and GPS fix timestamp." (N printed p.2)

Field order and wording are the author's. Proposed names and types:

| # | Author's field [N] | Name [proposal] | Type [proposal] | Validation [proposal] |
|---|---|---|---|---|
| 1 | session ID | `session_id` | string, registered | exists in the session registry version in force |
| 2 | node role | `node_role` | `human` · `machine` · `environment` | equals the role registered for `sensor_id` |
| 3 | sensor ID | `sensor_id` | string, registered | exists in the sensor registry version for the session |
| 4 | sample number | `sample_number` | unsigned 64-bit | sequence rules §5 |
| 5 | acquisition timestamp | `acquisition_timestamp` | signed 64-bit ns, sensor's own clock domain | finite; clock domain from sensor registry |
| 6 | measurement type | `measurement_type` | versioned vocabulary | allowed for the sensor; fixes unit and axis |
| 7 | measured value | `measured_value` | exact decimal string or binary64 [decision D-2] | finite |
| 8 | unit | `unit` | closed SI vocabulary | equals the unit fixed by `measurement_type` [decision D-3] |
| 9 | GPS latitude | `gps_latitude` | decimal degrees, optional | [−90, 90] |
| 10 | GPS longitude | `gps_longitude` | decimal degrees, optional | [−180, 180) |
| 11 | GPS fix timestamp | `gps_fix_timestamp` | signed 64-bit ns, GNSS clock domain, optional | present exactly when position is present |

First-light units [N p.1]: volts (cardiac voltage), amperes (device current), teslas (magnetic flux density).

## 3. Record layers and identities [proposal]

| Layer | Record | Identity | Created for | Mutable? |
|---|---|---|---|---|
| **L0** | Received bytes — one delivery unit exactly as it arrived | `received_id = SHA-256(bytes)` | every delivery, including unparseable ones | never |
| **L1** | Ingest event — one delivery attempt | `event_id = SHA-256(canonical event record)`; each event includes `prev_event_id` (hash chain per session) | every delivery, including repeats | never |
| **L2** | Parse outcome — the eleven fields as extracted, or a parse error | `parse_id = SHA-256(received_id ‖ parser version ‖ outcome)` | every L0 record | never; a new parser version adds a new L2 record |
| **L3** | Canonical validated package | `package_id = SHA-256(canonical encoding of the eleven fields)` [decision D-1] | L2 outcomes that parse and validate | never |
| **L4** | Derived records — corrected times, frames, labels, windows | content hash, with references to inputs | 002b, 002c | never; recomputation adds new records |

Two identities are kept apart on purpose:

- **`received_id`** identifies *what arrived*: the original bytes, including encoding details, whitespace and malformed content. It is the identity of the original measurement as delivered.
- **`package_id`** identifies *what was measured*: the eleven field values in canonical form. Equal `package_id`s mean equal measurements, whatever their encodings.

Every L3 package records the `received_id`(s) it was derived from; every L1 event records the `received_id` it delivered. A reader can therefore return from any frame to the canonical package, from the package to every byte sequence that carried it, and from those bytes to every delivery event.

## 4. Ingest [N step 1]

"Every package is received and checked for complete fields, valid units, and sequential sample numbers. Gaps are flagged, not hidden." (N p.2)

### 4.1 Order of operations [proposal]

1. Store L0 bytes (idempotent by `received_id`).
2. Append an L1 event referencing `received_id`, with transport, receive time (ingest clock), ingest software version, and the session- and sensor-registry versions in force (§7).
3. Parse into L2.
4. Validate (§2, registries, sequence) and, when valid, canonicalize into L3.
5. Record the outcome on the L1 event's successor record (outcomes are appended, never edited into the event).

Steps 1–2 complete before any parsing, so every delivery is retained even when parsing fails.

### 4.2 Outcomes

| Outcome | Layer reached | Condition |
|---|---|---|
| `accepted` | L3 | valid; sample number is the expected next value |
| `accepted_after_gap` | L3 | valid; sample number above expected; a gap record covers the missing range |
| `duplicate_delivery` | L1 | identical bytes already received (`received_id` seen) |
| `duplicate_package` | L3 link | different bytes, identical canonical package (`package_id` seen) |
| `conflict` | L2 | same (session, sensor, sample number) as a stored package, different `package_id` |
| `out_of_order` | L2 | sample number below expected with no stored package at that number [decision D-5] |
| `sequence_reset` | L2 | sample number returns to the sensor's initial value [decision D-4] |
| `rejected_malformed` | L0, L1, L2 (error) | bytes do not parse into the eleven fields |
| `rejected_incomplete` | L2 | a required field is absent, or GPS fields partially present |
| `rejected_type` | L2 | a field fails its type or range rule (including NaN, ±∞) |
| `rejected_unit` | L2 | unit differs from the unit fixed by measurement type and sensor registry |
| `rejected_unregistered` | L2 | unknown session, sensor, role or measurement type |

### 4.3 Retention of rejected and malformed deliveries

Rejected deliveries keep their L0 bytes, L1 event and L2 outcome (with the parse or validation error). Retention never depends on successful parsing or canonicalization: a delivery that is not even valid UTF-8 or JSON is still an L0 record with an L1 event. Rejected records are excluded from frames and remain available for audit. Gap records — (session, sensor, first missing, last missing, detecting event) — are themselves append-only.

## 5. Repeated deliveries and sequence semantics [proposal]

| Situation | Result |
|---|---|
| Same bytes delivered twice | one L0 record; two L1 events; second outcome `duplicate_delivery` |
| Same measurement re-encoded (e.g. key order, whitespace) | two L0 records; one L3 package linked to both `received_id`s; second outcome `duplicate_package` |
| Same sample number, different values | both L0 and L2 retained; second outcome `conflict`; neither silently replaces the other |
| Late arrival into a recorded gap | outcome per decision D-5; the gap record stays and a closing record may reference it |

## 6. Storage guarantees: prevention and evidence [proposal]

Two different properties are specified and tested separately.

**Prevention of modification (application level).** The storage interface offers append and read only: no update, overwrite or delete operation exists for L0–L4. This prevents modification through the software. It is an access-control property of the interface and of deployment permissions; an operator with direct storage access can still change bytes. Write-once (WORM) media or object-lock storage, where used, extend prevention to the storage layer [decision D-17].

**Tamper evidence.** Any change to stored records is detectable:
- each record is addressed by its SHA-256, so a changed record no longer matches its identity;
- L1 events form a per-session hash chain (`prev_event_id`), so removal, insertion or reordering of events is detectable;
- at session close, a **session commitment** is computed: the head of the event chain, a Merkle root over the ordered `received_id`s, a Merkle root over `package_id`s, the count of each outcome, and the hashes of the registry and calibration versions used.

**Independently retained commitments.** Tamper evidence holds only against a commitment the store's operator cannot later rewrite. Each session commitment is therefore published to at least one location outside the store's control — for example a signed tag in a separate repository, a trusted timestamping service, or a copy held by a collaborator [decision D-18]. Verification recomputes the commitment from the store and compares it with the retained copy.

## 7. Registries, calibration and explicit version references [proposal]

All registries and calibration records are append-only and versioned; each version has a content hash.

- **Session registry**: `session_id`; `record_origin` ∈ {`synthetic`, `bench`, `phantom`, `human`}; for `synthetic`, generator, version, commit and seed; operator; consent and ethics reference (required for `human`; this specification authorizes no human session); GPS policy.
- **Sensor registry**: `sensor_id`, `node_role`, allowed measurement types, nominal rate, clock domain, axis and orientation, calibration record reference.
- **Calibration records**: gain and offset with uncertainty, delay model, drift model, validity interval, measurement procedure.

Every record that depends on one of these carries its exact version hash: L1 events name the session- and sensor-registry versions used for validation; L4 corrected times name the calibration version; frames and windows name the builder version and every registry and calibration version they used. A record never refers to "the current" registry.

Synthetic and physical records stay apart: `record_origin` is fixed in the session registry, inherited by every derived record, and a window mixing origins is refused. Synthetic results are reported as computational evidence.

## 8. Eleven-field traceability matrix [proposal]

| # | Field [N] | L0 | L2 | L3 canonical | Used in validation | Carried into frames (002b) | Carried into windows (002c) |
|---|---|---|---|---|---|---|---|
| 1 | session ID | as received | extracted | `session_id` | session registry version | frame header | window header |
| 2 | node role | as received | extracted | `node_role` | must match sensor registry | per cell | per channel |
| 3 | sensor ID | as received | extracted | `sensor_id` | sensor registry version | cell key | channel key |
| 4 | sample number | as received | extracted | `sample_number` | sequence, gap, conflict | via `package_id` reference | via frame references |
| 5 | acquisition timestamp | as received | extracted | `acquisition_timestamp` | finiteness, clock domain | original kept; corrected time in L4 with calibration version | via frames |
| 6 | measurement type | as received | extracted | `measurement_type` | vocabulary, sensor registry | cell key | channel key |
| 7 | measured value | as received | extracted | `measured_value` | finiteness, representation | cell value with state | inputs to measures |
| 8 | unit | as received | extracted | `unit` | vocabulary, dimension | cell unit | measure units |
| 9 | GPS latitude | as received | extracted | `gps_latitude` | range, completeness | optional, under GPS policy | optional |
| 10 | GPS longitude | as received | extracted | `gps_longitude` | range, completeness | optional, under GPS policy | optional |
| 11 | GPS fix timestamp | as received | extracted | `gps_fix_timestamp` | completeness, clock domain | optional, under GPS policy | optional |

No field is dropped, merged or renamed between layers; derived values live in separate L4 records beside the originals.

## 9. Clock correction — 002b [N step 2]

"Each timestamp is adjusted for that sensor's known delay and clock drift, so it reflects when the event happened." (N p.2) [proposal] Affine model per sensor and calibration version: t_ref = a + (1 + r)·t_sensor − d, each parameter with standard uncertainty; the strictly monotone inverse places frame boundaries in sensor time. Corrected times are L4 records `(package_id, calibration_version, t_ref, σ_t)`; the original timestamp stays in L3. A constant residual offset is invisible to PLV and S(t) (Lean `plvDisc_offset_invariant`), so delay and drift are validated against an independent timing reference.

## 10. Frames, labels and windows — 002b/002c [N steps 3–6]

Frame k covers [t₀ + kΔ, t₀ + (k+1)Δ) in reference time. Each registered channel holds one cell: `measured` (packages in the interval, with `package_id`s, t_ref, σ_t), `carried_forward` (latest earlier measured value with its `package_id` and age, within the hold limit [D-11]), or `missing` (reason: `gap`, `beyond_hold_limit`, `before_first_sample`, `rejected_only`). No interpolation: "No values are invented." (N p.2)

Event labels: source ∈ {`heart`, `device`, `environment`, a stated combination, `unresolved`} with a defined confidence [D-13]; `unresolved` is a first-class outcome. Channel identity (sensor, node role) and source identity (label) are separate fields: an environment-registered magnetometer channel can carry cardiac, device and ambient contributions (Lean `mixed_channel_self_lock`, TI-15).

Windows: frame range, length and step, cell-state fractions per channel, measure definitions and versions. When definedness conditions fail, the output is `undefined` with a reason — distinct from 0 (Lean `plvOpt`, `plvWindowOpt`, `snetOpt`, `leadTimeOpt`). Every output carries uncertainty (N p.3).

## 11. Acceptance tests for 002a [proposal]

Positive: valid synthetic sessions for all three node roles reach L3 `accepted`; the session commitment recomputes from storage and matches the independently retained copy.

Negative (each produces the named outcome and leaves earlier records unchanged):

1. undecodable bytes (invalid UTF-8) → L0 + L1 retained, `rejected_malformed`;
2. syntactically broken encoding → `rejected_malformed`, bytes retained;
3. each of fields 1–8 missing → `rejected_incomplete` (8 tests);
4. latitude without longitude; position without fix time → `rejected_incomplete`;
5. unit `mT` where `T` is required; `V` on a current channel → `rejected_unit`;
6. NaN, +∞, −∞ → `rejected_type`; latitude 90.000001, longitude 180 → `rejected_type`;
7. unknown sensor; `machine` sensor sending `node_role = human` → `rejected_unregistered`;
8. identical bytes twice → one L0, two L1, `duplicate_delivery`;
9. same measurement with reordered keys → two L0, one L3, `duplicate_package`;
10. sample numbers 1, 2, 4 → `accepted_after_gap`, gap [3, 3];
11. sample 2 twice with different values → `conflict`, both retained;
12. an update or delete call → absent from the interface;
13. one byte changed in stored L0 → identity mismatch detected;
14. one L1 event removed or reordered → hash chain break detected;
15. store altered and its internal commitment recomputed → mismatch with the independently retained commitment;
16. a record referring to a registry version absent from the registry → refused;
17. a window mixing `synthetic` and `bench` sessions → refused;
18. test suite run with assertions disabled (Python `-O`) → fails closed.

## 12. Decisions

| ID | Decision | Status |
|---|---|---|
| D-1 | Canonical encoding for `package_id` (canonical JSON or deterministic CBOR) | engineering |
| D-2 | Measured value: exact decimal string or binary64 | engineering, author input |
| D-3 | Unit vocabulary: SI symbols only, or prefixed units with canonical conversion | author + engineering |
| D-4 | Sample-number start, wrap-around and reset semantics | author (device behaviour) |
| D-5 | Late arrivals into recorded gaps | engineering |
| **D-6** | Vector magnetometer encoding. **Provisional engineering proposal:** one package per axis, with axis carried by `measurement_type` (e.g. `magnetic_flux_density_x`), preserving the eleven fields unchanged. Alternative: a vector value, which changes the author's field definition | **provisional — pending author review** |
| D-7 | Reference clock and comparison method | author + engineering |
| D-8 | Delay and drift models and measurement procedure | engineering, bench |
| D-9 | Frame step Δ and t₀ | author (research question) |
| D-10 | Several packages from one channel in one frame | author |
| **D-11** | Carried-forward hold limit. **Provisional engineering proposal:** a per-channel limit stored in the sensor registry, defaulting to one nominal sample period, after which the cell becomes `missing` with reason `beyond_hold_limit`; age always recorded | **provisional — pending author review** |
| D-12 | GPS fix timestamp clock domain | engineering |
| D-13 | Attribution confidence definition and calibration | author + magnetometry collaborator |
| D-14 | Window lengths and steps per measure | author (research question) |
| D-15 | Per-pair relationship measure, band and locking ratio (TI-16) | author |
| D-16 | Uncertainty representation | engineering |
| D-17 | Storage-layer prevention (WORM / object lock) in deployment | engineering |
| D-18 | Where session commitments are independently retained | owner + collaborators |

## 13. Boundaries

The record architecture establishes traceability. Attribution performance, synchronization meaning, viability and clinical value remain physical validation questions (audit §7). GPS data is optional in bench design and protected in any deployment. Carina Nicolosi remains the author of the TI architecture, the eleven-field measurement package and the frame algorithm.
