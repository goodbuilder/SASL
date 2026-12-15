# Reviewer round 2

These are author summaries of independent subagent reports, preserving the
reviewers' actual dispositions. The unchanged repository `reviewer.toml` and
reviewer skill profile were used. No target verdict was supplied. The same
source allowlist was extended for all reviewers to the Zhang reference [6]
note. Protected source data remained read-only.

| Reviewer | Actual provisional disposition | Remaining findings |
| --- | --- | --- |
| Novelty and literature | Accept | Current contribution and literature scope are supported. Use explicitly future-oriented wording for the survey hypothesis; freeze software revision and data-access terms before external submission. |
| Experiments and statistics | Accept | Tables and eligibility counts reproduce; round-1 concerns are addressed. Before GT collection, specify independent camera-orientation survey and the two-primary-endpoint decision rule. |
| Method, frames, and reproducibility | Minor Revision | Add GPS snapshot receive ages and forward-depth closest-ray gaps; specify closest-ray midpoint, mount-axis mapping and radian units; restore the initial “A” in reference [5]. |

The Accept recommendations are reported as given; they have not been relabelled
Minor Revision to match the author's initial target. All verdicts are internal
and provisional because no submission venue was specified.

## Author response

- Added P1/P2 GPS app-receive age median/P95, counts above 1 s, and a sensitivity
  subset using the code's default 1 s GPS readiness age. This is a descriptive
  boundary and does not claim that the full runtime readiness policy passed.
- Added closest-gap median/P95/maximum for both methods on the exact same
  forward-depth intersection as the main range table. No unvalidated gap
  cutoff was introduced. Small gap is not treated as accuracy evidence.
- Described the closest-ray midpoint computation, its common optical frame,
  the optical RDF-to-body FRD axis mapping, and radian units in the local
  geodetic approximation. No Workstation transform or runtime code changed.
- Restored “A” in reference [5] and changed the Discussion hypothesis wording
  to explicitly refer to the planned independent survey.
- Software revision identification and archive-sharing decisions remain
  pre-submission items. The current checkout's Git metadata is broken, so no
  commit ID is invented. Independent camera-axis survey and endpoint rules
  remain requirements before GT collection, not completed experiments.

The methods report used “10 October” once when discussing closest gaps. The
assigned source and reported values are the 10 September session; the author
response uses the verified source date throughout.

All three reviewers were assigned the revised manuscript for round 3. Their
shared allowlist additionally includes `workstation_core/gnss_operation.py`
and `measurement/geometry.py` under `apps/Workstation` to verify the GPS
readiness default and its configuration handoff.
