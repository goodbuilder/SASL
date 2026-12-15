# Decision log

Append decisions. Supersede prior entries instead of deleting them.

## 2026-10-28 — GPS baseline yaw 90° is the primary Workstation paper method

- **Node:** D-001
- **Status:** Accepted by explicit user direction.
- **Decision:** Center the method description and planned ground-truth hypothesis on PIXHAWK_RP_GPS_BASELINE_YAW. Keep PIXHAWK_RTK_LIVE as a paired comparator.
- **Evidence:** User selected GPS baseline yaw 90° as the main method. Source review confirms that the method builds camera-yaw candidates from P1→P2 NED azimuth ±90°, chooses a branch from wrapped P1/P2 Pixhawk yaw errors, and stores branch evidence per attempt.
- **Boundary:** The user's assessment that the method is more accurate is not a result from the current archive because independent ground truth is absent. The current paper must not present quantitative accuracy superiority.
- **Linked ADR:** ADR-0004.

## 2026-10-28 — Preserve the Goheung archive unchanged

- **Status:** Hard user constraint.
- **Decision:** Read-only access only. Analysis outputs and scripts stay in the repository. No copy, rename, edit, or deletion in the source archive.
- **Evidence:** Explicit user instruction.
- **Linked risk:** R-008.

## 2026-10-28 — Keep publication packaging open

- **Node:** D-002
- **Status:** Proposed default, not a final submission decision.
- **Decision:** Draft a field-characterization manuscript now and use the planned survey experiment to determine whether to integrate the results into one accuracy paper or publish two papers with distinct questions.
- **Reason:** The current data support branch behavior and run-specific method output differences, while the accuracy comparison requires GT. Publishing a current pilot and later republishing the same data without distinct claims risks overlap.
- **Linked gates:** G-001, G-002, G-005.

## 2026-10-28 — Reviewer round 1

- **Node:** G-001
- **Status:** HOLD pending revision and round 2.
- **Evidence:** Three independent reviewers using the same repository reviewer.toml each returned a provisional Minor Revision. Their supported comments identify yaw-reference freshness, app-receive versus sensor acquisition time, signed-depth diagnostic outputs, selection scope, and a small set of reproducibility details.
- **Decision:** Keep the selected primary method and current field-characterization scope. Reanalyze existing logs with yaw-reference age and forward-depth eligibility. Do not turn the user's accuracy assessment into a measured result.
- **No new field work required for the current descriptive claims.** The planned independent survey remains necessary for any accuracy-superiority claim.
- **Process note:** An initial methods reviewer opened an unassigned geometry file, stopped on self-report, and withheld its review. The replacement reviewer stayed within the exact allowlist and is the counted methods review.
- **Linked risks:** R-003, R-011, R-012.

## 2026-10-28 — Reviewer round 2 and diagnostic expansion

- **Node:** G-001; risks R-013 and R-014.
- **Actual dispositions:** Novelty Accept, experiments Accept, methods Minor Revision; all provisional.
- **Decision:** Preserve the actual stronger verdicts. Treat the user goal as a Minor-or-better quality threshold, not a requirement to force reviewer labels. Add the supported GPS-age and closest-gap diagnostics and request the same three independent reviewers to recheck the revised manuscript.
- **Evidence:** Existing logs supply the additional diagnostics. No new field evidence or accuracy result is implied.
- **Status:** HOLD pending round 3.

## 2026-10-28 — Final internal review outcome

- **Node:** G-001 / M-002.
- **Actual dispositions:** Novelty Accept, methods Accept, experiments Accept; all provisional and limited to the current characterization.
- **Decision:** Mark the internal manuscript review gate PASS. Preserve the reviewers’ actual labels rather than changing them to Minor.
- **Evidence:** Table 1–3 and age/gap subsets reproduced from six protected source files; material review comments addressed. See review_round_3.md.
- **Remaining gates:** GT acquisition, accuracy superiority, venue fit and final one-paper versus multiple-paper packaging remain unverified. No submission is authorized or performed.

## 2026-10-28 — User supersedes the primary data scope

- 8× is mandatory primary evidence; 1× is optional supplementary evidence.
- ADR-0005 and the adjacent gnss_baseline_yaw_8x project supersede the 1× drafting default.
- The earlier blanket call for additional repeated field tests was not based on a full archive audit. Existing session and condition coverage must be inspected first; new collection is conditional on a demonstrated evidence gap. Independent GT remains a separate requirement for accuracy claims.
- Existing reviewer dispositions remain attached to their original manuscript only.
