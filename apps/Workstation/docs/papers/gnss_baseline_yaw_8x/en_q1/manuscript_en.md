# Geometric characteristics of GNSS-baseline common yaw in 8× zoom stereo measurement: a field-recording study without independent ground truth

[Author names and affiliations: to be added]

Corresponding author: [name, postal address and e-mail: to be added]

**Target journal (default):** *Measurement* (Elsevier). Confirm the current quartile and author guidelines before submission.

---

## Highlights

- Common GNSS-baseline yaw is compared with per-camera Pixhawk yaw on identical pairs.
- Positive-depth outcomes reversed between two recording groups of 8× sessions.
- A 1° one-sided yaw offset changed the median range far more than a common offset.
- All 1,381 logged records were replayed without numerical difference.
- No ground-truth accuracy is claimed; an independent survey is still required.

---

## Abstract

Long-range stereo measurement requires camera orientations that agree with both the image geometry and the baseline between the cameras. We analyze a common camera yaw derived from a GNSS baseline (GPS Yaw 90°) in an 8× zoom stereo system and compare it with a per-camera path that uses each camera's own Pixhawk attitude (Pixhawk RTK), evaluated on identical detection pairs. Sixteen nominal 8× sessions comprising 1,381 logged records were grouped by recorded calibration state: Group A (13 sessions, no recorded calibration images) and Group B (3 sessions, recorded calibration images). In Group A, the common-yaw path gave positive depth in both cameras for 1,254 of 1,256 records, against 1,014 for the per-camera path; in Group B the order reversed (95 of 124 against 124 of 124). Among the 1,108 pairs with positive depth for both methods, the sign of the session-median range difference varied between sessions. Replaying the recorded selected-yaw geometry reproduced all logged outputs exactly. In a fixed-input perturbation, a +1° one-sided yaw offset changed the median range by 29.5% and 96.4% in two detailed cases, whereas a common offset of 1° changed it by less than 0.1%. No independent ground truth for target position or camera attitude was available, so the study does not establish the accuracy or superiority of either method. The results characterize conditional geometric outputs and failure patterns, and they specify the requirements of a planned independent survey.

**Keywords:** GNSS baseline; camera yaw; stereo measurement; zoom camera; Pixhawk; field recording

---

## 1. Introduction

Long-range stereo measurement combines four inputs: the intrinsic parameters of each camera, the relative position and orientation of the two cameras, time-consistent observations of the same target, and a defined output coordinate system [6,13]. Zoom optics extend the reach of a stereo pair but narrow its field of view. For the recorded nominal intrinsics of Group A (fx = fy ≈ 8241.6 px for a 1280-pixel-wide image), the horizontal field of view is about 8.9°. At this scale, a small relative rotation between the cameras moves the image of a distant target by many pixels, so the way camera orientation is obtained directly affects the computed range.

Two sources of camera orientation are common in field systems. The first is the attitude estimate of each camera's own autopilot or inertial unit. The second is a heading derived from a GNSS baseline between two positions. Dual-GNSS heading has been used for vehicle localization [1] and for calibrating the misalignment of a dual-antenna GNSS/IMU sensor [3], and the LAMBDA method underpins GNSS compass solutions [7]. GNSS information has also been combined with stereo-camera calibration [2,4,5]. The sources reviewed in Section 2 do not, however, examine how a baseline-derived common heading propagates into the range of a zoom stereo pair.

We study Workstation, an in-house application that triangulates detections from two cameras using two GNSS and Pixhawk units, P1 and P2. For each detection pair, the software can evaluate two camera-orientation paths. The primary path, GPS Yaw 90° (identifier PIXHAWK_RP_GPS_BASELINE_YAW), sets one common yaw for both cameras from the horizontal P1-to-P2 baseline, under the assumption that the camera-forward direction is perpendicular to that baseline. The comparison path, Pixhawk RTK live (identifier PIXHAWK_RTK_LIVE), uses each camera's own recorded attitude. Both paths use the GNSS baseline as the translation input. The comparison is therefore between two ways of constructing camera orientation, not between GNSS-based and non-GNSS methods.

We address three questions. (RQ1) How do the positive-depth outcomes and the range outputs of the two paths differ across sessions and recording groups? (RQ2) How do input-state diagnostics (input age, receive separation and ray gap) relate to these outputs? (RQ3) How do fixed-input perturbations of a common yaw and of a single camera's yaw change the stereo geometry?

The study does not claim that either path is more accurate. No independent target coordinates or camera attitudes were available. The accuracy experiment that would be needed is specified only as a set of requirements (Section 6.5). Our contributions are: (i) a documented construction of a GNSS-baseline common yaw for an 8× stereo pair, with its frame and timing conventions; (ii) a hash-verified offline analysis of 16 nominal 8× sessions that reports explicit denominators and the cases that contradict the main pattern; (iii) a conditional characterization of positive-depth outcomes and range differences; and (iv) a fixed-input comparison that separates the effect of a common yaw offset from that of a one-sided offset.

## 2. Related work

**GNSS baseline heading.** Dual-antenna GNSS gives the direction of a baseline, which can serve as a heading when the baseline is resolved reliably. Teunissen [7] presents the LAMBDA method for the GNSS compass, in which carrier-phase ambiguities are resolved before the baseline direction is used. Souza et al. [1] address localization of car-like vehicles through loosely coupled integration of dual-GNSS measurements. Kozlov and Kapralov [3] calibrate the angular misalignment between a dual-antenna GNSS unit and an inertial sensor. These works apply a baseline heading to a vehicle or to an inertial frame. The present study applies the same geometric idea to the optical axes of two cameras.

