# Workstation paper portfolio risk plan v1

## Contract

- **Purpose:** Select defensible Workstation paper claims and organize present evidence and the planned ground-truth experiment without treating unverified estimates as accuracy results.
- **Inputs and constraints:** User-selected primary method is GPS baseline yaw 90°. No independent ground truth is available yet. A ground-truth field experiment is planned. Files in the protected Goheung archive must never be modified or deleted. The repository-root reviewer.toml is read-only.
- **Expected outputs:** A reviewable current field-characterization draft, a source-traceable read-only analysis, a ground-truth experiment protocol, and a decision on whether to submit one combined paper or separate papers.
- **Non-goals:** No Workstation algorithm changes, no ground-truth results invented, no claim that either method has superior accuracy before the independent survey, and no modification or copying of the protected archive.
- **Evidence collected:** 2026-10-28. Workstation source code, local Workstation literature notes and reports, three recalculated workbooks, and the corresponding method-evaluation logs.
- **Assumptions and unknowns:** The camera stations may have been static during the selected Goheung sessions, but station displacement is not independently measured. The archived intrinsic profile hash is common across the selected runs; the workbooks record zero calibration images and zero reprojection error, which do not establish calibration quality. Public data-sharing permission is unknown.

## Decision map

~~~mermaid
flowchart TD
    D1["D-001 Primary method<br/>GPS baseline yaw 90°<br/>USER SELECTED"] --> D2{"D-002 Current paper route"}
    D2 -->|"CHOOSE A"| A["Internal field-characterization draft<br/>No accuracy claim"]
    D2 -->|"CHOOSE B"| B["Wait for surveyed truth<br/>One accuracy-validation paper"]
    D2 -->|"CHOOSE C"| C["Split current and future papers<br/>Only with non-overlapping claims"]
    A --> G1{"G-001 Three independent reviews"}
    G1 -->|"PASS: three Minor-or-better reviews; material comments addressed"| G2["Prepare GT experiment"]
    G1 -->|"HOLD: fix supported issues"| A
    G1 -->|"PIVOT: no defensible contribution"| B
    G2 --> G3{"G-002 Independent survey and calibration"}
    G3 -->|"PASS"| D3{"D-003 Integrate or separate"}
    G3 -->|"HOLD"| B
    D3 -->|"CHOOSE one paper"| B
    D3 -->|"CHOOSE separate"| C
    D4["D-004 Clock-rate study<br/>raw trace unavailable"] --> G4{"G-003 Recover or recollect trace"}
    G4 -->|"PASS"| E["Separate timing paper candidate"]
    G4 -->|"HOLD"| EH["Retain timing note; recover or recollect raw traces"]
    EH -->|"New evidence"| G4
    D5["D-005 Integrated field reliability<br/>separate system question"] --> G5{"G-004 Replicate field qualification"}
    G5 -->|"PASS"| F["Separate reliability paper candidate"]
    G5 -->|"HOLD"| FH["Retain system evidence; plan replicated qualification"]
    FH -->|"New evidence"| G5
~~~

Relations: **CHOOSE** marks mutually exclusive publication routes; the GT experiment is **AND** work for any accuracy claim; **IF** marks evidence gates. GPS baseline yaw 90° is the confirmed primary method. The number and timing of submissions remain open.

## Paper-track comparison

Effort and publication risk are qualitative planning estimates, not measured probabilities.

