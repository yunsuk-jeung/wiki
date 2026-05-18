---
type: paper-note
pdf: ../PDFs/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf
arxiv: 2504.20040
venue: preprint
year: 2025
tags: [SfM, monocular-prior, depth, low-overlap]
---

# MP-SfM: Monocular Surface Priors for Robust Structure-from-Motion

## 한 줄 요약
COLMAP incremental SfM에 monocular depth/normal prior를 tight하게 통합해 low-overlap·low-parallax·high-symmetry 시나리오에서도 robust한 reconstruction을 수행.

## 원리 (Principle)
- **Two-view init with single-view lifting**: parallax가 부족하면 monocular depth로 한 view의 feature를 3D로 lift → PnP로 absolute pose 추정. Three-view track 요구 제거.
- **Depth/normal-conditioned BA**: 비용함수 C_BA + C_reg + C_int. C_reg는 scene point와 refined depth 일치, C_int는 normal integration(Cao et al.)으로 depth prior에 conditioning. Metric3D-v2 / DSINE의 uncertainty를 weight로 사용.
- **Alternating optimization**: refined depth D*와 (pose, scene point)를 block-coordinate descent. Schur trick 안 통하는 sparsity 구조를 우회.
- **Depth consistency check**: 새 view 등록 시 refined depth를 인접 view에 reproject하여 forward-backward inconsistency ratio β로 symmetry로 인한 잘못된 등록을 reject.
- Sparse(SP+LG) / dense(RoMa, MASt3R) correspondence 모두 지원.

## 결과 (Results)
- 데이터셋: ETH3D(triplet & full), SMERF, Tanks & Temples, RealEstate10k.
- ETH3D minimal-overlap (0%): SP+LG+ours AUC@1°/5°/20° = 23.5/55.9/71.8 (vs SP+LG+COLMAP 1.1/2.3/3.1). MASt3R+ours = 34.9/67.2/81.7, RoMa+ours = 33.4/60.6/74.4.
- SMERF minimal overlap: MASt3R+ours AUC = 17.2/54.6/77.1 (vs MASt3R-SfM 3.9/10.4/18.4). T&T minimal: MASt3R+ours 21.7/65.7/83.4.
- RealEstate10k low-parallax incremental: MASt3R+ours AUC@1°/10°/30° = 35.5/81.9/91.5.
- 비교: SIFT/SP+LG+COLMAP, SP+LG+GLOMAP, SLR, VGG-SfM, LoFTR+DF-SfM, MASt3R-SfM 대비 low-overlap에서 큰 폭 우위, high-overlap도 SOTA 유지.

## 한계 / Notes
- Monocular prior uncertainty의 calibration에 의존 — 대부분 모델은 over-confident.
- Vegetation 등 표면 형태가 모호한 야외 영역에서 normal estimation 약화.
- SfM runtime이 증가 (depth/normal 0.65s/image, sky mask +0.12s).
- Image retrieval / matching 자체의 실패는 여전히 약점.