**GNSS-aided camera orientation and calibration.** Gopaul et al. [2] calibrate the camera of a stereo system integrated with GPS/INS. Wang et al. [4] calibrate relative extrinsic parameters of outdoor stereo vision systems with the help of sensors. Zhang et al. [5] measure long-range three-dimensional displacement of high-rise structures with two non-overlapping cameras, and their system includes a GNSS-based estimate of each camera's yaw angle. Unlike these studies, we do not estimate extrinsic or mounting parameters. The recorded intrinsics and each camera's roll and pitch are used as recorded, and only the yaw input is varied.

**Stereo ranging, timing and calibration.** Stereo triangulation for UAV distance estimation has been revisited recently [9]. Gueguen et al. [10] address GNSS-based time synchronization of stereo images, which is relevant to the timing diagnostics in this paper. Zhang [6] introduced a flexible planar calibration technique that is widely used for intrinsic calibration. Gao et al. [8] studied stereo camera calibration with a zoom lens for large-field digital image correlation in *Measurement*. Sims-Waterhouse et al. [11] and Ren et al. [12] develop uncertainty analyses for stereo-photogrammetric systems, in which several contributions must be quantified jointly. Hartley and Zisserman [13] provide the multi-view geometry and triangulation conventions used here.

In the sources we reviewed, none analyzes a GNSS-baseline common yaw for a zoom stereo pair under field-recorded conditions while separating its effect from that of a one-sided orientation error. This statement concerns the sources reviewed here and is not an exhaustive survey.

## 3. Methods

### 3.1 Frames, time and triangulation

The latitude and longitude of P1 and P2 are WGS84 values. The altitude is the mean-sea-level altitude used by the production code, and the ellipsoidal height is stored separately. The P2-minus-P1 difference is converted to a local north-east-down (NED) vector using the Earth radius R = 6,378,137 m and the mean latitude φ_m:

N = R·Δφ, E = R·cos(φ_m)·Δλ, D = −Δh,

with Δφ and Δλ in radians and Δh in meters. The baseline azimuth is θ_b = wrap360(atan2(E, N)) in degrees, measured clockwise from north and taken in [0°, 360°).

Each Pixhawk attitude is a WXYZ quaternion that rotates PX4 body FRD coordinates (forward, right, down) into world NED. Image pixels (u to the right, v downward) define rays in the OpenCV optical RDF frame (right, down, forward). The fixed optical-to-body map is [F, R, D]_body = [Z, X, Y]_optical, that is, the matrix [[0,0,1],[1,0,0],[0,1,0]].

Triangulation expresses both rays in the left-camera RDF frame, finds the closest points on the two ray lines, and takes their midpoint. The Euclidean distance between the two closest points is the ray gap (closest_gap_m). The output point is expressed in attempt-local baseline-center FRD coordinates (forward, right, down) in meters. Its origin is the midpoint between the left optical origin and an estimated right optical origin. The right origin uses the GNSS antenna baseline as a surrogate, and no surveyed antenna-to-optical-center lever arm is applied. Range is a separate scalar distance from this origin. The baseline-center frame is distinct from the global NED frame, and this paper analyzes only the baseline-center output and the scalar range.

Detection pairs are matched on the host receive time (app_receive_monotonic). Each measurement attempt freezes the latest available P1 and P2 position and attitude snapshots. The two positions are not interpolated to a common sensor time.

### 3.2 GNSS-baseline common yaw (GPS Yaw 90°)

The method forms two candidate camera-forward directions, θ_b − 90° and θ_b + 90°, which are perpendicular to the horizontal P1-to-P2 baseline. Each candidate is scored by its mean absolute circular difference from the available P1 and P2 yaw references, with differences taken in [−180°, 180°). The candidate with the smaller score is selected, and a tie selects −90°. A candidate margin below 5° is flagged as low. The selected yaw ψ is applied to both cameras. Each camera keeps its own roll and pitch from its Pixhawk. Figure 1 summarizes the construction and the calculation path.

**Figure 1.** Construction of the GNSS-baseline common yaw and its calculation path. (a) Baseline P1→P2 and common forward direction ψ in the horizontal NED plane. The arrows show the same direction drawn at P1 and at P2. They are perpendicular to the baseline and indicate direction only, not optical-center positions or surveyed mounting angles. (b) The GNSS baseline sets the common yaw ψ, which is combined with each camera's roll and pitch. The NED baseline is expressed in the left optical RDF frame, and triangulation gives the per-attempt output baseline_center_frd [F,R,D] relative to the midpoint of the estimated optical origins. No lever arm was surveyed, and the diagram is conceptual rather than a scaled installation drawing.

![Figure 1. Construction of the GNSS-baseline common yaw](figures/fig4_method_geometry.png)

If both cameras share the same yaw, a common offset leaves their relative rotation unchanged while changing how the baseline is represented in each camera frame. A one-sided change alters the relative rotation directly. Section 4.4 tests this structural difference with fixed inputs.

In all 1,381 analyzed records, both yaw references preferred the selected −90° direction, and no low-margin case occurred. We report this only as a logged input-state descriptor. It is not a correctness rate, because the selected direction was not checked against an independent attitude reference, and it is not a result of this study.

### 3.3 Timing and input status

Three quantities are kept distinct. The first is the receive separation between the two detections of a pair. The second is the age, at the attempt, of the P1 and P2 position inputs. The third is the age of the attitude inputs. Receive times are not exposure times, and the analyzed logs contain no paired GNSS acquisition timestamps.