| Track | Expected effect | Evidence now | Additional cost and dependency | Main failure mode | Reversibility and route |
| --- | --- | --- | --- | --- | --- |
| A — Field characterization draft | Makes the selected method, branch behavior, and present paired outputs reviewable now. | High for implementation and logged branch behavior; insufficient for accuracy. | Low to moderate authoring effort; uses the three selected 1× sessions. | Reviewers may find the standalone contribution too narrow without independent truth. | Highly reversible. Keep internal; merge into Track B if no distinct result survives review. |
| B — Ground-truth accuracy validation | Can support the user's primary accuracy hypothesis and a stronger empirical contribution. | Method and pilot records exist; no GT results yet. | High field effort; requires independent camera/target survey, lever-arm and boresight measurements, verified calibration, and repeated setups. | Reference survey shares estimator inputs or lacks enough uncertainty margin to distinguish methods. | Reversible until collection. If a gate fails, report the limitation or redesign before claiming superiority. |
| C — Camera clock-rate study | Could answer a separate Workstation timing question without depending on the stereo-yaw paper. | A 1,800 s, single-pair clock-rate summary is recorded in local notes. | Moderate effort; raw trace is missing, so recovery or recollection is required. | Clock-rate agreement is overstated as exposure synchronization or stereo-position accuracy. | Keep as a separate candidate; defer until raw traces and an independent timing reference are available. |
| D — Integrated field reliability | Could report connection continuity and recovery across cameras, Pixhawks, and NTRIP. | Mixed passing runs, failure cases, and camera-integrity recovery notes exist locally. | Moderate to high effort; needs repeated, topology-controlled runs and consistent failure/recovery definitions. | A small set of mixed runs is generalized as a system reliability rate. | Keep separate from position accuracy; stop or narrow to a case report if replication is unavailable. |

| Node | Decision question | Credible options | Recommendation and reason | Selection status | Dependencies / child nodes | Linked ADR |
| --- | --- | --- | --- | --- | --- | --- |
| D-001 | Which Workstation geometry method is the primary paper method? | GPS baseline yaw 90°; PIXHAWK_RTK_LIVE; defer selection until ground truth | Use GPS baseline yaw 90° as the main method because the user selected it. Treat its accuracy advantage as an untested hypothesis. | Accepted by user | D-002, G-002 | ADR-0004 |
| D-002 | How should the paper work be packaged before GT exists? | A: current field characterization as an internal draft; B: wait and write one GT accuracy paper; C: publish two separate papers | A is the current reversible default for drafting and review. Do not submit it as an accuracy paper. Revisit after G-002. | Proposed; publication choice open | G-001, G-002, D-003 | none |
| D-003 | Should the present pilot and GT results be one paper or two? | Combine into one accuracy-validation paper; separate only if the current field result has a distinct research question and non-overlapping evidence | Prefer one paper unless the current study supports an independent result that is not a partial version of the GT study. | Deferred until GT | G-002 | none |
| D-004 | Is the camera clock-rate observation ready for a separate paper? | Recover raw trace and repeat; retain as a literature/method note | Defer a paper until raw traces are available and additional pairs or an independent reference are recorded. | Deferred | G-003 | none |
| D-005 | Is integrated field reliability a separate Workstation paper? | Keep as internal system evidence; plan replicated field qualification | Keep as a separate candidate only if connection continuity, camera integrity, telemetry freshness, and NTRIP continuity are evaluated with repeated, auditable runs. | Deferred | G-004 | none |

## Decision monitoring and milestones

All five decision nodes were last reviewed on 2026-10-28. Benefits, costs,
dependencies, and failure modes are described in the paper-track comparison
above; the following contracts specify who revisits each choice and when.

