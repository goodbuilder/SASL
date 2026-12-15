# StereoWIRIS Workspace Layout

- Status: Revised after audit; adapter-backed implementation present
- Depends on: 00_PRODUCT_VISION.md, 01_USER_WORKFLOW.md, 02_INFORMATION_ARCHITECTURE.md

## 1. Main Window Structure

QMainWindow
- Menu Bar
- Primary Toolbar
- Left Navigation Dock
- Central Workspace
- Right Inspector Dock
- Bottom Diagnostics Dock
- Status Bar

Concept:

┌──────────────────────────────────────────────────────────────┐
│ Menu Bar                                                     │
├──────────────────────────────────────────────────────────────┤
│ Primary Toolbar                                              │
├──────────────┬───────────────────────────────┬───────────────┤
│ Navigation   │       Central Workspace       │ Inspector     │
├──────────────┴───────────────────────────────┴───────────────┤
│ Diagnostics                                                  │
├──────────────────────────────────────────────────────────────┤
│ Global Status                                                │
└──────────────────────────────────────────────────────────────┘

## 2. Priority

1. Workspace
2. Navigation
3. Inspector
4. Diagnostics
5. Toolbar / Status

## 3. Target Display

Primary target: 1920×1080 or larger, mouse+keyboard, landscape. 1366×768 remains usable with collapsible docks.

## 4. Menu / Toolbar

Toolbar height target: 28–34 px. Candidate groups: connection, preview/detection, recording, data, diagnostics.

## 5. Navigation Dock

Default width candidate: 220–280 px, initial ~240 px, minimum ~180 px. Use hierarchical tree.
When saved hidden, reveal it while the pointer is at the Workstation window's 5 px left-edge
strip; hide it 400 ms after the pointer leaves. A saved or manually shown Navigation remains
pinned, and temporary reveals do not overwrite saved dock state. Toolbar and View-menu toggles
remain the manual controls.

## 6. Workspace

Should receive approximately 55–65% or more of horizontal space under default layout. Local tabs are allowed inside one engineering context.

Camera and Pixhawk network candidate tables retain compact native QTableView geometry while adding
an `Assigned` role-set projection. Candidate count is runtime-variable. `Assign Camera NIC/P1/P2`
opens one native before/after confirmation; asynchronous STOPPING/APPLYING/VERIFYING/RECONNECTING/
ROLLING BACK status stays in the existing bounded status region and never rebuilds the table, moves
selection, changes scroll, or resizes adjacent controls.

## 7. Inspector Dock

Default width candidate: 280–340 px, initial ~300 px, minimum ~240 px. Contextual, compact, collapsible.

The Status group remains common where a source-backed channel exists. The section below it
changes its title and field labels for the active context (for example Camera pair, Base
operation, Physical alignment, or Data recording). Selecting a supported table row or
engineering value temporarily switches that section to Selection details. Inspector values
remain read-only projections and preserve the producer's frame, unit, and timestamp contract.

## 8. Diagnostics Dock

Default height candidate: 180–240 px, initial ~200 px. Initial tabs may be System, Log, Measurement. Opening Diagnostics shall not replace Workspace.

## 9. Status Bar

Height target: 22–28 px. Candidate indicators: CAM L/R, P1/P2, RTK, DET, MEAS, REC, FPS.

## 10. Collapsible Regions

Navigation, Inspector, Diagnostics may be hidden. Workspace remains dominant. Focus mode may temporarily hide docks.

## 11. Docking Behavior

Use stable default locations. Resizing required. Floating optional. Complex free docking is not necessary in first implementation.

## 12. Workspace Switching

Persistent shell remains unchanged; only Workspace and Inspector context changes.

## 13. Camera Workspace

Image-dominant, possibly left/right panes with compact facts below or beside. Preserve aspect ratio.

Camera readiness actions are ordered as IP discovery, WIRIS control, RTSP enablement,
and RTSP frame check. Left/right mapping and saving camera settings are kept in a separate
mapping/settings group.

