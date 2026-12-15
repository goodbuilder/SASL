# GNSS Baseline Yaw Branch Selection for Field Stereo Measurement

Anonymous working manuscript

## Abstract

Long-range stereo measurement depends on a camera-pose estimate that is consistent with the GNSS baseline and the image geometry. This paper characterizes Workstation's GPS Yaw 90° method, which forms two camera-forward yaw candidates perpendicular to the horizontal P1-to-P2 GNSS baseline and selects a branch using the P1 and P2 Pixhawk yaw references. We analyzed three selected nominal 1× Goheung sessions containing 673 paired detections. The selector recorded the −90° branch in every pair, and both yaw references preferred that branch in all 673 cases. However, both references were at or below the code's 2 s stale-advisory threshold in only 184 pairs. For the paired range comparison, we retained only detections with positive depths in both cameras under both methods; 30 pairs in the degraded session had negative depths for both methods and were excluded. The forward-depth paired median GPS Yaw 90° range differences from PIXHAWK_RTK_LIVE were +34.86 m, +0.50 m, and −27.13 m across sessions. No independent ground truth is available. We therefore report logged branch behavior and method-conditioned range outputs, not absolute accuracy or superiority. A planned independent survey will test the accuracy hypothesis.

**Keywords:** stereo measurement; GNSS baseline; camera yaw; Pixhawk; field characterization; ground truth

## Introduction

Stereo systems need camera intrinsics, relative camera pose, paired image observations, and a frame contract for the resulting 3D point. A field system may estimate camera pose from direct Pixhawk attitudes, GNSS positions, a calibrated stereo transform, or a combination of these sources. These choices can produce different range estimates from the same image detections.

Workstation includes a method called GPS Yaw 90°. It uses the horizontal direction of the P1-to-P2 GNSS baseline to form two camera-forward yaw candidates at ±90°. It then chooses between them from the yaw references reported by the two Pixhawks. We select this method as the primary method. The planned independent survey will test the hypothesis that it yields lower field error than PIXHAWK_RTK_LIVE. The current Goheung archive contains no independent position or orientation reference, so the present study does not test that hypothesis.

The study asks two narrower questions that the current data can answer. First, does the selector repeatedly choose the same yaw branch in the included field sessions? Second, how different are its range outputs from PIXHAWK_RTK_LIVE when both methods use the same left and right detections? These questions describe the method's logged behavior. They do not establish which estimate is closer to truth.

The paper's contribution is an operational evidence chain for this specific camera-forward branch path: it records the branch scores and yaw-reference ages, compares the two pose paths on the same detections, and separates forward-depth pairs from signed-depth diagnostics. The three-session analysis characterizes these outputs and defines the independent survey needed to evaluate accuracy. It does not propose a new general GNSS attitude estimator, estimate the actual camera-to-Pixhawk boresight, or claim absolute measurement accuracy.

## Related work

Dual-GNSS baselines have been used to initialize vehicle yaw in visual-inertial-GNSS localization. Souza et al. subtract a known antenna mounting angle from the baseline direction to initialize vehicle yaw, then estimate vehicle pose in a factor graph [1]. Their output is vehicle pose. Workstation instead selects between two perpendicular camera-forward candidates for stereo target measurement.

Ding et al. use a known baseline-length constraint to improve carrier-phase ambiguity resolution and derive vehicle heading and pitch [2]. That method estimates platform attitude from carrier-phase observations. Workstation uses the azimuth of a P1/P2 position difference and Pixhawk yaw references to select a fixed ±90° camera-yaw branch.

Other studies estimate camera-navigation or stereo extrinsics. Gopaul et al. combine stereo auto-calibration with GPS/INS measurements to estimate camera and navigation-system relationships [3]. Kozlov and Kapralov estimate GNSS/IMU angular misalignment under rotation-excitation conditions [4]. Wang et al. use GNSS or range geometry, inclinometers, and image features to calibrate outdoor stereo extrinsics [5]. These methods estimate a broader transform or calibration quantity. The Workstation method applies a fixed perpendicular-mount assumption and selects one yaw branch for each measurement attempt.

Zhang et al. combine two non-overlapping ground-camera views to measure high-rise structural displacement, using surveyed GNSS camera/target geometry and inclinometer orientation [6]. Their controlled translation-stage test provides a relevant ground-camera measurement comparison. Their estimand is structural displacement from non-overlapping views, rather than the stereo target-point position estimated here.

