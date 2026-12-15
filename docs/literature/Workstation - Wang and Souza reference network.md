---
색상그룹: "참고문헌보강"
type: "literature-reference-network"
track: "Workstation"
checked: 2026-10-27
source_article_count: 2
unique_cited_papers: 95
new_workstation_nodes: 90
existing_paper_nodes_reused: 5
tags:
  - workstation
  - literature-map
  - reference-backfill
---

# Workstation — Wang·Souza 참고문헌 네트워크

이 노트는 Wang et al. (2023)과 Souza et al. (2026)의 **직접 참고문헌 목록**을 Workstation 그래프에 연결한다. 참고문헌의 참고문헌까지 재귀적으로 확장한 목록은 아니다. 두 원 논문은 기존 노드를 재사용한다: [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026), WS-101]] 및 [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023), SIM-055]].

## 수와 중복 처리

- Springer 참고문헌 77개: publisher list에서 70개를 논문·학회 논문으로, 7개를 비논문 자료로 분류했다. 참조 중복을 합치면 고유 논문 67편이다. ref. 9의 FastSLAM 항목은 Tech Rep로 표기됐지만 DOI·제목·저자가 ref. 17의 AAAI 논문과 일치해 동일 노드로 묶었다. 이에 따라 서로 다른 비논문 자료는 6건이다.
- MDPI 참고문헌 28개: 모두 학술지·학회 논문으로 확인했다.
- 두 목록에 실린 고유 인용 논문은 95편이다. 기존 vault 노드 5개를 재사용하고 새 Workstation 노드 90개를 추가했다.
- 기존 core 30 + discovery 70의 각 100편 목록 수에는 포함하지 않는다.
- 같은 논문이 한 목록에 여러 번호로 반복되면 노드는 하나만 만들고 원래 번호를 모두 보존했다.

## Souza et al. (2026) 참고문헌

출판사 참고문헌 번호 1–77. 표의 한 행은 고유 논문 노드 하나이며 반복 번호는 함께 적었다.