The details region also contains a fixed-height `RTP / decode` text group for each side. It shows
worker-measured five-second rolling RTP packets/s, sequence-gap missing packets/s, estimated loss,
H.264 access-units/s, and decoded Hz without changing preview geometry.

## 14. Time / Sync Workspace

The field clock sequence is visible together: set WIRIS time from the PC, edit/apply/save
RTCP/NTP sync limits, and check stream evidence. Workstation timing evidence includes WIRIS
RTC/STUS-GDTI, live RTCP/NTP frame metadata, and the editable sync-limit contract; still-image
capture, FTP, and EXIF comparison remain Legacy-only.

## 15. Data and Measurement Workspaces

`Data` is the top-level storage/capture surface with `Status` and `Capture` tabs. Status owns the
fixed JSONL/CSV stream table, writer/queue/drop state, data-folder access, Retry Storage, and a file-manager
link to legacy recordings. A fixed second Files action row owns `Update Latest XLSX` and
`Open Latest XLSX`; a fixed two-line status strip shows target/published generation, state, row
count, and compact error while the tooltip retains full path/detail. Status also owns Target reference.
Capture owns HR/OZ events/import and ULog tools. Data does not expose Session lifecycle, package completeness,
legacy `review.xlsx`, or legacy catalog rows. The latest XLSX is a replaceable one-Measurement view,
not a restored Review workspace.

Measurement owns one `측정 시작`/`측정 종료` control and transient
`IDLE/QUEUED/STARTING/RUNNING/STOPPING/ERROR` status. The control stays enabled when storage is
degraded. Actual camera contention appears as QUEUED and resumes automatically. The readiness and
method tables remain evidence projections and preserve PX4, GNSS NED, candidate virtual-FRD/NED,
and OpenCV RDF contracts.

Baseline Yaw90 installation alignment is accessed in `Alignment > Baseline Yaw90`.
The Measurement method group has no installation-alignment shortcut button.

The Measurement Method comparison replaces the visible shared Quality/Result/WGS84
blocks. It uses a stable participant-row table with original FRD, existing per-method
midpoint/P1 horizontal FRD, and WGS84 modes. Row selection populates same-pair
Quality/Result/R,t details without changing calculation selection. Updates are coalesced
at 4 Hz while visible; a pair stays until terminal or one second, then moves to the
latest pair. Missing/partial coordinate outputs never erase successful relative results.
Legacy adapters remain internal; the former standalone WGS84 projection displays latitude/longitude in
degrees (nine decimals) and ellipsoid/MSL heights in metres (three decimals), using
the same latest accepted `DistanceHistoryPoint` as Range/Forward/Right/Down. The
two-column group uses the existing EngineeringValue component and follows the page
scroll. It shows time since that result, retains it with increasing age when no new
result arrives, replaces unavailable coordinates with `--` on a new result, and clears
when history is empty. Inspector clicks identify WGS84 and each height datum; neither
the screen nor Inspector interprets these coordinates as camera FRD.

## 16. Calibration Workspace

The primary surface keeps the local `촬영`, `계산·적용`, and `프로파일` tabs. `촬영` places
checkerboard status, capture commands, current-run/current-set counters, and the latest factual
status before an equal-width Left/Right overlay pair. This keeps critical evidence and commands
inside the unscrolled 1366x768 viewport even when Navigation, Inspector, and Diagnostics are open;
the preview continues immediately below. Live status rows have fixed height and elide long detail
into a tooltip, so they do not move controls, focus, selection, or scroll. Photo-set roots, exact
file selection, setup, diagnostics, raw K,D/R,t evidence and detailed command responses remain under
collapsed `고급 캘리브레이션`; the hidden owner UI is not a fallback.

## 17. Pixhawk / GNSS / Detection / Recording / Analysis

