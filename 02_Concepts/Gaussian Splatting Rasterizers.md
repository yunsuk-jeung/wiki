---
title: Gaussian Splatting Rasterizers
type: concept
status: draft
date: 2026-05-26
tags: [3DGS, rasterizer, gsplat, implementation, library, reference]
aliases: [gsplat, diff-gaussian-rasterization, GS rasterizer]
---

# Gaussian Splatting Rasterizers

> Gaussian Splatting의 **CUDA rasterizer 구현체** 비교. 같은 수학 (EWA splatting,
> tile-based rasterization) 을 다른 라이브러리로 굴리는데, **라이선스 / 기능 / 성능
> / API** 에서 차이가 커서 프로젝트 선택에 직접 영향을 준다.

---

## Summary

3DGS의 핵심은 미분 가능한 CUDA rasterizer다. 현재 사실상 두 백엔드 + 한 모드:

1. **Vanilla** — Inria의 `diff-gaussian-rasterization`. SIGGRAPH 2023 원논문 부속.
2. **gsplat** — Nerfstudio 팀의 오픈소스 alternative. 두 가지 모드:
   - **Default (EWA)** — vanilla와 같은 1차 선형 projection.
   - **3DGUT mode** — NVIDIA가 2025-04에 통합한 Unscented Transform 기반 projection.
     광각/fisheye/rolling shutter/distorted lens 정확도 개선. `with_ut=True,
     with_eval3d=True` 플래그로 활성화. **MCMC densifier 만 호환.** 자세히는
     [[3DGUT]] 참조.

→ vanilla ↔ gsplat 마이그레이션 시 EWA 모드는 1:1 대응. 3DGUT mode 활성화는 gsplat 안에서
플래그 추가 (별도 코드베이스 마이그레이션 불필요).

vanilla vs gsplat의 기본 forward/backward 수학은 동일하지만 **라이선스, 기능 옵션,
API 형태, 유지보수 활성도** 가 다르다. 후속 GS 연구의 대부분이 **gsplat으로 이주 중**이라
새 프로젝트는 기본적으로 gsplat을 선택하는 것이 합리적. 광각/distorted 카메라 시나리오에선
gsplat의 3DGUT mode를 켜는 것으로 충분 — **별개 라이브러리 도입 불필요**.

---

## 1. 기본 정보 비교

