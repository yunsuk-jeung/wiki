---
title: Depth-Augmented SfM — COLMAP 성능을 depth prior로 끌어올리는 연구
type: research
status: draft
author: Claude
date: 2026-05-27
tags: [SfM, COLMAP, monocular-depth, mono-depth-prior, bundle-adjustment, dense-matching, DUSt3R, MASt3R]
---

# Depth-Augmented SfM — COLMAP 성능을 depth prior로 끌어올리는 연구

> **Scope**: [[MP-SfM]] 처럼 **COLMAP-style incremental/global SfM의 정확도 + 완성도
> (density)** 를 **depth prior (monocular depth/normal 또는 학습기반 pointmap)** 로
> 끌어올린 연구들을 카테고리별로 정리. 기준은 (a) depth prior 가 SfM optimization
> 자체에 들어가는가, (b) COLMAP을 보강하는가 대체하는가, (c) 어떤 시나리오에 유효한가.
>
> 관련 wiki: [[MP-SfM-vs-VGGT]] (직접 비교), [[Gaussian-Splatting-vs-MP-SfM-Pipelines]]
> (downstream 3DGS init), [[Gaussian-Splatting-Point-Augmentation]] §1.2 (mono-depth
> back-project init — downstream용).
>
> **fisheye/360 확장**: MP-SfM에 fisheye depth prior(UniK3D / Depth Any Camera 등)를 넣는
> 방법은 [[Omnidirectional-Fisheye-SfM-Dense-GS]] §A.6 참고 (MP-SfM 핀홀 전용 제약 + 통합 전략 3종).

---

## 0. Reference point: [[MP-SfM]] (Pataki et al., arXiv:2504.20040)

본 페이지의 anchor. **COLMAP incremental SfM에 monocular depth/normal prior를 BA 안에서
tight하게 통합**.

핵심:
- **Two-view init with single-view lifting**: parallax 부족 시 mono-depth로 feature를
  lift → PnP로 absolute pose 추정. **3-view track 요구 자체를 제거**.
- **Depth/normal-conditioned BA**: 비용함수 = C_BA + C_reg + C_int. Metric3D-v2 / DSINE의
  uncertainty가 weight로 들어감.
- **Alternating optimization**: refined depth와 (pose, scene point) block-coordinate
  descent.
- **Depth consistency check**: symmetry로 인한 false registration을 forward-backward
  inconsistency로 reject.