An attitude input older than 2 s can add an advisory while the computation continues. The software uses 1 s as the default readiness age for GPS inputs and 50 ms as the default P1/P2 receive interval. In this analysis these values serve only as sensitivity boundaries. The complete runtime readiness configuration and gate state of each session were not fully restored, so these boundaries do not establish whether the original runtime passed its readiness checks. The status labels VALID, ESTIMATED and INVALID describe computability and advisories, not accuracy grades. A diagnostic solver retains finite results with negative depth and with large ray gaps.

## 4. Data and analysis

### 4.1 Candidate census and inclusion

A census of the 8× folder found 22 recalculation workbooks. This is a file-level census and does not establish 22 independent physical installations. Sessions were classified from their folder placement, the zoom values recorded in the software settings, and the source of the internal parameters. The classification is nominal and is not an independent optical magnification measurement. To avoid selecting favorable sessions, the inclusion rules were applied independently of the distance and depth results (Table 1).

**Table 1.** Candidate recalculation workbooks and their inclusion status (22 workbooks).

| Category | Workbooks | Treatment |
| --- | ---: | --- |
| Group A: no recorded calibration images; setting and source zoom both 8 | 13 | Primary analysis, reported session by session |
| Group B: recorded calibration images; setting and source zoom both 8 | 3 | Primary analysis, reported separately from Group A |
| Setting zoom 8, parameter source zoom 1 | 3 | Excluded; documented as a condition-mismatch case |
| No paired distance columns for the two methods | 2 | Excluded from the method comparison |
| Comparison workbook without an evaluation log | 1 | Excluded; identifier and time-input audit pending |

Group A and Group B both have a paired comparison column, one evaluation log per method, and zoom values (8, 8). Group A and Group B are kept apart because their calibration states differ. The split is not a selection of favorable outputs. Sessions with low-count or degraded save states are included. The session recorded on 7 September at 14:31 has no evaluation log, and its workbook repeats pair-sequence numbers, so records cannot be linked uniquely. We did not merge it into the analysis.

The 16 analyzed sessions were recorded between 7 and 10 September 2026, giving 1,256 records in Group A and 125 in Group B, or 1,381 in total. For one Group B record (pair sequence 38 of session B03), the evaluation log contains finite results but the workbook shows a pending entry. The workbook-based comparison therefore uses 44 finite pairs for B03. Adding the log record in a sensitivity check changes the B03 median difference from +106.36 m to +100.88 m, with the sign unchanged. For the workbook-to-log range comparison over the 1,380 finite workbook pairs, the largest absolute difference was about 3.6 × 10⁻¹² m.

### 4.2 Recorded session conditions

The P1-to-P2 baseline has a median of 24.76–25.21 m across the 16 sessions. Over all records it ranges from 24.74 m to 25.23 m.

*Group A (13 sessions).* The recorded calibration state is 1280 × 720 pixels, fx = fy ≈ 8241.647 px, principal point (639.5, 359.5) px and zero distortion. The recorded calibration image count and reprojection error are both zero. These values are therefore treated as nominal parameters, not as validated calibration results.

*Group B (3 sessions).* The left camera has fx/fy ≈ 9494.628/9477.547 px and the right camera has fx/fy ≈ 8436.207/8445.943 px. Both cameras have non-zero distortion coefficients. The recorded calibration images number 268 (left) and 286 (right), with reprojection errors of about 0.554 px and 0.506 px. These are calibration metadata, not an independent accuracy test. The two groups also differ in scene, date and time, so their differences cannot be attributed causally to the calibration state.

*Target classes.* The detector labels are model outputs, not verified target identities. Group A contains airplane, helicopter, kite and bird labels. Group B is dominated by helicopter labels.

### 4.3 Metrics and denominators

Four denominators are kept separate: (i) logged records; (ii) finite paired workbook outputs; (iii) pairs with positive depth in both cameras for each method, evaluated on finite pairs; and (iv) common positive-depth pairs, for which both methods satisfy the condition and on which range differences are computed. For each common pair, Δ is the GPS Yaw 90° range minus the Pixhawk RTK range. The median of the pairwise Δ values generally differs from the difference of the two medians. The ray gap is the distance between the two closest points in meters. The input age is the time between receipt of an input and the attempt.

All statistics are descriptive. Frames within a session are temporally correlated, and sessions are neither independent installations nor independent target blocks. We therefore do not compute confidence intervals or treat record counts as independent trials. The percentile ranges in the sensitivity analysis describe the spread of a fixed sample and are not confidence bounds.

### 4.4 Frozen-input replay and yaw-offset sensitivity

*Replay.* For the 1,381 primary-method records, we called the current Workstation triangulation and attitude functions to recompute the geometry after yaw selection. The inputs were the logged pixels, intrinsics and distortion, each camera's roll and pitch, the selected yaw and the NED baseline. At zero offset, the recomputed range, both depths and the ray gap matched the logged values exactly (maximum absolute difference 0). The replay did not recompute the branch score, the selection, or the comparison path. It verifies the numerical reproduction of the post-selection geometry only.

*Sensitivity.* For two cases, we held the detection inputs fixed and applied a yaw offset δ after selection. δ runs from −2° to +2° in steps of 0.05° (81 values). Two modes were compared. In the common mode, the selected yaw of both cameras changes by δ. In the right-only mode, only the right camera's yaw changes by δ, and the NED baseline is re-expressed in the left RDF frame. Pixels, intrinsics, distortion and roll and pitch are held fixed. The two cases are A11 and B02. A11 has 105 attempts, all with positive depth in the primary method at zero offset. B02 has 66 attempts, of which 52 have positive depth at zero offset. The remaining 14 B02 attempts are kept in the failure analysis of Section 5.1 and are excluded from this sensitivity sample. The metric is |R_δ − R_0|/R_0, where R_0 is the range originally computed by the software. It is not a reference value. Finite results with negative depth are retained in the distribution, and the forward fraction is reported separately.

