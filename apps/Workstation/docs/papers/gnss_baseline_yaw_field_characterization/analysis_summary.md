# Selected Goheung analysis

## Scope and provenance

The analysis uses three selected sessions from the 1× zoom, 101–300 paired-measurement grouping. Each has both GPS Yaw 90° and PIXHAWK_RTK_LIVE results and a recalculated workbook. This package does not establish the denominator for every Goheung session or excluded trial.

| Session | Recalculated workbook | Method-evaluation log |
| --- | --- | --- |
| 20260908_145439_055874217+0900 ideal 1x long hover | 20260908_145439_055874217+0900_measurement_recalc.xlsx | raw/20260908_145439_055874217+0900_method_evaluations.jsonl |
| 20260909_134706_280991371+0900 | 20260909_134706_280991371+0900_measurement_recalc.xlsx | raw/20260909_134706_280991371+0900_method_evaluations.jsonl |
| 20260910_103112_746633543+0900 | 20260910_103112_746633543+0900_measurement_recalc.xlsx | raw/20260910_103112_746633543+0900_method_evaluations.jsonl |

The Goheung archive is outside the repository and remains user-protected. The analysis script accepts its root as an argument, reads the six listed files, and prints JSON to standard output. It writes no file. The following SHA-256 values identify the inputs analyzed:

| Session | Workbook SHA-256 | Method-evaluation log SHA-256 |
| --- | --- | --- |
| 2026-09-08 | 5fb548cb23827bbfea64654378d12bfc5171a82dfcd31c1a472e237697bc1cfe | 3084fb3d48a8469fea9f0e288d2ff1d47c594ec8d870836690cc553d14c29d5c |
| 2026-09-09 | 3fa06a11e22e5db57ee3df574d44db42164716aca4695fd7db693b201901d0d8 | f4d20f093edd9b2c87b535f0084fffb5dcccf186f83e383d478a1aa24ac90e17 |
| 2026-09-10 | ecc0b31891c2e9b5ed091c0b3000129ef4170c6ff8a8246f2bc8eab9ebe7852a | 3cfd343fba840548524cbb2b450bc6cbe3bd102ba0aa6524b09cfa74c06131e1 |

To reproduce the extraction, run the script with the protected archive root supplied at runtime:

~~~text
python3 apps/Workstation/docs/papers/gnss_baseline_yaw_field_characterization/analyze_selected_runs.py --data-root ARCHIVE_ROOT --compact
~~~

The extractor reads cached values in the workbook sheets 00_요약, 01_거리비교, 03_Calibration, and 90_Flat, then reads method-evaluation JSONL records for branch, timing, and quality-state evidence. It does not recalculate the Workstation solver from raw telemetry.

## Paired range outputs

Each row in 01_거리비교 is a paired image-detection record. The signed difference is GPS Yaw 90° range minus PIXHAWK_RTK_LIVE range. For the forward-depth comparison, both methods must have positive left-ray and right-ray depths on the same pair. The final column reports Q1–Q3 of absolute differences, not the IQR width. These are descriptive output differences, not errors against ground truth.

| Session | Total / forward-depth pairs | Archive storage state | GPS Yaw 90° median and range (m) | PIXHAWK_RTK_LIVE median and range (m) | Median signed difference (m) | Absolute difference Q1–Q3 (m) |
| --- | ---: | --- | --- | --- | ---: | --- |
| 2026-09-08 | 168 / 168 | READY | 111.74 (36.82–144.62) | 77.01 (31.96–91.18) | +34.86 | 33.09–36.43 |
| 2026-09-09 | 262 / 262 | OK | 26.73 (26.06–26.80) | 26.22 (25.65–26.35) | +0.50 | 0.49–0.52 |
| 2026-09-10 | 243 / 213 | DEGRADED | 105.99 (92.56–225.49) | 133.16 (113.35–456.33) | −27.13 | 26.66–27.92 |

