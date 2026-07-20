---
type: paper-note
pdf: ../PDFs/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.pdf
arxiv: 2312.14132
venue: CVPR 2024 (arXiv Dec 2023)
year: 2024
tags: [3D-reconstruction, pointmap, foundation-model, MVS, SfM, DUSt3R, naver, CroCo]
authors: [Shuzhe Wang, Vincent Leroy, Yohann Cabon, Boris Chidlovskii, Jerome Revaud]
affiliation: [Aalto University, Naver Labs Europe]
project: https://github.com/naver/dust3r
license: CC BY-NC-SA 4.0 (non-commercial)
---

# DUSt3R: Geometric 3D Vision Made Easy

## 한 줄 요약
**카메라 intrinsic도 pose도 모르는** 이미지 쌍에서, projective 카메라 모델 제약을 버리고 두 이미지의 **pointmap (per-pixel 3D 좌표, 둘 다 첫 이미지 좌표계)** 을 직접 회귀하는 transformer. Pointmap 하나로 calibration·depth·matching·relative pose·dense reconstruction을 모두 파생 → "minimal problem들의 사슬"인 고전 SfM/MVS를 하나의 feed-forward로 대체. 이후 모든 [[2024_MASt3R_Grounding_Image_Matching_in_3D|MASt3R]]/[[2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors|Pow3R]]/Splatt3R/MonST3R/VGGT 계열의 출발점.

## 원리 (Principle)

### 핵심 표현: Pointmap
- **Pointmap** X ∈ ℝ^{W×H×3}: RGB 이미지의 각 픽셀 (i,j) ↔ 3D 점 X_{i,j} 의 1:1 dense mapping. 픽셀 ray가 단일 3D 점에 닿는다고 가정 (translucent 무시).
- 네트워크 F(I¹, I²) → pointmap X^{1,1}, X^{2,1} + confidence C¹, C². **두 pointmap 모두 첫 이미지 I¹의 좌표계로 표현** → camera pose 정보가 pointmap 안에 암묵적으로 들어감. 이것이 monocular/binocular를 하나로 통합하는 핵심.

### 아키텍처 (CroCo 기반)
- **Siamese ViT-Large 인코더** (weight 공유) → F¹, F² 토큰.
- **두 개의 transformer decoder** 가 매 블록마다 **cross-attention 으로 정보 교환** (한 뷰의 토큰이 다른 뷰의 토큰을 attend). 이 정보 공유가 pointmap을 같은 좌표계로 정렬하는 데 결정적.
- **Regression head (DPT)** 두 개 → pointmap + confidence.
- 가중치는 **CroCo (Cross-View Completion, MAE류 self-supervised pretraining)** 로 초기화 — pretraining이 정확도에 결정적 (ablation).

### 학습 목표
- **3D regression loss** (eq.2): scale-normalized Euclidean 거리 ‖(1/z)X − (1/z̄)X̄‖. z, z̄ = valid 점들의 origin까지 평균 거리 (scale ambiguity 처리).
- **Confidence-aware loss** (eq.4): L_conf = Σ Cᵢ·ℓ_regr − α·log Cᵢ. 하늘/translucent 같은 ill-defined 영역에 낮은 confidence 학습 (명시적 supervision 없이).
- 학습 데이터: **8.5M pairs, 8개 데이터셋** (Habitat, MegaDepth, ARKitScenes, Static Scenes 3D, Blended MVS, ScanNet++, CO3D-v2, Waymo). 224px → 512px 순차 학습, aspect ratio 랜덤.

### Pointmap에서 파생하는 task (Sec 3.3)
- **Point matching**: 3D pointmap 공간에서 reciprocal NN → 대응점. (정밀도는 낮음 → MASt3R가 개선)
- **Intrinsic 복구**: principal point 중심·square pixel 가정 하에 **Weiszfeld** 로 focal f* 추정.
- **Relative pose**: (a) 2D matching → essential matrix, (b) pointmap 간 **Procrustes alignment** (closed-form), (c) RANSAC + PnP (가장 robust).
- **Absolute pose (visual localization)**: query↔DB pointmap으로 2D-3D 대응 → PnP-RANSAC.

### Global Alignment (multi-view)
- 쌍별 pointmap을 공통 3D 좌표계로 병합하는 **post-processing 최적화**.
- Connectivity graph G(V,E) (image retrieval 또는 모든 쌍). 각 edge e=(n,m)에 pairwise pose Pₑ ∈ ℝ^{3×4}, scale σₑ 부여.
- 최적화 (eq.5): χ* = argmin Σₑ Σᵢ Cᵢ·‖χᵢ − σₑPₑX^{v,e}ᵢ‖. **2D reprojection error가 아니라 3D projection error** 를 최소화 → 빠르고 수렴 우수 (수백 step, 수 초).
- ⚠️ 고전 BA와 다름: 명시적 reprojection 없이 3D 공간에서 직접 정렬.

