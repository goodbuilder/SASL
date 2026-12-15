# ADR-0004: Use GPS baseline yaw 90° as the primary Workstation paper method

- **Status:** accepted
- **Date (ISO 8601):** 2026-10-28
- **Owner:** user; recorded by the authoring agent
- **Blueprint links:** D-001, R-001, R-002, G-002
- **Supersedes / Superseded by:** none

## Context and decision question

The Workstation contains a direct Pixhawk attitude method and a GPS-baseline yaw method. The user selected GPS baseline yaw 90° as the paper's main method and assessed it as more accurate in operation. The current Goheung data have no independent target or camera ground truth. The decision is how to structure the paper without turning that assessment into an unmeasured accuracy result.

## Constraints and decision drivers

- Keep the main method aligned with the user's explicit selection.
- Preserve the distinction between code behavior, current measurements, and the user's qualitative assessment.
- Do not modify the protected Goheung source archive.
- Keep the manuscript's coordinate, timing, and output-frame contracts consistent with Workstation code.
- Do not claim comparative accuracy until independent GT data are available.

## Options considered

| Option | Benefits | Costs and risks | Reversibility | Evidence quality |
| --- | --- | --- | --- | --- |
| GPS baseline yaw 90° as primary method; Pixhawk RTK as comparator | Matches the user-selected method and enables same-image-pair output comparison; the code logs branch scores and consensus. | Current paired differences do not determine which estimate is accurate; branch assumes a right-angle mount and baseline proxy has no measured lever arm. | High; the manuscript can be reframed after GT. | Code and three field sessions; no independent truth. |
| PIXHAWK_RTK_LIVE as primary method | Simpler to describe as direct attitude-based geometry. | Conflicts with the user's selected main method and does not test the intended GNSS-baseline yaw hypothesis. | High. | Same current data; no independent truth. |
| Defer method selection until GT | Prevents choosing a primary method before comparative validation. | Delays the requested paper draft and ignores the user's methodological decision for the current writing task. | High. | Would improve the accuracy comparison but does not resolve the immediate framing. |

## Decision and rationale

Use GPS baseline yaw 90° as the primary method and PIXHAWK_RTK_LIVE as the secondary paired comparator. This records the user's method choice. The present manuscript will describe branch behavior and method-conditioned field outputs only. It will state that accuracy superiority is a hypothesis and will reserve that conclusion for an independent surveyed comparison.

## Evidence, assumptions, and uncertainties

- **Verified:** baseline_yaw.py computes P1→P2 horizontal NED azimuth, forms ±90° candidates, and chooses the lower mean wrapped angular-error score against available P1/P2 Pixhawk yaw references.
- **Verified:** geometry_resolver.py combines the selected yaw with side-specific roll and pitch for both cameras. The direct comparator uses the recorded left/right Pixhawk attitudes.
- **Verified:** three selected Goheung sessions contain 673 paired detections. Both yaw references were present and preferred −90° in all 673 attempts. The per-run paired range difference changes magnitude and sign.
- **Verified:** the public result is attempt-local baseline_center_frd [Forward, Right, Down] metres plus scalar Range. The GNSS baseline is used as a camera-baseline proxy without a measured antenna-to-camera lever arm.
- **User assessment:** GPS baseline yaw 90° is much more accurate in operation. No independent truth source in the current archive verifies the comparison.
- **Unknown:** surveyed branch correctness, target-position accuracy, optical-center lever arms, and whether P1/P2 sample skew mattered for the fixed camera stations.

## Consequences and residual risk

The manuscript will focus on the intended method and will retain the paired comparator as context. Its current conclusions will not rank accuracy. The selected method's right-angle mount assumption and unmeasured lever arm remain explicit limitations. The future experiment must survey camera and target positions independently and must compare both methods on matched detections.

## Re-evaluation and exit contract

- **Leading signal:** paired absolute range and 3D-position error against independently surveyed truth.
- **Observation window:** the planned ground-truth field campaign, with repeated independent setups.
- **Trigger:** retain the accuracy-superiority hypothesis only if a pre-registered paired confidence interval favors GPS baseline yaw 90°; set the application tolerance and sample size before collecting data.
- **Containment:** until that gate passes, keep all manuscript wording at field-characterization level.
- **Fallback:** if the comparison does not favor GPS baseline yaw 90°, revise the main claim to describe the measured conditions and method dependence.
- **Review date:** after the first ground-truth analysis.

## Verification

- [x] User's selected method recorded
- [x] Alternative and trade-offs recorded
- [x] Evidence, user assessment, and unknowns separated
- [x] Re-evaluation and fallback criteria recorded
- [x] Linked to blueprint node D-001
