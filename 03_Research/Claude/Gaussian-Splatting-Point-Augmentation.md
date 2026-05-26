---
title: Point / Point-Cloud Augmentation in 3D Gaussian Splatting
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-18
tags: [3DGS, point-cloud, initialization, densification, sparse-view, DUSt3R, MVS]
---

# Point / Point-Cloud Augmentation in 3D Gaussian Splatting

> **Coverage**: 3DGS에 들어가는 **point**의 양·품질을 늘리거나 보강한 사례 정리.
> 본 페이지는 다음 네 가지로 구분:
>
> 1. **Initialization augmentation** — SfM이 뽑은 sparse 점군에 추가 점을 섞어 넣어
>    enrich. (Section 1)
> 2. **Feed-forward Gaussian-center prediction** — vanilla 3DGS init을 *증강*하는
>    것이 아니라, 학습된 모델이 가우시안 중심을 *직접 예측*. (Section 2)
> 3. **Training-time densification control** — vanilla 3DGS의 split/clone을 강화.
>    (Section 3)
> 4. **Densification replacement via dense init** — "초기화가 충분히 dense하면
>    densification을 줄이거나 제거 가능"이라는 thesis. (Section 4)
>
> 추가로 보조 그룹: **sparse-view / generative regularization** (Section 5),
> 별개 방향 **3DGS as data generator** (Section 6).
>
> 관련 wiki: [[Gaussian-Splatting-Robust-Input]] (sparse-view 일반), [[Gaussian-Splatting-Resolution-and-Intrinsics]]
> (SR/intrinsic 결합), [[3D Gaussian Splatting]].

---

## 0. Why point augmentation matters

Vanilla 3DGS는 SfM (COLMAP) sparse 점군으로 초기화하고 학습 중 **adaptive density
control** (split/clone/prune) 으로 가우시안을 늘린다. 두 가지 한계:

1. **Sparse view / blurry / low-light에선 SfM 점군 자체가 부족** — 빈 영역에선
   densification이 시작점을 못 잡음.
2. **Densification은 dense initialization을 제대로 못 살린다** —
   ["The Role and Relationship of Initialization and Densification in 3DGS"
   (arXiv:2603.20714)](https://arxiv.org/abs/2603.20714) 의 핵심 발견 (저자 결론): laser
   scan / MVS / monocular depth로 *dense하게* 초기화해도 기존 densification scheme이
   그 dense init의 이점을 충분히 살리지 못함. 네 가지 init을 체계적으로 비교한 벤치마크
   결과.

→ Point augmentation의 두 갈래는 위 두 한계에 각각 대응:
- **Init 보강** (Section 1) — 1번 한계
- **Densification 자체를 줄이거나 대체** (Section 4 — EDGS, dense feature matching
  기반) — 2번 한계의 진단을 그대로 받아들인 처방

---

## 0.5. Counter-thesis: 점이 너무 많으면 오히려 나쁠 수 있다

§0이 "점이 부족하면 나쁘다" 라면, 반대 방향도 동시에 성립한다 — **단순히 양을 늘리는
init은 비용 대비 이득이 작거나 음수일 수 있다**. 본 페이지의 augmentation 방법들도
이 위험을 (명시적/암시적으로) 인지하고 설계됨.

### 직접 정량 근거: arXiv:2603.20714

같은 벤치마크에서 **dense init이 sparse init보다 성능을 떨어뜨리는 시나리오**가 보고됨.

- **Finding #6**: laser scan 균일 dense init이 ScanNet++ on-trajectory에서 IDHFR/MCMC
  densification 성능을 **오히려 낮춤**. 이유:
  - 균일 density가 "textured 영역에 더 많은 가우시안을 배치" 하는 densification 전략을
    방해. Budget이 잘못 분배됨.
  - Reflective 표면 (유리창 등) 은 laser 포인트가 빠져 가짜 균일성. 그 영역은 budget이
    이미 다른 곳에 소진되어 못 채움.
- **Finding #1**: "어떤 densification 조합에서는 dense init이 오히려 성능을 떨어뜨림"
  (전반 결론).
- **Finding #5**: "Sparse SfM 대비 dense init의 이득은 전반적으로 작음" — laser scan
  추가 도입 가치 **제한적**.
- **Finding #2**: dense init은 **off-trajectory** test (train view에서 멀리 떨어진
  관측) 에서만 유의미한 이득. **On-trajectory** (robot mapping 처럼 trajectory를
  따라 보는 시나리오) 에선 효과 미미. 비용 대비 효과 의사결정에 직결.
- **Finding #3**: MCMC, IDHFR 은 init quality 에 둔감 → **좋은 densification만 있으면
  init 노력의 한계 수익이 거의 0** 일 수 있음.

### 부가 메커니즘 (위 논문 외)