| | Vanilla (Inria) | gsplat (Nerfstudio) |
|---|---|---|
| Repo | [graphdeco-inria/diff-gaussian-rasterization](https://github.com/graphdeco-inria/diff-gaussian-rasterization) | [nerfstudio-project/gsplat](https://github.com/nerfstudio-project/gsplat) |
| 출처 | Kerbl et al., SIGGRAPH 2023 | Nerfstudio 팀 (Tancik et al.), 2024~ |
| 라이선스 | **Inria license (research / non-commercial only)** | **BSD-3-Clause (상용 deploy OK)** |
| 유지보수 | 거의 정지 (가끔 패치) | 활발 — 월 단위 release |
| 첫 릴리스 | 2023.7 (SIGGRAPH) | 2024 초 |
| 언어 | C++/CUDA + pybind11 | C++/CUDA + Python-first API |

**상용 deploy 시 라이선스가 결정타.** Vanilla로 학습한 코드/모델을 그대로 제품에 못
넣는다. 산업 적용 관점에서 gsplat이 사실상 표준이 됨.

---

## 2. 수학 / 결과물

**기본 모드는 동일**: 같은 EWA splatting, 같은 tile-based rasterization, 같은 forward
+ backward. 같은 hyperparam에서 같은 photometric loss로 수렴 → **PSNR/LPIPS 거의
동일**.

차이가 나는 지점은 **gsplat에 모드 옵션이 더 많음**:

| 기능 | Vanilla | gsplat |
|---|---|---|
| 기본 EWA splatting | ✓ | ✓ |
| [[Mip-Splatting]] anti-aliasing (3D smoothing filter) | 직접 구현 | `antialiased=True` |
| [[AbsGS]] absolute gradient densification | 직접 구현 | `absgrad=True` |
| [[2D Gaussian Splatting\|2DGS]] disk primitive | 별도 fork | 최근 mode 지원 |
| N-D rendering (RGB 외 임의 채널) | 어려움 | 인자로 지원 |
| Sparse gradient mode | ✗ | ✓ (large scene 메모리 절약) |
| Per-tile depth sort | 표준 | 표준 + 옵션 |
| SH degree | 0~3 hardcoded | 0~3, configurable |

→ Vanilla에 위 기능을 다 직접 코딩해 넣으면 같아지지만 **표준 vanilla = 기능 없음**.
연구 후속 trick들이 옵션화되어 들어와있는 게 gsplat의 큰 매력.

---

## 3. 성능 (벤치마크 일반 경향)

| 축 | Vanilla | gsplat | 비고 |
|---|---|---|---|
| 학습 속도 | 기준 | **1.2~1.5× 빠름** | 메모리 접근 최적화, redundant compute 제거 |
| 학습 메모리 | 기준 | 약간 효율적 | sparse gradient 모드면 더 큼 |
| 추론 FPS | real-time | real-time | 거의 동일 |
| 수치 안정성 | 가끔 NaN | 더 robust | covariance 계산 안정화 |

벤치마크 수치는 scene / GPU / batch size 의존이라 정확한 ratio는 case-by-case.
"같은 GPU에서 gsplat이 항상 빠르다" 는 일반적 경향성 정도.

---

## 4. API / 사용성

| | Vanilla | gsplat |
|---|---|---|
| 호출 형태 | C++ binding, rigid layout | Python-first, 함수형 |
| Custom 채널 추가 | 어려움 (CUDA 수정) | 인자만 추가 |
| Custom 손실 | rasterizer 수정 필요 | rendering output에 바로 |
| Checkpoint 호환 | 자체 포맷 | vanilla 호환 layer 있음 |
| 디버깅 | CUDA 디버깅 필요 | Python stack trace |
| Documentation | 빈약 | [gsplat.studio](https://docs.gsplat.studio/) |

연구 prototyping이나 위키에 나온 변종들 (DN-Splatter, SpotLessSplats, LERF, feature-3DGS
등) 구현 시 gsplat이 압도적으로 편함. **대부분 후속 연구가 gsplat로 옮겨가는 중**.

---

## 5. 호환성 함정

- **Vanilla 코드를 gsplat로 그대로 못 옮긴다**. API 다름 (`RasterizationSettings` vs
  `gsplat.rasterization()`). 변환 wrapper 또는 약간의 리팩터링 필요.
- **Checkpoint 파라미터 순서/이름 약간 다름**. gsplat에 vanilla 로더 있지만 가끔 SH
  차수 등에서 미세 차이.
- **Vanilla 기준 published baseline 재현 시** gsplat을 쓰면 **±0.1 PSNR 정도 차이**
  날 수 있음. 동일 hyperparam에서 micro-detail이 다름. **Critical reproduction이면
  vanilla 그대로 사용 권장**.
- **Vanilla → gsplat checkpoint 변환**: 보통 OK. 반대 (gsplat → vanilla) 는 sparse
  gradient나 antialiased 모드로 학습한 경우 호환 안 됨.

---

## 6. 언제 어느 걸

### gsplat 선택
- 상용 deploy 또는 BSD 환경 필수
- Mip-Splatting / AbsGS 같은 modern feature 기본 사용
- N-D 렌더 (semantic, feature, depth as channel)
- Custom 손실 / 채널 추가
- Nerfstudio 에코시스템 사용
- 새 프로젝트 시작

### Vanilla 선택
- 원논문 결과 정확 재현
- Published 3DGS baseline과 micro-level 비교
- 의존하는 외부 코드가 vanilla rasterizer를 hardcode
- Inria license가 사용 환경에서 문제없을 때 (학술/내부 연구)

---

## 7. 위키 trick과의 매핑

gsplat은 본 위키의 여러 페이지에 정리된 trick을 **라이브러리 옵션으로 흡수**하고
있다. 새 프로젝트가 gsplat을 쓰는 순간 자동으로 다음 trick들이 동시에 적용 가능:

| 위키 페이지 | gsplat 옵션 |
|---|---|
| [[Gaussian-Splatting-Floater-Removal]] §2 (densification 개선) | `absgrad=True` (AbsGS) |
| [[Gaussian-Splatting-Floater-Removal]] §4.1 (Mip-Splatting) | `antialiased=True` |
| [[2D Gaussian Splatting]] §Track1 | 2DGS rasterization mode |
| [[Gaussian-Splatting-Point-Augmentation]] §3 (densification control) | densification policy 옵션 |
| LERF / feature-3DGS / semantic GS | N-D rendering 지원 |

→ 최근 published 논문 baseline이 **"gsplat with antialiased + absgrad"** 로 수렴 중.
오래된 vanilla 결과와 비교할 땐 같은 trick 옵션을 끄고 측정해야 공정.

---

## 8. 기타 rasterizer (참고)

### 8a. 3DGUT — gsplat의 mode로 통합됨 ([[3DGUT]])

vanilla/gsplat default가 같은 EWA 사상이라면 **3DGUT은 EWA 자체를 Unscented Transform
으로 대체**. 광각/fisheye/360/rolling-shutter/distorted lens 에서 정확도 크게 개선.
원조 repo `nv-tlabs/3dgrut` 가 3DGRT (ray tracing) 까지 한 묶음. Apache 2.0.

**2025-04부터 gsplat에 정식 통합** (NVIDIA 직접 협업). 별도 백엔드 도입 불필요 —
`gsplat.rasterization(..., with_ut=True, with_eval3d=True)` 플래그 두 개로 활성화.
단 **MCMC densifier 만 호환** (DefaultStrategy / absgrad 미지원).

자세한 통합 상태 + densification 호환성 매트릭스는 [[3DGUT]] 와
[[Gaussian-Splatting-Densification-in-Nerfstudio]] 참고.

### 8b. Viewer / 경량 inference 전용

- **3DGS.cpp** — CPU/CPU-GPU 하이브리드 inference 라이브러리. 학습용 아님.
- **Brush** — Rust + WebGPU 기반, 브라우저/모바일 렌더. 학습도 가능 (실험적).
- **SuperSplat (PlayCanvas)** — WebGL 기반 viewer/editor. 학습 X.
- **gsplat.js / SparkJS** — WebGL/WebGPU 기반 viewer. inference 전용.
- **Taichi-GS** — Taichi 언어 기반 학습 framework, 연구/교육용.
- **diff-surfel-rasterization** (Huang 2DGS 원본) — 2DGS 전용 vanilla 구현, 비상용.

학습/연구 목적이면 vanilla / gsplat / 3DGUT 중 하나, viewer만 필요하면 SuperSplat /
gsplat.js / Brush 등을 별도로 쓰는 게 일반적 패턴.

---

## Related Pages

- [[3D Gaussian Splatting]] — 본체 알고리즘
- [[2D Gaussian Splatting]] — surface-aligned 2DGS / image-domain 2D GS 구분
- [[Gaussian-Splatting-Floater-Removal]] — densification 개선 / anti-aliasing이 gsplat 옵션화된 부분 참조
- [[Gaussian-Splatting-Point-Augmentation]] — densification control 비교

## Sources

- Kerbl et al. **3D Gaussian Splatting for Real-Time Radiance Field Rendering**,
  SIGGRAPH 2023. [arXiv:2308.04079](https://arxiv.org/abs/2308.04079) ·
  [diff-gaussian-rasterization repo](https://github.com/graphdeco-inria/diff-gaussian-rasterization)
- Ye et al. **gsplat: An Open-Source Library for Gaussian Splatting**, JMLR 2025.
  [arXiv:2409.06765](https://arxiv.org/abs/2409.06765) ·
  [repo](https://github.com/nerfstudio-project/gsplat) ·
  [docs](https://docs.gsplat.studio/)
- Yu et al. **Mip-Splatting**, CVPR 2024. [arXiv:2311.16493](https://arxiv.org/abs/2311.16493)
- Ye et al. **AbsGS**. [arXiv:2404.10484](https://arxiv.org/abs/2404.10484)
- Huang et al. **2D Gaussian Splatting**, SIGGRAPH 2024.
  [arXiv:2403.17888](https://arxiv.org/abs/2403.17888)