The distinction is the operation being evaluated. The current paper does not claim that GNSS-baseline heading, stereo calibration, or camera-to-navigation alignment is new. It characterizes the specific P1/P2 baseline-to-camera branch-selection path in an operating stereo workstation and keeps branch evidence separate from target-position accuracy.

## System and method

### Coordinate and time contracts

The GNSS receiver positions are recorded as WGS84 latitude, longitude, and altitude. Workstation computes the right/P2-minus-left/P1 displacement from altitude_m, the producer's MSL-height field, in local NED metres ordered [North, East, Down]. altitude_ellipsoid_m is retained separately and is not substituted. With Earth radius R = 6,378,137 m and mean latitude φ̄, the local approximation is N = R Δφ, E = R cos(φ̄) Δλ, and D = −Δh, with φ̄, Δφ, and Δλ expressed in radians and Δh in metres. The horizontal baseline azimuth is θb = wrap360(deg(atan2(East, North))), where atan2 returns radians, deg converts to degrees, and wrap360 maps to [0°, 360°). North is 0° and clockwise-positive.

Pixhawk attitude is a separate orientation input. Its quaternion is ordered WXYZ and rotates PX4 body FRD components into world NED. The yaw selector uses the P1 and P2 Pixhawk yaw references to choose a branch; it does not treat those yaw values as target-position truth.

Image pixels use (u right, v down). Rays and camera-to-camera transforms use OpenCV optical RDF, ordered [Right, Down, Forward]. The configured mount maps optical camera axes to PX4 body FRD: [F,R,D]body = [Z,X,Y]optical for optical components [X,Y,Z] = [Right,Down,Forward]. Its optical-to-body matrix is [[0,0,1],[1,0,0],[0,1,0]]. The public triangulated position is attempt-local baseline_center_frd, ordered [Forward, Right, Down], in metres. Range is a separate scalar in metres. The attempt-local point is not a global NED coordinate.

Left and right image detections are paired using host app_receive_monotonic time. RTCP/NTP observations are retained as timing metadata but do not measure sensor exposure time. For each attempt, the selected baseline uses the latest available P1/P2 GPS snapshots at attempt capture; Workstation does not interpolate them to a common sensor epoch. The P1/P2 position timestamps in the selected logs use app_monotonic_receive. The corresponding 50 ms policy threshold therefore applies to host receive-time separation, not the difference between GNSS sensor acquisition epochs. Paired sensor acquisition timestamps are absent from these records.

### GPS Yaw 90° branch selection

Let N and E be the horizontal components of the P1-to-P2 GNSS baseline in local NED. The method computes θb = wrap360(deg(atan2(E, N))), then forms θ− = wrap360(θb − 90°) and θ+ = wrap360(θb + 90°). The wrap operation maps compass headings to [0°, 360°) and angular errors to [−180°, 180°). These are camera-forward yaw candidates under the assumption that camera forward is perpendicular to the P1-to-P2 baseline.

For each available Pixhawk yaw reference ψk, the method calculates the absolute wrapped angular error to each candidate. It averages the available errors for each branch and selects the branch with the smaller score; a score tie selects −90°. When both P1 and P2 references are available, consensus records whether each reference separately prefers the same branch. The method marks a score margin below 5° as low margin. An operator Reverse setting flips the automatically chosen branch after scoring.

The yaw-reference ages recorded for an attempt are the elapsed host-monotonic time from each Pixhawk attitude receipt to the frozen attempt time. Workstation adds an advisory when a Pixhawk attitude age exceeds 2 s but can still compute using the available value. The current analysis reports branch behavior both across all recorded attempts and in a sensitivity subset where both yaw-reference ages were at or below 2 s. This software advisory threshold is an input-freshness condition, not a camera-yaw accuracy limit.

For the selected geometry, Workstation combines the shared selected yaw with the left Pixhawk roll and pitch to create the left body-to-NED orientation and with the right Pixhawk roll and pitch to create the right orientation. Thus, the two cameras retain separate roll and pitch readings but use the same selected yaw. PIXHAWK_RTK_LIVE instead uses the independently recorded left and right Pixhawk attitudes.

