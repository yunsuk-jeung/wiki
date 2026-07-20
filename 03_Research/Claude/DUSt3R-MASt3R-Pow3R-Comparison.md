---
type: research
status: reviewed
confidence: high
created: 2026-06-05
tags: [DUSt3R, MASt3R, Pow3R, pointmap, foundation-model, 3D-reconstruction, SfM, MVS, matching, comparison, naver]
---

# DUSt3R vs MASt3R vs Pow3R — 비교 분석

> **한 줄 정리**: 세 모델은 모두 **Naver Labs Europe 주도**의 **pointmap 회귀** 계보다(DUSt3R는 Aalto, Pow3R는 UCL 공저). **DUSt3R**가 "calibration-free 3D reconstruction"이라는 패러다임을 열었고, **MASt3R**는 그 위에 *매칭·metric*을 얹어 정밀도를 끌어올렸으며, **Pow3R**는 *test-time prior(K/pose/depth) 주입*이라는 축을 더했다.
>
> ⚠️ **(wiki 종합 / 논문 주장 아님)** 본 페이지는 세 확장을 **직교(orthogonal)** 축으로 본다 — 매칭(MASt3R) ⟂ 조건부 prior(Pow3R) ⟂ N-view(VGGT). 이 "직교 확장" 프레이밍과 §6 결정 가이드는 어느 논문의 결론이 아니라 본 위키의 해석이다.

관련 source notes:
- [[2024_DUSt3R_Geometric_3D_Vision_Made_Easy|DUSt3R (2024, CVPR)]] · PDF: `01_Sources/PDFs/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.pdf` · arXiv:2312.14132
- [[2024_MASt3R_Grounding_Image_Matching_in_3D|MASt3R (2024, ECCV)]] · PDF: `01_Sources/PDFs/2024_MASt3R_Grounding_Image_Matching_in_3D.pdf` · arXiv:2406.09756
- [[2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors|Pow3R (2025, CVPR)]] · PDF: `01_Sources/PDFs/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.pdf` · arXiv:2503.17316

---

## 1. 공통 DNA (셋 다 공유)

세 모델은 **같은 뼈대** 위에 서 있다:

- **Pointmap 표현** — RGB 이미지의 각 픽셀 (i,j) ↔ 3D 점 X_{i,j} ∈ ℝ³ 의 dense 1:1 mapping. **두 이미지의 pointmap을 모두 첫 이미지 좌표계로** 표현 → camera pose가 출력 안에 암묵적으로 인코딩됨. projective 카메라 모델을 hard constraint에서 빼버린 게 핵심.
- **CroCo 기반 아키텍처** — Siamese **ViT-Large 인코더(weight 공유)** → 매 블록 **cross-attention으로 정보 교환하는 두 transformer 디코더** → regression head. **CroCo(cross-view completion) 사전학습** 으로 초기화.
- **Confidence-aware 회귀 손실** — 하늘·translucent 등 ill-defined 영역에 낮은 confidence를 명시적 supervision 없이 학습.
- **같은 학습 데이터 계열** — DUSt3R·Pow3R는 8개 데이터셋 8.5M pairs로 동일, MASt3R는 14개로 확장(650k/epoch × 35).
- **2-view(binocular) 본체** — 셋 다 이미지 쌍을 처리하는 게 본체. ⚠️ **단 global alignment를 공통 DNA로 묶으면 안 됨**: DUSt3R·Pow3R 논문은 multi-view를 위해 global alignment(3D projection error 최소화) 후처리를 쓰지만, **MASt3R 본체 논문은 binocular case로 한정하며 DUSt3R global alignment를 쓰지 않는다**(DTU MVS 결과도 full-res 매칭+triangulation에서 나옴). multi-view SfM(retrieval+sparse global alignment+BA)은 후속 [[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM]]의 영역. *N-view를 한 번에 처리하는 것은 [[2025_VGGT_Visual_Geometry_Grounded_Transformer|VGGT]]의 영역.*
- **비상용 라이선스** — DUSt3R·MASt3R는 **CC BY-NC-SA 4.0**, Pow3R는 **NAVER 자체 non-commercial 라이선스**(CC가 아님). 배포 관점에선 셋 다 비상용 제약.

→ 즉 셋의 차이는 "무엇을 더 얹었는가"에 있다.

---

## 2. 한눈에 보는 마스터 비교 테이블