The total number of computations is 25,434 (81 offsets × 2 modes × 157 fixed samples). All returned finite values. The two cases were chosen to illustrate contrasts visible in the data and are not random samples. The δ grid is an exploratory perturbation range chosen by us. It is not a measured sensor uncertainty.

## 5. Results

### 5.1 Positive-depth outcomes by method and group

Table 2 summarizes the counts, and Figure 2 shows them by session. In Group A, the common-yaw path gave positive depth in both cameras for 1,254 of 1,256 records (99.8%), whereas the per-camera path did so for 1,014 records (80.7%). Of the 1,256 records, 241 were positive only for the common-yaw path, one only for the per-camera path, and one for neither method.

In Group B, the order reversed. Of the 124 finite pairs, the common-yaw path gave positive depth for 95 (76.6%), and the per-camera path for all 124. Twenty-nine pairs were positive only for the per-camera path. At session level, B01 gave positive depth for the common-yaw path in only 1 of 14 records, B02 in 52 of 66 and B03 in 42 of 44.

Sessions A11–A13, recorded on 10 September 2026, contain 271 records. The common-yaw path gave positive depth for all 271, whereas the per-camera path gave it for 30. Sections 6.2 and 6.3 discuss why positive depth is not evidence of accuracy and how the sensitivity results relate to this pattern.

**Table 2.** Positive-depth outcomes by method and group. "Positive" means positive depth in both cameras.

| Group | Logged records | Finite paired outputs | GPS Yaw 90° positive | Pixhawk RTK positive | Both positive | Only GPS Yaw 90° | Only Pixhawk RTK | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A (no recorded calibration images) | 1,256 | 1,256 | 1,254 | 1,014 | 1,013 | 241 | 1 | 1 |
| B (recorded calibration images) | 125 | 124 | 95 | 124 | 95 | 0 | 29 | 0 |
| Total | 1,381 | 1,380 | 1,349 | 1,138 | 1,108 | 241 | 30 | 1 |

**Figure 2.** Share of records with positive depth in both cameras, by session and method. Bar ends show counts over the finite paired workbook outputs; one pending pair in B03 is excluded from the denominator. These fractions are computed before the common-pair filter. They are not accuracy measures.

![Figure 2. Positive-depth share by session and method](figures/fig1_forward_depth.png)

### 5.2 Range outputs on common positive-depth pairs

Table 3 gives the session-level medians on the 1,108 common positive-depth pairs. Fifteen sessions have at least one common pair. Twelve of them show a positive median Δ, meaning the GPS Yaw 90° range exceeds the Pixhawk RTK range. Three show a negative median Δ: A11, A12 and B01. A12 and B01 each rest on a single common pair, so the only substantial negative session is A11 (29 pairs). The sign therefore changes between sessions, and the session medians cannot be pooled into one accuracy figure.

**Table 3.** Range outputs on common positive-depth pairs, by session. Records/finite/common denote logged records, finite paired workbook outputs and common positive-depth pairs. Medians are in meters. Δ is the GPS Yaw 90° range minus the Pixhawk RTK range, computed pair by pair; its median is therefore not the difference of the two medians. A dash indicates no common pairs.

| Session | Records/finite/common | GPS Yaw 90° median (m) | Pixhawk RTK median (m) | Median of pairwise Δ (m) |
| --- | --- | ---: | ---: | ---: |
| A01 | 53/53/53 | 860.71 | 376.59 | 484.13 |
| A02 | 122/122/122 | 792.61 | 175.07 | 617.54 |
| A03 | 38/38/38 | 375.05 | 146.34 | 228.71 |
| A04 | 4/4/4 | 699.35 | 209.57 | 491.84 |
| A05 | 199/199/199 | 1051.30 | 589.79 | 461.51 |
| A06 | 17/17/16 | 3113.18 | 1750.74 | 1331.61 |
| A07 | 165/165/165 | 1862.24 | 1266.84 | 596.36 |
| A08 | 137/137/137 | 1393.10 | 822.53 | 570.57 |
| A09 | 20/20/20 | 2734.85 | 1022.37 | 1712.91 |
| A10 | 230/230/229 | 1069.82 | 585.00 | 484.40 |
| A11 | 105/105/29 | 385.34 | 1423.59 | −1038.32 |
| A12 | 145/145/1 | 461.08 | 2501.66 | −2040.57 |
| A13 | 21/21/0 | — | — | — |
| B01 | 14/14/1 | 73.27 | 247.58 | −174.32 |
| B02 | 66/66/52 | 1133.51 | 207.86 | 933.47 |
| B03 | 45/44/42 | 791.41 | 725.58 | 106.36 |

Figure 3 shows all 1,108 common pairs on logarithmic axes, separated into Groups A and B. The diagonal marks equal outputs. Most pairs (1,068 of 1,108) lie above it, where GPS Yaw 90° gives the larger range. The 40 pairs below it are concentrated in A11 (29 pairs) and A12 (1 pair), with one pair in B01 and nine in B03. It is an agreement line, not a truth line, and the points lie away from it for many pairs. Ranges on these pairs extend from about 50 m to about 11.7 km. The session-level points are temporally correlated, so they are not independent samples.