The P1/P2 GNSS position difference also supplies the translation used by triangulation. Workstation rotates the NED baseline into the left optical-camera RDF frame using the selected left pose and the fixed camera mount mapping. The stored geometry treats the antenna baseline as a camera-baseline proxy; it does not apply a surveyed antenna-to-optical-center lever arm.

### Stereo triangulation and result status

The method uses each detection and its camera intrinsic matrix to form an undistorted optical RDF ray. It rotates the right ray into the left-camera RDF frame, finds the closest point on each ray line and takes their midpoint, then converts the result to the attempt-local baseline-center FRD frame. The origin is the midpoint between the left optical origin and the selected right-camera origin estimate. The right-camera origin is based on the GNSS antenna baseline proxy, not a surveyed optical center. The distance is the norm from that attempt's baseline-center origin.

Workstation labels a calculable attempt ESTIMATED when at least one advisory warning is present. A hard block yields INVALID; no hard block and no advisory yields VALID. The GPS Yaw 90° path always records the perpendicular-mount assumption as an advisory. Therefore, ESTIMATED is a calculation-status label, not an accuracy classification. VALID would not by itself establish accuracy either.

The Workstation diagnostic geometry policy retains finite closest-ray midpoint results with negative signed depths or large closest-ray gaps. The two closest points are expressed in the common left-camera optical frame; their gap is a scalar Euclidean distance in metres. It is a geometry diagnostic and is not an error against surveyed truth. For the primary paired range table, we apply an offline forward-depth eligibility rule: both methods must report positive left-camera and right-camera depths for the same detection pair. A pair failing this rule remains in the source records and is counted as a diagnostic output, but it is not interpreted as a forward target range. This analysis filter does not modify the saved Workstation measurements. It tests forward depth only; no validated closest-gap cutoff is available, so no gap cutoff is applied and gap distributions are reported separately.

### Main method and comparison

GPS Yaw 90° is the primary method. PIXHAWK_RTK_LIVE is a secondary comparator because the archived workbook evaluates both methods on the same image-pair detections. Paired range differences are defined as GPS Yaw 90° range minus PIXHAWK_RTK_LIVE range. A positive value means the main method returned a larger range for that pair. No ground-truth error is calculated.

## Data and analysis

### Session selection

We selected three sessions from the nominal 1× zoom, 101–300 paired-measurement grouping that contain both method outputs and a recalculated workbook. They are dated 8, 9, and 10 September 2026 and contain 168, 262, and 243 recorded pairs. Selection is based on zoom grouping, both methods being available on the same pair, and the archived sample-size grouping. The 10 September session's degraded-storage status is retained in the results. The analysis package does not establish the denominator for every Goheung trial, so we do not describe these sessions as a census of the archive.

All three workbooks reference the same intrinsic-profile hash. They record 1280×720 images, fx=fy=1030.206 pixels, principal point (639.5, 359.5) pixels, and zero distortion coefficients. The workbook calibration records show zero calibration images and 0 pixels of reprojection error. These stored fields do not document an independent calibration validation.

The scene and target class vary by session. The 8 September session contains 167 helicopter pairs and one fighter-jet pair. The 9 September session contains 262 person pairs. The 10 September session contains 238 person pairs, three truck pairs, and two airplane pairs. Results are summarized by session rather than pooled across targets.

### Analysis

For each paired detection, the analysis reads both method ranges and each method's signed left/right depths from the recalculated workbook. The primary range comparison keeps the same detection pair only when both methods have positive depth in both cameras. It reports the total recorded pair count, the forward-depth pair count, per-session median and range for each method, the median signed paired difference, and the Q1–Q3 interval of absolute paired differences. Thirty pairs in the 10 September session had negative depths in both cameras under both methods; they remain diagnostic records but are excluded from the forward-depth table.

GPS snapshot ages and closest gaps are read from the method-evaluation JSONL fields baseline.left_age_at_capture_s, baseline.right_age_at_capture_s, and result.triangulated.closest_gap_m. The analysis also counts yaw-reference age at attempt capture, selected branches, P1/P2 branch preferences, branch-score margins, P1/P2 app-receive time separation, baseline fix labels, signed-depth outcomes, and advisory-derived status. The 2 s yaw-reference age limit and 50 ms P1/P2 receive-time limit are existing Workstation advisory thresholds, not calibrated accuracy cutoffs.