## 결과 (Results)

### Multi-view pose (CO3Dv2 / RealEstate10K, Table 2, 10 frames)
| 방법 | CO3Dv2 RRA@15 | RTA@15 | mAA(30) | RE10K mAA(30) |
|---|---|---|---|---|
| PoseDiffusion | 80.5 | 79.8 | 66.5 | 48.0 |
| **DUSt3R 512 (w/ GA)** | **96.2** | 86.8 | 76.7 | 67.7 |
| DUSt3R 512 (w/ PnP) | 94.3 | 88.4 | 77.2 | 61.2 |

### Multi-view depth (Table 3, GT pose/depth-range/intrinsic 없이, alignment만)
- 평균 rel **4.73**, τ(1.03) **64.52**, time **0.13s/쌍** — COLMAP (≈3min) 대비 압도적 속도.

### MVS 3D reconstruction (DTU, zero-shot, Table 4)
- Acc 2.677 / Comp **0.805** / Overall 1.741 mm. 본문: 평균 정확도 2.7mm, completeness 0.8mm, 평균 거리 1.7mm.
- Domain-trained MVS보다 수치는 낮지만 **calibration/pose 없이 plug-and-play** 라는 점이 강점.

### Monocular depth (Table 2 left)
- Zero-shot인데도 self-supervised baseline 능가, supervised와 on-par.

### 추론 속도
- 쌍당 **≈40ms (H100)**.

## 한계 / Notes
- **정밀도 한계**: pointmap regression은 본질적으로 noise가 있어 matching/MVS 정밀도가 sub-pixel triangulation 기반 고전 방법에 못 미침 → MASt3R가 matching head로 보완.
- **2-view only (본체)**. Multi-view는 별도 global alignment 필요.
- **Scale ambiguity**: 기본 모델은 scale-invariant (metric 아님). Metric weight는 후속.
- **Prior 주입 불가**: intrinsic/pose/depth를 test time에 알아도 못 쓴다 → Pow3R가 해결.
- **고정 해상도 (512px)**: 큰 이미지는 downscale 필요 (centered principal point 가정) → Pow3R native-res가 해결.
- **License CC BY-NC-SA 4.0** — 상용 불가.

## 심층 분석 (Deep Analysis)

### 패러다임 전환의 핵심
- 고전 SfM = 매칭→essential→triangulation→BA 의 "minimal problem 사슬", 각 단계 오류 누적·brittle. DUSt3R는 이 사슬 전체를 **하나의 회귀 문제** 로 치환. 카메라 모델을 hard constraint가 아니라 **데이터로 학습된 soft prior** 로 다룸 → texture-less·non-Lambertian·low-overlap에 robust.
- Pointmap이 (a) scene geometry, (b) 픽셀-점 대응, (c) 두 뷰 관계를 **동시에** 인코딩 → "정보를 한 번에 회귀"가 가능한 이유.

### 왜 global alignment이 reprojection을 안 쓰나
- Pointmap이 이미 3D라서, 고전 BA의 2D reprojection 대신 3D 공간에서 rigid+scale 정렬만 하면 됨 → convex에 가깝고 수 초 수렴. 단 metric 정확도는 BA보다 약함.

### 후속 계보에서의 위치
- **[[2024_MASt3R_Grounding_Image_Matching_in_3D|MASt3R]]**: + local feature head + metric → 매칭/localization 정밀도 대폭 개선.
- **[[2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors|Pow3R]]**: + test-time prior 주입 (K/pose/depth) + X^{2,2} + native-res.
- **[[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM]]**: retrieval + sparse global alignment + BA로 본격 SfM 파이프라인화.
- **[[2025_VGGT_Visual_Geometry_Grounded_Transformer|VGGT]]**: global alignment 자체를 제거하고 N-view end-to-end로.
- **Splatt3R / InstantSplat**: pointmap을 3DGS init으로.

## 관련 연구와의 위치
| 비교 | 차이 |
|---|---|
| **COLMAP (고전 SfM/MVS)** | DUSt3R는 calibration·pose 불필요 + 수 초. COLMAP은 표준 조건에서 더 정밀. |
| **CroCo / CroCo v2** | DUSt3R의 pretraining backbone (cross-view completion). |
| **MASt3R** | matching head + metric scale 추가. |
| **Pow3R** | test-time prior conditioning + X^{2,2} 추가. |
| **VGGT** | N-view를 한 transformer로 (alignment 제거). |

## Wiki 컨텍스트 위치
- [[DUSt3R-MASt3R-Pow3R-Comparison]] — 본 3부작 직접 비교 (centerpiece)
- [[MP-SfM-vs-VGGT]] / [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — downstream SfM/3DGS 맥락
- [[Depth-Augmented-SfM]] §2.2 — foundation-model SfM 계보
- [[3D Gaussian Splatting]] — downstream init 응용