| Node | Accountable owner | Assumption under review | Observation window and switch threshold | Reversible exit / fallback |
| --- | --- | --- | --- | --- |
| D-001 | Author; user owns the selected main method | The fixed perpendicular-mount model is relevant to the intended setup; its accuracy advantage is unverified. | At every review and after the prespecified GT analysis: any unsupported accuracy statement triggers removal; a GT interval failing the superiority criterion prevents a superiority conclusion. | Keep the selected method as the study subject and report measured limits or a null result; do not silently change the main method. ADR-0004 records the selection. |
| D-002 | Author; user owns external submission decisions | A limited field-characterization draft is useful before GT collection. | At each three-reviewer round: any Major/Reject or unresolved material evidence error triggers revision. A lack of a defensible standalone contribution triggers integration into the GT manuscript. | Keep the draft internal and reuse its method/provenance sections in Track B. No submission commitment has been made. |
| D-003 | Author; user owns publication packaging | Separate manuscripts are worthwhile only for distinct research questions and conclusions. | After G-002 and before either submission: compare question, dataset, endpoint, and conclusion side by side; substantive overlap without a distinct result triggers one combined paper. | Merge drafts before submission. Separation remains deferred. |
| D-004 | Timing-study owner | The reported clock-rate observation can be reproduced from recoverable or newly collected traces. | Before drafting a result paper: if raw traces or the claimed clock-layer reference are missing, G-003 remains HOLD; each new trace package reopens the gate. | Preserve the existing timing note and defer a result manuscript. Required replication scope is fixed before new collection. |
| D-005 | Field-qualification owner | Repeated field runs can support separately defined reliability outcomes. | Before a systems result draft: audit each run for topology, duration, failures, recovery, camera integrity, telemetry freshness, and NTRIP continuity; missing replication or denominators keeps G-004 on HOLD. | Retain a bounded case report or internal evidence note. Required run count and acceptance thresholds remain provisional until the qualification protocol is set. |

| Milestone | Deliverable | Acceptance gate | Current state |
| --- | --- | --- | --- |
| M-001 | Code-grounded method and read-only analysis | G-000 | Completed for the selected three sessions. |
| M-002 | Revised manuscript with three independent reviewer reports | G-001 | Completed: round 3 returned three provisional Accept recommendations. |
| M-003 | Prespecified independent GT protocol and acquired reference data | G-002 | Protocol outline exists; tolerance, sample plan, calibration, and field collection remain open. |
| M-004 | One-paper or multiple-paper publication package | G-005 | Deferred until the GT evidence and overlap audit. |
| M-005 | Timing or reliability candidate ready for a result manuscript | G-003 / G-004 | Deferred; raw timing traces and replicated qualification are outstanding. |

## Claim and evidence inventory

| Claim | Evidence status | Permitted use now | Evidence needed to expand the claim |
| --- | --- | --- | --- |
| The code forms two camera-forward yaw candidates at the P1→P2 horizontal baseline azimuth ±90° and selects the lower wrapped-error score against P1/P2 Pixhawk yaw references. | Verified in baseline_yaw.py, geometry.py, and geometry_resolver.py. | Describe the implemented method and its assumptions. | None for implementation description; physical mount-angle validity still needs measurement. |
| Both yaw references were present and preferred −90° in all 673 selected paired attempts. | Verified in the three read-only logs. Both references were at or below the code's 2 s stale-advisory threshold in only 184 attempts. | Report logged branch behavior with the age distribution and a fresh-input sensitivity subset. | Independent camera-forward survey to establish branch correctness. |
| GPS Yaw 90° ranges differ from PIXHAWK_RTK_LIVE ranges on the same detections. | Verified in the three recalculated workbooks. The signed median difference changes by run. Thirty pairs in the degraded session have negative depths in both cameras under both methods. | Report the same-pair difference only for the intersection where both methods have positive left/right depths; report diagnostic exclusions separately. | Independent truth to interpret the difference as error or accuracy. |
| P1/P2 GNSS timestamps often differ by more than 50 ms. | All selected baseline records label the clock domain app_monotonic_receive; paired sensor acquisition timestamps are absent. | Call this host app-receive time separation and avoid treating it as sensor-epoch skew. | Synchronized acquisition-time records or independent station-stability evidence. |
| GPS Yaw 90° is more accurate. | User engineering assessment; not measured against ground truth in the current data. | State as the planned primary hypothesis outside the paper's current findings. | Independent surveyed target and camera positions, verified lever arms, and paired error analysis. |
| The method yields globally accurate target coordinates. | Unsupported. Output is attempt-local baseline_center_frd and uses the GNSS antenna baseline as a camera-baseline proxy without measured lever arms. | Do not claim. | Surveyed transforms from each attempt-local frame to a common world frame. |
| Stream clock rates establish exposure synchronization or explain range error. | Unsupported. Existing 30-minute observation estimates clock-rate differences; raw trace is unavailable and exposure is not measured. | Keep as a separate future timing candidate. | Raw traces, independent clock/exposure reference, and a designed test of impact on 3D results. |
| The Workstation stack is reliable in field operation. | Mixed local evidence on connection continuity, media integrity, telemetry, and NTRIP. | Report each state separately in a systems candidate. | Replicated qualification runs and defined failure/recovery outcomes. |