**Figure 3.** Range outputs of the two methods on the 1,108 common positive-depth pairs. Both axes are logarithmic and cover the same range. Each point is one detection pair. Overlapping points are shown with transparency. The diagonal denotes equal outputs and is not a reference for accuracy. Points from one session are temporally related and should not be read as independent samples or as evidence of a causal group effect.

![Figure 3. Paired range outputs](figures/fig2_paired_ranges.png)

### 5.3 Input age and ray gap

The input-state counts are as follows. Among the 1,381 records, both yaw references were within 2 s of receipt for 493 records (466 in Group A and 27 in Group B). Both GPS position inputs were within 1 s for 322 records (302 in Group A and 20 in Group B). The P1/P2 receive separation was within 50 ms for 72 records (71 in Group A and 1 in Group B). These subsets overlap only partially. Within the common positive-depth pairs, 306 have both yaw references within 2 s (302 in Group A and 4 in Group B), and 195 have both GPS inputs within 1 s (193 in Group A and 2 in Group B). Restricting the common pairs to those with both attitude inputs within 2 s does not remove the session-level differences. Positive session medians persist in A01–A10 (n = 4–66; medians +460 to +2,218 m). A11–A13 and B02 contain no such pairs, and B01 (one pair) and B03 (three pairs) have negative medians of −174 m and −1,229 m. The freshness subsets therefore do not address the B-group reversal, and several are too small to be informative.

Table 4 gives the ray-gap medians and 95th percentiles on the common pairs, together with the counts for the two freshness criteria. The gap is large in some sessions. The single common pair of B01 has a common-yaw gap of 25.05 m. The per-camera gap is largest in A12 (15.62 m, one pair), B03 (P95 15.38 m) and A11 (P95 12.08 m). For B02 and B03, the common-yaw gap has P95 values of 24.29 m and 24.30 m. A positive depth in both cameras therefore does not imply that the two rays meet closely.

**Table 4.** Ray-gap diagnostics on common positive-depth pairs and input-state counts over all records. Gap values are median/P95 in meters. Freshness counts are records meeting the criterion out of all records of the session. A dash indicates no common pairs.

| Session | Ray gap, GPS Yaw 90° (m) | Ray gap, Pixhawk RTK (m) | Both yaw inputs ≤ 2 s | Both GPS inputs ≤ 1 s |
| --- | ---: | ---: | ---: | ---: |
| A01 | 6.05/9.35 | 2.12/2.56 | 4/53 | 1/53 |
| A02 | 5.98/11.71 | 1.38/1.52 | 40/122 | 19/122 |
| A03 | 1.89/3.06 | 0.28/0.48 | 5/38 | 3/38 |
| A04 | 1.18/1.26 | 0.46/0.49 | 4/4 | 4/4 |
| A05 | 0.39/2.29 | 0.24/0.78 | 61/199 | 46/199 |
| A06 | 2.34/10.90 | 1.67/4.91 | 13/17 | 6/17 |
| A07 | 0.64/1.99 | 0.47/1.70 | 66/165 | 52/165 |
| A08 | 0.76/3.99 | 0.28/1.39 | 31/137 | 26/137 |
| A09 | 1.16/5.88 | 0.51/1.37 | 20/20 | 11/20 |
| A10 | 0.58/2.92 | 0.21/1.03 | 60/230 | 27/230 |
| A11 | 0.33/0.70 | 0.76/12.08 | 45/105 | 29/105 |
| A12 | 2.11/2.11 | 15.62/15.62 | 98/145 | 59/145 |
| A13 | —/— | —/— | 19/21 | 19/21 |
| B01 | 25.05/25.05 | 2.10/2.10 | 14/14 | 11/14 |
| B02 | 9.21/24.29 | 1.32/1.72 | 8/66 | 5/66 |
| B03 | 11.82/24.30 | 8.54/15.38 | 5/45 | 4/45 |

**Figure 4.** Input age and ray-gap diagnostics by session. (a) Fraction of all logged records in each session with both yaw inputs within 2 s, and separately with both GPS inputs within 1 s. The two criteria are separate and do not represent the runtime readiness pass rate. (b) Median common-pair ray gap for each method on a logarithmic axis. A13 has no common pairs and is not plotted. The A12 and B01 gaps are single values. The panels have different denominators, and no causal relation between freshness and gap is inferred.

![Figure 4. Input age and ray-gap diagnostics](figures/fig3_input_and_gap.png)

### 5.4 Attempt-level sequences of two cases

Figure 5 shows attempt-level sequences for A11 (105 attempts) and B02 (66 attempts), each on its own time axis. The top panel shows the selected NED yaw and the two Pixhawk yaw references. The middle panel shows the finite range outputs of both methods on a logarithmic scale, with open circles for positive depth in both cameras and crosses for other results. The bottom panel shows, for each attempt, the larger of the two yaw-reference ages, with a 2 s reference line. The time axis is the host attempt time of the primary method, set to zero at the first attempt of each session. The two methods are plotted at the same attempt times.

Each point is one attempt, and no lines connect them. The selected records do not carry a continuous target track identity, so the points cannot be linked into a target trajectory, and the figure does not show target motion. The two cases were selected to illustrate the contrast in Section 5.1. They are exploratory and are not a representative sample.