| 축 | **DUSt3R** (2024 CVPR) | **MASt3R** (2024 ECCV) | **Pow3R** (2025 CVPR) |
|---|---|---|---|
| 풀네임 | Dense Unconstrained Stereo 3D Reconstruction | Matching And Stereo 3D Reconstruction | (Power-3R) Camera & Scene Priors |
| arXiv | 2312.14132 | 2406.09756 | 2503.17316 |
| 1줄 정체성 | calibration-free 3D 회귀의 **원조** | DUSt3R + **정밀 매칭·metric** | DUSt3R + **test-time prior 주입** |
| 빌드 베이스 | CroCo | **DUSt3R** | **DUSt3R** (MASt3R 아님) |
| 입력 | RGB 쌍 | RGB 쌍 | RGB 쌍 + **임의 prior 부분집합** (K₁,K₂,P₁₂,D¹,D²) |
| 핵심 추가 | pointmap + global alignment | **local feature head** (d=24, InfoNCE) + **metric scale** | **modality conditioning** (MLP 주입) + **X^{2,2} head** |
| 주요 출력 | X^{1,1}, X^{2,1}, conf | + dense local descriptor | + X^{2,2} (이미지2 자기 좌표계) |
| 매칭 | pointmap NN (저정밀) | **fast reciprocal NN** (O(kWH), ~64×) + coarse-to-fine | DUSt3R 수준 (matching head 없음) |
| metric scale | ✗ (scale-invariant) | **✓** (GT metric 시) | ✗ (출력은 unscaled; depth/pose prior도 정규화해 입력) |
| relative pose | PnP-RANSAC / Procrustes | essential matrix / PnP | **Procrustes 1-forward** (~10× 빠름) |
| 고해상도 | 512px 고정 (downscale) | **coarse-to-fine** window | **native-res** sliding-window (crop K guidance) |
| test-time prior | **못 씀** | 못 씀 | **핵심 기능** |
| 대표 강점 | 패러다임·범용성·속도 | 매칭·localization 정밀도 | prior 활용·depth completion·고해상도·pose 속도 |
| 대표 약점 | 매칭/MVS 정밀도 낮음 | prior 못 씀, 2-view | prior 없으면 ≈DUSt3R, matching head 없음 |
| 코드/가중치 | github.com/naver/dust3r (코드+가중치) | github.com/naver/mast3r (코드+가중치) | github.com/naver/pow3r (**inference 코드 + CVPR checkpoint 공개; 학습 코드는 미공개**) |
| 라이선스 | CC BY-NC-SA 4.0 | CC BY-NC-SA 4.0 | **NAVER 자체 non-commercial** (CC 아님) |

---

## 3. 핵심 feature 심층 (모델별)

### 3.1 DUSt3R — 패러다임을 연 모델
- **무엇이 새로웠나**: 고전 SfM/MVS는 매칭→essential→triangulation→BA의 "minimal problem 사슬"이라 단계마다 오류 누적·brittle. DUSt3R는 이 전체를 **하나의 회귀**로 치환. 카메라 모델을 **데이터로 학습된 soft prior**로 다뤄 texture-less·non-Lambertian·low-overlap에 robust.
- **Global alignment**: 쌍별 pointmap을 공통 3D 좌표계로 병합 — 고전 BA의 **2D reprojection이 아니라 3D projection error**를 최소화해 수 초 수렴.
- **파생 task**: depth(=pointmap z), focal(Weiszfeld), relative/absolute pose, dense reconstruction을 pointmap 하나에서 전부.
- **속도**: 쌍당 ≈40ms(H100).
- **남긴 한계** → 후속의 출발점: ① 매칭 정밀도 낮음(→MASt3R), ② prior 못 씀(→Pow3R), ③ 512px 고정, ④ scale-invariant.

### 3.2 MASt3R — 매칭과 metric으로 정밀도
- **Matching head + InfoNCE**: 각 픽셀에 d=24 local descriptor를 회귀하고 **분류(InfoNCE)**로 학습 → 회귀와 달리 "정확히 그 픽셀"을 강제 → 고정밀 대응.
- **Fast reciprocal matching**: naïve O(W²H²) reciprocal NN을 반복 sub-sampling으로 **O(kWH), ~64× 빠름**. cycle-수렴 subset만 채택해 **outlier가 걸러져 정확도까지 향상**. (k=3000, FAISS)
- **Coarse-to-fine**: 512px 제한을 window crop으로 우회해 고해상도 매칭.
- **Metric prediction**: GT가 metric이면 scale normalization off → metric scale 직접 출력(localization 필수).
- **대표 성과**: Map-free localization VCRE AUC를 2등 대비 **+30%p(절대)**, median trans err 2m→**36cm**. DTU MVS overall Chamfer **0.374 vs DUSt3R 1.741 — 약 4.7× 낮음**.