Baseline Yaw90 is the leftmost Method tab in Alignment, followed by Mountain + GNSS.
Mountain + GNSS remains the default selection. Baseline Yaw90's primary surface has an
existing-owner Preview control, two uncropped Live views with optional Center line, read-only
Attitude (P1/P2, Roll, Pitch, State, Age) and GNSS (azimuth, two vertex angles, State, Age) tables,
yaw candidates/Reverse Apply/Save, and collapsed midpoint reference. No level target is displayed.
Wheel up/down over either live image independently zooms its display 1×–8× around the cursor;
returning to 1× restores the centered full image. New frames retain the current display zoom.
The Center line follows the native image midpoint, stays one display pixel wide and disappears
when that midpoint is outside the zoomed view. Camera optical zoom and source pixels are unchanged.
Entering it hides the common frozen/reference/candidate regions without rebuilding their state;
leaving restores those regions. The tab receives existing frames and visible-only 4 Hz evidence.
The former Telemetry installation group, Calibration Center line and Measurement Reverse controls
are moved here; the Pixhawk common tables and all original measurement/recording semantics remain.
The live pair observes its outer viewport's Resize events through a coalesced, view-owned timer.
Height-only window changes and Diagnostics visibility/size changes therefore refit the videos even
when the scrollable content keeps its previous minimum height. Hidden tabs stop pending fit work.
On Yaw90 exit, only its owner-tagged Inspector detail is cleared; table/annotation/candidate
selections and unrelated Inspector selections remain intact.

Pixhawk, Base GNSS, and Alignment have separate Workstation pages. Pixhawk presents P1/P2
attitude, rover fix numbers, and NED/FRD baseline evidence. Directly below Connection it keeps a
bounded, horizontally scrollable NIC/address/route candidate table plus stable P1/P2 assignment
summaries; live status refresh must not rebuild that table or move its selection. Its `Pixhawk Parameters`
group has P1/P2 tabs, each split into Accelerometer, Gyroscope, Compass/Magnetometer,
Level Horizon, and manual Board Orientation groups. The first four groups provide a guarded
reset button that sends PX4 `param reset` only for that group's parameters and then refreshes
the readback; Board Orientation is explicitly manual and has no calibration reset. Priority
values are shown with their PX4 semantic label and raw number. These values retain the PX4
sensor-axis/board-parameter contract and are not converted to NED, ENU, or camera frames.
The P1/P2 MAG Priority cards also show a bounded read-only `sensor_mag instance → device_id →
role/CAL_MAG slot` topology map, a priority candidate preview, and the actual
`vehicle_magnetometer` device. Priority combos stage edits per side and readback refresh never
overwrites them; `Discard` restores confirmed PARAM values. Candidate and actual are deliberately
separate. CAN2 stays editable outside the stock range. A known PX4 1.17 sparse-voter gap blocks
Apply and names the disabled lower instance; incomplete topology marks the guard unavailable.
Draft and warning rows use short summaries with detail in tooltips so live text updates do not move
controls or scroll.
The IMU magnetometer table shows the three `SCALED_IMU/2/3` rows plus the existing dedicated
RM3100 `DEBUG_VECT` `CAN1_MAG`/`CAN2_MAG` rows, preserving each row's original topic and unit.
Stable PX4 Shell `sensor_mag` readback may populate those same RM3100 rows with a
`px4-shell/sensor_mag/<instance>` topic and Gauss unit; the source remains visible.
The IMU and dedicated CAN magnetometer tables additionally show fixed `RAW yaw°`, `Corrected yaw°`,
and `PX4 yaw°` columns. RAW is an explicitly labelled producer-axis `atan2(-y,x)` diagnostic;
Corrected yaw applies the read-back `CAL_MAG` offset/scale/misalignment/rotation when the user
has manually refreshed parameters. `PX4 yaw°` is the fresh, declination-corrected firmware
`ATTITUDE.yaw` reference, shown only when the row's device ID matches the active
`vehicle_magnetometer`; `Δyaw°` remains the backend diagnostic difference `PX4−RAW` and stays
hidden. Before readback, the corrected cell remains `PARAM 대기`. Missing, stale, and
uncalibrated values use bounded text and do not resize the table, move selection, or alter
priority/calibration ownership.
Base GNSS presents the Base receiver, Survey-in/NTRIP, discovered receiver candidates, and
RTCM delivery; Alignment presents physical sampling and iteration evidence. Detection remains
with Cameras, writer/capture status is Data, and Manual record/video files are Advanced.
The Alignment page places compact readiness and shared frozen native left/right annotation views
below the page header. The previews are side by side when each can retain at least 560 px width and
stack vertically otherwise. Below them, promoted `Baseline Yaw90`, `Mountain + GNSS`, `Horizon`, `Terrain PnP`,
`Drone Rotation`, `Drone Multi-view`, and `Combine` tabs replace the former nested
`R,t methods` structure. Candidate residuals/side-specific observability and immutable Apply/Revert
remain in one common review area: right of the tabs at widths of at least 1200 px and below them on
narrower screens. Overview shows one read-only card per catalog method (ten, in fallback order);
each card shows the runtime state, VALID/BLOCKED/FAILED counters, and the first blocker with a
`+N more` count, and its tooltip lists every current reason plus the method's required inputs.
Measurement shows all frozen/live method details; the explicit Method/Solver selection identifies the representative. Pixhawk/RTK remains the primary worker lane. Alignment Apply/Revert/Reset is
app-lifetime state and is not a second calibration owner.

