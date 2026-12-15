# ADR-0003: Retain `reviewer.toml` and validate verdict accuracy

- **Status:** proposed
- **Date (ISO 8601):** 2026-10-28
- **Owner:** repository owner; pending user decision
- **Blueprint links:** none
- **Supersedes / Superseded by:** none

## Context and decision question

The repository has a read-only `reviewer.toml` agent with four dispositions: Accept, Minor Revision, Major Revision, and Reject. Its rules distinguish optional improvements from blocking defects and require evidence for revision and rejection. The user already runs three reviewers with Auto-subagents. A local report also records three read-only reviewers using the common `reviewer.toml` (`apps/Simulation/docs/changes/20261021-report-workbook-supplement/verification.md`). The user reports that final published papers often receive Minor Revision under this workflow. The decision is whether to replace the config/workflow or retain them and correct the verdict target/calibration.

The target construct must be explicit. A content-based reviewer recommendation is different from predicting a particular journal or conference's editorial outcome. The latter depends on venue policy, reviewer aggregation, and acceptance constraints. Published status can be a held-out reference label, but must not be shown to blinded reviewers or used as proof that every claim is valid.

## Constraints and decision drivers

- Preserve the current evidence-first, read-only review contract.
- Keep the four-level disposition; a three-way summary may collapse Minor and Major Revision only after preserving the subtype.
- Improve measured agreement without treating venue outcomes as unambiguous scientific ground truth.
- Avoid adopting extra agents or scoring mechanics without a local comparison.

## Options considered

| Option | Benefits | Costs and risks | Reversibility | Evidence quality |
| --- | --- | --- | --- | --- |
| Replace TOML with a different prompt/config format | Could ease integration with a chosen framework | No evidence found that changing the file format itself improves verdict accuracy; migration risks losing the current decision boundaries | Reversible, but requires migration and revalidation | Low |
| Keep TOML and the existing three-reviewer workflow unchanged | No migration; preserves the established criteria and existing process | Does not measure verdict disagreement or whether the synthesis step is calibrated | Fully reversible | Existing local configuration and review reports |
| Keep TOML and the three-reviewer workflow; benchmark targeted improvements to reviewer diversity, synthesis, or decision boundaries | Builds on the existing process and focuses effort on measurable failure modes | Requires a held-out labeled set; four-way gains remain uncertain | Revert to current config and workflow | Moderate for binary outcomes; low for this repository's four dispositions |

## Decision and rationale

Proposed: retain `reviewer.toml` and the existing three-reviewer Auto-subagent workflow. Do not add reviewers or migrate formats. Keep the current four-way evidence thresholds as the content-review baseline. Make the task contract explicit: report (a) the content-based reviewer recommendation and (b) the predicted editorial outcome as separate judgments. The second judgment is provisional unless the venue and a matched historical calibration set are supplied. First audit the Minor decisions on final published positive controls against the existing four required conditions. Tune that boundary only if the audit shows the reviewers promote non-blocking recommendations. Prefer official venue guidelines when the venue is known. Do not turn the criteria into an additive point total or reveal positive-control labels to reviewers before scoring.

This choice follows the available evidence: measured gains came from reviewer aggregation and venue-specific guidance, not from changing TOML to another format. The user already has an ensemble. More directly, the current config intentionally says publication/acceptance history is not validity evidence, so its content verdict is not designed to predict the historical editorial outcome. Repeated Minor decisions on final published papers are a calibration warning, but without the individual rationales and count they do not yet prove that the four-part Minor gate itself is too weak.

## Evidence, assumptions, and uncertainties

- **Verified — local configuration:** `reviewer.toml` defines Accept, Minor Revision, Major Revision, and Reject with evidence and fixability requirements; it is read-only and requests a structured report.
- **Verified — existing workflow:** the user reports that Auto-subagents already runs three reviewers; the local verification record independently says three read-only reviewers used the common `reviewer.toml`.
- **User-reported calibration signal:** final published papers often receive Minor Revision. The count, venue mix, and three reviewers' rationales are not yet available in the repository.
- **Verified — task-target mismatch:** `reviewer.toml` explicitly says publication/acceptance history must not be used as validity evidence and that positive-control outcome and content evidence should be recorded separately. This is appropriate for blinded content review but does not directly optimize agreement with the editorial outcome label.
- **External corroboration, preprint:** [Major Revision, Minor Accountability](https://arxiv.org/abs/2610.31414) reviewed 200 already-published 2026 articles with four LLMs; 75.6% of the 800 reports recommended major revision or rejection, with large differences among models. This supports the risk of harsh, unstable verdicts on published positives, but does not identify the cause in this local workflow.
- **Verified — ensemble evidence:** [ReviewerToo](https://arxiv.org/abs/2510.08867) reports 81.8% binary accept/reject accuracy for its all-reviewer meta-reviewer on 1,963 ICLR 2025 papers, versus 75.1% for all-reviewer majority vote and 83.9% for average human reviewers. Its exact five-way accuracy is 52.5%; those five labels are conference tiers, not revision classes.
- **Verified — guideline evidence:** [Evaluating the Impact of Reviewer Guideline Design](https://aclanthology.org/2026.findings-acl.1511.pdf) reports lower score RMSE against human ratings when official conference guidelines are supplied. For Qwen3-30B-A3B, RMSE fell from 3.06 without guidelines to 2.07 with NeurIPS guidelines. The study also found rigid point-allocation rubrics worsened alignment. This measures rating alignment, not exact disposition accuracy.
- **Verified — comparative selection:** [Evaluating automated refereeing with heterogeneous LLM panels](https://doi.org/10.1007/s11192-026-05783-y) reports 72%/66% accept-reject alignment on a 100-paper ICLR 2026 replication, against a 55% majority-class baseline. Its task ranks batches under acceptance quotas; it is not independent four-way manuscript review.
- **Unknown:** no local labeled holdout set or measured confusion matrix was provided, and the cited studies do not establish improvement for Accept/Minor Revision/Major Revision/Reject on this repository's research domain.

## Consequences and residual risk

The configuration and existing three-reviewer process remain intact. Separating content critique from editorial outcome prediction prevents a useful critique from being misread as a wrong historical decision prediction. A targeted audit can identify whether Minor errors come from reviewer disagreement, synthesis, or an over-broad blocking threshold. Venue outcomes remain noisy and should not be treated as definitive scientific truth about content validity.

## Re-evaluation / exit contract

- **Leading signal:** a blind, held-out local evaluation of the existing three-reviewer workflow, with content verdicts and editorial-outcome predictions scored separately.
- **Candidate variants:** a narrowly revised Minor gate only if the audit shows non-blocking suggestions being promoted; venue-specific outcome calibration only when a sufficient labeled set exists.
- **Metrics:** four-class macro-F1 for content recommendations; three-class macro-F1 and per-class confusion matrix for editorial outcomes; separately report exact agreement and Accept↔Reject errors. Do not use accuracy alone on imbalanced labels.
- **Trigger:** adopt a candidate only if it improves the predeclared metric for the intended target without worsening the predeclared severe-error limit. Set both limits before inspecting test results; no local threshold is calibrated yet.
- **Fallback:** keep the current `reviewer.toml` and three-reviewer workflow if the benchmark is unavailable or a candidate fails the gate.
- **Review date:** after a local labeled set and benchmark result exist.

## Verification

- [x] Baseline and alternatives recorded
- [x] External evidence and scope limitations linked
- [x] Proposed status reflects pending local validation and user decision
- [ ] Decision owner reviewed
- [ ] Held-out local verdict benchmark passed