## Unknowns and next decisions

| Unknown | Affected node | Route | Owner | Evidence needed | Needed when / trigger |
| --- | --- | --- | --- | --- | --- |
| Does GPS Yaw 90° reduce absolute target error relative to PIXHAWK_RTK_LIVE? | D-001, D-003 | Experiment | User and field team | Independent survey of target, optical centers, antenna locations, lever arms, and boresight | Before any accuracy-superiority statement |
| Were the camera stations effectively static during P1/P2 app-receive time separation? | D-002 | Investigate | Analysis owner | Raw position trajectories and field setup notes; if unavailable, a repeat test | Before attributing receive-time separation to baseline error |
| Does the recorded branch persist when both yaw references are ≤2 s old? | D-001 | Investigate completed | Analysis owner | 12, 103, and 69 fresh-reference pairs; all retained −90°, with 12, 103, and 57 positive-depth paired results | Report as a sensitivity subset; surveyed branch correctness remains for G-002 |
| Do negative-depth outputs affect the paired range summaries? | D-002 | Investigate completed | Analysis owner | Thirty 10 September pairs had both camera depths non-positive under both methods; the forward-depth median difference is −27.13 m | Use the positive-depth intersection in Table 1 and report excluded diagnostics separately |
| Does the common intrinsic profile have independent calibration evidence? | D-002 | Investigate / experiment | Calibration owner | Calibration target, image count, reprojection residual distribution, zoom-specific profile provenance | Before accuracy paper submission |
| Can the local archive be shared with external reviewers? | D-002 | User decision / defer | User | Permission and a de-identified, portable data package | Before external submission |
| Can the 30-minute clock-rate trace be recovered? | D-004 | Investigate | Data owner | Original raw trace, camera identities, temperature and run metadata | Before a standalone clock paper |
| Is there enough replicated integrated field evidence for a reliability paper? | D-005 | Experiment | Field team | Repeated topology-controlled runs with failed and passing conditions | Before a separate reliability draft |

## Risk and early prevention

