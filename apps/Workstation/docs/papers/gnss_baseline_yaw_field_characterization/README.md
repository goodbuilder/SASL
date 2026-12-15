# GNSS baseline yaw paper project

> Historical 1× pilot. The user selected 8× as the primary evidence. Current Korean manuscript and new reviews: [8× paper](../gnss_baseline_yaw_8x/README.md). The reviews below apply only to this earlier 1× manuscript.

## Artifacts

- Manuscript: [Markdown](manuscript.md), [Word](manuscript.docx), [PDF](manuscript.pdf).
- Planning: [claim and decision blueprint](blueprint.md), [rendered portfolio map](portfolio.svg), [risk register](risk-register.csv), [decision history](decision-log.md).
- Evidence: [analysis summary](analysis_summary.md), [machine-readable results](analysis_results.json), [read-only extractor](analyze_selected_runs.py), [verification record](verification_record.md).
- Review history: [round 1](review_round_1.md), [round 2](review_round_2.md), [round 3](review_round_3.md). Final internal result: three provisional Accept recommendations for the current field-characterization scope.

## Confirmed direction

The primary method is Workstation's **PIXHAWK_RP_GPS_BASELINE_YAW**, labelled GPS Yaw 90° in the measurement workbook. The paired **PIXHAWK_RTK_LIVE** method is a comparator. The user has assessed GPS Yaw 90° as the more accurate operating method. The current archive does not contain independent ground truth, so this assessment remains a hypothesis in the manuscript until surveyed reference measurements are collected.

## Claims available now

| Claim | Current evidence | Boundary |
| --- | --- | --- |
| Workstation creates camera-forward yaw candidates from the horizontal P1→P2 GNSS baseline azimuth at ±90° and chooses the branch with the lower mean wrapped error to available P1/P2 Pixhawk yaw references. | baseline_yaw.py, geometry_resolver.py, and measurement attempt records. | Assumes a right-angle baseline-to-camera mount; it does not estimate the actual boresight or mount-angle error. |
| The branch selector chose −90° in all 673 paired attempts across three selected 1× sessions; both Pixhawk yaw references preferred that branch in all 673 attempts. | method_evaluations.jsonl records for the three sessions. | Both yaw references were at or below the code's 2 s stale-advisory threshold in only 184/673 attempts. Their agreement is logged behavior, not independent orientation truth. |
| GPS Yaw 90° produced different range estimates from PIXHAWK_RTK_LIVE on the same image pairs. | Recalculated workbook, same-pair comparison sheet. | Difference is method disagreement, not error against truth. Direction and magnitude vary by session. |
| P1/P2 GPS app-receive time separation was often above the configured 50 ms advisory threshold. | Per-attempt baseline records label the clock domain app_monotonic_receive; paired GNSS acquisition timestamps are absent. | This is a host receive-time difference, not a sensor measurement-epoch difference. It does not by itself prove a baseline error if both stations were stationary. |
| Thirty 10 September pairs had non-positive depth in both cameras under both methods. | The recalculated workbook's 90_Flat sheet records left/right triangulation depths. | The Workstation solver retains signed-depth results for diagnostics. These pairs are excluded from the primary range comparison by an explicit offline forward-depth rule and remain in the source archive. |
| The output is attempt-local baseline-center FRD, with a scalar range. | Workstation coordinate-contract constants and triangulation path. | It is not a global NED coordinate and does not use a measured camera lever arm. |

## Claims that need more evidence

- GPS Yaw 90° is more accurate than PIXHAWK_RTK_LIVE.
- Either method meets an absolute range or 3D-position tolerance.
- The inferred camera yaw equals the surveyed camera-forward yaw.
- Stream-clock rate agreement establishes exposure-time synchronization.
- A result generalizes across zoom levels, devices, sites, targets, or environmental conditions.

The first three require the planned independent ground-truth experiment. Exposure-time claims require a visible timing signal or independent hardware exposure reference. Generalization requires additional cameras, zooms, sites, and runs.

## Candidate paper tracks

1. **Current field characterization.** Use the three 1× Goheung sessions to document branch behavior, per-run output differences, software status semantics, and the limits of interpreting those outputs without truth. This is the current working manuscript and should not claim accuracy superiority.
2. **Ground-truth accuracy validation.** After the planned survey experiment, compare GPS Yaw 90° with PIXHAWK_RTK_LIVE on matched detections and independently surveyed camera and target positions. This is the strongest candidate for a main journal paper. The current data can be its pilot rationale or a small exploratory appendix.
3. **Camera stream-clock field study.** The literature note records a 30-minute relative clock-rate observation, but its raw trace is not in the repository and it covers one camera pair without exposure-time truth. Recover or recollect trace data before drafting it as a standalone result.
4. **Integrated field reliability study.** Existing Workstation evidence separates camera integrity, Pixhawk freshness, and NTRIP continuity. It could support a distinct systems paper if its research question and dataset remain separate from stereo-position accuracy.

