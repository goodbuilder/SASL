---
색상그룹: "참고문헌보강"
paper_id: "WS-196"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2013
venue_year: "Proceedings of the 2013 European Control Conference (ECC), 2013"
title: "On the use of the inclinometers in the PnP problem"
author_hint: "D’Alfonso, L.; Garone, E.; Muraca, P.; Pugliese, P."
doi: "10.23919/ecc.2013.6669852"
source_url: "https://doi.org/10.23919/ECC.2013.6669852"
citation_sources:
  - "SIM-055 refs 24"
summary_access_level: "official proceedings full text"
summary_source_url: "https://skoge.folk.ntnu.no/prost/proceedings/ecc-2013/data/papers/1338.pdf"
summary_source_locator: "https://skoge.folk.ntnu.no/prost/proceedings/ecc-2013/data/papers/1338.pdf"
summary_coordinate_frames: "The paper names camera and object reference frames, known object points, and inclinations relative to gravity. It does not give SASL-specific axis directions."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# On the use of the inclinometers in the PnP problem

**인용 서지:** D’Alfonso, L.; Garone, E.; Muraca, P.; Pugliese, P. *Proceedings of the 2013 European Control Conference (ECC)*, 2013.

## 논문 내용 요약

**연구 질문:** Can gravity-referenced inclinations from IMUs on camera and object reduce ambiguity in PnP pose estimation when object feature coordinates are known?

**방법과 평가:** Adds camera/object inclination measurements to PnP. A two-point solution yields two candidates; a geometric test rejects a candidate when possible, and a more robust PnP method resolves remaining ambiguities. Numerical and experimental tests compare the three-point IMU-assisted method with camera-only P4P and an earlier IMU-assisted method.

**확인된 결과:** The proceedings paper reports that P3PIMU performs better on average than the compared approaches in experiments; it also states that the IMU-assisted methods can outperform four-point camera-only PnP despite using three points.

**SASL과의 관계:** Combining inclinometer/attitude information with camera geometry is relevant to SASL camera pose estimation, but the paper’s camera-object setup and gravity alignment differ from SASL’s NED/body and optical-frame contracts.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://skoge.folk.ntnu.no/prost/proceedings/ecc-2013/data/papers/1338.pdf)

## 인용 관계

- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023; SIM-055)]] — reference 24

## 서지 링크

- [10.23919/ecc.2013.6669852](https://doi.org/10.23919/ecc.2013.6669852)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