The Workstation diagnostic triangulator retains finite signed-depth solutions, including negative depths. In the 2026-09-10 session, 30 of 243 pairs had negative left and right depths under both methods. The table excludes those 30 pairs from the forward-depth comparison. No selected pair had one method forward and the other behind. The all-solver-output range summary for that session was GPS Yaw 90° median 105.73 m (65.47–225.49 m) and PIXHAWK_RTK_LIVE median 132.85 m (58.64–456.33 m); it includes the 30 diagnostic pairs. The target classes also differed by session: the first session had 167 helicopter pairs and one fighter-jet pair; the second had 262 person pairs; the third had 238 person, three truck, and two airplane pairs. Do not pool the three session medians or describe one method as more accurate from these differences.

## Branch-selection and input-state evidence

| Session | Selected branch; P1/P2 both prefer −90° | Low margin | Branch-score margin median (°) | P1 yaw-reference age median / P95 (s) | P2 yaw-reference age median / P95 (s) | Both yaw ages ≤2 s | Forward-depth pairs among fresh subset |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-09-08 | 168 / 168 | 0 | 173.37 | 22.25 / 72.55 | 24.15 / 81.89 | 12 / 168 | 12 |
| 2026-09-09 | 262 / 262 | 0 | 167.16 | 2.18 / 8.03 | 6.24 / 14.75 | 103 / 262 | 103 |
| 2026-09-10 | 243 / 243 | 0 | 170.74 | 28.94 / 55.62 | 31.22 / 56.02 | 69 / 243 | 57 |

Across 673 attempts, both yaw references were present, both preferred the −90° branch, and no reference pair disagreed. The score margin is the difference between branch scores, not a yaw uncertainty or independent camera-orientation measure. The Workstation code adds a stale-attitude advisory when a Pixhawk attitude age exceeds 2 s but continues to calculate when the old value remains available. Both yaw references were at or below 2 s in only 184 of 673 attempts. In the forward-depth subset with both yaw references at or below 2 s, the paired counts were 12, 103, and 57; all three subsets still selected −90°. Their signed median range differences were +39.24 m, +0.51 m, and −27.67 m. These are freshness sensitivity results, not accuracy results.

The log clock domain for the baseline timestamps is app_monotonic_receive in all 673 attempts, and gps_selection_basis is latest_app_monotonic_at_attempt_capture. The P1/P2 delta is therefore the host app-receive timestamp separation, not the GNSS sensor measurement-epoch difference. The paired GNSS acquisition-time fields were absent in all 673 attempts. The default 50 ms policy adds an advisory to this receive-time separation; only 38 of 673 attempts were within that threshold. Whether this separation affected the baseline depends on station motion, which was not independently measured.

Left/right detection app-receive separations had session medians of 23.8, 17.6, and 23.6 ms and P95 values of 59.8, 45.4, and 58.7 ms. The session maxima were 126.8, 68.3, and 86.1 ms. These receipt-time intervals do not measure exposure-time differences.

## GPS snapshot age and closest-ray diagnostics

**Diagnostic table. GPS app-receive age at capture and closest-ray gaps**

GPS age values use all recorded attempts. Gap values use the same forward-depth intersection as the primary range table (168, 262, and 213 pairs). Age is median / P95 in seconds; gap is median / P95 / maximum in metres.

| Session | P1 GPS age (s) | P2 GPS age (s) | GPS Yaw 90° gap (m) | PIXHAWK_RTK_LIVE gap (m) |
| --- | --- | --- | --- | --- |
| 8 September | 22.40 / 72.73 | 24.51 / 82.41 | 2.24 / 2.63 / 4.88 | 1.62 / 1.88 / 2.88 |
| 9 September | 2.03 / 7.84 | 6.07 / 14.74 | 0.48 / 0.53 / 4.50 | 0.50 / 0.54 / 4.51 |
| 10 September | 28.93 / 55.51 | 31.22 / 55.97 | 3.48 / 4.37 / 7.09 | 4.01 / 4.94 / 8.98 |

