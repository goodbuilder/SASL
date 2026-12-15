# Author verification record

Date: 2026-10-28. This records analysis and document checks, not a new field experiment.

- Reran the read-only extractor on the six named protected inputs. All six SHA-256 values match the recorded provenance.
- Forward-depth counts: 168, 262, 213. GPS-age sensitivity forward-depth counts: 6, 70, 54. Each closest-gap summary has the same denominator as its forward-depth session.
- Three independent reviewers recomputed the reported statistics from the assigned sources. Actual review dispositions are recorded separately.
- Built DOCX from manuscript.md using the repository-local build_manuscript.py. Exported with system LibreOffice and visually inspected all eight PDF pages, including all three tables and the references. Short tables and individual references are kept together.
- No Workstation application code or protected archive file was changed. No application test suite was run.
- Targeted portable-path scan of paper text/scripts and ADR-0004: zero violations. The full portable-path check and git status fail because the checkout .git points to a missing worktree metadata directory. Tracking/ignored status and commit ID cannot be verified; no Git metadata repair or commit was attempted.

## Artifact fingerprints

| Artifact | SHA-256 |
| --- | --- |
| manuscript.md | a5988279c35046a08238e39d9e346d8976076c331c3ebf954087682c76479665 |
| manuscript.docx | b7070dc5047e9a365164dfbf1219698e3cb38d13063082217646094690b07237 |
| manuscript.pdf | 0d19ce01d25450bb5f90179fcb3254966296b31327bf307b407bbf8da72b33e8 |
| analyze_selected_runs.py | 1aeb9e0ee197dd2c3f7ae82a8d8be9195490969ddd4103c9683b707f8d2b15ea |
| analysis_results.json | 4416d9fa9021fcd6e28bd71ed5a1c4ee07d89f79ee06271ed12de3e11ae34602 |
| build_manuscript.py | e94448760ef09f01b33f9ec8fe5eee2ddb6758483d4fcf2644fd849d805e5a8b |
| repository-root reviewer.toml | 174f5e024ee9dfcdb06705b75fa8f286627e6bd6fb0f0c270ab9f4fae4d916e0 |

Coordinate contract checked: WGS84 latitude/longitude radians and MSL altitude to local NED [N,E,D]; PX4 body FRD/WXYZ to NED; optical RDF [R,D,F] to body FRD via [Z,X,Y]; attempt-local baseline-center FRD [F,R,D] and scalar range. GPS/yaw age and pair separation are host-receive diagnostics, closest gap is in metres, and no diagnostic is treated as GT error.