These statistics are descriptive. Adjacent image pairs are temporally related, target classes and station conditions differ by session, and no independent truth is available. The paper does not calculate confidence intervals for accuracy or treat 673 frames as 673 independent field trials.

## Results

### Paired range outputs

**Table 1. Forward-depth range outputs for identical image-pair detections**

The table includes only pairs with positive left and right depths under both methods. Values are medians (minimum–maximum) in metres. Δ is GPS Yaw 90° minus PIXHAWK_RTK_LIVE. The final column gives Q1–Q3 of absolute paired differences.

| Session | Total / forward pairs; archive storage state | GPS Yaw 90° (m) | PIXHAWK_RTK_LIVE (m) | Median signed Δ (m) | Absolute Δ Q1–Q3 (m) |
| --- | --- | --- | --- | ---: | --- |
| 8 September | 168 / 168; READY | 111.74 (36.82–144.62) | 77.01 (31.96–91.18) | +34.86 | 33.09–36.43 |
| 9 September | 262 / 262; OK | 26.73 (26.06–26.80) | 26.22 (25.65–26.35) | +0.50 | 0.49–0.52 |
| 10 September | 243 / 213; DEGRADED | 105.99 (92.56–225.49) | 133.16 (113.35–456.33) | −27.13 | 26.66–27.92 |

The direction of the paired difference changed across sessions. On 10 September, the 30 pairs with both methods' left and right depths below zero were retained by Workstation as signed-depth diagnostic outputs but excluded from Table 1. The remaining 213 forward-depth pairs had signed differences from −234.89 m to −20.79 m. The all-solver-output range medians before this filter were 105.73 m for GPS Yaw 90° and 132.85 m for PIXHAWK_RTK_LIVE. The forward-depth table shows method-conditioned output differences; neither summary identifies which output is closer to the target's true range.

All 673 GPS Yaw 90° outputs were marked ESTIMATED. This follows from advisory warnings, including the method's perpendicular-mount assumption. In the first session, PIXHAWK_RTK_LIVE had two VALID and 166 ESTIMATED results. All comparator outputs in the other two sessions were ESTIMATED. Neither state reports error against ground truth.

### Branch selection and sensor timing

The selector recorded the −90° candidate in all 673 attempts. Both P1 and P2 yaw references were present and each preferred −90° in all 673 attempts. No preference disagreement or low-margin decision was recorded. The median difference between branch scores ranged from 167.16° to 173.37° by session. This margin measures separation between branch scores, not yaw uncertainty or camera-orientation accuracy.

**Table 2. Yaw-reference age and P1/P2 app-receive separation at attempt capture**

| Session | P1 yaw age median / P95 (s) | P2 yaw age median / P95 (s) | Both yaw ages ≤2 s | P1/P2 receive Δ median / P95 (s) | Within 50 ms |
| --- | --- | --- | ---: | --- | ---: |
| 8 September | 22.25 / 72.55 | 24.15 / 81.89 | 12/168 | 1.87 / 23.40 | 4/168 |
| 9 September | 2.18 / 8.03 | 6.24 / 14.75 | 103/262 | 2.09 / 10.58 | 18/262 |
| 10 September | 28.94 / 55.62 | 31.22 / 56.02 | 69/243 | 1.15 / 3.86 | 16/243 |

The 2 s threshold is the Workstation stale-attitude advisory; older references still produced logged branch outputs. In the sensitivity subset where both yaw references were no older than 2 s and both methods had positive depths, the paired counts were 12, 103, and 57. The branch remained −90° in all three subsets. Their median signed range differences were +39.24 m, +0.51 m, and −27.67 m. These results describe the recorded inputs and outputs, not the true camera yaw.

All 673 baseline records identify the GPS clock domain as app_monotonic_receive. Paired GNSS receiver-acquisition timestamps were absent, so the P1/P2 delta in Table 2 is a host receive-time separation, not sensor measurement-epoch skew. The 50 ms advisory applies to this receive-time separation. It does not establish the effect on baseline geometry, particularly if camera stations were stationary.

Left/right detection app-receive separations had session medians of 23.8, 17.6, and 23.6 ms and P95 values of 59.8, 45.4, and 58.7 ms. Their maximum observed values were 126.8, 68.3, and 86.1 ms. These host receive-time differences do not measure camera exposure-time differences.