| Risk ID | Scenario | First preventable point | Detection signal and window | Severity / likelihood / confidence | Immediate containment | Alternative route |
| --- | --- | --- | --- | --- | --- | --- |
| R-001 | An accuracy-superiority claim appears without independent truth. | Abstract and conclusion claim audit. | Search all occurrences of accuracy, error, better, and precise before each review round. | Critical / high / high | Remove or label the claim as a hypothesis. | Hold accuracy paper until G-002. |
| R-002 | Internal yaw-reference agreement is presented as independent camera-orientation validation. | Methods and results wording. | Check whether P1/P2 yaw inputs also select the branch. | High / medium / high | Call it internal branch agreement and report its dependency. | Evaluate branch correctness against surveyed camera yaw. |
| R-003 | P1/P2 app-receive time separation is misreported as GNSS sensor-epoch skew or proof of baseline error. | Timestamp contract in data analysis and manuscript. | Report app_monotonic_receive domain, absent acquisition-time pairs, and the 50 ms threshold against host receipt time. | High / medium / high | Rename the metric and avoid causal attribution. | Collect paired sensor acquisition timestamps or independently verify station stability. |
| R-004 | The antenna baseline is treated as a calibrated optical baseline. | Method and coordinate-contract review. | Search for lever-arm or camera-center claims; inspect the stored baseline origin model. | Critical / medium / high | State that the GNSS baseline is a proxy and keep the output attempt-local. | Survey antenna-to-optical-center lever arms before GT comparison. |
| R-005 | Zero image count and zero reprojection error are misread as validated calibration. | Data provenance table. | Inspect the selected workbooks' 03_Calibration sheet for all three sessions. | High / medium / high | Report those stored fields without interpreting them as a calibration test. | Recalibrate and archive target images and residuals. |
| R-006 | Heterogeneous targets or a degraded session are pooled into a misleading average. | Inclusion criteria and results table. | Compare results by run, target class, and storage status. | High / medium / high | Preserve run-level estimates and include the degraded session with a label. | Use a controlled static-target campaign for the primary accuracy comparison. |
| R-007 | “ESTIMATED” is described as inaccurate or invalid. | Status definition in Methods. | Check every status interpretation against measurement_attempt.py and measurement_policy.py. | Medium / medium / high | Define it as a calculable result with advisory warnings, not an accuracy label. | Report the advisory reasons separately. |
| R-008 | The protected Goheung archive is altered during analysis or copied into the repository. | Data-analysis implementation. | Inspect the script for write operations; use read-only opens and no output files under the archive. | Critical / low / high | Stop analysis if any write path is introduced; preserve the original archive. | Run from a separately supplied read-only export only with user approval. |
| R-009 | Current field characterization and future GT validation become overlapping publications. | Portfolio decision after G-002. | Compare research questions, datasets, endpoints, and novel claims before submission. | High / medium / medium | Keep the current paper as an internal draft until the distinction is clear. | Combine pilot and GT results into one paper. |
| R-010 | A clock-rate paper claims exposure synchronization or stereo accuracy from sender-clock drift. | Claim review for D-004. | Check each timing claim against RTCP/RTP, host monotonic, and exposure-time contracts. | High / medium / high | Limit the claim to the observed clock-rate relation. | Recollect with a visible timing source and independent exposure measurement. |
| R-011 | Branch agreement is presented without disclosing stale yaw inputs. | Results and status interpretation. | Report P1/P2 yaw-reference age per attempt and the 2 s advisory threshold. | High / medium / high | Call outputs with old references logged branch results; show the both-fresh subset. | Repeat with fresh yaw references and independent camera-forward survey. |
| R-012 | Negative signed-depth outputs are presented as forward target ranges. | Paired range eligibility rule. | Count left/right signed depths for both methods and report the positive-depth intersection. | High / medium / high | Exclude non-forward pairs from primary range comparison while preserving all raw diagnostics. | Report raw solver outputs separately as diagnostic observations. |

## Gate contracts

| Gate | Evidence required | Pass condition | Fail condition | Action on fail | Owner |
| --- | --- | --- | --- | --- | --- |
| G-000 Code and data audit | Method source, coordinate contracts, selected workbooks, raw method-evaluation logs | Method description matches code; counts reconcile; time domain, yaw age, depth signs, and output frame are reported; protected inputs are only read | A frame, status, count, or input source is ambiguous | HOLD, investigate; do not write accuracy claims | Author |
| G-001 Three-reviewer paper review | Same manuscript, root reviewer.toml, same allow-listed sources | Target is three independent Minor Revision or stronger recommendations; preserve actual verdicts and address all material comments | Any Major or Reject recommendation, or unsupported claim remains | HOLD and revise; report the actual verdicts; do not adjust reviewer prompts to force a verdict | Author |
| G-002 Ground-truth readiness | Independent survey protocol, calibration provenance, lever arms, paired acquisition, prespecified endpoint | Truth reference is independent of the Workstation estimator; frames and uncertainty are documented; comparison and sample plan are fixed before acquisition | Truth shares the estimator inputs, or survey/calibration uncertainty cannot resolve the target error | HOLD, repair protocol or collect better reference data | User and field team |
| G-003 Clock-study readiness | Raw RTCP/RTP traces for repeated runs and an independent clock or exposure reference | Raw traces are reproducible and the claim is limited to the measured clock layer | Raw trace is missing or exposure is inferred from rate agreement | HOLD or recollect; keep the candidate as a literature note | Data owner |
| G-004 Reliability-study readiness | Repeated topology-controlled field runs, including failure and recovery records | Connection, camera integrity, telemetry freshness, and NTRIP outcomes are separately defined and reported | Single short run or mixed states are treated as a general reliability rate | HOLD and collect replicated evidence | Field team |
| G-005 Publication packaging | Current pilot, GT results, candidate paper overlap audit | One combined paper or multiple papers have distinct questions, data, endpoints, and claims | Two papers reuse the same pilot result without a distinct contribution | PIVOT to one integrated paper | Author |