- **노이즈의 영구 정착**: MVS / DUSt3R / monocular depth로 만든 dense init은 outlier
  점을 적잖이 포함. Densification은 점을 늘리지만 잘못된 init 점을 적극 제거하지는
  않음 — 그 점들이 [[Gaussian-Splatting-Floater-Removal|floater]] 의 발판이 됨.
  Opacity reset이 일부 도움이 되지만 한계.
- **계산 비용 직접 비례**: per-iter splat rendering, gradient backprop, optimizer
  state 모두 N에 비례. 같은 wall-time이면 수렴 덜 됨. GPU memory도 압박.
- **Densification의 진단 능력 잠식**: vanilla ADC는 "어디가 부족한지" 를 view-space
  gradient로 학습 중 발견. 이미 균일 dense면 발견할 게 없어 정보를 못 얻고, 도리어
  잘못된 곳을 split 함.

### 본 페이지 방법들이 이 위험에 대응하는 방식

대부분의 dense-init 논문은 단순히 "더 dense" 가 아니라 **"선별된 dense"** 를 제공:

- **[[EAP-GS]]** — DBSCAN-유사 region selection으로 **attention region에만** 점 추가.
  전 영역 균일 dense를 피함.
- **[[Dust-GS]]** — DUSt3R pointmap을 그대로 쓰지 않고 **dynamic depth mask** 로
  far-distance 노이즈 제거.
- **[[LE3D]] Cone Scatter** — random sampling이지만 **camera cone** 으로 공간 제약.
- **[[Initialize to Generalize]]** — **geometric / visibility prior** 로 noise 억제.
- **[[EDGS]]** — dense하되 **triangulated 2D correspondences** (= view-dependent
  quality 와 정합) 기반. Laser처럼 view-독립 균일과 다름.

### 실용 가이드라인

1. **첫 시도는 항상 vanilla sparse SfM + 좋은 densification** (3DGS-MCMC, AbsGS).
   이게 베이스라인이고, 양 늘리기는 그 다음.
2. **Sparse-view (8~20장) 이면 dense init 이득 큼** — DUSt3R / MVS 도입 가치 있음.
   View가 충분하면 ROI 급감.
3. **Robot trajectory / on-trajectory 평가 시나리오** — laser scan 같은 균일 dense
   init은 비용 대비 효과 적음. SfM + monocular depth augmentation 정도가 적절.
4. **Dense init을 쓰면 반드시 정제** — confidence threshold, far-distance mask,
   NN-distance outlier 제거. 정제 없으면 floater 정착지가 됨.
5. **Init과 densification 짝짓기** — MCMC/IDHFR은 init에 둔감하므로 init 노력 줄여도
   됨. vanilla ADC는 init 품질에 더 민감.
6. **"분포가 view-quality와 정합하는가"** 가 양보다 중요. 같은 점 수여도 EDGS-style
   correspondence-driven 분포는 laser-style 균일 분포보다 효과적.

→ 종합하면 **"more is better"는 거짓**. 본 페이지의 augmentation 방법들이 가치를 갖는
지점은 단순 양 증가가 아니라 **"densification이 발견 못 하는 영역에 view-aware
quality 점을 선별적으로 추가"** 하는 부분.

---

## 1. Initialization Augmentation (sparse SfM 점군 enrich)

기존 SfM 점군을 출발점으로 두고, 추가 점을 *섞어 넣어* enriched cloud를 만든 뒤
vanilla 3DGS 학습에 입력하는 방식.

### 1.1 SfM track / correspondence 기반

SfM의 candidate 영역이나 two-view track을 활용해 의미 있는 점만 retain / 추가.

- **[[EAP-GS]]** (Dai et al., **CVPR 2025**) — **Efficient Augmentation of Pointcloud**
  for Few-Shot Scene Reconstruction.
  - 핵심: **DetectorFreeSfM**으로 추가 two-view track을 뽑되, 모든 track을 쓰지 않고
    point-cloud **density / scene complexity** 기반 DBSCAN-유사 region selection으로
    **"attention regions"** 만 retain.
  - "Attentional" = density-aware region selection (학습된 attention 모듈 아님, 단안
    depth/ZoeDepth 사용 안 함 — Codex 검증으로 정정).
  - 시점: 초기화 시점 — enriched cloud를 vanilla 3DGS에 그대로 투입.
  - 타겟: few-shot sparse-view.

- **["Point Cloud Densification for 3DGS from Sparse Input Views"]** (ACM MM 2024) —
  depth-map regularization 대신 *high-quality 점군을 미리 생성*해 초기화 사용.

- **["Dense 3DGS Initialization for Sparse Image Data"]** (Eurographics 2024) —
  **DFM4SfM** (dense feature matching for SfM) 기반 denser 점군 생성 후 3DGS init.