The median P1→P2 baseline lengths were 25.118, 25.199, and 25.334 m by session. Baseline fix labels were GOOD for all 168 pairs on 8 September, GOOD for 251 and DEGRADED for 11 pairs on 9 September, and DEGRADED for all 243 pairs on 10 September. The 10 September archive storage state is also DEGRADED and is reported separately from GNSS fix quality.

### GPS snapshot age and closest-ray diagnostics

**Table 3. GPS app-receive age at capture and closest-ray gaps**

GPS age values use all recorded attempts. Gap values use the same forward-depth intersection as Table 1 (168, 262, and 213 pairs). Age is median / P95 in seconds; gap is median / P95 / maximum in metres.

| Session | P1 GPS age (s) | P2 GPS age (s) | GPS Yaw 90° gap (m) | PIXHAWK_RTK_LIVE gap (m) |
| --- | --- | --- | --- | --- |
| 8 September | 22.40 / 72.73 | 24.51 / 82.41 | 2.24 / 2.63 / 4.88 | 1.62 / 1.88 / 2.88 |
| 9 September | 2.03 / 7.84 | 6.07 / 14.74 | 0.48 / 0.53 / 4.50 | 0.50 / 0.54 / 4.51 |
| 10 September | 28.93 / 55.51 | 31.22 / 55.97 | 3.48 / 4.37 / 7.09 | 4.01 / 4.94 / 8.98 |

The GPS snapshot ages are attempt time minus each position message's host receive time, recorded as left_age_at_capture_s and right_age_at_capture_s. They describe how long the host retained the input, not sensor measurement age. P1/P2 ages exceeded 1 s in 160/162 of 168 attempts, 173/175 of 262, and 174/175 of 243, respectively. Using the code's default GPS readiness age of 1 s as a descriptive sensitivity boundary, both position ages were within 1 s in 6, 70, and 65 attempts. Their forward-depth intersections contained 6, 70, and 54 pairs, with median signed range differences +43.75, +0.49, and −27.70 m. This subset does not also require the yaw-age filter and does not certify the full runtime readiness policy or accuracy.

Positive depths do not imply a small closest-ray gap. Table 3 reports the retained geometric mismatch without introducing an unvalidated gap cutoff or interpreting a smaller gap as lower position error. The primary range results remain conditional on forward depth alone. Neither GPS receive age nor inter-receiver receive separation quantifies baseline error without independent station-motion evidence.

## Discussion

### What the current data show

The two-reference branch selector recorded the same −90° choice across the three selected sessions. Both yaw references were no older than 2 s in only 184 of 673 attempts, and the product marks older attitudes with an advisory rather than blocking the estimate. The 184-attempt fresh subset retained the −90° selection, but its references are still selector inputs and not independent camera-orientation truth.

The forward-depth paired range outputs vary by session. One session shows a median difference of about 0.50 m, while the other two show median differences of about +34.86 m and −27.13 m. The 10 September table includes 213 forward-depth pairs; 30 additional pairs had both camera depths negative under both methods. The comparison does not establish an accuracy ranking. The sessions differ in targets, baseline quality, storage state, and input freshness, and the current data contain no independent range or position truth.

The hypothesis for the planned independent survey is that GPS Yaw 90° has lower field error than the direct Pixhawk yaw path. The present results can motivate and scope the test, but they cannot confirm it.

### Limits of the current evidence

First, no surveyed target position or independently surveyed camera pose is available. The method therefore has no external reference for absolute range error, 3D-position error, or camera-yaw correctness.

Second, the method assumes the camera-forward axis is perpendicular to the P1-to-P2 baseline. It selects one of two branches but does not estimate the mount angle or camera-to-Pixhawk boresight. The GNSS antenna baseline is also used as an optical-baseline proxy without a measured lever arm.

Third, the P1/P2 app-receive time separation frequently exceeds Workstation's 50 ms advisory threshold. The sensor acquisition-epoch difference is unavailable in these logs, and Table 3 shows that position snapshots were often retained for many seconds before capture. Since the stations may have been static, this receive-time separation cannot be converted directly to baseline error. A future experiment should record host receive and GNSS acquisition timestamps separately, and should synchronize the position inputs or measure station stability independently.

Fourth, the archived intrinsic-profile records are incomplete as calibration evidence: they list zero calibration images and 0 pixels reprojection error. A future accuracy test should use a verified zoom-specific calibration and archive its source images, fit residuals, profile hash, and uncertainty.