The figure also gives quantitative context that the range panels do not show. The two Pixhawk yaw references differ from each other: P2 minus P1 has a median of +2.75° in A11 (range +2.67° to +2.86°) and −6.04° in B02 (range −6.21° to −5.92°). The selected common yaw also differs from the references by different amounts. In A11 it exceeds P1 by a median of 7.06° and P2 by 4.30°. In B02 it exceeds P1 by 0.40° but P2 by 6.45°. The references are not attitude truth, so these differences cannot be attributed to either source. They show, however, that in these sessions the two paths construct camera orientations that differ by several degrees, more than the 1° offsets analysed in Section 5.5. The attitude inputs were also often stale. The larger of the two yaw-reference ages exceeded 2 s in 60 of 105 A11 attempts and in 58 of 66 B02 attempts, exceeded 10 s in 32 and 45 attempts, and reached 27.6 s (A11) and 39.8 s (B02). In the bottom panels the ages rise with attempt time over long stretches, a pattern consistent with a stalled attitude feed. We did not verify this in the logs.

**Figure 5.** Attempt-level sequences for A11 and B02. Top: selected NED yaw (0° north, positive clockwise) and the two Pixhawk yaw references. Middle: finite range outputs of both methods on a logarithmic scale; open circles denote positive depth in both cameras, and crosses denote other results. Bottom: the larger of the two yaw-reference ages at each attempt, with a 2 s reference line. Panels in each row share a y-axis range across the two cases. Points are individual attempts and are not connected. The yaw references are inputs to the choice of forward direction and are not independent camera-direction truth.

![Figure 5. Attempt-level sequences](figures/fig5_attempt_timeseries.png)

### 5.5 Fixed-input yaw sensitivity

Table 5 and Figure 6 summarize the sensitivity analysis. Common offsets produced small changes. Across ±2°, the median relative range change stayed at or below 0.20% in both cases, with the largest value (0.202%) at −2° for B02. Right-only offsets produced large changes. At ±0.5°, the median change was 20.2% (A11, −0.5°) to 33.2% (A11, +0.5°) and 22.2% (B02, +0.5°) to 24.5% (B02, −0.5°). At +1°, the median change was 96.4% for A11 and 29.5% for B02, with P10–P90 spans of 32.1–260.9% and 6.2–65.8%, respectively. Under the +1° right-only offset, the forward fraction fell to 67 of 105 for A11 and to 23 of 52 for B02.

The response is asymmetric in sign. For A11, the median right-only change is 96.4% at +1° and 33.6% at −1°. This asymmetry is expected from the nonlinear dependence of range on disparity, discussed in Section 6.3.

**Table 5.** Fixed-input yaw-offset sensitivity for the two cases. Entries are the median relative range change in percent, |R_δ − R_0|/R_0, with the P10–P90 range in parentheses. The right-only forward count is the number of fixed samples with positive depth in both cameras after the offset (A11: 105 fixed samples; B02: 52).

| Case | Offset δ (°) | Common offset: median (P10–P90) (%) | Right-only offset: median (P10–P90) (%) | Right-only forward count |
| --- | ---: | --- | --- | ---: |
| A11 | −2.0 | 0.045 (0.005–0.096) | 50.35 (32.75–73.85) | 105 |
| A11 | −1.0 | 0.013 (0.003–0.035) | 33.64 (19.57–58.50) | 105 |
| A11 | −0.5 | 0.005 (0.001–0.015) | 20.22 (10.84–41.32) | 105 |
| A11 | +0.5 | 0.009 (0.003–0.021) | 33.22 (13.84–215.90) | 104 |
| A11 | +1.0 | 0.026 (0.009–0.047) | 96.38 (32.11–260.89) | 67 |
| A11 | +2.0 | 0.081 (0.046–0.123) | 113.23 (33.00–1151.85) | 52 |
| B02 | −2.0 | 0.202 (0.118–0.932) | 57.28 (31.66–72.65) | 52 |
| B02 | −1.0 | 0.086 (0.044–0.451) | 41.49 (19.49–56.02) | 52 |
| B02 | −0.5 | 0.039 (0.018–0.222) | 24.46 (10.79–38.15) | 52 |
| B02 | +0.5 | 0.031 (0.010–0.214) | 22.24 (12.31–81.46) | 34 |
| B02 | +1.0 | 0.055 (0.013–0.421) | 29.51 (6.24–65.81) | 23 |
| B02 | +2.0 | 0.080 (0.004–0.811) | 59.90 (17.83–172.25) | 20 |

**Figure 6.** Exploratory yaw-offset sensitivity for the two fixed-input cases (A11 and B02). Both columns hold the 105 and 52 fixed samples with positive depth at zero offset. Top: median absolute relative range change with the P10–P90 band, in symmetric-log scale. Middle: forward fraction of the fixed sample. Bottom: median ray gap. The top and bottom panels use symlog scales that are linear below 0.1, with the same y-range within each row for both cases. The δ range is an exploratory choice. The shaded band is not a confidence interval, and finite results with negative depth are included in the distribution. A small response to a common offset does not by itself establish 3D position or bearing accuracy.

![Figure 6. Yaw-offset sensitivity](figures/fig6_yaw_sensitivity.png)

## 6. Discussion

### 6.1 What the recorded data support

Under the conditions recorded here, the common-yaw path kept positive depth in both cameras more often in Group A and less often in Group B. The sign of the session-level median range difference changed between sessions. The input-state diagnostics did not explain this pattern. In the two cases examined, a one-degree one-sided yaw offset changed the median range by tens of percent, whereas a common offset of the same size changed it by less than 0.1%. These statements concern the recorded geometric outputs. They do not establish which path is more accurate.

### 6.2 Positive depth and small ray gaps are not accuracy

A positive depth in both cameras means that the two rays meet in front of both cameras. It does not show that the meeting point is the target. Both paths can produce finite, positive and mutually consistent results from attitudes that are wrong but internally consistent. A small ray gap is similarly a measure of the mutual consistency of the two rays, not of their correctness. For this reason the paper reports these diagnostics without converting them into accuracy grades, and it does not treat branch agreement as a performance measure.

