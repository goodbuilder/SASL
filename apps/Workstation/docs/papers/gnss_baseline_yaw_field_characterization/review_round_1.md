# Reviewer round 1

## Assignment and result

Three independent subagents reviewed the same rendered manuscript under the repository-root reviewer.toml and the general reviewer skill configuration. They received the same explicit source allowlist, did not browse the web, and were instructed not to edit any file. The Goheung archive remained read-only.

| Reviewer focus | Provisional disposition | Main finding |
| --- | --- | --- |
| Novelty and literature | Minor Revision | Keep accuracy superiority as a future hypothesis; make the field-characterization contribution and session scope precise; add the closest local ground-camera displacement comparison. |
| Method, frames, and reproducibility | Minor Revision | Report the yaw-reference ages, distinguish app-receive time from sensor acquisition time, and disclose negative-depth outputs in the range summary. |
| Experiments and statistics | Minor Revision | Reanalyze freshness and geometry eligibility using existing logs; define the selected population, status labels, and reference-time semantics. |

All three verdicts are provisional because no target venue was specified. No reviewer found evidence requiring a new field experiment to support the current, narrowly scoped field-characterization claim. They agreed that absolute accuracy and superiority remain untested without independent ground truth.

One initial methods reviewer reported opening a code file outside the assigned allowlist. That review was stopped and withheld. A clean replacement reviewer received the exact same configs and source scope; only the replacement report is counted above.

## Revision register

| ID | Round 1 finding | Planned response |
| --- | --- | --- |
| R1-01 | Accuracy hypothesis is written as a current test although no independent truth exists. | GPS Yaw 90° remains the primary method; the superiority hypothesis is assigned to the planned GT experiment. Current results are limited to field logs. |
| R1-02 | GNSS pair delta is host app-receive time, not sensor acquisition-epoch skew. | Manuscript and analysis summary now call it P1/P2 app-receive time separation, report app_monotonic_receive, and state that paired sensor acquisition timestamps are absent. |
| R1-03 | Pixhawk yaw-reference samples are stale in many attempts. | P1/P2 yaw-reference age distributions and the 2 s advisory threshold are reported. The branch result and range difference are summarized for the both-fresh subset. |
| R1-04 | Thirty 10 September pairs have negative depths in both cameras for both methods. | The main paired range table uses the positive-depth intersection for both methods; the 30 signed-depth diagnostics and original solver-output summary are reported separately. |
| R1-05 | Table reports Q1–Q3 as IQR and storage state could be confused with GNSS fix or measurement status. | The final column is labelled Q1–Q3, and the storage state is named separately from GNSS fix and measurement status. |
| R1-06 | The selected three sessions are not a verified census of the entire archive. | The manuscript says “three selected sessions,” gives the criteria and IDs, and explicitly avoids claiming an archive-wide census. |
| R1-07 | Calibration profile records zero calibration images and 0 px reprojection error. | The manuscript states that these archived metadata are not independent calibration validation. |
| R1-08 | Baseline length, altitude field, output origin, software revision, data availability, and reference 5 author details need clarification. | Baseline lengths, the altitude_m field, and the attempt-local midpoint are stated; the missing lever arm remains explicit. A release revision and data-sharing decision remain pre-submission items. The 9/8 log SHA-256 is 64 characters and matches the read-only extractor output. Reference 5's full authors were verified against the publisher page and added. |
| R1-09 | Related work can better locate the field camera application. | Zhang et al.'s non-overlapping ground-camera displacement study is added and distinguished by its displacement estimand. |
| R1-10 | Left/right image app-receive time differences provide useful timing context. | Session-level camera-pair receive-time median, P95, and maximum are reported and explicitly separated from exposure time. |

## Round 1 scope

Allowed inputs were the manuscript DOCX, its Markdown source and data-analysis companion, named Workstation method/coordinate files, specified local literature notes, and the three selected workbook/log pairs. No other protected archive files or external web sources were used. No tests were run.

## Author response before round 2

- The introduction now states that the lower-error claim is the planned GT hypothesis; the present paper reports only field logs.
- P1/P2 timing is named host app-receive separation. The logs use app_monotonic_receive, the acquisition-epoch pair is absent, and no sensor-time claim is made.
- P1/P2 yaw-reference age is reported at attempt capture. The analysis separates all recorded branches from the both-references-within-2-s subset.
- Paired range summaries now require positive left/right depths in both methods. The 30 non-forward pairs from 10 September remain counted as diagnostic outputs and are excluded from the primary table.
- Table columns distinguish archive storage state from measurement status and GNSS fix quality; the absolute-difference interval is labeled Q1–Q3.
- The manuscript limits selection claims to three selected sessions, includes session baseline lengths and camera app-receive timing, clarifies the MSL altitude field and baseline-center origin, and adds the non-overlapping-camera displacement comparison.
- The 8 September 2026 method-evaluation SHA-256 was checked against the extractor output and has 64 hexadecimal characters. The local Zotero API was not running; the reference 5 author list was verified against the official publisher page.
- The protected Goheung archive was not modified or copied. Round 2 is pending.
