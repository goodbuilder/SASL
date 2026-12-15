# Reviewer round 3 — final internal review

Date: 2026-10-28. These author summaries preserve the actual independent
subagent dispositions. Reviewers used the unchanged repository-root
`reviewer.toml`, the reviewer skill profile, the same manuscript and source
allowlist, and the same six read-only archive inputs. They were not supplied
other reviewers' reports or a target verdict.

| Reviewer | Actual provisional disposition | Evidence and remaining advice |
| --- | --- | --- |
| Novelty and literature | Accept | Current contribution is a bounded field characterization. New age/gap statistics reproduce. Keep the 1 s subset distinct from actual runtime readiness decisions; fix revision/data-access metadata before submission. |
| Method, frames, and reproducibility | Accept | Prior C1–C5 are addressed. Tables 1–3, both freshness subsets and six source hashes reproduce. No remaining material research issue was identified within the assigned scope. |
| Experiments and statistics | Accept | Same-pair eligibility and age/gap results reproduce. Clarify the JSONL gap source and scalar-distance wording; finalize independent camera-orientation survey and endpoint rules before GT collection. |

All three reviewers independently returned Accept, which is stronger than the
author's Minor Revision quality target. These are internal, provisional
recommendations for the current limited field-characterization scope. They
are not venue acceptance, evidence of accuracy superiority, or a decision to
submit the current pilot as a separate publication.

## Author response and evidence boundaries

- The GPS-age and gap additions were verified by all three reviewers. The
  primary comparison contains 168, 262 and 213 positive-depth pairs. The
  separate GPS-age sensitivity contains 6, 70 and 54 positive-depth pairs.
- The 1 s boundary is the code default and is also visible in selected warning
  text, but a full session-wide readiness configuration/gate reconstruction
  was not performed. The manuscript explicitly does not certify runtime
  readiness or accuracy from this subset.
- The novelty reviewer reported a Markdown/DOCX caption mismatch. The author
  checked both manuscript formats: both say “Table 3.” “Diagnostic table”
  appears in the separate analysis-summary companion, so no manuscript
  mismatch was found and no caption change was required.
- The methods reviewer referred once to “10 October.” The input is the
  10 September session. The manuscript and analysis consistently use the
  verified September date.
- After the review, two editorial clarifications were added: the exact JSONL
  fields used for GPS ages/gap, and that the gap is a scalar distance between
  points in a common left-camera RDF frame. No number, filter, method,
  conclusion or claim changed. DOCX/PDF were rebuilt and inspected afterward.
- Before GT collection, specify an independent 3D camera-orientation survey
  (such as surveyed fiducials with a documented optical-axis transform), its
  uncertainty, GPS-age handling, and the joint decision rule for range and
  3D-position endpoints. These are future requirements, not acquired truth.
- Before external submission, identify the software revision, choose the
  venue and manuscript type, and decide on permitted data access. The broken
  checkout metadata currently prevents a verified commit ID.

## Review coverage

All three reviewed the full manuscript, three tables, inline equations,
reference list, methods, data selection, analysis, limitations and future GT
plan. They compared the selected numerical evidence with the assigned
workbooks/logs and source code. The common stereo backend was not independently
audited in this review scope. External full-text verification and venue-fit
assessment were outside the review scope. Reviewers did not use the web or
edit files. The author's separate bibliography check used the official
[publisher page for reference 5](https://www.mdpi.com/2072-4292/15/5/1300).

Coordinate contract checked: WGS84/MSL → local NED [N,E,D]; PX4 body FRD/WXYZ →
NED; optical RDF [R,D,F] → body FRD [F,R,D]; attempt-local baseline-center FRD
and scalar range. Receive age, receive separation and closest gap remain
diagnostics and are not labelled ground-truth errors.