### 3.3 Pow3R — test-time prior라는 직교 축
- **Versatile conditioning**: K₁,K₂,P₁₂,D¹,D²의 **임의 부분집합(없을 수도)** 을 주입. intrinsic→camera ray patchify, depth→sparsity mask와 patchify(→encoder), pose→CLS token에 더하기(→decoder). 매 iter 랜덤 부분집합 학습 → **단일 모델이 모든 조합** 처리. (inject-1 최적, +4% params)
- **X^{2,2} head**: 이미지2를 자기 좌표계로도 예측 → Procrustes로 **single-forward relative pose**, DUSt3R PnP 대비 ~10× 빠름(30 fps).
- **새 능력**: ① crop intrinsic guidance로 **native/고해상도** sliding-window, ② **sparse→dense depth completion**(NYUv2 SOTA, KITTI MAE<30cm zero-shot).
- **Controllability(중요)**: 틀린 prior를 주면 맹신하지 않고 RGB 증거와 견줘 무시·confidence 하향 → **noisy prior에 robust**. prior를 hard constraint가 아니라 *guidance*로 둔 결과.
- **특징**: prior가 없으면 성능이 **DUSt3R와 사실상 동급**(native 성능을 잃지 않음). 이득은 prior가 있을 때 발생.

---

## 4. 벤치마크 교차 비교 (동일 셋업 한정)

출처 표: DUSt3R Tables 2(pose)/4(MVS); MASt3R Tables 2(Map-free)/3(pose·MVS)/4(localization); Pow3R Tables 1(guidance)/2(고해상도)/3(MVD)/4(MVS)/5(pose). 절대수치는 각 논문 표 안에서만 비교 유효.

### 4.1 Multi-view relative pose — CO3Dv2 / RealEstate10K (10 frames; DUSt3R T.2 / MASt3R T.3 / Pow3R T.5)
| 모델 | CO3Dv2 RRA@15 | RTA@15 | mAA(30) | RE10K mAA(30) | 추론 |
|---|---|---|---|---|---|
| DUSt3R (w/PnP) | 94.3 | 88.4 | 77.2 | 61.2~61.7 | PnP (느림) |
| **MASt3R** | 94.6 | **91.9** | **81.8** | **76.4** | matching |
| Pow3R (Pro, prior 없음) | 94.6 | 90.3 | 78.1 | 66.3 | **~30 fps** |
| **Pow3R w/K (Pro)** | **95.0** | 92.1 | 82.2 | 72.5 | ~30 fps |

→ **정확도 절대값**은 MASt3R(매칭)·Pow3R w/K가 최상위권. **속도**는 Pow3R Procrustes가 압도(PnP 대비 ~10×). RE10K(미학습 도메인)에서는 MASt3R 매칭이 가장 강함.

### 4.2 MVS 3D reconstruction — DTU (zero-shot, Chamfer mm; DUSt3R T.4 / MASt3R T.3e / Pow3R T.4)
| 모델 | Acc↓ | Comp↓ | Overall↓ |
|---|---|---|---|
| DUSt3R | 2.677 (논문) / 2.116 (재현) | 0.805 / 1.370 | 1.741 / 1.743 |
| **MASt3R** | **0.403** | **0.344** | **0.374** |
| Pow3R (prior 없음) | ≈DUSt3R | ≈DUSt3R | ≈1.743 |
| **Pow3R w/K+RT** | 1.384 | 0.846 | 1.115 |

→ **MASt3R가 압도적**(overall 0.374, DUSt3R 1.741의 ~1/4.7 — 정밀 매칭→full-res triangulation 우위). Pow3R는 prior(K+RT)를 받아 DUSt3R 대비 36% 개선하지만 MASt3R 수준엔 못 미침 — *매칭 head가 없기 때문*. (DTU 절대수치는 논문/재현 코드베이스에 따라 다름 — 같은 표·코드베이스 내 상대 비교만 유효)

### 4.3 Multi-view depth — RobustMVD 평균 (rel↓ / τ↑; Pow3R T.3)
| 모델 | rel | τ(1.03) |
|---|---|---|
| DUSt3R | 3.7 | 68.2 |
| **Pow3R w/K+RT** | **3.2** | **73.3** |

→ **이 multi-view depth / depth-completion 셋업에 한해** Pow3R가 prior로 SOTA(전 task 무조건 SOTA라는 뜻 아님). 고해상도 sliding-window(crop K)로 KITTI/T&T에서 추가 향상(naïve 고해상도는 실패).

> ⚠️ **주의**: 세 논문이 *모든* 벤치마크를 공통 표로 보고하진 않는다. Map-free localization은 MASt3R, depth completion·고해상도는 Pow3R만 보고. 위 표는 **세 모델이 동일 셋업으로 비교 가능한 항목만** 추렸다. 절대수치 비교는 같은 표/코드베이스 안에서만 신뢰할 것.

---

## 5. 진화 서사 — 왜 이 순서였나

