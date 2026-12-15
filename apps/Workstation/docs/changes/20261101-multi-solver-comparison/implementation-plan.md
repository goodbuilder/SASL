# Slices
S1 versioned request/outcome/bundle identities and independent legacy hash tests.
S2 candidate identities and algorithm variants using explicit NED/RDF contracts.
S3 dispatch/planning/commit/record retention by execution identity.
S4 frozen batch admission, worker lifecycle, cancellation, GUI-thread commit.
S5 source forms, command routing, result table/selection and representative choice.
S6 authoritative streams, manifest hashes, derived Parquet/XLSX, reopen/migration.
S7 targeted and required regression, runtime UI checks, portability, product docs.
Do not mark completion while any acceptance criterion is NOT_RUN/FAIL.


## RT comparison expansion (explicit user request)

Outcome: all Method/configuration R,t in one read-only table, with live inputs,
frozen/prior-bearing candidates, loaded profiles, no-result and failure rows distinguished.
Existing QTableWidget/forms are extended rather than introducing another dashboard or executor.

RT1 backend projection: immutable candidate poses + lightweight batch/config/run evidence;
latest admitted execution dominates old success for the same config. Missing results have no
identity/zero pose. Actual legacy/custom candidates and loaded stereo profiles remain visible.
RT2 coordinates: X_right_RDF=R_right_from_left_RDF X_left_RDF+t_right_RDF, metres.
Compact R/P/Y is the right virtual FRD orientation relative to left virtual FRD, degrees,
NOT Euler extraction from the displayed inverse left-to-right optical matrix. Relative Euler
singularities preserve matrix/t and show unavailable Euler fields. Position NED and body FRD
remain producer-owned; no aliasing into RDF fields.
RT3 UI: compact RPY/t + matrix mode, Method/computed filters and full details; stable row_id,
selection/scroll and candidate/Combine state across 4-Hz visible-only polls. Keep the Baseline
setup geometry using a bounded setup-height mode. No Apply/solve/device commands on reads.
RT4 freshness: live ages use oldest-input monotonic time; frozen ages use creation UTC and
are labelled separately. Partial/prior DOFs are explicit; frozen raw candidates are not
silently filled from newer sensors. Latest failed/pending runs do not masquerade as old success.
RT5 verification: independent asymmetric rotation/translation fixtures, source-specific errors,
late/latest runs, loaded profiles, cold UI and full action->snapshot->view handoff; scoped tests
and native desktop inspection. New rows remain a derived view of already authoritative records.
No recording schema/dependency/worker change is required.