`R,t · 전체 비교` is the final surface at the bottom of Alignment, below Method/Solver and candidate review. It displays the two
live sensor references plus every Method/configuration slot, latest frozen candidate and
loaded stereo profile. Baseline Yaw90 retains the same comparison below the installation
page, preserving its first-viewport camera/attitude/angle controls. Compact rows show
Method, Solver, Source, State, relative Roll/Pitch/Yaw and right-optical t components.
Full-matrix mode shows the 3x3 R and t. Method and calculated-value filters and expandable
read-only details allow inspection without changing candidate/Combine selection or Apply.
Table bounds and column widths stay stable on visible-page status polls; rows scroll
internally and wider columns have horizontal scrolling rather than widening the workspace.
`크게 보기` reparents the same comparison group into a maximized nonmodal QDialog; the
main controls remain enabled. The view keeps live updates even over another workspace,
without polling hidden Baseline setup controls. Closing restores the same table/filter/
selection and the current Method's normal placement. MainWindow closes this view before
its ordinary shutdown path. No additional backend, dataset, timer or worker is created.

All R,t values satisfy `X_right_RDF = R_right_from_left_RDF * X_left_RDF + t_right_RDF`,
t in right optical RDF metres. The summary R/P/Y is right virtual-FRD orientation relative
to left virtual FRD (`C * R^T * C^T`); it is not a subtraction of absolute Euler angles.
Euler singularity only suppresses the angle summary; full R,t remains available.
Frozen values retain their original prior-bearing pose and do not inherit new live sensor
fills in this view. LIVE ages use oldest-input monotonic time, frozen ages use pose-creation
UTC and undated profiles show no invented age. Failed/pending calculations have blank
transforms. Latest admission, not completion order, determines the configuration row.
Query errors retain last confirmed values as ERROR independently per live/frozen owner.
The view never starts a calculation or changes active geometry or recording state.
The Alignment evidence keeps raw RTK NED `[N,E,D]` and the separate P1 body-FRD
`[F,R,D]` projection in adjacent groups so the operator can use the intuitive P1
orientation without confusing it with camera optical RDF or public measurement output.
The Pixhawk page keeps the raw P1/P2 ATTITUDE diagnostic separate from GNSS installation alignment.
Telemetry keeps Live position, RTCM delivery and disparity. Its installation reference has moved
to Baseline Yaw90; signed midpoint F/R/D/Rg, line angle and 90° deviation remain available in
collapsed reference rows with complete age, fix and timestamp-spread evidence in their tooltips.
Immediately below this baseline/yaw group, Pixhawk adds one compact read-only `Drone Pixhawk
geometry · F/R/D/Rg` table with `Dr from Baseline Center`, `Dr from P1`, and `Dr from P2` rows.
The midpoint row is GNSS baseline-center local-level FRD; the P1/P2 rows are their respective
PX4 body-FRD vectors. Its separate `∠Dr-P1-P2` and `∠Dr-P2-P1` values use horizontal F/R only,
are unsigned internal angles, and do not add a 3D/yaw verdict. Fixed formats and in-place refresh
preserve group height, focus, row selection, and outer scroll.