```
CroCo (cross-view completion 사전학습)
   │
   ▼
DUSt3R  ── pointmap 회귀로 calibration-free 3D reconstruction 패러다임
   │        한계: ①매칭 정밀도 ②prior 못씀 ③512px ④non-metric
   │
   ├──▶ MASt3R    : ① 해결 — matching head + metric + fast NN + coarse-to-fine
   │      └──▶ MASt3R-SfM : retrieval + sparse global alignment + BA = 본격 SfM
   │      └──▶ Splatt3R    : + Gaussian head = feed-forward 3DGS
   │
   ├──▶ Pow3R     : ② 해결 — test-time prior conditioning + X^{2,2} + native-res
   │
   └──▶ VGGT      : 2-view+alignment 자체를 제거 → N-view end-to-end (직교 축)
```

세 확장은 **직교**한다: 매칭(MASt3R) ⟂ 조건부 prior(Pow3R) ⟂ N-view(VGGT). 원리상 결합 가능(MASt3R-style matching + Pow3R-style conditioning)하나 단일 논문으로는 미발표.

---

## 6. 언제 무엇을 쓸까 (결정 가이드)

| 상황 | 추천 | 이유 |
|---|---|---|
| 빠른 범용 3D 추정, 입력은 RGB only, 정밀도 보통 | **DUSt3R** | 가장 단순·범용, ~40ms/쌍 |
| **정밀 매칭 / visual localization / extreme viewpoint** | **MASt3R** | matching head·metric, Map-free·InLoc SOTA |
| **MVS reconstruction 품질**(점군/메시) | **MASt3R** | DTU Chamfer ≈DUSt3R의 1/2 |
| **보정된 intrinsic / RGB-D·LiDAR depth / SfM 점군**이 있음 | **Pow3R** | 그 prior를 그대로 먹여 정확도·dense depth 획득 |
| **고해상도/native-res** pointmap 필요 | **Pow3R** | crop K guidance sliding-window (DUSt3R/MASt3R는 512 제한) |
| **sparse→dense depth completion** | **Pow3R** | 전용 능력 (NYUv2 SOTA) |
| **빠른 relative pose**(many pairs) | **Pow3R** | Procrustes single-forward ~30 fps |
| **대규모 unordered collection SfM** | **[[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion\|MASt3R-SfM]]** | retrieval로 O(N), BA refine |
| **N-view를 한 번에**(alignment 싫음) | **[[2025_VGGT_Visual_Geometry_Grounded_Transformer\|VGGT]]** | end-to-end, alignment 제거 |
| 상용 배포 | (셋 다 ✗) → 대안 검토 | **비상용**(DUSt3R·MASt3R: CC BY-NC-SA 4.0 / Pow3R: NAVER non-commercial) |

*(아래는 wiki 종합 — 논문이 평가한 권고가 아닌 응용 추론)* 로봇(LiDAR/RGB-D/보정 rig 흔함) 맥락에선 **Pow3R**가 prior 활용으로 실용적이고, 맵·재방문 localization 정밀도가 핵심이면 **MASt3R/MASt3R-SfM**이 우선.

---

## 7. 공통 한계 / 주의

- **비상용 라이선스** — DUSt3R·MASt3R는 CC BY-NC-SA 4.0, Pow3R는 NAVER 자체 non-commercial. 셋 다 상용 deploy 불가(학술·내부 R&D 한정).
- **2-view(binocular) 본체** — N-view 일관성은 후처리 global alignment(DUSt3R/Pow3R) 또는 별도 SfM 파이프라인(MASt3R-SfM)에 의존(누적·정렬 비용). VGGT가 이를 제거하는 방향.
- **고전 photogrammetry 대비**: 학습기반은 sparse/low-overlap에서 우위지만, **표준 high-overlap 항공/정밀 측량에서는 COLMAP이 여전히 우월** (→ [[2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks|UseGeo 평가]]). foundation model이 모든 조건에서 우월한 게 아님.
- **벤치마크 cherry-pick 위험**: 각 논문이 자기 강점 벤치마크를 강조 — 교차 비교는 같은 표 안에서만.

---

## 8. Wiki 컨텍스트 위치
- [[2024_DUSt3R_Geometric_3D_Vision_Made_Easy|DUSt3R note]] / [[2024_MASt3R_Grounding_Image_Matching_in_3D|MASt3R note]] / [[2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors|Pow3R note]] — per-paper 심층
- [[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM]] — MASt3R의 multi-view SfM 확장
- [[MP-SfM-vs-VGGT]] — classical+prior(MP-SfM) vs foundation feed-forward(VGGT) 비교
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — downstream 3DGS init 파이프라인 맥락
- [[Depth-Augmented-SfM]] §2.2 — foundation-model SfM 계보
- [[2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks|UseGeo 평가]] — COLMAP 대비 한계 실증
- [[3D Gaussian Splatting]] — downstream renderer/init