| 참고번호 | 논문 노드 | 참고문헌 출처 | DOI / 서지 링크 |
|---:|---|---|---|
| 1 | [[Self-driving cars - a survey|Self-driving cars: a survey]] | WS-101 | [10.1016/j.eswa.2020.113816](https://doi.org/10.1016/j.eswa.2020.113816) |
| 2 | [[A survey of motion planning and control techniques for self-driving urban vehicles|A survey of motion planning and control techniques for self-driving urban vehicles]] | WS-101 | [10.1109/tiv.2016.2578706](https://doi.org/10.1109/tiv.2016.2578706) |
| 3 | [[A survey of autonomous driving - common practices and emerging technologies|A survey of autonomous driving: common practices and emerging technologies]] | WS-101 | [10.1109/access.2020.2983149](https://doi.org/10.1109/access.2020.2983149) |
| 4 | [[IC-GVINS - a robust, real-time, INS-centric GNSS-visual-inertial navigation system|IC-GVINS: a robust, real-time, INS-centric GNSS-visual-inertial navigation system]] | WS-101 | [10.1109/lra.2022.3224367](https://doi.org/10.1109/lra.2022.3224367) |
| 5 | [[Multi-GNSS PPP - INS - Vision - LiDAR tightly integrated system for precise navigation in urban environments|Multi-GNSS PPP/INS/Vision/LiDAR tightly integrated system for precise navigation in urban environments]] | WS-101 | [10.1016/j.inffus.2022.09.018](https://doi.org/10.1016/j.inffus.2022.09.018) |
| 6 | [[VIENA - A Multidisciplinary Platform for Education|VIENA: A Multidisciplinary Platform for Education]] | WS-101 | [10.1109/cispee47794.2021.9507202](https://doi.org/10.1109/cispee47794.2021.9507202) |
| 7 | [[CARLA - an open urban driving simulator|CARLA: an open urban driving simulator]] | WS-101 | [10.48550/arxiv.1711.03938](https://doi.org/10.48550/arxiv.1711.03938) |
| 8 | [[Visual and visual-inertial SLAM - state of the art, classification, and experimental benchmarking|Visual and visual-inertial SLAM: state of the art, classification, and experimental benchmarking]] | WS-101 | [10.1155/2021/2054828](https://doi.org/10.1155/2021/2054828) |
| 9, 17 | [[FastSLAM - A factored solution to the simultaneous localization and mapping problem|FastSLAM: A factored solution to the simultaneous localization and mapping problem]] | WS-101 | [10.5555/777092.777184](https://doi.org/10.5555/777092.777184) |
| 10, 36 | [[A Multi-state constraint kalman filter for vision-aided inertial navigation|A Multi-state constraint kalman filter for vision-aided inertial navigation]] | WS-101 | [10.1109/robot.2007.364024](https://doi.org/10.1109/robot.2007.364024) |
| 11 | [[Unscented Kalman filtering on lie groups|Unscented Kalman filtering on lie groups]] | WS-101 | [10.1109/iros.2017.8206066](https://doi.org/10.1109/iros.2017.8206066) |
| 12, 23 | [[iSAM - incremental smoothing and mapping|iSAM: incremental smoothing and mapping]] | WS-101 | [10.1109/tro.2008.2006706](https://doi.org/10.1109/tro.2008.2006706) |
| 14 | [[VINS-mono - a robust and versatile monocular visual-inertial state estimator|VINS-mono: a robust and versatile monocular visual-inertial state estimator]] | WS-101 | [10.1109/tro.2018.2853729](https://doi.org/10.1109/tro.2018.2853729) |
| 15 | [[ORB-SLAM3 - an accurate open-source library for visual, visual-inertial, and multimap SLAM|ORB-SLAM3: an accurate open-source library for visual, visual-inertial, and multimap SLAM]] | WS-101 | [10.1109/tro.2021.3075644](https://doi.org/10.1109/tro.2021.3075644) |
| 16 | [[A solution to the simultaneous localization and map building (SLAM) problem|A solution to the simultaneous localization and map building (SLAM) problem]] | WS-101 | [10.1109/70.938381](https://doi.org/10.1109/70.938381) |
| 18 | [[docs/literature/papers/workstation/FastSLAM 2.0 - an improved particle filtering algorithm for simultaneous localization and mapping that provably converges.md|FastSLAM 2.0: an improved particle filtering algorithm for simultaneous localization and mapping that provably converges]] | WS-101 | [IJCAI 2003 proceedings](https://ijcai.org/proceedings/2003/164) |
| 19 | [[Unscented slam for large-scale outdoor environments|Unscented slam for large-scale outdoor environments]] | WS-101 | [10.1109/iros.2005.1545002](https://doi.org/10.1109/iros.2005.1545002) |
| 20 | [[The graph SLAM algorithm with applications to large-scale mapping of urban structures|The graph SLAM algorithm with applications to large-scale mapping of urban structures]] | WS-101 | [10.1177/0278364906065387](https://doi.org/10.1177/0278364906065387) |
| 21 | [[MonoSLAM - real-time single camera SLAM|MonoSLAM: real-time single camera SLAM]] | WS-101 | [10.1109/tpami.2007.1049](https://doi.org/10.1109/tpami.2007.1049) |
| 22 | [[Fast 3D pose estimation with out-of-sequence measurements|Fast 3D pose estimation with out-of-sequence measurements]] | WS-101 | [10.1109/iros.2007.4399318](https://doi.org/10.1109/iros.2007.4399318) |
| 24 | [[iSAM2 - Incremental smoothing and mapping with fluid relinearization and incremental variable reordering|iSAM2: Incremental smoothing and mapping with fluid relinearization and incremental variable reordering]] | WS-101 | [10.1109/icra.2011.5979641](https://doi.org/10.1109/icra.2011.5979641) |
| 25 | [[An o(n 2) square root unscented Kalman filter for visual simultaneous localization and mapping|An o(n^2) square root unscented Kalman filter for visual simultaneous localization and mapping]] | WS-101 | [10.1109/tpami.2008.189](https://doi.org/10.1109/tpami.2008.189) |
| 26 | [[Factor graph based incremental smoothing in inertial navigation systems|Factor graph based incremental smoothing in inertial navigation systems]] | WS-101 | [저자 연구실 페이지](https://people.csail.mit.edu/kaess/pub/Indelman12fusion.html) |
| 27 | [[Parallel tracking and mapping for small AR workspaces|Parallel tracking and mapping for small AR workspaces]] | WS-101 | [10.1109/ismar.2007.4538852](https://doi.org/10.1109/ismar.2007.4538852) |
| 28 | [[ORB-SLAM - a versatile and accurate monocular SLAM system|ORB-SLAM: a versatile and accurate monocular SLAM system]] | WS-101 | [10.1109/tro.2015.2463671](https://doi.org/10.1109/tro.2015.2463671) |
| 29 | [[ORB-SLAM2 - An open-source SLAM system for monocular, stereo, and RGB-D cameras|ORB-SLAM2: An open-source SLAM system for monocular, stereo, and RGB-D cameras]] | WS-101 | [10.1109/tro.2017.2705103](https://doi.org/10.1109/tro.2017.2705103) |
| 30 | [[DTAM - Dense tracking and mapping in real-time|DTAM: Dense tracking and mapping in real-time]] | WS-101 | [10.1109/iccv.2011.6126513](https://doi.org/10.1109/iccv.2011.6126513) |
| 31 | [[SVO - Fast semi-direct monocular visual odometry|SVO: Fast semi-direct monocular visual odometry]] | WS-101 | [10.1109/icra.2014.6906584](https://doi.org/10.1109/icra.2014.6906584) |
| 32 | [[SVO - semidirect visual odometry for monocular and multicamera systems|SVO: semidirect visual odometry for monocular and multicamera systems]] | WS-101 | [10.1109/tro.2016.2623335](https://doi.org/10.1109/tro.2016.2623335) |
| 33 | [[LSD-SLAM - Large-scale direct monocular SLAM|LSD-SLAM: Large-scale direct monocular SLAM]] | WS-101 | [10.1007/978-3-319-10605-2_54](https://doi.org/10.1007/978-3-319-10605-2_54) |
| 34 | [[Large-scale direct SLAM with stereo cameras|Large-scale direct SLAM with stereo cameras]] | WS-101 | [10.1109/iros.2015.7353631](https://doi.org/10.1109/iros.2015.7353631) |
| 35 | [[Direct sparse odometry|Direct sparse odometry]] | WS-101 | [10.1109/tpami.2017.2658577](https://doi.org/10.1109/tpami.2017.2658577) |
| 37 | [[High-precision, consistent EKF-based visual-inertial odometry|High-precision, consistent EKF-based visual-inertial odometry]] | WS-101 | [10.1177/0278364913481251](https://doi.org/10.1177/0278364913481251) |
| 38 | [[Iterated extended Kalman filter based visual-inertial odometry using direct photometric feedback|Iterated extended Kalman filter based visual-inertial odometry using direct photometric feedback]] | WS-101 | [10.1177/0278364917728574](https://doi.org/10.1177/0278364917728574) |
| 39 | [[Invariant Kalman filtering for visual inertial SLAM|Invariant Kalman filtering for visual inertial SLAM]] | WS-101 | [10.23919/icif.2018.8455807](https://doi.org/10.23919/icif.2018.8455807) |
| 40 | [[An invariant-ekf vins algorithm for improving consistency|An invariant-ekf vins algorithm for improving consistency]] | WS-101 | [10.1109/iros.2017.8205965](https://doi.org/10.1109/iros.2017.8205965) |
| 41 | [[Keyframe-based visual-inertial SLAM using nonlinear optimization|Keyframe-based visual-inertial SLAM using nonlinear optimization]] | WS-101 | [10.15607/rss.2013.ix.037](https://doi.org/10.15607/rss.2013.ix.037) |
| 42 | [[Direct visual-inertial odometry with stereo cameras|Direct visual-inertial odometry with stereo cameras]] | WS-101 | [10.1109/icra.2016.7487335](https://doi.org/10.1109/icra.2016.7487335) |
| 43 | [[ICE-BA - Incremental, consistent and efficient bundle adjustment for visual-inertial SLAM|ICE-BA: Incremental, consistent and efficient bundle adjustment for visual-inertial SLAM]] | WS-101 | [10.1109/cvpr.2018.00211](https://doi.org/10.1109/cvpr.2018.00211) |
| 44 | [[A General Optimization-based framework for global pose estimation with multiple sensors|A General Optimization-based framework for global pose estimation with multiple sensors]] | WS-101 | [10.48550/arxiv.1901.03642](https://doi.org/10.48550/arxiv.1901.03642) |
| 45 | [[Kimera - an open-source library for real-time metric-semantic localization and mapping|Kimera: an open-source library for real-time metric-semantic localization and mapping]] | WS-101 | [10.1109/icra40945.2020.9196885](https://doi.org/10.1109/icra40945.2020.9196885) |
| 46 | [[Visual-inertial mapping with non-linear factor recovery|Visual-inertial mapping with non-linear factor recovery]] | WS-101 | [10.1109/lra.2019.2961227](https://doi.org/10.1109/lra.2019.2961227) |
| 47 | [[OKVIS2 - Realtime scalable visual-inertial SLAM with loop closure|OKVIS2: Realtime scalable visual-inertial SLAM with loop closure]] | WS-101 | [10.48550/arxiv.2202.09199](https://doi.org/10.48550/arxiv.2202.09199) |
| 48 | [[DM-VIO - delayed marginalization visual-inertial odometry|DM-VIO: delayed marginalization visual-inertial odometry]] | WS-101 | [10.1109/lra.2021.3140129](https://doi.org/10.1109/lra.2021.3140129) |
| 49 | [[AWL-VIO - Adaptive window length–based visual-inertial odometry using statistical measures|AWL-VIO: Adaptive window length–based visual-inertial odometry using statistical measures]] | WS-101 | [10.1177/01423312251329627](https://doi.org/10.1177/01423312251329627) |
| 50 | [[GOMSF - graph-optimization based multi-sensor fusion for robust UAV pose estimation|GOMSF: graph-optimization based multi-sensor fusion for robust UAV pose estimation]] | WS-101 | [10.1109/icra.2018.8460193](https://doi.org/10.1109/icra.2018.8460193) |
| 51 | [[Tightly-coupled fusion of global positional measurements in optimization-based visual-inertial odometry|Tightly-coupled fusion of global positional measurements in optimization-based visual-inertial odometry]] | WS-101 | [10.1109/iros45743.2020.9341697](https://doi.org/10.1109/iros45743.2020.9341697) |
| 52 | [[GVINS - tightly coupled GNSS-visual-inertial fusion for smooth and consistent state estimation|GVINS: tightly coupled GNSS-visual-inertial fusion for smooth and consistent state estimation]] | WS-101 | [10.1109/tro.2021.3133730](https://doi.org/10.1109/tro.2021.3133730) |
| 53 | [[Tightly-coupled GNSS-aided visual-inertial localization|Tightly-coupled GNSS-aided visual-inertial localization]] | WS-101 | [10.1109/icra46639.2022.9811362](https://doi.org/10.1109/icra46639.2022.9811362) |
| 54 | [[G-VIDO - a vehicle dynamics and intermittent GNSS-aided visual-inertial state estimator for autonomous driving|G-VIDO: a vehicle dynamics and intermittent GNSS-aided visual-inertial state estimator for autonomous driving]] | WS-101 | [10.1109/tits.2021.3107873](https://doi.org/10.1109/tits.2021.3107873) |
| 55 | [[DeepVIO - Self-supervised deep learning of monocular visual inertial odometry using 3D geometric constraints|DeepVIO: Self-supervised deep learning of monocular visual inertial odometry using 3D geometric constraints]] | WS-101 | [10.1109/iros40897.2019.8968467](https://doi.org/10.1109/iros40897.2019.8968467) |
| 56 | [[TartanVO - A generalizable Learning-based VO|TartanVO: A generalizable Learning-based VO]] | WS-101 | [10.48550/arxiv.2011.00359](https://doi.org/10.48550/arxiv.2011.00359) |
| 57 | [[DROID-SLAM - Deep visual SLAM for monocular, stereo, and RGB-D cameras|DROID-SLAM: Deep visual SLAM for monocular, stereo, and RGB-D cameras]] | WS-101 | [10.48550/arxiv.2108.10869](https://doi.org/10.48550/arxiv.2108.10869) |
| 58 | [[NeRF-SLAM - Real-time dense monocular SLAM with neural radiance fields|NeRF-SLAM: Real-time dense monocular SLAM with neural radiance fields]] | WS-101 | [10.1109/iros55552.2023.10341922](https://doi.org/10.1109/iros55552.2023.10341922) |
| 59, 62 | [[Deep patch visual odometry|Deep patch visual odometry]] | WS-101 | [10.48550/arxiv.2208.04726](https://doi.org/10.48550/arxiv.2208.04726); [10.5555/3666122.3667818](https://doi.org/10.5555/3666122.3667818) |
| 60 | [[NICER-SLAM - neural implicit scene encoding for RGB SLAM|NICER-SLAM: neural implicit scene encoding for RGB SLAM]] | WS-101 | [10.1109/3dv62453.2024.00096](https://doi.org/10.1109/3dv62453.2024.00096) |
| 61 | [[Deep Patch Visual SLAM|Deep Patch Visual SLAM]] | WS-101 | [10.1007/978-3-031-72627-9_24](https://doi.org/10.1007/978-3-031-72627-9_24) |
| 63 | [[M2C-GVIO - motion manifold constraint aided GNSS-visual-inertial odometry for ground vehicles|M2C-GVIO: motion manifold constraint aided GNSS-visual-inertial odometry for ground vehicles]] | WS-101 | [10.1186/s43020-023-00102-9](https://doi.org/10.1186/s43020-023-00102-9) |
| 64 | [[Impact of the earth rotation compensation on MEMS-IMU preintegration of factor graph optimization|Impact of the earth rotation compensation on MEMS-IMU preintegration of factor graph optimization]] | WS-101 | [10.1109/jsen.2022.3192552](https://doi.org/10.1109/jsen.2022.3192552) |
| 65 | [[Robust UAV position and attitude estimation using multiple GNSS receivers for laser-based 3D mapping|Robust UAV position and attitude estimation using multiple GNSS receivers for laser-based 3D mapping]] | WS-101 | [10.1109/iros40897.2019.8967894](https://doi.org/10.1109/iros40897.2019.8967894) |
| 67 | [[Camera Calibration with Distortion Models and Accuracy Evaluation|Camera calibration with distortion models and accuracy evaluation]] | WS-101 | [10.1109/34.159901](https://doi.org/10.1109/34.159901) |
| 69 | [[Adaptive filtering on gps-aided mems-imu for optimal estimation of ground vehicle trajectory|Adaptive filtering on gps-aided mems-imu for optimal estimation of ground vehicle trajectory]] | WS-101 | [10.3390/s19245357](https://doi.org/10.3390/s19245357) |
| 70 | [[Strapdown inertial navigation integration algorithm design part 2 - velocity and position algorithms|Strapdown inertial navigation integration algorithm design part 2: velocity and position algorithms]] | WS-101 | [10.2514/2.4242](https://doi.org/10.2514/2.4242) |
| 71 | [[Strapdown inertial navigation integration algorithm design part 1 - attitude algorithms|Strapdown inertial navigation integration algorithm design part 1: attitude algorithms]] | WS-101 | [10.2514/2.4228](https://doi.org/10.2514/2.4228) |
| 74 | [[UrbanNav - An open-sourced multisensory dataset for benchmarking positioning algorithms designed for urban areas|UrbanNav: An open-sourced multisensory dataset for benchmarking positioning algorithms designed for urban areas]] | WS-101 | [10.33012/2021.17895](https://doi.org/10.33012/2021.17895) |
| 75 | [[Hong Kong UrbanNav - an open-source multisensory dataset for benchmarking urban navigation algorithms|Hong Kong UrbanNav: an open-source multisensory dataset for benchmarking urban navigation algorithms]] | WS-101 | [10.33012/navi.602](https://doi.org/10.33012/navi.602) |
| 76 | [[M2DGR - a multi-sensor and multi-scenario SLAM dataset for ground robots|M2DGR: a multi-sensor and multi-scenario SLAM dataset for ground robots]] | WS-101 | [10.1109/lra.2021.3138527](https://doi.org/10.1109/lra.2021.3138527) |

## Wang et al. (2023) 참고문헌

MDPI 참고문헌 번호 1–28. MDPI 직접 HTML 요청은 HTTP 429를 반환했고 PDF 가져오기는 도구 용량 제한에 걸렸다. 출판사 색인에 노출된 1–28 목록과 Crossref 총 참고문헌 수 28을 대조했다. 개별 논문의 전문 검토를 의미하지 않는다.

| 참고번호 | 논문 노드 | 참고문헌 출처 | DOI / 서지 링크 |
|---:|---|---|---|
| 1 | [[Characterization of the strain-life fatigue properties of thin sheet metal using an optical extensometer|Characterization of the strain-life fatigue properties of thin sheet metal using an optical extensometer]] | SIM-055 | [10.1016/j.optlaseng.2014.03.011](https://doi.org/10.1016/j.optlaseng.2014.03.011) |
| 2 | [[Characterizing dynamic deformation of marine propeller blades with stroboscopic stereo digital image correlation|Characterizing dynamic deformation of marine propeller blades with stroboscopic stereo digital image correlation]] | SIM-055 | [10.1016/j.ymssp.2021.108072](https://doi.org/10.1016/j.ymssp.2021.108072) |
| 3 | [[Close-Range Camera Calibration|Close-Range Camera Calibration]] | SIM-055 | [National Diet Library 기록](https://ndlsearch.ndl.go.jp/books/R100000136-I1570009749197360000); [J-GLOBAL 기록](https://jglobal.jst.go.jp/en/detail?JGLOBAL_ID=201602020685996365) |
| 4 | [[Sensor modelling and camera calibration for close-range photogrammetry|Sensor modelling and camera calibration for close-range photogrammetry]] | SIM-055 | [10.1016/j.isprsjprs.2015.10.006](https://doi.org/10.1016/j.isprsjprs.2015.10.006) |
| 5 | [[A Versatile Camera Calibration Technique for High-Accuracy 3-D Machine Vision Metrology|A versatile camera calibration technique for high-accuracy 3D machine vision metrology using off-the-shelf TV cameras and lenses]] | SIM-055 | [10.1109/jra.1987.1087109](https://doi.org/10.1109/jra.1987.1087109) |
| 6 | [[A Flexible New Technique for Camera Calibration|A flexible new technique for camera calibration]] | SIM-055 | [10.1109/34.888718](https://doi.org/10.1109/34.888718) |
| 7 | [[Camera self-calibration - Theory and experiments|Camera self-calibration: Theory and experiments]] | SIM-055 | [10.1007/3-540-55426-2_37](https://doi.org/10.1007/3-540-55426-2_37) |
| 8 | [[Intrinsic and extrinsic active self-calibration of multi-camera systems|Intrinsic and extrinsic active self-calibration of multi-camera systems]] | SIM-055 | [10.1007/s00138-013-0541-x](https://doi.org/10.1007/s00138-013-0541-x) |
| 9 | [[Simultaneous self-calibration of a projector and a camera using structured light|Simultaneous self-calibration of a projector and a camera using structured light]] | SIM-055 | [10.1109/cvprw.2011.5981781](https://doi.org/10.1109/cvprw.2011.5981781) |
| 10 | [[A Novel Stratified Self-calibration Method of Camera Based on Rotation Movement|A Novel Stratified Self-calibration Method of Camera Based on Rotation Movement]] | SIM-055 | [10.4304/jsw.9.5.1281-1287](https://doi.org/10.4304/jsw.9.5.1281-1287) |
| 11 | [[Extrinsic Camera Calibration Without Visible Corresponding Points Using Omnidirectional Cameras|Extrinsic Camera Calibration Without Visible Corresponding Points Using Omnidirectional Cameras]] | SIM-055 | [10.1109/tcsvt.2017.2731792](https://doi.org/10.1109/tcsvt.2017.2731792) |
| 12 | [[Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens|Stereo camera calibration for large field of view digital image correlation using zoom lens]] | SIM-055 | [10.1016/j.measurement.2021.109999](https://doi.org/10.1016/j.measurement.2021.109999) |
| 13 | [[A calibration method for stereo vision sensor with large FOV based on 1D targets|A calibration method for stereo vision sensor with large FOV based on 1D targets]] | SIM-055 | [10.1016/j.optlaseng.2011.06.011](https://doi.org/10.1016/j.optlaseng.2011.06.011) |
| 14 | [[An improved two-point calibration method for stereo vision with rotating cameras in large FOV|An improved two-point calibration method for stereo vision with rotating cameras in large FOV]] | SIM-055 | [10.1080/09500340.2019.1601783](https://doi.org/10.1080/09500340.2019.1601783) |
| 15 | [[A novel and accurate calibration method for cameras with large field of view using combined small targets|A novel and accurate calibration method for cameras with large field of view using combined small targets]] | SIM-055 | [10.1016/j.measurement.2014.11.027](https://doi.org/10.1016/j.measurement.2014.11.027) |
| 16 | [[Improved separated-parameter calibration method for binocular vision measurements with a large field of view|Improved separated-parameter calibration method for binocular vision measurements with a large field of view]] | SIM-055 | [10.1364/oe.379099](https://doi.org/10.1364/oe.379099) |
| 17 | [[Frequency domain triangulation for full-field 3D operating-deflection-shape identification|Frequency domain triangulation for full-field 3D operating-deflection-shape identification]] | SIM-055 | [10.1016/j.ymssp.2019.106287](https://doi.org/10.1016/j.ymssp.2019.106287) |
| 18 | [[Multicamera measurement system to evaluate the dynamic response of utility-scale wind turbine blades|Multicamera measurement system to evaluate the dynamic response of utility-scale wind turbine blades]] | SIM-055 | [10.1002/we.2505](https://doi.org/10.1002/we.2505) |
| 19 | [[A calibration strategy for vision-guided robot assembly system of large cabin|A calibration strategy for vision-guided robot assembly system of large cabin]] | SIM-055 | [10.1016/j.measurement.2020.107991](https://doi.org/10.1016/j.measurement.2020.107991) |
| 20 | [[An efficient solution to the five-point relative pose problem|An efficient solution to the five-point relative pose problem]] | SIM-055 | [10.1109/tpami.2004.17](https://doi.org/10.1109/tpami.2004.17) |
| 21 | [[In defense of the eight-point algorithm|In defense of the eight-point algorithm]] | SIM-055 | [10.1109/34.601246](https://doi.org/10.1109/34.601246) |
| 22 | [[A new approach for solving the Five-Point Relative Pose Problem for vision-based estimation and control|A new approach for solving the Five-Point Relative Pose Problem for vision-based estimation and control]] | SIM-055 | [10.1109/acc.2014.6859364](https://doi.org/10.1109/acc.2014.6859364) |
| 23 | [[Inertial measurement unit aided extrinsic parameters calibration for stereo vision systems|Inertial measurement unit aided extrinsic parameters calibration for stereo vision systems]] | SIM-055 | [10.1016/j.optlaseng.2020.106252](https://doi.org/10.1016/j.optlaseng.2020.106252) |
| 24 | [[On the use of the inclinometers in the PnP problem|On the use of the inclinometers in the PnP problem]] | SIM-055 | [10.23919/ecc.2013.6669852](https://doi.org/10.23919/ecc.2013.6669852) |
| 25 | [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras|GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras]] | SIM-055 | [10.3390/rs14020379](https://doi.org/10.3390/rs14020379) |
| 26 | [[Good features to track|Good features to track]] | SIM-055 | [10.1109/cvpr.1994.323794](https://doi.org/10.1109/cvpr.1994.323794) |
| 27 | [[Unmanned aerial vehicle-aided stereo camera calibration for outdoor applications|Unmanned aerial vehicle-aided stereo camera calibration for outdoor applications]] | SIM-055 | [10.1117/1.oe.59.1.014110](https://doi.org/10.1117/1.oe.59.1.014110) |
| 28 | [[Real-time Matching Strategy for RotaryObjects using Digital Image Correlation|Real-time Matching Strategy for RotaryObjects using Digital Image Correlation]] | SIM-055 | [10.1364/ao.397655](https://doi.org/10.1364/ao.397655) |

## 비논문 인용 자료

아래 항목은 Souza 참고문헌에 있지만 논문 노드로 만들지 않았으며 논문 수에도 포함하지 않는다. FastSLAM ref. 9는 ref. 17과 같은 DOI·제목의 AAAI 논문으로 위 표의 단일 노드에 합쳤다.

| 참고번호 | 자료 | 유형·출처 |
|---:|---|---|
| 13 | Factor graphs and GTSAM: a hands-on introduction | [technical report](http://tinyurl.com/gtsam) |
| 66 | Introductory techniques for 3-D computer vision | book |
| 68 | Small unmanned aircraft: theory and practice | [book](https://github.com/randybeard/mavsim_public) |
| 72 | Factor graphs for robot perception | [book/monograph](https://doi.org/10.1561/2300000043) |
| 73 | Ceres Solver | [software](https://github.com/ceres-solver/ceres-solver) |
| 77 | Exploratory data analysis | book |

## 서지 주의와 검토 범위

- Brown의 Wang 참고문헌 ref. 3은 MDPI 목록에 2002로 인쇄됐으나, Photogrammetric Engineering 37(8), 855–866의 도서관·기록원 정보는 1971로 확인된다. 해당 WS 노드에는 출판 연도 1971과 인용 목록의 2002 표기를 함께 기록했다.
- Springer에서 Souza 참고문헌 1–77을 확인했다. Wang은 출판사 색인 목록과 Crossref 총수로 번호 1–28을 대조했다.
- 90개 새 WS 노드에는 출판사·학회 초록 또는 접근 가능한 방법·평가 발췌를 바탕으로 간결한 한국어 요약을 추가했다. `review_status`와 `summary_access_level`은 각 노트의 실제 검토 범위를 나타내며, 초록·발췌 요약은 전문 전체 검토나 새로움 판정을 뜻하지 않는다. Brown 노드는 원 출판사 PDF의 색인 발췌를 근거로 했고 직접 PDF 가져오기는 실패했다.