Finally, the data cover one nominal zoom and one site. They do not establish performance across zoom levels, camera pairs, weather, temperature, target ranges, target classes, or moving-camera conditions. RTCP/NTP values do not establish exposure time, and the paper makes no exposure-synchronization claim.

### Ground truth validation plan

The next experiment will compare GPS Yaw 90° and PIXHAWK_RTK_LIVE on the same detected image pairs against an independent survey. A total station or equivalent survey should measure each target control point, both camera optical centers, and the P1/P2 antenna positions. The antenna-to-camera lever arms and actual baseline-to-camera mounting angle should be measured separately. The reference frame should be tied to a local site datum and transformed explicitly to NED or ENU; each attempt-local baseline_center_frd estimate must be transformed using that attempt's surveyed camera pose before 3D errors are computed. The experiment should record both host receipt timestamps and sensor acquisition timestamps, and should either keep both yaw references within 2 s of the attempt or report stale-reference strata separately.

The first campaign should hold zoom fixed at 1×, use several static targets at distinct ranges, and repeat independent camera setups and target observations. It should retain raw images, camera calibration evidence, attitude age at each attempt, host-receive and sensor-acquisition timestamps, method warnings, signed depths, closest-ray gaps, and both method outputs. If camera stations remain fixed, their positions should be surveyed before and after each block so that asynchronous messages can be interpreted.

The primary endpoints will be paired absolute range error and paired 3D-position error against surveyed truth. Secondary endpoints will include signed bias, RMSE, 95th-percentile error, branch correctness against surveyed camera-forward yaw, output availability, and error by range and input-quality state. Confidence intervals should resample independent setup or target blocks rather than adjacent frames.

The superiority hypothesis passes only if a pre-registered interval for paired error reduction favors GPS Yaw 90°. The required application tolerance and sample size must be set before collection. If this criterion is not met, the paper should report the measured conditions and avoid claiming the method is more accurate.

## Conclusion

Workstation's GPS Yaw 90° method selects between two camera-yaw branches formed from the P1-to-P2 horizontal GNSS baseline. In three selected Goheung sessions, both Pixhawk yaw references preferred the −90° branch for all 673 paired detections. The same-image range outputs differed from PIXHAWK_RTK_LIVE, and the difference varied by session.

The current archive supports a field characterization of branch behavior and method-conditioned outputs. It does not support an absolute accuracy comparison. The next independent survey experiment is required to test the future accuracy hypothesis for GPS Yaw 90°.

## Data and code availability

The source recordings and workbooks remain in a protected local archive and are not included in this repository. The read-only extraction script and source hashes are included with this working manuscript. The software revision used for this draft still needs a repository tag or commit identifier before external submission. The authors must also decide whether a de-identified data package can be shared with reviewers and readers.

## References

1. V. Souza, J. Gaspar, J. F. P. Fernandes, and A. Bernardino, “Localization for car-like vehicles using loosely coupled dual-GNSS integration,” *Discover Vehicles*, vol. 2, art. 2, 2026. https://doi.org/10.1007/s44465-026-00004-5
2. W. Ding, W. Sun, H. Yan, W. Li, Y. Jiang, and Y. Gao, “Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint,” *Measurement*, vol. 239, art. 115492, 2025. https://doi.org/10.1016/j.measurement.2024.115492
3. N. S. Gopaul, J. Wang, and B. Hu, “Camera auto-calibration in GPS/INS/stereo camera integrated kinematic positioning and navigation system,” *Journal of Global Positioning Systems*, vol. 14, art. 3, 2016. https://doi.org/10.1186/s41445-016-0003-7
4. A. Kozlov and F. Kapralov, “Angular misalignment calibration for dual-antenna GNSS/IMU navigation sensor,” *Sensors*, vol. 23, no. 1, art. 77, 2023. https://doi.org/10.3390/s23010077
5. J. Wang, B. Guan, Y. Han, Z. Su, Q. Yu, and D. Zhang, “A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems,” *Remote Sensing*, vol. 15, no. 5, art. 1300, 2023. https://doi.org/10.3390/rs15051300
6. D. Zhang, Z. Yu, Y. Xu, L. Ding, H. Ding, Q. Yu, and Z. Su, “GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras,” *Remote Sensing*, vol. 14, no. 2, art. 379, 2022. https://doi.org/10.3390/rs14020379