The main publication risk is splitting one method story into overlapping papers before the GT study establishes a distinct result. The risk plan recommends keeping the accuracy-validation paper as the publication target, while using the current field-characterization manuscript as a reviewable internal draft. A separate paper should proceed only if it has a non-overlapping question and evidence.

## Data scope and handling

The current analysis selected three sessions from the 1× zoom, 101–300 paired-measurement grouping that contain both method outputs and a recalculated workbook. It does not claim these are every eligible session in the full Goheung archive:

- **20260908_145439_055874217+0900**, labelled “ideal 1x long hover”
- **20260909_134706_280991371+0900**
- **20260910_103112_746633543+0900**

The third session reports degraded source-storage status and remains included as a disclosed condition. The three sessions contain 168, 262, and 243 paired detections. Selection is based on zoom grouping, paired method availability, and sample size, not on which method has a preferred result.

The source workbooks and logs remain in the user's protected Goheung archive outside this repository. They have only been read. The analysis script accepts the archive root at runtime, opens files read-only, and prints results to standard output. It does not copy, modify, rename, or delete any file in the archive.

## Coordinate and time contract

- P1-to-P2 GNSS positions are WGS84 geodetic inputs converted to local NED [North, East, Down] metres using the producer's altitude_m MSL field; altitude_ellipsoid_m is kept separate. The horizontal azimuth uses atan2(East, North), with North at 0° and clockwise-positive angles.
- Pixhawk attitude is PX4 body FRD orientation into NED, with quaternion order WXYZ. P1/P2 yaw is used as branch-selection evidence, not as an independent camera-yaw truth.
- Pixels and rays use OpenCV optical RDF [Right, Down, Forward]. The configured mount maps optical axes into body FRD.
- The public result is attempt-local baseline_center_frd [Forward, Right, Down] metres plus scalar Range in metres. The GNSS antenna baseline is a camera-baseline proxy; a measured antenna-to-camera lever arm is not applied.
- Workstation pairs detections using host app_receive_monotonic time. RTCP/NTP fields are recorded separately and do not directly measure sensor exposure time.
- The GNSS readiness default permits at most 50 ms between P1/P2 app-receive timestamps before adding a timing advisory. The sensor acquisition-time pair is absent from these records. The camera frame-pair policy uses a separate 100 ms app-receive-time limit.
- A Pixhawk yaw-reference age above 2 s adds an advisory but does not hard-block branch calculation. The analysis reports the logged yaw ages and separately summarizes attempts where both references were at or below 2 s.
- The forward-depth eligibility filter is an offline analysis rule: a pair enters the primary range comparison only if both methods have positive left and right ray depths. It does not change any saved Workstation result.
- ESTIMATED means an advisory was present; it is not an accuracy score. The 90° mounting assumption itself is recorded as an advisory.

## Planned ground-truth gate

Before an accuracy claim is added, the experiment should survey both camera optical centers, the target points, the P1/P2 antenna positions, and the antenna-to-camera lever arms independently of the Workstation method. The first comparison should use one zoom with a verified intrinsic profile and repeated independent setups. The main endpoint is paired absolute range and 3D-position error against surveyed truth. A paired confidence interval should be clustered by target/setup, not by adjacent video frame. The superiority claim passes only if the pre-registered interval favors GPS Yaw 90°; the application's absolute tolerance and required sample size must be set before collection.

## Review workflow

The repository-root reviewer.toml remains unchanged and is the project-specific review profile. Three subagents received the same profile, manuscript, and allow-listed evidence. They reviewed independently, did not edit files, and were not told the target verdict. The authoring goal is a defensible Minor Revision recommendation; any Major or Reject finding remains a real stop-and-revise signal.

## Rebuilding the Word manuscript

The Markdown file is the editable manuscript source. The repository-local
`build_manuscript.py` converts it to DOCX using Python 3 and `python-docx`.
From this directory, run:

```sh
python3 build_manuscript.py manuscript.md manuscript.docx
```

Install `python-docx` in the chosen document-build environment if unavailable.
For layout inspection, export the DOCX to PDF with LibreOffice and render the
PDF with Poppler's `pdftoppm`. These tools are document-build dependencies;
the read-only archive analysis uses only the Python standard library.
The final author check rendered and visually inspected all eight pages.

The revised diagnostics also report GPS snapshot receive ages and closest-ray gaps. Positive depth is only a geometric direction condition; neither small gap nor fresh host receipt establishes accuracy. See the analysis summary and reviewer round 2 response for the corresponding evidence.
