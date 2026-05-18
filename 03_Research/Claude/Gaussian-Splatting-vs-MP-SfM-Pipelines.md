---
title: MP-SfM + 3DGS vs Alternative Pipelines
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-18
tags: [3DGS, SfM, MP-SfM, VGGT, MASt3R-SfM, DUSt3R, sparse-view, low-overlap, pose-estimation]
---

# MP-SfM + 3DGS vs Alternative Pipelines

> **Question**: MP-SfM (CVPR'25, ETH/CVG)을 SfM 단계로 두고 그 결과로 3DGS를
> 학습하는 파이프라인 대비, *더 효과적일 만한* 대안은?
>
> **Claude의 합성 추천 (literature consensus 아님)**: 시나리오에 따라 다르며, 가장
> 유력한 대안은 **(1) VGGT/VGGT-X + 3DGS** (속도·확장성), **(2) MP-SfM 포즈 +
> EDGS/InstantSplat-style splatting** (downstream 3DGS init/densification 보강),
> **(3) DN-Splatter / MS-GS / LM-Gaussian 류 — 3DGS 내부에 prior를 직접 통합**
> (SfM 단계 자체 우회). 본 페이지의 비교는 *직접 head-to-head 평가가 부족한
> 시점의 추정*이며, 각 항목의 가설성 정도를 본문에서 명시한다.

---

## 0. MP-SfM이 무엇이고 무엇이 아닌가

[**MP-SfM**](https://arxiv.org/abs/2504.20040) (Pataki, Sarlin, Schönberger,
Pollefeys — **CVPR 2025**)은:

- **SfM 모듈만**. 단안 depth + normal prior를 incremental SfM 안에 *tightly*
  통합. 출력은 카메라 poses + sparse 3D 점군 (COLMAP 호환).
- **3DGS와 직접 결합/평가하지 않음** — 논문이 Gaussian Splatting 단계의 quality를
  직접 측정하지 않으며 downstream 통합도 보고하지 않음.
- 강점: **low-overlap / low-parallax / symmetric** 실내 환경에서 자체 페이퍼의
  ETH3D minimal-3-view-overlap 세팅에서 COLMAP, GLOMAP, StudioSfM, MASt3R-SfM 능가
  (AUC@1°/5°/20°: **27.3/55.9/71.8** vs COLMAP 1.1/2.3/3.0, GLOMAP 8.4/15.8/22.5).
  다른 세팅의 일반화는 별개.
- 약점:
  - **단안 prior의 uncertainty가 부정확**할 때 취약 (대부분의 SOTA depth model은
    uncertainty 출력 안 함).
  - **Outdoor vegetation**에서 normal 추정이 무너짐 → 성능 저하.
  - Incremental BA 기반이라 **VGGT/MASt3R-SfM 대비 느림**.
  - 3DGS 학습 단계는 별도. 결국 *"MP-SfM의 좋은 pose가 3DGS densification까지
    잘 전달되는가"* 라는 [[arXiv:2603.20714 thesis]]에서 지적된 문제에 노출.

→ "MP-SfM + 3DGS" 파이프라인의 비교 대상은 **(a) SfM 단계 대체** + **(b) 3DGS
단계 강화** + **(c) SfM 단계 자체 건너뛰기** 세 갈래.

---

## 1. SfM 단계 대체 (드롭인 교체)

### 1.1 VGGT / VGGT-X (가장 유력한 일반 대안)

- **[[VGGT]]** (Wang et al., **CVPR 2025 Best Paper Award**, arXiv:2503.11651)
  — Visual Geometry Grounded Transformer. **단일 feed-forward**로
  카메라 intrinsic/extrinsic + pointmap + depth map + 3D point track을 한 번에
  예측. 1장 ~ 수백 장까지 **<1초** 처리. **COLMAP 호환 출력**으로 gsplat /
  NeRF 라이브러리에 그대로 투입.
- **[[VGGT-X]]** ([project](https://dekuliutesla.github.io/vggt-x.github.io/))
  — VGGT + global alignment + joint 3DGS pose-and-splat training.
  **1,000장+** 이미지 scale (memory-efficient), COLMAP-free dense NVS에서 SOTA.
- **MP-SfM 대비 우열**:
  - 속도·확장성 ★★★ 우위 (수백 초 → 1-2초, 저자 보고).
  - low-overlap 정확도: VGGT/MASt3R/DUSt3R 비교 평가(arXiv:2507.14798, 항공 영상
    벤치)에서 VGGT가 *DUSt3R/MASt3R 대비 더 안정*. **그러나 MP-SfM과 VGGT의
    직접 head-to-head는 본 조사에서 발견되지 않음**.
  - **추천 (Claude 합성)**: 일반 sparse-view + 속도 우선 → VGGT-X; 극단적
    low-overlap 실내 + MP-SfM이 직접 보고한 벤치 ↔ MP-SfM.

### 1.2 MASt3R-SfM

- **MASt3R-SfM** (arXiv:2409.19152) — image matching을 3D 문제로 재정의해
  quadratic → near-linear 계산복잡도. 1,000장+ 처리 가능. **COLMAP 드롭인 교체**
  지향.
- **MP-SfM이 자체 페이퍼에서 MASt3R-SfM을 능가했다고 보고**. 그러나 단순 속도/규모
  관점에선 MASt3R-SfM이 더 가벼움. 정확도-속도 trade-off.

### 1.3 GLOMAP

- **GLOMAP** — global SfM, COLMAP보다 빠르되 incremental BA 없음. MP-SfM 페이퍼에서
  ETH3D AUC@1°/5°/20° **8.4/15.8/22.5** vs MP-SfM **27.3/55.9/71.8**으로 패배.
  → MP-SfM의 약점 시나리오(outdoor vegetation 등)에선 도리어 GLOMAP이 더 안정할 수
  있음 (가설).

---

## 2. SfM 단계 자체를 건너뛰기 (feed-forward / pose-free)

3DGS에 들어가기 위해 굳이 SfM이 필요한가? — *아니다*. 다음은 SfM 없이도 3DGS를
얻는 파이프라인.

### 2.1 InstantSplat (현 버전 MASt3R-based + Gaussian BA)

- v1은 DUSt3R 기반이었으나 **현재 버전은 MASt3R 기반 + Gaussian Bundle Adjustment**
  (per `01_Sources/Notes/2024_InstantSplat_...md` 참고). pairwise pointmap →
  global alignment → 가우시안 초기화. Weiszfeld algorithm으로 focal length 복원.
- **MP-SfM 대비** (가설): MP-SfM 같은 incremental BA 정밀도는 없지만 end-to-end
  3DGS 완성까지 매우 빠름.

### 2.2 PF3plat (ICML 2025)

- **PF3plat** ([Project](https://cvlab-kaist.github.io/PF3plat/),
  arXiv:2410.22128) — **Pose-Free Feed-Forward 3DGS**. wide-baseline,
  dense view / accurate pose / substantial overlap 가정을 모두 완화.
- 단안 depth + visual correspondence model로 coarse alignment → learnable
  refinement → geometry confidence score로 Gaussian 매개변수 conditioning.
- RealEstate10K, ACID, DL3DV에서 pose-free NVS SOTA. **wide-baseline에서 강함**
  → MP-SfM의 강점 시나리오와 겹침. 직접 head-to-head 비교는 본 조사 범위 밖.

### 2.3 MV-DUSt3R+ (CVPR 2025 Oral)

- DUSt3R의 multi-view 확장. **2초 안에 sparse-view scene 재구성**.
- AnySplat (SIGGRAPH Asia'25, VGGT-based)와 함께 "feed-forward 3DGS" 트렌드 대표.

### 2.4 Splatt3R / MVSplat

- **Splatt3R** (arXiv:2408.13912) — MASt3R 위에 가우시안 attribute head. stereo
  pair → 3DGS *zero-shot*.
- **MVSplat** (ECCV'24 Oral) — plane-sweep cost volume + multi-view Tx → feed-forward.
- 두 시점 / 소수 시점에서 강하지만, MP-SfM이 다루는 **장면 전체 누적 SfM** 시나리오와는
  타겟이 다름.

---

## 3. SfM은 그대로 두고 3DGS 측면을 강화

SfM 단계의 약점을 *3DGS optimization 안*에서 보강하는 접근. MP-SfM 같은 모듈
유지하면서 가장 큰 ROI를 낼 수 있는 갈래.

### 3.1 EDGS (CVPR 2026)

- **EDGS** (arXiv:2603.20714 thesis 기반의 처방) — Eliminating Densification for
  Efficient Convergence. **Triangulated 2D correspondences across image pairs**로
  직접 dense init → split/clone 제거 → 학습 가속 + 구현 단순화.
- ["Role and Relationship" 분석 (arXiv:2603.20714)]은 *현 densification scheme이
  dense init의 이점을 충분히 살리지 못함*을 진단. EDGS는 그 처방.
- **MP-SfM + EDGS** 조합: MP-SfM의 정확한 sparse 포즈 + EDGS의 dense
  correspondence init. 본 조사 시점엔 직접 평가 보고 없음, 그러나 두 페이퍼의
  thesis가 정합적이라 *시도해볼 만한 조합*.

### 3.2 DN-Splatter (WACV 2025)

- 3DGS optimization에 **depth + normal prior**를 직접 정규화로 통합 — MP-SfM이
  *SfM 단계*에 동일 prior를 통합한 것과 **대칭**.
- 시사: prior가 SfM에서 한 번, 3DGS에서 다시 한 번 들어가는 *이중 정규화*가
  더 좋을 수 있음 (가설). 또는 MP-SfM의 prior가 잘 듣지 않는 영역(outdoor
  vegetation)을 DN-Splatter가 보완.

### 3.3 MS-GS / Enhanced 3DGS / LM-Gaussian

- **MS-GS** (arXiv:2509.15548) — mono depth align + back-project로 SfM 보강.
- **Enhanced 3DGS** (MDPI Sensors 2025) — Depth-Anything V2 + adaptive densification.
- **LM-Gaussian** (arXiv:2409.03456) — DUSt3R + Marigold + ControlNet + video
  diffusion 결합. *대형 모델 prior 다중 결합* 접근.

### 3.4 Initialize-to-Generalize

- Frequency-aware SfM + relaxed correspondence + 1-pass 3DGS centroid + geom/visibility
  prior. **여러 보강 단계를 stack**한 init pipeline.

---

## 4. 시나리오별 추천 (Claude 합성 — 직접 head-to-head 보고는 일부만 존재)

| 시나리오 | 추천 파이프라인 | 이유 |
|---|---|---|
| **극단적 low-overlap 실내** | **MP-SfM** + EDGS/InstantSplat-style splatting | MP-SfM이 이 영역의 SOTA pose. dense init splatting이 약점 보완 |
| **수백~수천 장 대규모** | **VGGT-X** | 메모리/속도 절대 우위, 1000+ 장 처리 |
| **속도가 가장 중요** | **VGGT + AnySplat** 또는 **InstantSplat** | 초 단위 end-to-end |
| **Wide-baseline 2~소수 시점** | **PF3plat** 또는 **Splatt3R** | feed-forward, 별도 SfM 불필요 |
| **Outdoor vegetation** | **GLOMAP / MASt3R-SfM** + **DN-Splatter** | MP-SfM 약점 회피 + 3DGS 측 prior |
| **저조도 / RAW** | LE3D + (모든 SfM은 어차피 어려움) | 3DGS 측면이 critical, SfM은 cone scatter로 보조 |
| **모바일 로봇 SLAM 시나리오** | **DROID-SLAM / Splat-SLAM** | online incremental + dense BA + 3DGS map deformation |

---

## 5. Key Insights (Claude 합성)

1. **MP-SfM은 *SfM only*. 직접 비교 대상은 다른 SfM 또는 SfM을 우회하는 pipeline.**
   3DGS 모듈은 독립적이므로 두 단계를 따로 optimize해야 한다.

2. **VGGT는 MP-SfM의 일반적 대안 — 속도/확장성에선 압도, 정확도 SOTA는
   시나리오별로 갈릴 가능성**. CVPR 2025 Best Paper로 빠르게 표준화 중.

3. **MP-SfM 자체는 SfM 단계의 문제만 풀고, 그 다음의 densification은 별개 문제** —
   arXiv:2603.20714와 EDGS의 thesis가 *3DGS pipeline 전체의 bottleneck*으로
   densification을 지목. MP-SfM + EDGS 조합은 paper-level로 평가되지 않은
   *가설적 조합*.

4. **단안 prior를 SfM에 넣은 MP-SfM과 3DGS에 넣은 DN-Splatter는 상보적**.
   둘을 *동시에* 쓰는 파이프라인은 아직 별로 없음 → 잠재적 빈틈.

5. **"feed-forward vs incremental"** 트레이드오프가 결국 핵심. Feed-forward (VGGT,
   DUSt3R) 는 속도와 확장성, incremental (MP-SfM) 은 어려운 시나리오의
   정확도. **혼합 (VGGT 초기화 + incremental BA refinement)** 이 가장 유망한
   미래 방향(가설).

---

## 6. Open Questions

- **MP-SfM + VGGT의 직접 비교**가 ETH3D / SMERF 같은 low-overlap 벤치에서 어떻게
  나오는지 — 양측 페이퍼 모두 자기 벤치에서만 SOTA 주장.
- **MP-SfM + EDGS** 또는 **MP-SfM + InstantSplat-style joint opt** 의 실제 성능?
  서로 다른 thesis(prior in SfM vs dense init replaces densification)가 동시에
  작용할 때 시너지인지 충돌인지.
- **MP-SfM이 outdoor vegetation에서 실패한다고 자체 보고** — 그 시나리오의 SOTA
  대안은? (정답은 아마 *vegetation-aware* depth model + 일반 SfM 조합)
- **VGGT-X의 1000+ scale에서 MP-SfM 수준의 정확도가 나오는가?**

---

## Related Wiki Pages

- [[Gaussian-Splatting-Point-Augmentation]] — init 관련 갈래 (EAP-GS, DUSt3R,
  EDGS 등)
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — VGGT/TrackGS의 intrinsic
  처리
- [[Gaussian-Splatting-Robust-Input]] — sparse-view / low-overlap 일반 대응
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — incremental 시나리오
- [[3D Gaussian Splatting]] / [[SLAM]] — 기본 컨셉

---

## Sources

### MP-SfM (기준점)

- Pataki, Sarlin, Schönberger, Pollefeys. **MP-SfM: Monocular Surface Priors for
  Robust Structure-from-Motion**, **CVPR 2025**.
  [arXiv:2504.20040](https://arxiv.org/abs/2504.20040) ·
  [Code (cvg/mpsfm)](https://github.com/cvg/mpsfm) ·
  [OpenCV blog](https://opencv.org/blog/mp-sfm/)

### 대체 SfM / feed-forward

- Wang et al. **VGGT: Visual Geometry Grounded Transformer**,
  **CVPR 2025 Best Paper**.
  [arXiv:2503.11651](https://arxiv.org/abs/2503.11651) ·
  [Code (facebookresearch/vggt)](https://github.com/facebookresearch/vggt) ·
  [Project](https://vgg-t.github.io/)
- **VGGT-X** — VGGT + 3DGS dense COLMAP-free pipeline.
  [Project](https://dekuliutesla.github.io/vggt-x.github.io/)
- **MASt3R-SfM: a Fully-Integrated Solution for Unconstrained Structure-from-Motion**,
  arXiv:2409.19152.
- **GLOMAP** — global SfM (MP-SfM 비교 baseline).
- **InstantSplat**: see [[Gaussian-Splatting-Point-Augmentation]] §2.2.
- **PF3plat: Pose-Free Feed-Forward 3DGS**, **ICML 2025**.
  [arXiv:2410.22128](https://arxiv.org/abs/2410.22128) ·
  [Project](https://cvlab-kaist.github.io/PF3plat/)
- **MV-DUSt3R+**, **CVPR 2025 Oral**: see [[Gaussian-Splatting-Point-Augmentation]] §2.2.
- **Splatt3R**, arXiv:2408.13912: see Point-Augmentation page.
- **MVSplat**, ECCV 2024 Oral, arXiv:2403.14627: see Point-Augmentation page.
- **AnySplat** (VGGT-based feed-forward 3DGS), SIGGRAPH Asia 2025.
  [DOI 10.1145/3763326](https://dl.acm.org/doi/10.1145/3763326)

### 3DGS 측면 강화

- **EDGS** (CVPR 2026, CompVis): see [[Gaussian-Splatting-Point-Augmentation]] §4.
- **"Role and Relationship..."** arXiv:2603.20714: see [[Gaussian-Splatting-Point-Augmentation]] §4.
- **DN-Splatter**, WACV 2025: see [[Gaussian-Splatting-Resolution-and-Intrinsics]] §2.5.
- **MS-GS**, arXiv:2509.15548: see Robust-Input page.
- **LM-Gaussian**, arXiv:2409.03456: see Robust-Input page.
- **Initialize-to-Generalize**, arXiv:2510.17479: see Point-Augmentation page.

### 직접 비교 / 평가

- **An Evaluation of DUSt3R/MASt3R/VGGT 3D Reconstruction on Photogrammetric
  Aerial Blocks**, arXiv:2507.14798.
  [abs](https://arxiv.org/abs/2507.14798)

---

## Verification

Codex 검증 완료 (2026-05-18, codex-cli 0.130.0, gpt-5.5) →
[[Gaussian-Splatting-vs-MP-SfM-Pipelines-verification]]
(`90_Verification/Gaussian-Splatting-vs-MP-SfM-Pipelines-verification.md`)

**적용된 수정 (v2)**:
- 오타 "일반화 raphael 대안" → "일반적 대안"
- "MP-SfM has no GS mention" → "doesn't integrate/evaluate 3DGS" 표현 정확화
- InstantSplat 현 버전은 **MASt3R-based + Gaussian BA** (DUSt3R-only는 v1)
- MP-SfM 강점 수치에 "자체 페이퍼의 ETH3D minimal-3-view-overlap 세팅"이라는
  scope 한정
- VGGT vs MP-SfM 직접 비교 head-to-head 부재를 명시
- Summary, 시나리오 표, Key Insights에 "Claude 합성" 라벨 강화
- "MP-SfM 진정한 약점은 densification" 과장 완화 → "downstream densification은
  별개 문제이며 MP-SfM 자체 약점이 아님"

**남은 한계**:
- GLOMAP, EDGS, AnySplat, LE3D, DROID-SLAM, Splat-SLAM의 1차 출처는 cross-page
  참조만 — 본 페이지의 inline citation은 미보강.
- 본 페이지는 다른 research 페이지와 어느 정도 중복 (feed-forward 그룹은
  [[Gaussian-Splatting-Point-Augmentation]]에 깊이 있게 다룸). 본 페이지는
  **decision matrix** 역할로 유지.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2024_PF3plat_Pose-Free_Feed-Forward_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_PF3plat_Pose-Free_Feed-Forward_3D_Gaussian_Splatting.pdf) — arXiv:2410.22128 · [요약](../../01_Sources/Notes/2024_PF3plat_Pose-Free_Feed-Forward_3D_Gaussian_Splatting.md)
- [2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf](../../01_Sources/PDFs/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf) — arXiv:2507.14798 · [요약](../../01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md)
- [2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf](../../01_Sources/PDFs/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf) — arXiv:2504.20040 · [요약](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
- [2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf](../../01_Sources/PDFs/2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf) — arXiv:2503.11651 · [요약](../../01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md)
