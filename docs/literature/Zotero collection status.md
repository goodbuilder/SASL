---
색상그룹: "서지자료"
tags:
  - zotero
  - literature-provenance
  - sasl
checked: 2026-10-20
---

# Zotero collection status and provenance

> [!note] Snapshot date
> This collection-count snapshot was read from Zotero on **2026-10-20** and has not been refreshed. The 2026-10-28 item-level crosswalk in [[Literature vault|the literature home]] records DOI/title matches for Obsidian paper notes; it does not refresh collection membership counts.

## Collection snapshot

2026-10-20에 Zotero 10 local API로 두 collection을 갱신하고 다시 읽어 확인했다.

| Collection | Key | Peer-reviewed papers | Technical references |
|---|---|---:|---:|
| Simulation | `9EUARULB` | 30 | 7 |
| Workstation | `6SGRDB2A` | 30 | 5 |

Workstation Technical references 5건 중 RFC 3550 1건은 기존 항목이고 4건을 추가했다. Simulation의 `Bundle Adjustment—A Modern Synthesis` 서적 장, 양쪽 collection의 child notes, Workstation RFC는 peer-reviewed paper 30편 수에 포함하지 않는다.

Obsidian의 추가 발견 후보 70편/분야는 Zotero에 일괄 import하지 않았다. 현재 Zotero의 peer-reviewed paper collection은 분야별 30편이고, 새 70편은 탐색·선별용 Obsidian 목록이다.

## 초기 라이브러리에서 재사용한 항목

| Reference | Zotero item key | BibTeX key | Collection |
|---|---|---|---|
| Zhuang et al. (2026) | `QJRBC6AD` | `zhuang_revisiting_2026` | Simulation |
| Malapelle et al. (2016) | `FQ93K62Z` | `malapelle_data-fusion_2016` | Simulation |
| Chen et al. (2023) | `ZS2APR7A` | `chen_learning_2023` | Simulation |
| Gueguen et al. (2025) | `5CXCS3G9` | `gueguen_gnss-based_2025` | Workstation |
| Seyfu & Yang (2025) | `4INHI5UA` | `seyfu_stereo_2025` | Workstation |
| Zhou et al. (2024) | `HAN97J6V` | `zhou_subframe-level_2024` | Workstation |
| RFC 3550 (2003) | `PQM6RCY3` | `schulzrinne_rtp_2003` | Workstation |

신규 Zotero records의 제목·저자·연도·venue·DOI는 publisher/official proceedings/official repositories와 대조했다. 목록 적합성은 공개 초록 수준에서 선별했다. 그때 개별 논문 전체의 방법·결과·제한을 요약하는 Zotero child note는 만들지 않았다.

## 재사용 링크

- [[Existing Zotero stereo references]] — 기존 camera calibration, triangulation, uncertainty records.
- [[Technical references]] — standards, RFC, metrology guides, software documentation. Peer-reviewed paper 수에는 포함하지 않는다.
- [[Simulation - 30 papers]] / [[Workstation - 30 papers]] — Zotero의 두 core paper collection과 연결된 30편 목록.