The GPS snapshot ages are attempt time minus each position message's host receive time, recorded as left_age_at_capture_s and right_age_at_capture_s. They describe how long the host retained the input, not sensor measurement age. P1/P2 ages exceeded 1 s in 160/162 of 168 attempts, 173/175 of 262, and 174/175 of 243, respectively. Using the code's default GPS readiness age of 1 s as a descriptive sensitivity boundary, both position ages were within 1 s in 6, 70, and 65 attempts. Their forward-depth intersections contained 6, 70, and 54 pairs, with median signed range differences +43.75, +0.49, and −27.70 m. This subset does not also require the yaw-age filter and does not certify the full runtime readiness policy or accuracy.

Positive depths do not imply a small closest-ray gap. Diagnostic table reports the retained geometric mismatch without introducing an unvalidated gap cutoff or interpreting a smaller gap as lower position error. The primary range results remain conditional on forward depth alone. Neither GPS receive age nor inter-receiver receive separation quantifies baseline error without independent station-motion evidence.

## Output status and interpretation

The main GPS Yaw 90° method had 673 ESTIMATED results and no VALID results in these sessions. This status is generated when a calculable result has at least one advisory. The baseline-yaw resolver always records the assumed perpendicular mount as an advisory, so ESTIMATED does not imply that the value is inaccurate. Conversely, it does not establish accuracy. Only two PIXHAWK_RTK_LIVE results were marked VALID in the first session; the other comparator outputs were ESTIMATED.

## Calibration and coordinate-contract review

All three workbooks reference the same stored intrinsic-profile hash and a 1280×720 profile with fx=fy=1030.206 px, principal point (639.5, 359.5) px, and zero stored distortion coefficients. The calibration sheet records zero calibration images and 0 px reprojection error. These metadata are not independent evidence that the profile was experimentally validated. The median P1→P2 baseline lengths were 25.118 m, 25.199 m, and 25.334 m across the three sessions.

The calculation contracts verified in code and records are:

- GNSS positions are WGS84 geodetic. The P1-to-P2 difference is local NED [North, East, Down] metres using the producer's altitude_m MSL field; altitude_ellipsoid_m is retained separately. The horizontal heading is North-referenced and clockwise-positive.
- Pixhawk orientation is PX4 body FRD into NED, quaternion order WXYZ. GPS position frame and attitude orientation frame are distinct.
- Image coordinates are (u right, v down). Camera rays and relative transforms use OpenCV optical RDF [Right, Down, Forward].
- The public point is attempt-local baseline_center_frd [Forward, Right, Down] metres, with Range as a separate positive scalar in metres. Its origin is the midpoint of the left optical origin and the selected right-camera origin estimate. This is not WGS84, NED, or left-camera RDF.
- The right-camera origin is derived from the P1/P2 GNSS antenna baseline and the selected pose. The code describes the GNSS baseline as an optical-baseline proxy without a measured antenna-to-camera lever arm.
- Detection pairing uses host app_receive_monotonic time. The P1/P2 position delta also uses host app-receive timestamps in these records. Sensor acquisition epochs were not recorded as a paired timestamp. RTCP/NTP observations are record-only and are not sensor exposure-time truth.

**Coordinate contract checked:** WGS84 GNSS positions → local NED [N,E,D]; PX4 body FRD orientation → NED; optical RDF [R,D,F]; output attempt-local baseline_center_frd [F,R,D] plus scalar Range. No frame is relabelled as another.

The GPS-age and gap fields come from the method-evaluation JSONL: baseline.left_age_at_capture_s, baseline.right_age_at_capture_s, and result.triangulated.closest_gap_m. The gap is a scalar Euclidean distance between closest points represented in a common left-camera RDF frame. The 1 s subset is descriptive; session-wide effective readiness configuration and gate state have not been reconstructed.