The B02 session illustrates this point. The per-camera path gave positive depth for all 66 attempts, with a median range of 208 m over its 52 common pairs. The common-yaw path gave positive depth for 52 of the 66 attempts, with a median of 1,134 m on the same 52 pairs. For the same detections, the two medians differ by more than five-fold, so at least one of them is wrong for most pairs. Positive-depth counts do not show which.

### 6.3 Why a common yaw and a one-sided yaw differ

The sensitivity results suggest a first-order geometric explanation. For a pinhole camera with focal length f, a relative yaw error δ shifts the image of a distant point horizontally by approximately f·tan δ. With the recorded Group A focal length (fx ≈ 8241.6 px), a 1° relative error shifts image coordinates by about 144 px. For a target at 1,000 m with a baseline of 24.8–25.2 m, the disparity is about 204–208 px. At 1,500 m it is about 136–139 px. A one-degree relative error is therefore comparable to the disparity of a long-range target, so a one-sided offset can change the computed range by tens of percent and can drive depth negative. A common offset shifts both images by nearly the same amount and leaves their relative rotation unchanged, so the disparity changes much less. Because range varies inversely with disparity, a shift that reduces the disparity can increase the range without bound, whereas a shift that increases the disparity can reduce the range by at most 100%. This accounts for the sign asymmetry in Section 5.5 and for the medians above 100% in Table 5. These are first-order estimates based on nominal parameters. The exact computation also includes the change in the baseline representation that a common offset produces, which the first-order argument does not capture. The numerical results in Section 5.5 are the basis for the statements about the common offset.

The same argument suggests a testable hypothesis. The per-camera path uses two independently recorded attitudes, so any yaw disagreement between the two units enters the relative rotation directly. The common-yaw path uses one yaw for both cameras and has no such disagreement by construction. The logged references already show disagreements of 2.75° (A11) and 6.04° (B02) (Section 5.4), larger than the 1° offsets analysed in Section 5.5. B02 nevertheless gave positive depth for every per-camera attempt despite its 6.04° disagreement (Section 6.2), so the disagreement alone does not determine whether a positive depth is correct. Whether the disagreement, the stale attitude inputs, or both explain the per-camera failures has not been tested. Relating yaw disagreement and input age to range error across all 16 sessions is the first step of a follow-up analysis.

### 6.4 Limitations

1. No independent ground truth was available for target positions, camera attitudes or lever arms. The data therefore cannot rank the accuracy of the two paths.
2. The Group A intrinsics are recorded nominal values with zero calibration images and zero reprojection error. Group B differs in scene, date and time. Parameter group, scene and time are confounded, and no causal effect of calibration state is identified.
3. The sessions are not independent installations, and their frames are temporally correlated. Several sessions contain very few common pairs (A04: 4; A12: 1; B01: 1; A13: 0). Their medians are not interpretable as session characteristics.
4. The two sensitivity cases were chosen to illustrate contrasts. The δ grid is an arbitrary exploratory range.
5. The input timing uses host receive times. Exposure times and paired GNSS acquisition timestamps are not available in these logs.
6. The lever arm between the GNSS reference and the optical centers was not surveyed. The right-origin estimate uses the GNSS antenna baseline as a surrogate.
7. Target identity is not verified, since no continuous track identifiers are available. Attempt-level plots are not target trajectories.
8. The detector labels are model outputs and have not been verified against the actual targets.
9. One Group B pair is pending in the workbook (Section 4.1). A sensitivity check with that pair is reported, but the primary tables exclude it.
10. For external submission, the software revision and the permitted data-access arrangement must be confirmed. The local repository link of the working copy is currently broken, so no commit identifier is given.
11. The per-camera path uses the attitude inputs directly, and in B02 they were often stale (Section 5.4). In B02 the GNSS positions used for the baseline were also old, with median receive ages of 12.1 s and 16.2 s, so the common yaw there is computed from stale inputs too. The freshness subsets are small (Section 5.3), so the results mix stale and fresh geometry.
12. The GNSS baseline on which the common yaw depends is computed from two position inputs whose host receive times can differ by several seconds (session medians up to 9.0 s in A01 and 8.5 s in A05). The baseline length stayed between 24.74 m and 25.23 m, which suggests a rigid pair with little relative motion, but the analysed logs cannot quantify any direction bias caused by unpaired receive times.
13. The yaw references are not attitude truth. In A11, the selected common yaw exceeds P1 by a median of 7.06° (Section 5.4), and the two references differ by 2.75° in that session. Without an independent attitude reference, these differences cannot be assigned to either source.

### 6.5 Requirements for an accuracy study

An accuracy claim requires an independent experiment designed before data collection. Such an experiment should include: surveyed reference points for the targets, with a pre-defined rule for matching each detection to a reference point; surveyed optical centers and antenna-to-optical lever arms; an independent attitude reference for each camera, or a surveyed mounting; recorded capture and receive times, the applied readiness configuration and gate states; acceptance criteria and a sampling plan fixed in advance; independent target blocks, rather than frames, as the unit of replication; and the reporting of failures and availability together with the errors. Success should be judged by a pre-specified criterion on three-dimensional position error and range error. Positive depth, ray gap and branch agreement should not be used as substitutes.

## 7. Conclusions