## Gate outcomes to date

| Gate | Outcome | Evidence |
| --- | --- | --- |
| G-000 Code and data audit | PASS for the current descriptive analysis | Code contracts, read-only source hashes, reference ages, app-receive time domain, signed depths, and forward-depth filter are documented. |
| G-001 Three-reviewer paper review | PASS for the current internal characterization | Round 3 returned Accept / Accept / Accept. All material findings have responses; venue fit, revision metadata and future GT gates remain open. |
| G-002 Ground-truth readiness | HOLD | The independent survey experiment has not been run. |
| G-003 Clock-study readiness | HOLD | The raw 30-minute trace is not available in the repository. |
| G-004 Reliability-study readiness | HOLD | Replicated topology-controlled qualification remains a separate candidate. |
| G-005 Publication packaging | HOLD | Final one-paper versus multiple-paper choice remains open until GT evidence is available. |

## Replanning rules

- A completed independent ground-truth experiment reopens D-002 and D-003.
- A failure of G-002 keeps accuracy claims out of the manuscript.
- A supported Major review comment reopens the affected method or analysis node; it does not trigger a wholesale rewrite.
- Recovering clock traces reopens D-004 only.
- New permission to share data changes the data-availability route, not the protected-source invariant for the current archive.
- Hard invariant: no file in the protected Goheung archive is modified, deleted, renamed, or replaced.

## History

| Date | Node / risk | Evidence | Decision | ADR | Reviewer |
| --- | --- | --- | --- | --- | --- |
| 2026-10-28 | D-001 | User-directed method choice; Workstation source code read | GPS baseline yaw 90° is the primary method; accuracy superiority remains unverified without GT | ADR-0004 | Pending |
| 2026-10-28 | D-002 | No GT in current archive; three 1× sessions support descriptive branch and output analysis | Internal field-characterization draft is the reversible current default; final publication packaging remains open | none | Pending |
| 2026-10-28 | G-001 | Three independent reviewer.toml reviews returned provisional Minor Revision; freshness, receive-time, positive-depth, literature-scope, and reproducibility revisions are now in the manuscript | HOLD pending second-round review | none | Pending |

## Round 2 risk update

R-013 covers stale GPS position snapshots hidden by a small receive-time separation; R-014 covers large closest-ray gaps hidden by positive depths. The analysis now reports both GPS ages, a separate 1 s sensitivity subset, and method-specific gap distributions. No gap cutoff or accuracy claim is inferred. The timing and reliability HOLD routes retain notes and loop back only when new evidence is available.

**2026-10-28 — G-001 final outcome:** Round 3 returned three independent provisional Accept recommendations. Statistics, source hashes and frame/time contracts were rechecked. The current internal draft passes G-001; future GT and publication gates remain open. ADR-0004 is unchanged.

Before M-003 collection, freeze the independent camera-axis/pose survey procedure and its uncertainty, GPS input-age handling, and the joint rule for the two primary error endpoints. Camera-center coordinates alone do not establish full camera orientation.
