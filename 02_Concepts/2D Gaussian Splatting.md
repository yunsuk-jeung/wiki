---
title: 2D Gaussian Splatting
type: concept
status: draft
date: 2026-05-26
tags: [2DGS, surface-reconstruction, mesh, image-representation, disambiguation]
aliases: [2DGS, 2D Gaussian Splatting (surface), 2D Gaussian Splatting (image)]
---

# 2D Gaussian Splatting

> **이 페이지는 disambiguation을 1차 목적으로 한다.** "2D Gaussian Splatting" 이라는
> 이름은 학계에서 **서로 다른 두 트랙**을 동시에 가리키며, 헷갈리는 경우가 많다.

---

## Summary

"2D Gaussian Splatting" 은 두 가지 별개 연구 트랙의 공통 이름:

1. **Surface-aligned 2DGS** — 3D scene을 **2D 평면 disk (oriented planar surfel)** 로
   reconstruction. [[3D Gaussian Splatting|3DGS]] 의 후속/변종. Huang et al.
   (SIGGRAPH 2024). **출력은 3D scene**.
2. **Image-domain 2D Gaussian Splatting** — **2D 이미지 한 장**을 2D 가우시안 집합으로
   표현. 이미지 압축/SR/표현 학습. 3D 무관. **출력은 2D image**.

같은 단어를 다른 축으로 사용:
- 첫 번째는 "primitive 차원이 2D" (3D ellipsoid → 2D disk 로 차원 감축)
- 두 번째는 "도메인이 2D" (이미지 평면 안에서만 splatting)

위키 인용 시 항상 **어느 트랙인지 명시** 하는 게 안전. 단순히 "2DGS" 라고 적으면
대개 첫 번째 (Huang 2024) 를 의미하지만, 컨텍스트에 따라 확인 필요.

---

## Track 1. Surface-Aligned 2DGS (Huang et al., SIGGRAPH 2024)