Using a GNSS-baseline common yaw for an 8× zoom stereo pair produced different positive-depth outcomes and range outputs from a per-camera attitude path, and the difference depended on the session and the recording group. Because the pattern reverses between groups, these data do not support declaring either path superior. Fixed-input perturbations show that the two forms of yaw error have very different consequences: a common offset changes range little, whereas a one-sided offset of one degree can change it by tens of percent. The results characterize conditional geometric behavior. An accuracy comparison requires an independent survey with criteria fixed before the data are collected.

---

## Data and code availability

Raw workbooks and evaluation logs are stored in a local archive that was read without modification. Relative paths and SHA-256 hashes of the 22 workbooks and 19 logs are listed in an inventory file, and the analysis stops if a hash differs. Scripts for the census, replay, sensitivity analysis, figure generation and document generation are provided in the repository folder. [To be completed by the authors: data-sharing conditions and the repository commit identifier.]

## Declarations

- Funding: [to be completed]
- Declaration of competing interest: [to be completed]
- CRediT authorship contribution statement: [to be completed]
- Declaration of generative AI and AI-assisted technologies in the writing process: [to be completed by the authors according to the journal's policy]
- Acknowledgements: [to be completed]

## References

1. V. Souza, J. Gaspar, J. F. P. Fernandes, A. Bernardino, Localization for car-like vehicles using loosely coupled dual-GNSS integration, *Discover Vehicles* 2(1) (2026) art. 2. https://doi.org/10.1007/s44465-026-00004-5
2. N. S. Gopaul, J. Wang, B. Hu, Camera auto-calibration in GPS/INS/stereo camera integrated kinematic positioning and navigation system, *Journal of Global Positioning Systems* 14 (2016) art. 3. https://doi.org/10.1186/s41445-016-0003-7
3. A. Kozlov, F. Kapralov, Angular misalignment calibration for dual-antenna GNSS/IMU navigation sensor, *Sensors* 23(1) (2023) art. 77. https://doi.org/10.3390/s23010077
4. J. Wang, B. Guan, Y. Han, Z. Su, Q. Yu, D. Zhang, Sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems, *Remote Sensing* 15(5) (2023) art. 1300. https://doi.org/10.3390/rs15051300
5. D. Zhang, Z. Yu, Y. Xu, L. Ding, H. Ding, Q. Yu, Z. Su, GNSS aided long-range 3D displacement sensing for high-rise structures with two non-overlapping cameras, *Remote Sensing* 14(2) (2022) art. 379. https://doi.org/10.3390/rs14020379
6. Z. Zhang, A flexible new technique for camera calibration, *IEEE Transactions on Pattern Analysis and Machine Intelligence* 22(11) (2000) 1330–1334. https://doi.org/10.1109/34.888718
7. P. J. G. Teunissen, The LAMBDA method for the GNSS compass, *Artificial Satellites* 41(3) (2006) 89–103. https://doi.org/10.2478/v10018-007-0009-1
8. Z. Gao, Y. Gao, Y. Su, Y. Liu, Z. Fang, Y. Wang, Q. Zhang, Stereo camera calibration for large field of view digital image correlation using zoom lens, *Measurement* 185 (2021) 109999. https://doi.org/10.1016/j.measurement.2021.109999
9. J. Zhuang, D. Yuan, G. Han, Z. Weng, R. Yan, W. Huang, W. Li, J. Xu, Revisiting stereo triangulation in UAV distance estimation, *Sensors* 26(15) (2026) art. 4798. https://doi.org/10.3390/s26154798
10. L.-A. Gueguen, M. Wieser, G. Mandlburger, GNSS-based time synchronisation of stereo images, *The International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences* XLVIII-G-2025 (2025) 535–540. https://doi.org/10.5194/isprs-archives-XLVIII-G-2025-535-2025
11. A. D. Sims-Waterhouse, M. Isa, S. Piano, R. K. Leach, Uncertainty model for a traceable stereo-photogrammetry system, *Precision Engineering* 63 (2020) 1–9. https://doi.org/10.1016/j.precisioneng.2019.12.008
12. Y. Ren, C. F. Cheung, C. Wang, X. Yang, Y. Cao, L. Li, P. Cao, Factorial-design-based uncertainty analysis for stereo-vision photogrammetry, *IEEE Transactions on Instrumentation and Measurement* 72 (2023). https://doi.org/10.1109/TIM.2023.3328705
13. R. Hartley, A. Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004.

## Appendix A. Session identifiers

**Table A1.** Session identifiers used in this paper and their original folder names and save states. Folder names are reproduced as recorded; "헬기 착륙" means helicopter landing, and "지나감" means a passing target.

| ID | Original session folder name | Original save state |
| --- | --- | --- |
| A01 | 20260907_150913 헬기 착륙 | not recorded |
| A02 | 20260908_101150_532180759+0900 | READY |
| A03 | 20260908_104000_975395639+0900 | READY |
| A04 | 20260908_134000_752560226+0900 | READY |
| A05 | 20260909_141506_673477082+0900 | DEGRADED |
| A06 | 20260909_143446_412884028+0900 지나감 | OK |
| A07 | 20260909_144257_510273330+0900 | OK |
| A08 | 20260909_150935_417713990+0900 | OK |
| A09 | 20260909_153552_159689948+0900 | OK |
| A10 | 20260909_154442_630696550+0900 | DEGRADED |
| A11 | 20260910_101043_567235008+0900 | DEGRADED |
| A12 | 20260910_104040_861358595+0900 | DEGRADED |
| A13 | 20260910_104835_817112058+0900 | OK |
| B01 | 20260908_143103_203156910+0900 | READY |
| B02 | 20260908_144112_460045641+0900 | READY |
| B03 | 20260908_153435_838095555+0900 | DEGRADED |