Its Discovery candidate table uses fixed source-neutral `Source`, `NIC / Device`, `Link / Kind`,
`Evidence`, and `Role` columns. A new USB/network search intentionally clears prior table selection
and feedback without moving the assignment cards, controls, docks, splitters, or outer scroll.
Network rows may say `P1, P2 (shared NIC)`; USB rows show one physical endpoint and the observed
P1/P2/Drone sysid separately, so a shared host NIC cannot be mistaken for a shared Radio.
The bounded reason and static coordinate-contract hint
remain visible without moving controls, focus, selection, scroll, docks, or splitters at the
existing visible-workspace refresh cadence.
Data Status keeps Target reference connectivity; Data Capture keeps HR purpose/import events and a PX4 ULog table.
UAM target telemetry is shown as deferred rather
than erroneous; target Drone data is a separate receive-only source and never replaces P1/P2
attitude, GNSS baseline, or nominal stereo geometry.

## 18. Density Targets

- margins 4–8 px
- section spacing 4–8 px
- toolbar 28–34 px
- control 24–30 px
- tree/table row 22–28 px
- status 22–28 px

## 19. Anti-Patterns

Avoid giant scrolling settings pages, excessive nested top-level tabs, dashboard cards, duplicated status, routine modal monitoring, separate windows per subsystem, oversized bars, hidden critical state.

## 20. Phase 1 Minimum

Menu, Toolbar, Navigation, Central Workspace, Diagnostics, Status Bar. Inspector may initially be minimal but architecture reserves the region.

## 21. Acceptance Criteria

- Workspace visually dominant
- critical state visible without navigation
- Diagnostics opens without replacing Workspace
- Navigation and commands separate
- major regions resizable
- no new top-level tab per feature
- desktop layout remains usable

Implementation note: the current Workstation keeps one hidden runtime owner and provides
source-backed Overview, Camera, Pixhawk, Base GNSS, Measurement, Alignment, Calibration,
Recording/Review/Export, and Advanced pages. The internal owner UI is not a user-visible
fallback. 1366×768, 1600×900, and 1920×1080 offscreen construction was checked, while
field data density and long-running finalization remain conditions.

## Target reference connection controls

The implemented sessionless location is Data → Status (the legacy Current tab), with TargetReferenceView composed into RecordingWorkspace. It uses the existing compact group/control/table vocabulary: platform/transport, endpoint/baud/SYS/COMP, UDP listen ports, Find Network/Find USB/Cancel, bounded candidate table, Use selected/Connect/Stop/Save, connection state and two fixed receive-status lines. UAM disables live controls while retaining stable group geometry. Long errors and endpoints have detail tooltips. In-place age updates preserve focus, selection and outer scrolling; a newly accepted search clears only its candidate selection.

## Qt Designer layout source

Static Workstation layout is stored in `ui/forms/*.ui` and loaded with PyQt5
through `ui/designer.py`. The shell and feature/component forms preserve the
existing workspace, command and resource owners. Custom rendering remains in
its original widget classes; dynamic models and runtime settings are not form
data. See [QT_DESIGNER.md](QT_DESIGNER.md) for exact editing and binding rules.


## Live Drone GNSS pane

Calibration keeps its native tabs and adds 실시간 Drone GNSS 보정. Primary Start/Stop/Save, compact Drone Telemetry source/fix/age/counts, source-subscribed live camera pair and GNSS/vision NED/range-error table remain visible. Training statistics, complete pair/model/time provenance and reuse controls are disclosed details. Numeric error identifies its evaluated pair and age; it is not inferred from the currently painted image. Views coalesce only numeric updates, never own camera/YOLO workers.