### 원논문
Huang, Yu, Chen, Geiger, Gao. **2D Gaussian Splatting for Geometrically Accurate
Radiance Fields**, **SIGGRAPH 2024**. [arXiv:2403.17888](https://arxiv.org/abs/2403.17888) ·
[Project](https://surfsplatting.github.io/)

### 동기 — 3DGS의 표면 모호성 문제
3DGS의 3D ellipsoid는 view에 따라 projection 모양/depth가 달라져 **view-consistent
surface** 정의가 어렵다. Mesh 추출, normal 추정, depth 정확도가 모두 약해짐. → primitive
자체를 표면 위에 평탄 정렬되는 형태로 바꾸자.

### Primitive 비교

| 항목 | 3DGS | 2DGS (Huang) |
|---|---|---|
| Primitive | 3D ellipsoid (volumetric) | 2D oriented disk (planar surfel) |
| Position | $\mu \in \mathbb{R}^3$ | $\mu \in \mathbb{R}^3$ |
| Scale | $s \in \mathbb{R}^3$ (3개) | $(s_u, s_v) \in \mathbb{R}^2$ (**2개**) |
| Rotation | quaternion (3-DoF) | tangent frame $(t_u, t_v, n)$ |
| Color | SH | SH |
| Opacity | $\alpha$ | $\alpha$ |
| Rendering | ellipsoid → 2D projection → splat | ray-disk intersection → splat |
| Depth per pixel | view-dependent (불일치) | **view-consistent** (disk 평면과 교차) |

### Rendering 핵심
- 각 disk는 3D 공간 안의 **국소 tangent frame** $(t_u, t_v, n)$ 위에 정의됨.
- Pixel ray와 disk 평면의 **명시적 교차점**으로 depth가 결정 → 모든 view에서 같은
  표면점.
- 2D 가우시안 ($s_u, s_v$) 가중치로 alpha blending.

### Regularization
- **Normal consistency loss** $\mathcal{L}_c$ — rendered depth로부터 유도한 normal과
  rendered normal의 일치 강제. 표면 평탄성 유지.
- **Depth distortion loss** $\mathcal{L}_d$ — alpha-blended depth의 분산을 줄여
  단일 표면에 가우시안이 모이도록.

### 장점
- **Mesh 추출 품질**: TSDF + marching cubes로 깔끔한 mesh. DTU Chamfer 0.80
  (vanilla 2DGS), 후속 변종은 0.6 대.
- **Floater 감소**: primitive가 표면에 묶이므로 부유할 공간이 줄어듦
  ([[Gaussian-Splatting-Floater-Removal]] §6).
- **Normal 정확도**: NVS metric은 3DGS와 비슷하지만 normal/geometry는 명백히 우월.

### 단점
- **얇은/fuzzy 구조에 약함** — 식물 잎, 머리카락, 연기. Primitive가 표면 가정이라
  진짜 volumetric 구조 표현 한계.
- **얇은 표면 양면 처리**: disk는 한 방향 normal이라 양면을 따로 표현 필요.
- **NVS 절대 품질**: 3DGS 대비 약간 떨어지거나 비슷한 수준 (mesh가 목적이 아니면
  3DGS가 더 직접적).

### 후속 / 변종
- **[[2D-SuGaR]]** (Eurographics 2026 Short Paper, arXiv:2605.00569) — 2DGS + Metric3Dv2
  depth/normal prior + DBSCAN cluster pruning + SuGaR식 mesh refinement. DTU 0.67.
  자세한 분석은 [paper note](../01_Sources/Notes/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.md).
- **[[Sparse2DGS]]** — sparse-view에서 geometry-prioritized 2DGS.
- **[[GOF]]** (Gaussian Opacity Fields) — opacity level-set 으로 mesh 추출.
  2DGS와 유사 동기지만 3D primitive 유지.
- **[[PGSR]]** — planar-based GS, 비슷한 표면 정렬 동기.
- **[[RaDe-GS]]** — rasterized depth로 mesh-aware. Mesh quality 측면 강력한 경쟁자.
- **[[MILo]]** (TOG 2025) — mesh-in-the-loop.

### "Relaxed 3D" trick (2D-SuGaR가 발견)
2D-SuGaR ablation의 흥미로운 finding: 2DGS를 SuGaR식 mesh refinement에 그대로 쓰면
**strict 2D surfel이 너무 rigid해서 baseline보다 악화 (0.787 vs 0.759 Chamfer)**.
$s_z = 10^{-3}$ 작은 3차원을 도입해 "Relaxed 3D" surfel로 만들면 normal 방향 미세
조정이 가능해져 0.713으로 개선. **표현이 너무 정확히 표면이면 refinement가 망가진다**
는 일반화 가능한 신호.

---

## Open-Source 구현 현황 (Track 1, 최신순)

`gh` API로 직접 검증 (2026-07-06). ★ = star, license `NOASSERTION` = SPDX 미매핑 —
GS 계열은 대개 **Inria "Gaussian-Splatting License"(연구·비상용)** 를 의미. 상용은
**Apache-2.0** 저장소(gsplat / dn-splatter)만 안전.

### 진짜 2DGS (Huang disk primitive 계열)

| 논문 / 연도 | 저장소 | 라이선스 | ★ | 최근 push |
|---|---|---|---|---|
| [[2D-SuGaR]] (Eurographics 2026 short, arXiv:2605.00569) | ⚠️ 공개 저장소 미확인 | — | — | — |
| [[MILo]] (SIGGRAPH Asia 2025 / TOG) | `Anttwo/MILo` | NOASSERTION(비상용) | 478 | 2026-04 |
| [[Sparse2DGS]] (CVPR 2025) | `Wuuu3511/Sparse2DGS` | 미표기(unlicensed) | 67 | 2025-05 |
| 2DGS 원본 (Huang, SIGGRAPH 2024) | `hbb1/2d-gaussian-splatting` | NOASSERTION(Inria 비상용) | 3222 | 2025-11 |
| gsplat (2DGS strategy 내장 라이브러리) | `nerfstudio-project/gsplat` | **Apache-2.0** | 5325 | 상시 |

### 인접 surface-GS (mesh 목적 동일하나 3D primitive 유지 — 엄밀히 2DGS 아님)

| 논문 / 연도 | 저장소 | 라이선스 | ★ | 최근 push |
|---|---|---|---|---|
| [[RaDe-GS]] (2024, 활발) | `BaowenZ/RaDe-GS` | NOASSERTION | 686 | 2026-03 |
| DN-Splatter + AGS-Mesh (depth/normal prior) | `maturk/dn-splatter` | **Apache-2.0** | 820 | 2025-07 |
| [[PGSR]] (TVCG 2024) | `zju3dv/PGSR` | NOASSERTION | 1056 | 2024-12 |
| [[GOF]] (SIGGRAPH Asia 2024 / TOG) | `autonomousvision/gaussian-opacity-fields` | NOASSERTION | 1011 | 2024-11 |

**실무 선택**: 라이선스가 깨끗하고 [[3DGUT]]/fisheye 스택과 궁합 좋은 **gsplat의 2DGS
모드**가 1순위. mesh 품질 최신 계열은 **MILo(2025)**, sparse-view는 **Sparse2DGS**.
상용이면 **gsplat / DN-Splatter(Apache-2.0)** 로 제한. → 라이선스 배경은
[[Gaussian Splatting Rasterizers]].

---

## Track 2. Image-Domain 2D Gaussian Splatting

3D와 무관. 2D 이미지 평면에서 가우시안을 splat하는 트랙.

### 특징
- **Scene**: 2D 이미지 한 장 (또는 sequence)
- **Primitive**: 2D ellipse (위치 $(x,y) \in \mathbb{R}^2$, 2D covariance, color)
- **Rendering**: 2D alpha blending, **single view** (multi-view 개념 없음)
- **목적**: 이미지 압축, super-resolution, continuous representation, edit

### 대표 연구
- **GaussianImage** (Zhang et al., ECCV 2024, arXiv:2403.08551) — 이미지를 수천~수만개
  2D 가우시안으로 fitting. JPEG-XL과 비교되는 압축률, 1500+ FPS 렌더링.
- **[[GaussianSR-2D]]** (AAAI 2025, arXiv:2407.18046) — **arbitrary-scale image SR**.
  픽셀을 continuous 2D gaussian field로 표현 → 임의 배율 업샘플링.
- **GS-IR / Image Gaussian variants** — image inpainting, style transfer 등.

### 왜 2DGS (Huang) 와 헷갈리면 안 되나
- 3D 없음 → multi-view, depth, normal 개념 자체가 부재.
- Primitive 평면이 2D 이미지 좌표계 안에 있음. Huang 2DGS의 disk는 **3D 공간 안의
  2D 평면** 으로 완전히 다름.
- 학술 lineage: GaussianImage 류는 **INR (implicit neural representation) 대안**
  으로 자리하고, Huang 2DGS는 **3DGS 후속**.

---

## Disambiguation 권장 표기

| 컨텍스트 | 권장 표기 |
|---|---|
| Huang et al. (SIGGRAPH 2024) | "2DGS (Huang 2024)", "surface-aligned 2DGS" |
| Image-domain | "image-domain 2D Gaussian Splatting", "GaussianImage 류" |
| 둘 다 가능한 모호한 문맥 | 풀어 쓰기 — "2D primitives in 3D space" vs "Gaussians in 2D image plane" |

위키 인용 시: 단독 [[2D Gaussian Splatting]] 링크는 본 disambiguation 페이지로 옴.
구체적 method를 지칭하려면 [[2D-SuGaR]], [[GaussianSR-2D]] 처럼 변종 페이지로 직접
링크.

---

## 자주 생기는 오해

1. **"2DGS는 2D 이미지만 본다"** — 틀림. Surface-aligned 2DGS (Huang) 는 **3D scene
   reconstruction** 이다. Multi-view 입력 필요.
2. **"2DGS는 3DGS의 경량 버전이다"** — 부분적으로만 맞음. Primitive scale parameter는
   3 → 2로 줄지만 (메모리 약간 감소), **목적은 mesh/표면 품질** 이지 경량화가 아님.
   학습 시간도 비슷.
3. **"2D-SuGaR의 2D는 SuGaR가 2D라는 뜻"** — 틀림. SuGaR는 3DGS 기반. "2D" 는 base를
   2DGS (Huang) 로 바꿨다는 의미.
4. **"GaussianSR이 2DGS와 같은 계열"** — 틀림. GaussianSR-2D (AAAI 2025) 는 image-domain,
   GaussianSR-3D (arXiv:2406.10111) 는 3D scene SR. 둘 다 surface-aligned 2DGS와 별개.
5. **"2DGS는 COLMAP 안 돌려도 된다"** — 틀림. 2DGS (Huang 2024) 는 **3DGS와 동일한
   파이프라인**을 그대로 사용한다. 입력 = multi-view 이미지, pose = COLMAP/SfM, init =
   SfM sparse point cloud. "2D" 는 **primitive 차원 (3D ellipsoid → 2D disk)** 변경
   일 뿐, pipeline 변경이 아니다. 2D-SuGaR 논문 본문도 이 의존성을 명시: *"2DGS is
   dependent on the initialization through SfM."* — 그래서 Metric3Dv2 점을 SfM 위에
   **추가** 한 것이지 COLMAP을 제거한 게 아님. SfM-free 트랙 (InstantSplat / MASt3R /
   MonoGS-SLAM 등) 은 primitive 차원과 **직교** — 3DGS든 2DGS든 결합 가능하지만 자동은
   아니다.

---

## Sources

### Track 1 — Surface-Aligned 2DGS
- Huang, Yu, Chen, Geiger, Gao. **2D Gaussian Splatting for Geometrically Accurate
  Radiance Fields**, SIGGRAPH 2024. [arXiv:2403.17888](https://arxiv.org/abs/2403.17888) ·
  [Project](https://surfsplatting.github.io/) · [Code](https://github.com/hbb1/2d-gaussian-splatting)
- Gupta et al. **2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate
  Mesh Reconstruction**, Eurographics 2026 Short Paper.
  [arXiv:2605.00569](https://arxiv.org/abs/2605.00569)
- Yu, Sattler, Geiger. **Gaussian Opacity Fields (GOF)**, TOG 2024.
  [arXiv:2404.10772](https://arxiv.org/abs/2404.10772)

### Track 2 — Image-Domain 2D GS
- Zhang et al. **GaussianImage: 1000 FPS Image Representation and Compression by 2D
  Gaussian Splatting**, ECCV 2024. [arXiv:2403.08551](https://arxiv.org/abs/2403.08551)
- **GaussianSR (2D)** — High Fidelity 2D Gaussian Splatting for Arbitrary-Scale
  Image Super-Resolution, AAAI 2025. [arXiv:2407.18046](https://arxiv.org/abs/2407.18046)

## Related Pages

- [[3D Gaussian Splatting]] — 3DGS 본체
- [[2D-SuGaR]] — Surface-aligned 2DGS + Metric3Dv2 + SuGaR refinement
- [[Gaussian-Splatting-Floater-Removal]] §6 — surface-aligned 표현이 floater 감소에
  기여하는 메커니즘
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — mesh 추출 trade-off 매트릭스
- [[Gaussian-Splatting-Robust-Input]] §B.3 — GaussianSR-2D / GaussianSR-3D 분리