이미 위키 [paper note](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
에 자세히 정리.

→ 본 페이지는 **"MP-SfM 외에 이 axis로 어떤 연구가 있나"** 가 질문.

---

## 1. Tight integration (depth prior가 BA cost에 들어감)

가장 좁은 정의 — depth/normal prior를 SfM optimization objective에 직접 포함.

### 1.1 [[MP-SfM]] (Pataki et al., 2025, ETH/CVG)
- arXiv:2504.20040.
- Sparse (SP+LG) 또는 dense (RoMa, MASt3R) matcher 위에 mono-depth를 BA에 통합.
- Unstructured image collection 일반 — video 한정 아님.

### 1.2 StudioSfM (MP-SfM ref [37], 정확 arxiv ID 미확인)
- MP-SfM 본문 인용: *"leverages monocular depth in SfM specifically for **low-parallax
  video** scenarios by modifying COLMAP's initialization and bundle adjustment."*
- 즉 **video low-parallax 전용** — MP-SfM이 generalization을 강조하는 비교 baseline.
- 정확한 paper detail은 별도 검증 필요 (MP-SfM bibliography 직접 확인 필요).

### 1.3 [[COMO]] (Dexheimer & Davison, ECCV 2024 Oral, arXiv:2404.03531)
- *"Compact Mapping and Odometry."* Imperial College.
- **Real-time monocular SLAM** — normal integration (Cao et al.) + mono-depth tight
  coupling.
- 본 페이지 맥락에서 한계: **GPU 필수, 적은 이미지만**, video stream용. Unstructured
  SfM 일반에 미적용 (MP-SfM 본문 인용).
- 같은 normal integration 알고리즘을 MP-SfM도 차용 (Cao et al. [11]).

### 1.4 Cao et al. (normal integration; MP-SfM ref [11])
- 직접 SfM 시스템은 아니지만 **MP-SfM과 COMO 양쪽의 핵심 building block**.
- Surface normal을 depth로 통합하는 cost function — depth refinement에 BA 호환 형태로
  사용.

### 1.5 기타 sparse depth + BA (전통 RGB-D SLAM 영역)
- ORB-SLAM3 / RTAB-Map 등 sensor depth (RGB-D, LiDAR) 를 BA factor로 활용. 본 페이지의
  관심은 **monocular learned depth** 라서 분류만.

→ **Tight integration 카테고리는 사실상 MP-SfM/COMO/StudioSfM 3가지 정도가 학술계에 보고됨**
(2026-05 시점). 광범위한 sub-field가 아님 — 새 axis.

---

## 2. Foundation model 기반 (pointmap = implicit depth)

DUSt3R 류는 **per-pixel 3D point (pointmap)** 를 직접 회귀 — depth를 explicit prior로
넣는 게 아니라 **출력 자체가 depth + correspondence** 라 SfM-equivalent. COLMAP을 **보강**
하기보다 **대체**하는 경향.

### 2.1 DUSt3R / MASt3R (Naver Labs)
- DUSt3R: Wang et al. CVPR 2024 Oral. 두 이미지 → pointmap + confidence.
- MASt3R: Leroy et al. — local feature head 추가, multi-view alignment 강화.
- 자체로는 2-view지만 global alignment optimization으로 multi-view 결합.

### 2.2 MASt3R-SfM (MP-SfM ref [16])
- MASt3R pointmap을 multi-view SfM으로 확장. Global SfM-style.
- COLMAP을 안 쓰고 **pointmap 기반 다른 backbone**.
- 본 위키 [[MP-SfM-vs-VGGT]] §1 / [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] 참고.
- **Concurrent work with MP-SfM** — 같은 시기, 같은 문제 다른 접근.

### 2.3 [[VGGT]] (Wang et al., CVPR 2025 Best Paper, Meta)
- 1.2B param transformer로 **camera + depth + pointmap + tracks** 한 번에.
- Feed-forward 0.2s/scene + optional BA 1.8s.
- 본 위키 [[MP-SfM-vs-VGGT]] / [paper note](../../01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md).

### 2.4 후속 / 변종
- **MONSt3R** — dynamic scene DUSt3R 확장.
- **CUT3R** — dynamic.
- **MASt3R-SLAM** (Murai et al., 2025) — MASt3R + real-time SLAM.
- **MV-DUSt3R+** — multi-view 단일 stage.
- **AnySplat / NoPoSplat** — pose-free GS, DUSt3R 류 init 활용.

→ 이 카테고리는 "depth prior로 COLMAP 보강" 이 아니라 **"COLMAP을 통째로 대체"** 에 가까움.
MP-SfM 저자들의 주장 (paper §2): *"these pipelines still do not serve as universal
replacement for traditional SfM in more general, unstructured, or large-scale settings."*

---

## 3. 학습기반 matcher/feature로 COLMAP density 강화 (depth prior 아님)

엄밀히 user의 질문에 직접 답하는 카테고리는 아니지만, **"COLMAP density 끌어올리기"**
라는 목적은 공유. Depth 없이 dense matching/feature refinement로 해결.

### 3.1 Pixel-Perfect SfM (Lindenberger et al., ICCV 2021)
- **Featuremetric refinement** — keypoint 위치를 sub-pixel refinement.
- COLMAP triangulation 정확도 향상. **Density 자체 증가는 X, 기존 sparse 점 quality 향상**.

### 3.2 Detector-Free SfM (He et al., CVPR 2024, arXiv:2306.15669)
- **LoFTR/dense matcher 기반 SfM** — detector-free dense correspondences.
- Texture-less 영역에서도 dense match → COLMAP density 증가.
- "Dense → SfM" 자체는 depth prior 아님.

### 3.3 VGGSfM (Wang et al., CVPR 2024, MP-SfM ref [64])
- **End-to-end differentiable SfM**: tracker → camera + triangulation + BA.
- Learned track network. Camera pose 직접 회귀.
- Depth prior 사용 X, 그러나 learned components 가득.

### 3.4 [[GLOMAP]]
- Global SfM 파이프라인. COLMAP의 incremental 대체.
- 1-2 order of magnitude 빠름, 품질 동등 또는 상위.
- **Depth prior 사용 X, pure feature-based**.
- 2026-03부터 **COLMAP에 "global" mapper로 정식 통합**, 별도 repo는 archived.

→ 이 카테고리는 user 질문의 직접 답이 아니지만, **MP-SfM이 sparse/dense matcher 위에
얹어서 작동** 하므로 결합 가능 — 본 위키 [[MP-SfM]] paper note의 baseline 표에
SP+LG+ours, RoMa+ours, MASt3R+ours가 모두 등장하는 이유.

---

## 4. NeRF/GS-based post-hoc pose refinement (depth via rendering)

학습된 NeRF/3DGS의 rendered depth를 사용해 pose를 역으로 refine. SfM 자체를 보강하지는
않고 **SfM 후 결과를 다시 다듬는** 별개 axis.

### 4.1 BARF (Bundle-Adjusting NeRF, Lin et al., ICCV 2021)
- Coarse-to-fine positional encoding으로 NeRF + pose 동시 학습.
- Noisy pose에서 시작해 좋은 pose로 수렴.

### 4.2 NeRF-- (Wang et al., 2021)
- Camera-free NeRF — pose도 학습.

### 4.3 NoPe-NeRF (Bian et al., CVPR 2023)
- **Monocular depth prior** 를 NeRF + pose 공동 학습에 통합 — depth-aware pose 추정.
- 이름의 "NoPe" = No Pose (pose-free).
- 가장 본 페이지 axis에 가까운 NeRF 방법.

### 4.4 GARF, L2G-NeRF, DBARF 등
- Variants of pose-aware NeRF.

### 4.5 BAD-Gaussians / Pose-free 3DGS 변종
- 3DGS 위에서 pose refinement. 본 위키 [[Gaussian-Splatting-Deblurring]] 참고.

→ 이 카테고리는 **post-hoc** — SfM이 완료된 후 NeRF/GS 학습 중에 pose도 같이 조정.
MP-SfM은 SfM 자체 안에 prior를 넣는 다른 axis.

---

## 5. Sensor depth (RGB-D / LiDAR) + COLMAP — 실용 영역

학계 paper로는 적게 다뤄지지만 실용적으론 흔함:

- **COLMAP의 `--Mapper.read_known_camera_params` + sparse depth** — depth file을 prior로
  넣는 옵션 일부 있음.
- **OpenMVS** — COLMAP sparse를 MVS로 dense 화.
- **NerfStudio dataparser** (ScanNet, ARKitScenes, ScanNet++) — RGB-D 자동 로드.
- **NeuralRecon** — RGB-D + neural reconstruction.
- **GO-SLAM** — global optimization SLAM, depth factor 포함.

이 카테고리는 mono-depth prior가 아닌 sensor depth라 본 페이지 main axis는 아님.

---

## 6. 비교표 — 시나리오별 선택

| 시나리오 | 첫 시도 | 카테고리 |
|---|---|---|
| **Unstructured image collection + low-overlap** | **MP-SfM** | §1.1 tight |
| Low-parallax video | **StudioSfM** (또는 MP-SfM도 처리) | §1.2 tight |
| Real-time small-scale SLAM-like | **COMO** | §1.3 tight |
| 정확도 + 속도 + completeness 다 중요 | **VGGT** / **MASt3R-SfM** | §2 foundation |
| Standard photogrammetry (60-80% overlap) | **COLMAP / GLOMAP** | §3.4 baseline |
| Texture-less 실내 / dense match 필요 | **Detector-Free SfM** (또는 MP-SfM + RoMa) | §3.2 |
| Sub-pixel 정확도 critical | **Pixel-Perfect SfM** | §3.1 |
| Pose-free NeRF 학습 (SfM 우회) | **NoPe-NeRF**, BARF | §4 |
| RGB-D sensor depth 있음 | OpenMVS + COLMAP / ScanNet 류 dataparser | §5 sensor |

---

## 7. Key Insights

1. **MP-SfM의 axis는 학술계에 드물다.** Tight depth-prior + BA 카테고리는 본 위키
   기준 MP-SfM / COMO / StudioSfM 3편 정도. 대부분의 "depth + SfM" 작업은 (a) DUSt3R
   계열로 COLMAP을 **대체**하거나, (b) NeRF/GS 안에서 post-hoc로 다루거나, (c) 실용
   sensor-depth 결합. **Mono-depth를 classical SfM BA에 통합**하는 깊이 있는 학술 라인은
   이제 형성되는 중.

2. **"COLMAP 보강 vs 대체"** 가 본 axis의 큰 분기.
   - 보강 (MP-SfM 계열): COLMAP-compatible 출력, 기존 pipeline drop-in.
   - 대체 (DUSt3R/VGGT 계열): 별도 파이프라인, 더 빠르지만 정확도 / scalability
     trade-off.

3. **Depth prior의 uncertainty calibration이 결정적.** MP-SfM이 강조하는 부분. Mono-depth
   모델은 over-confident인 경향이라 정직한 uncertainty가 BA 통합 시 critical. Metric3D-v2와
   MASt3R는 uncertainty 출력 — DSINE은 normal uncertainty, Depth Anything V2 / Depth-Pro
   는 uncertainty 미예측.

4. **Sparse matcher vs dense matcher의 결합 효과**가 MP-SfM에서 명확. SP+LG (sparse)
   기반 + mono depth lift로 texture-less 영역까지 cover. 단순 dense matcher (MASt3R 등)
   만으론 low-overlap에서 hallucination 문제 — MP-SfM의 dense match를 "two-view-only
   track" 으로만 제한 사용하는 디자인 이유.

5. **본 위키 컨텍스트 매핑** — depth-aware SfM이 다운스트림에서 3DGS init quality에
   직결:
   - [[Gaussian-Splatting-Point-Augmentation]] §1.2 의 init augmentation 패턴 (MS-GS,
     2D-SuGaR, LM-Gaussian) 도 같은 "SfM + deep depth" pipeline이지만 **목적이 GS init**.
     SfM 자체 정확도는 부수효과.
   - 반대로 MP-SfM은 **SfM 정확도 자체가 목적**. 그 결과가 GS의 init으로 들어가면
     [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] 의 결과 분석 대상.

---

## 8. Open Questions

- **StudioSfM의 정확한 paper 정보** (arxiv ID, 저자, 연도) — MP-SfM bibliography 직접
  확인 필요. 현재 본 페이지는 MP-SfM 본문 인용 ([37]) 만으로 기록.
- **MP-SfM과 3DGS 결합** — MP-SfM 출력을 [[3DGUT]] mode + [[2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo|3DGS-MCMC]]
  로 받아 학습한 정량 비교 사례? 사용자 입장에서 가장 궁금한 조합.
- **GLOMAP + depth prior** 자연 확장 — global SfM이 본 위키에서 COLMAP에 통합된 이상,
  global pipeline 위에 mono-depth prior 추가가 미래 자연스러운 axis.
- **VGGT가 BA refinement 단계에서 depth uncertainty를 어떻게 다루는지** — MP-SfM의
  핵심인 uncertainty calibration이 VGGT의 BA에 어떻게 반영되는지 미명확.
- **Dynamic scene 확장** — MP-SfM은 static 가정. MONSt3R / CUT3R 같은 dynamic
  pointmap과 결합한 dynamic-MP-SfM 미존재.

---

## 9. Sources

### Tight depth-prior integration
- **MP-SfM**: Pataki et al. *Monocular Surface Priors for Robust Structure-from-Motion*,
  arXiv:2504.20040. ETH/CVG. 자세히는
  [paper note](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md).
- **COMO**: Dexheimer & Davison. *Compact Mapping and Odometry*, ECCV 2024 Oral.
  [arXiv:2404.03531](https://arxiv.org/abs/2404.03531). Imperial College.
- **StudioSfM**: MP-SfM ref [37]. 정확한 정보 미확인 (verification 필요).
- **Cao et al.**: MP-SfM ref [11]. Normal integration method, building block.

### Foundation-model SfM (depth-implicit via pointmap)
- **DUSt3R**: Wang et al. CVPR 2024 Oral.
- **MASt3R**: Leroy et al. Naver Labs.
- **MASt3R-SfM**: MP-SfM ref [16]. Concurrent multi-view paradigm.
- **VGGT**: Wang et al., CVPR 2025 Best Paper, Meta.
  [paper note](../../01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md).

### Learned matchers/features for COLMAP density (no depth prior)
- **Pixel-Perfect SfM**: Lindenberger et al., ICCV 2021,
  [arXiv:2108.08291](https://arxiv.org/abs/2108.08291).
- **Detector-Free SfM**: He et al., CVPR 2024,
  [arXiv:2306.15669](https://arxiv.org/abs/2306.15669).
- **VGGSfM**: Wang et al., CVPR 2024.
- **GLOMAP**: Pan et al., merged into COLMAP main as "global" mapper (2026-03).

### Pose-aware NeRF / GS (post-hoc depth-aware refinement)
- **BARF**: Lin et al., ICCV 2021.
- **NoPe-NeRF**: Bian et al., CVPR 2023 — uses mono-depth prior.
- **GARF, L2G-NeRF, DBARF** — variants.

### Sensor depth + SfM (practical)
- OpenMVS, NeuralRecon, GO-SLAM.

---

## Related Wiki Pages

- [[MP-SfM-vs-VGGT]] — direct comparison (classical+prior vs feed-forward)
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — downstream 3DGS init 영향
- [[Gaussian-Splatting-Point-Augmentation]] §1.2 — mono-depth back-project init (목적이 GS init인 다른 axis)
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — dense init / mesh 매트릭스

---

## Verification

미수행 (status: draft). 1차 점검 대상:

- **StudioSfM 정확 reference** — MP-SfM PDF의 references 섹션 직접 확인 필요. 본 페이지는
  본문 인용 [37] 만으로 기록 — arxiv ID / venue / 정확 title 미확정.
- **MASt3R-SfM 정확 reference** ([16]) — Duggal et al. 또는 Murai et al. 등 가능.
- **MASt3R-SLAM** (Murai et al., 2025) 의 정확 arxiv ID — 메모리 기반.
- **NoPe-NeRF의 mono-depth 사용 detail** — 본 페이지는 일반적 설명만, 정확 mechanism은
  paper 직접 확인 권장.
- **DUSt3R-SLAM, SLAM3R, CUT3R** 등 dynamic 변종의 분류 정확성.