- **["Initialize to Generalize"]** (arXiv:2510.17479) — 학습된 multi-stage init pipeline:
  1. **Frequency-aware SfM**: 저주파 view augmentation으로 baseline SfM 강화
  2. **Relaxed correspondence**로 추가 점 확보
  3. **3DGS self-initialization**: lightweight 1-pass 3DGS 학습 → primitive centroid를
     init에 합류
  4. **Geometric / visibility prior** 로 noise 억제 (※ 본 페이지 v1의 "physics-based
     regularization" 표현은 검증된 abstract에 없음 — 정정)

### 1.2 Monocular depth 기반 augmentation

학습된 단안 depth (ZoeDepth, Depth-Anything, Metric3Dv2 등) 의 dense depth를
back-project해 추가 점.

- **[[MS-GS]]** (Multi-Appearance Sparse-View 3DGS in the Wild, arXiv:2509.15548) —
  **Semantic depth alignment**: SfM points를 SAM에 prompt로 던져 region M_i 추출,
  region마다 least-squares로 mono-depth의 scale/shift를 SfM에 정렬: `argmin
  ‖s·D^mono(u,v) + t − d^sfm‖²`. **Local-semantic alignment** 라 inter-object 상대
  깊이 오차에 강건. Back-projection으로 dense init.

- **[[2D-SuGaR]]** (Eurographics 2026 Short, arXiv:2605.00569) — Metric3Dv2 per-image
  mono-depth + normal. **Per-image scale correction**으로 SfM 점군 reference 정렬
  (region 분할 없는 간단판). 이미지당 1000 픽셀 (50% center bias) sampling →
  back-project, normal로 2D Gaussian orientation 초기화. N_samples =
  min(75000, 1000·N_images). 자세히는
  [paper note](../../01_Sources/Notes/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.md).

- **["Enhanced 3DGS via Depth Priors, Adaptive Densification, and Denoising"]**
  (MDPI Sensors 2025) — **Depth-Anything V2**의 metric depth로 depth-aware
  regularization + adaptive densification + denoising.

#### 비교 — "SfM + deep depth init" 패턴 시나리오별 선택

본 §1.2 의 방법들 + §1.1·§2.2 의 관련 방법을 가로질러 정리. 거의 모든 기법이
**4단계 공통 골격** 을 공유:

1. **SfM 실행** → sparse 3D point + camera pose/intrinsic
2. **Deep depth model 호출** → per-image dense depth (mono) 또는 pointmap (DUSt3R)
3. **Scale/shift alignment** → mono-depth의 scale ambiguity를 SfM 점 기준 정렬
   (global / per-image / per-region 단위 차이)
4. **Back-project** → dense 3D 점 (색은 input image, 위치는 정렬된 depth, 선택적 normal)

차이가 결과를 좌우하는 축은 (a) **alignment 단위**, (b) **사용 모델**, (c) **outlier
정제 전략**. 모델 선택보다 alignment·정제가 더 중요.

| 시나리오 | 첫 시도 | Alignment | 모델 | 정제 |
|---|---|---|---|---|
| 일반 sparse-view, SfM 잘 됨 | **[[MS-GS]]** | per-semantic-region | mono-depth (학습기반) | semantic mask로 region 분리 |
| 표면/mesh 품질 critical | **[[2D-SuGaR]]** | per-image | Metric3Dv2 | DBSCAN cluster pruning (7K iter) |
| In-the-wild, multi-appearance | **[[MS-GS]]** | per-semantic-region | mono-depth | semantic mask가 appearance 변화에 robust |
| 3-view 극한 sparse + mesh | **[[Sparse2DGS]]** (§1.1) | implicit (MVS) | CLMVSNet (학습 MVS) | feature consistency loss |
| SfM이 textureless에서 실패 | **[[LM-Gaussian]]** (§5) | DUSt3R + mono-depth fusion | DUSt3R + Marigold | fg/bg threshold + cross-view reprojection |
| SfM 자체 우회 (pose-free OK) | **[[InstantSplat]] / [[Dust-GS]]** (§2.2) | global Weiszfeld | DUSt3R | dynamic depth mask |
| Depth + Normal 둘 다 필요 | **[[DN-Splatter]]** | per-pixel | sensor / mono-depth + mono-normal | depth + normal loss |
| 일반 베이스라인 | **vanilla 3DGS** | (init augment 없음) | — | — |

→ §0.5 의 "선별된 dense" thesis (양보다 분포 정합성) 가 여기서도 직결. "정제 전략"
열이 비어있는 방법은 floater 정착지가 됨.

### 1.3 단순 기하 augmentation (학습 모델 불필요)

SfM 점 주변에 기하적 규칙으로만 점을 추가 — 학습 prior가 부적합한 시나리오에 유리.

- **[[LE3D]]** (NeurIPS 2024) — **Cone Scatter Initialization**: 추정된 camera
  pose 기준 cone 영역 내에서 random point sampling → distant view에서 부정확한
  SfM 보강. 저조도/RAW 시나리오 ([[Gaussian-Splatting-Robust-Input]] B.1).
  [arXiv:2406.06216](https://arxiv.org/abs/2406.06216)

- **[[Deblurring 3D Gaussian Splatting]]** (ECCV 2024) — **K-Nearest-Neighbor 기반
  보조점**: 기존 점 주변에 점 추가 + depth-aware pruning. blurry SfM 시나리오
  ([[Gaussian-Splatting-Deblurring]] §1). [arXiv:2401.00834](https://arxiv.org/abs/2401.00834)

---

## 2. Feed-Forward Gaussian-Center Prediction (init을 *대체*)

vanilla 3DGS init을 *증강*하는 것이 아니라, 학습된 모델이 한 번에 가우시안 중심을
*예측*. SfM 자체를 생략하거나 SfM 결과를 무시할 수 있음.

> 엄밀히는 "vanilla 3DGS pipeline의 point augmentation"보단 별개 NVS 패러다임에 가깝지만,
> "어떻게 dense 점을 얻는가?" 라는 같은 질문에 답하므로 본 페이지에 묶어 비교.

### 2.1 MVS / Cost-volume

- **[[MVSplat]]** (Chen et al., **ECCV 2024 Oral**, arXiv:2403.14627)
  - **Plane-sweeping cost volume** + multi-view Transformer (self/cross-attention).
  - View 별 depth map → 3D unproject → **deterministic union으로 가우시안 중심**.
  - Feed-forward, per-scene 최적화 불필요.

### 2.2 DUSt3R / MASt3R 계열

[DUSt3R](https://github.com/naver/dust3r)는 image pair에서 per-pixel pointmap +
confidence를 *카메라 파라미터 없이* 예측. 3DGS init의 활발한 새 trend(Claude 합성).

- **[[InstantSplat]]** ("InstantSplat: Sparse-view Gaussian Splatting in Seconds",
  arXiv:2403.20309 v1 = 40초 버전; 현 버전 제목 단순화) — **Coarse Geometric
  Initialization (CGI)**.
  - DUSt3R로 pairwise pointmap 생성 → global alignment optimization (point map +
    transformation + scale).
  - **Camera intrinsic까지 복원** (Weiszfeld algorithm으로 focal length).
  - Dense pointmap을 그대로 가우시안 초기 위치로 사용. v1 기준 **1,000 iter만 학습 +
    adaptive density control 끔**.

- **[[Dust-GS]]** (arXiv:2409.08613)
  - DUSt3R 기반 pairwise pointmap + global alignment.
  - **Adaptive depth masking** + **Depth Correlation Loss** + **Dynamic Depth Mask** +
    **Gradient Profile Prior (GPP)** — ※ v1 페이지의 "Gaussian Process prior"는 잘못된
    약자 풀이로, GPP = *Gradient Profile Prior* 가 맞음 (Codex 검증으로 정정).
  - 8-view MipNeRF360 PSNR 12.58 vs vanilla 3DGS 9.89 (저자 보고).

- **[[Splatt3R]]** (arXiv:2408.13912) — Stereo pair → 3D Gaussian splat을 *zero-shot*
  으로. MASt3R 위에 가우시안 attribute head 추가.

- **MV-DUSt3R+** (CVPR 2025 Oral) — DUSt3R의 multi-view 확장, 2초 내 single-stage.

### 2.3 다른 foundation model 기반

- **AnySplat** (SIGGRAPH Asia 2025 / ACM TOG, [DOI 10.1145/3763326](https://dl.acm.org/doi/10.1145/3763326))
  - **VGGT** pseudo-geometry prior 사용 (※ DUSt3R 계열이 아님 — Codex 정정).
  - Unconstrained views에서 feed-forward 3DGS.

---

## 3. Training-time Densification Control

Vanilla 3DGS의 split/clone (단순 gradient threshold)을 강화하거나 일정 규칙으로 개선.

- **[[Taming 3DGS]]** (SIGGRAPH Asia 2024) — 제한된 GPU에서 고품질 radiance field.
  densification 스케줄 + cap 개선.

- **LA-KNN (Local Adaptive K-Nearest Neighbors)** — position gradient로 locality-aware
  propagation, boundary 근처에서 irregular Gaussian spread 억제.
  ※ 본 페이지에서 확인된 1차 출처는 **GradiSeg** (arXiv:2412.00392, segmentation
  boundary precision 맥락) 한 곳뿐. 일반 NVS densification 기법으로 일반화하기엔
  근거 부족 — qualifier 첨부.

---

## 4. Densification Replacement via Dense Init

[arXiv:2603.20714](https://arxiv.org/abs/2603.20714)의 thesis ("dense init이 있어도
기존 densification이 충분히 활용 못 함")를 그대로 처방으로 옮긴 갈래.

- **[[EDGS]]** (**CVPR 2026**, CompVis) — *Eliminating Densification for Efficient
  Convergence of 3DGS*.
  - **Triangulated 2D correspondences across image pairs**로 직접 dense init
    (학습된 feature matcher 활용).
  - **Densification 없이 수렴** (split/clone 제거). 학습 가속 + 구현 단순화.
  - 단, EDGS-style 의 dense correspondence init이 전제이며 *모든* dense init이
    densification 없어도 된다는 일반 주장은 아님.

- **["Role and Relationship..."]** (arXiv:2603.20714) — 4종 init (laser scan, MVS,
  monocular depth, sparse SfM) × 다양한 densification scheme 비교 벤치마크. EDGS와
  연결되는 진단 논문.

---

## 5. Sparse-view / Generative Regularization (경계 사례)

순수 init augmentation은 아니지만 *생성 prior로 빈 영역의 가우시안 형성*에 영향. 자세한
내용은 [[Gaussian-Splatting-Robust-Input]] 참고. 여기선 init-관련 부분만:

- **[[OracleGS]]** (arXiv:2509.23258) — generative view + **uncertainty-weighted
  optimization from MVS oracle**. Regressive와 generative trade-off 완화 목적.
- **[[SparseGS]]** (arXiv:2312.00206) — depth prior + generative + explicit constraint.
  background collapse / floating noise 억제 + 점군 사용에 영향.
- **[[LM-Gaussian]]** (arXiv:2409.03456) — large model (MDE + diffusion) prior 결합.

---

## 6. (별도 방향) 3DGS as Data Generator

> User 질문과 결이 다르지만 동일한 단어("augmentation")가 사용되므로 짧게 기록.
> 본 페이지에서 1차 검증된 detail은 abstract 수준이며, 깊이 있는 분석은 별도 페이지에서.

- **"Gaussian Splatting is an Effective Data Generator for 3D Object Detection"**
  ([arXiv:2504.16740](https://arxiv.org/abs/2504.16740)) — 학습된 3DGS scene에 3D
  asset을 삽입해 detector 학습용 augmentation.

---

## 7. 비교 표 (Claude 합성)

> 본 표는 페이지 저자의 정성적 종합이며 단일 벤치마크 결과가 아님. "신호" 열은 어떤
> 정보로 추가 점을 얻는지 보여줌.

| 방법 | 카테고리 | 신호 | 추가 학습 모델 | 시나리오 |
|---|---|---|---|---|
| **EAP-GS** | 1.1 SfM track | DetectorFreeSfM + density-aware region | none (학습 모듈 X) | few-shot |
| Point Cloud Densif. for 3DGS | 1.1 | high-quality 점군 사전 생성 | (논문에 따라 다름) | sparse |
| Dense 3DGS Init (Eurographics) | 1.1 | DFM4SfM dense feature matching | feature matcher | sparse |
| Initialize-to-Generalize | 1.1 | freq-aware SfM + 1-pass 3DGS centroid + geom prior | mini 3DGS | sparse |
| **MS-GS** | 1.2 mono-depth | aligned mono depth + back-project | mono depth | sparse + in-the-wild |
| Enhanced 3DGS | 1.2 | Depth-Anything V2 + adaptive densify | mono depth | general |
| **LE3D Cone Scatter** | 1.3 geometric | random cone sampling | none | low-light / RAW |
| **Deblurring 3DGS KNN** | 1.3 geometric | K-NN + depth-aware prune | none | blurry input |
| **MVSplat** | 2.1 cost-volume | plane sweep + multi-view Tx | learned MVS | sparse feed-forward |
| **InstantSplat** | 2.2 DUSt3R | DUSt3R pointmap + global align | DUSt3R | pose-free sparse |
| **Dust-GS** | 2.2 DUSt3R | DUSt3R + depth mask + **GPP** | DUSt3R | sparse (8 view) |
| **Splatt3R** | 2.2 MASt3R | MASt3R pointmap + Gaussian head | MASt3R | uncalibrated stereo |
| **MV-DUSt3R+** | 2.2 DUSt3R | multi-view DUSt3R | DUSt3R++ | 2s single-stage |
| **AnySplat** | 2.3 VGGT | VGGT pseudo-geometry | VGGT | unconstrained views |
| **Taming 3DGS** | 3 training-time | gradient + cap | none | 제한된 GPU |
| **LA-KNN (GradiSeg)** | 3 training-time | position gradient → KNN | none | seg boundary (※ 일반 NVS로 일반화 근거 부족) |
| **EDGS** | 4 dense-init replacement | triangulated 2D correspondences | feature matcher | densification 제거 |
| Role and Relationship paper | 4 (diagnosis) | benchmark 4 inits × densif. schemes | — | 일반 분석 |
| **OracleGS** | 5 generative reg | generative view + MVS oracle uncertainty | diffusion + MVS | sparse 360° |
| **SparseGS** | 5 generative reg | depth + generative + explicit | MDE + diffusion | 360° sparse |
| **LM-Gaussian** | 5 generative reg | MDE + diffusion priors | MDE + diffusion | sparse |

---

## 8. Key Insights (Claude 합성)

> 다음 항목은 각 논문의 결론을 모은 페이지 저자의 합성이며 단일 출처의 직접 결론이
> 아닙니다.

1. **"좋은 초기화" 가 학습 중 densification 보다 더 결정적일 가능성** — arXiv:2603.20714의
   진단(현 densification scheme이 dense init의 이점을 충분히 못 살림)과 EDGS의 처방
   (densification 없이 dense init만으로 수렴) 의 일관된 시사점. 단 EDGS-style의
   dense correspondence init이 전제이며 모든 시나리오에 일반화되는 것은 아님.

2. **DUSt3R / MASt3R 계열이 init에 활발히 도입되는 추세** — InstantSplat, Dust-GS,
   Splatt3R, MV-DUSt3R+ 등 다수가 같은 foundation model을 활용. 카메라 파라미터까지
   복원해 SfM 부담을 덜어주는 게 매력. "새 표준"이라 단정하기엔 아직 active research
   phase.

3. **"Density-aware" augmentation의 가능성** — EAP-GS가 모든 two-view track을 무차별
   추가하지 않고 density/complexity로 선택. 균등 augmentation은 메모리/계산 낭비라는
   *일반 원리*는 매력적이나, EAP-GS 한 논문의 결과로 광역 일반화하긴 이름.

4. **단순 기하 augmentation도 특정 시나리오에 효과적** — LE3D Cone Scatter,
   Deblurring 3DGS KNN. 저조도/blurry 시나리오에서 학습 prior(예: 단안 depth)는
   training distribution과 어긋날 때 위험할 수 있다는 가설이 있어, 단순 기하 보강이
   더 안전할 수 있음(가설).

5. **Feed-forward 모델과 "augmentation"의 경계** — MVSplat / Splatt3R / InstantSplat
   등은 엄밀히 vanilla 3DGS pipeline의 "init augmentation"이 아니라 *별도 NVS
   패러다임*. 같은 질문("어떻게 dense 점을 얻을까?")에 답하지만 vanilla 3DGS와
   결합되는 방식이 다름.

6. **Generative augmentation은 trade-off** — OracleGS의 motivation 자체가 generative
   모델의 *구조적 불일치*. 따라서 항상 regressive grounding이 함께.

7. **SR / intrinsic 페이지와 연결되는 cross-page 합성** — Initialization quality →
   SfM quality → image quality + intrinsic 추정의 사슬. [[Gaussian-Splatting-Resolution-and-Intrinsics]]
   의 noise-aware SR이 SfM을 개선하면 결과적으로 3DGS init도 개선될 가능성(가설).

---

## 9. Open Questions

- **Attentional augmentation의 정량적 효율**: EAP-GS의 attention이 attention 없는
  uniform dense augmentation 대비 GPU/메모리/품질에서 얼마나 우월한가? ablation
  공개 여부 확인 필요.
- **DUSt3R 의존성의 한계**: DUSt3R가 pre-train된 도메인 (mostly indoor + 일반
  outdoor)에서 벗어난 시나리오 (수중, 의료, 안개, 야간)에서도 동작하는가?
- **EDGS의 dense init 비용 vs 학습 가속 트레이드오프**가 실시간 SLAM에 의미 있는가?
- **Hybrid init (mono depth + DUSt3R + 생성 prior)** 의 best combination이 표준화
  되지 않음. Initialize-to-Generalize가 그 방향의 한 시도.

---

## Sources

### 가장 핵심

- **The Role and Relationship of Initialization and Densification in 3D Gaussian
  Splatting**, arXiv:2603.20714.
  [abs](https://arxiv.org/abs/2603.20714)
- Dai et al. **EAP-GS: Efficient Augmentation of Pointcloud for 3D Gaussian
  Splatting**, **CVPR 2025**.
  [CVF PDF](https://openaccess.thecvf.com/content/CVPR2025/papers/Dai_EAP-GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in_CVPR_2025_paper.pdf)
- **InstantSplat: Unbounded Sparse-view Pose-free Gaussian Splatting in 40
  Seconds**, arXiv:2403.20309.
  [Project](https://instantsplat.github.io/) · [HTML](https://arxiv.org/html/2403.20309v1)
- **Dense Point Clouds Matter: Dust-GS for Scene Reconstruction from Sparse
  Viewpoints**, arXiv:2409.08613.
  [HTML](https://arxiv.org/html/2409.08613v1)

### Foundation Model 기반

- Chen et al. **MVSplat: Efficient 3D Gaussian Splatting from Sparse Multi-View
  Images**, **ECCV 2024 Oral**, arXiv:2403.14627.
  [Project](https://donydchen.github.io/mvsplat/) ·
  [Code](https://github.com/donydchen/mvsplat)
- **Splatt3R: Zero-shot Gaussian Splatting from Uncalibrated Image Pairs**,
  [arXiv:2408.13912](https://arxiv.org/abs/2408.13912) ·
  [Project](https://splatt3r.active.vision/) ·
  [PDF](https://splatt3r.active.vision/static/pdfs/splatt3r.pdf)
- **MV-DUSt3R+: Single-Stage Scene Reconstruction from Sparse Views In 2
  Seconds**, **CVPR 2025 Oral**. [Project](https://mv-dust3rp.github.io/)
- **AnySplat: Feed-forward 3D Gaussian Splatting from Unconstrained Views**,
  **SIGGRAPH Asia 2025 / ACM TOG**.
  [DOI 10.1145/3763326](https://dl.acm.org/doi/10.1145/3763326) ·
  [Project](https://city-super.github.io/anysplat/)

### Depth-based / Generative

- **MS-GS: Multi-Appearance Sparse-View 3D Gaussian Splatting in the Wild**,
  arXiv:2509.15548. [HTML](https://arxiv.org/html/2509.15548)
- **Enhanced 3DGS for Real-Scene Reconstruction via Depth Priors, Adaptive
  Densification, and Denoising**, MDPI Sensors 2025.
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12656154/)
- **OracleGS: Grounding Generative Priors for Sparse-View Gaussian Splatting**,
  arXiv:2509.23258. [HTML](https://arxiv.org/html/2509.23258)
- **SparseGS: Sparse View Synthesis using 3D Gaussian Splatting**,
  arXiv:2312.00206. [HTML](https://arxiv.org/html/2312.00206v3)
- **LM-Gaussian: Boost Sparse-view 3DGS with Large Model Priors**,
  arXiv:2409.03456.

### Densification 강화

- **Taming 3DGS: High-Quality Radiance Fields with Limited Resources**,
  SIGGRAPH Asia 2024.
  [ACM DOI](https://dl.acm.org/doi/full/10.1145/3680528.3687694)
- **EDGS: Eliminating Densification for Efficient Convergence of 3DGS**,
  **CVPR 2026** (CompVis).
  [Code](https://github.com/CompVis/EDGS)
- **Point Cloud Densification for 3D Gaussian Splatting from Sparse Input
  Views**, ACM MM 2024.
  [DOI 10.1145/3664647.3681454](https://dl.acm.org/doi/10.1145/3664647.3681454)

### Hybrid Initialization

- **Initialize to Generalize: A Stronger Initialization Pipeline for Sparse-View
  3DGS**, arXiv:2510.17479.
  [HTML](https://arxiv.org/html/2510.17479v1)
- **Dense 3D Gaussian Splatting Initialization for Sparse Image Data**,
  Eurographics digital library.
  [Link](https://diglib.eg.org/items/777dca56-b620-412c-86a9-fd5163a90c92)

### 단순 기하 augmentation

- Jin et al. **LE3D: Lighting Every Darkness with 3DGS**, NeurIPS 2024.
  [arXiv:2406.06216](https://arxiv.org/abs/2406.06216) — Cone Scatter Initialization
  (see also [[Gaussian-Splatting-Robust-Input]] B.1).
- Lee et al. **Deblurring 3D Gaussian Splatting**, ECCV 2024.
  [arXiv:2401.00834](https://arxiv.org/abs/2401.00834) — K-NN 보조점 + depth-aware
  pruning (see also [[Gaussian-Splatting-Deblurring]] §1).

### Densification 강화 / 대체 (related)

- **GradiSeg: Gradient-Guided Gaussian Segmentation with Enhanced 3D Boundary
  Precision** (arXiv:2412.00392) — LA-KNN의 1차 출처. 본 페이지 §3 참고.

### 3DGS as Data Generator

- **Gaussian Splatting is an Effective Data Generator for 3D Object Detection**,
  arXiv:2504.16740.
  [HTML](https://arxiv.org/html/2504.16740v1)

---

## Related Wiki Pages

- [[3D Gaussian Splatting]] — 기본 표현 + densification 정의
- [[Gaussian-Splatting-Robust-Input]] — sparse-view / 화질 저하 일반
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — SR + intrinsic ↔ point density
- [[Gaussian-Splatting-Deblurring]] — K-NN 보조점 사례
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — incremental mapping 시점에서 point
  augmentation은 별개 문제

---

## Verification

Codex 검증 완료 (2026-05-18, codex-cli 0.130.0, gpt-5.5) →
[[Gaussian-Splatting-Point-Augmentation-verification]]
(`90_Verification/Gaussian-Splatting-Point-Augmentation-verification.md`)

**적용된 수정 (v2)**:
- **EAP-GS 메커니즘 전면 정정**: ZoeDepth + 학습 attention → DetectorFreeSfM
  two-view track + **density/complexity-aware DBSCAN-유사 region selection**.
  Codex가 1차 출처를 다시 검증해 잡아낸 핵심 오류.
- **Dust-GS "Gaussian Process prior" → "Gradient Profile Prior (GPP)"** 약자 정정.
- **AnySplat 분류 정정**: DUSt3R 계열 → **VGGT-based** 별도 그룹. SIGGRAPH Asia
  2025 / TOG venue 추가.
- **Taxonomy 재구성**: 1) SfM track 기반 init / 2) mono-depth 기반 / 3) 단순 기하 /
  4) feed-forward Gaussian-center prediction (MVS, DUSt3R, VGGT 등) / 5) training-time
  densification / 6) densification replacement (EDGS + 2603.20714 thesis) /
  7) sparse-view generative reg.
- **EDGS** 를 training-time densification 섹션에서 분리해 §4 *Densification
  Replacement via Dense Init* 에 배치 (2603.20714 thesis와 연결).
- **OracleGS / SparseGS / LM-Gaussian** 을 §5 "Sparse-view / Generative
  Regularization (경계 사례)" 로 분리. 본 페이지에서 깊이 다루지 않고
  [[Gaussian-Splatting-Robust-Input]] 참조.
- **Initialize-to-Generalize** 메커니즘 정정: "physics-based regularization" →
  "geometric / visibility prior"; "frequency-aware SfM + relaxed correspondence +
  1-pass 3DGS centroid" 명시.
- **InstantSplat** 현 제목 "Sparse-view Gaussian Splatting in Seconds" 반영 (v1은
  "Unbounded ... in 40 Seconds").
- **Splatt3R arXiv ID** `2408.13912` 추가.
- **LA-KNN** 의 1차 출처를 GradiSeg(arXiv:2412.00392)로 명시. 일반 NVS densification으로
  광역 일반화 근거 부족함을 caveat로 첨부.
- **Key Insights** 에 Claude 합성 라벨, 과장 표현 완화 ("새 표준" → "활발한 추세",
  "충분히 효과적" → "특정 시나리오에서 효과적", "더 결정적이다" → "더 결정적일 가능성").
- **3DGS as Data Generator** 섹션을 짧은 pointer로 축소 (verified deep 분석 없음).
- LE3D / Deblurring 3DGS 1차 출처 본 페이지에도 직접 인용.

**남은 한계**:
- 일부 method-level `[[...]]` 위키링크(`[[EAP-GS]]`, `[[MVSplat]]`, `[[EDGS]]` 등)는
  미해결 stub.
- Dense 3DGS Initialization의 Eurographics 정확한 트랙/연도는 본 페이지에서 미상세화.
- "3DGS as data generator" 섹션의 정량 결과는 본 페이지에서 검증 X.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.pdf) — arXiv:2312.00206 · [요약](../../01_Sources/Notes/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.md)
- [2024_Deblurring_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_Deblurring_3D_Gaussian_Splatting.pdf) — arXiv:2401.00834 · [요약](../../01_Sources/Notes/2024_Deblurring_3D_Gaussian_Splatting.md)
- [2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.pdf](../../01_Sources/PDFs/2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.pdf) — arXiv:2409.08613 · [요약](../../01_Sources/Notes/2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.md)
- [2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.pdf](../../01_Sources/PDFs/2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.pdf) — arXiv:2403.20309 · [요약](../../01_Sources/Notes/2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.md)
- [2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.pdf](../../01_Sources/PDFs/2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.pdf) — arXiv:2406.06216 · [요약](../../01_Sources/Notes/2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.md)
- [2024_Splatt3R_Zero-shot_Gaussian_Splatting_from_Uncalibrated_Image_Pairs.pdf](../../01_Sources/PDFs/2024_Splatt3R_Zero-shot_Gaussian_Splatting_from_Uncalibrated_Image_Pairs.pdf) — arXiv:2408.13912 · [요약](../../01_Sources/Notes/2024_Splatt3R_Zero-shot_Gaussian_Splatting_from_Uncalibrated_Image_Pairs.md)
- [2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.pdf](../../01_Sources/PDFs/2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.pdf) — CVF · [요약](../../01_Sources/Notes/2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.md)
- [2025_Gaussian_Splatting_is_an_Effective_Data_Generator_for_3D_Object_Detection.pdf](../../01_Sources/PDFs/2025_Gaussian_Splatting_is_an_Effective_Data_Generator_for_3D_Object_Detection.pdf) — arXiv:2504.16740 · [요약](../../01_Sources/Notes/2025_Gaussian_Splatting_is_an_Effective_Data_Generator_for_3D_Object_Detection.md)
- [2025_Initialize_to_Generalize_A_Stronger_Initialization_Pipeline_for_Sparse-View_3DGS.pdf](../../01_Sources/PDFs/2025_Initialize_to_Generalize_A_Stronger_Initialization_Pipeline_for_Sparse-View_3DGS.pdf) — arXiv:2510.17479 · [요약](../../01_Sources/Notes/2025_Initialize_to_Generalize_A_Stronger_Initialization_Pipeline_for_Sparse-View_3DGS.md)
- [2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.pdf](../../01_Sources/PDFs/2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.pdf) — arXiv:2509.15548 · [요약](../../01_Sources/Notes/2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.md)
- [2025_OracleGS_Grounding_Generative_Priors_for_Sparse-View_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_OracleGS_Grounding_Generative_Priors_for_Sparse-View_Gaussian_Splatting.pdf) — arXiv:2509.23258 · [요약](../../01_Sources/Notes/2025_OracleGS_Grounding_Generative_Priors_for_Sparse-View_Gaussian_Splatting.md)
- [2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.pdf) — arXiv:2603.20714 · [요약](../../01_Sources/Notes/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md)
