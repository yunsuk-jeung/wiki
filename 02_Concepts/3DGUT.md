---
title: 3DGUT
type: concept
status: draft
date: 2026-05-27
tags: [3DGS, rasterizer, NVIDIA, unscented-transform, distorted-camera, fisheye, rolling-shutter]
aliases: [3D Gaussian Unscented Transform, 3DGUT, nv-tlabs/3dgrut]
---

# 3DGUT — 3D Gaussian Unscented Transform

## Summary

3DGUT은 NVIDIA가 제안한 **3DGS rasterizer 의 정확도 개선판**. Vanilla 3DGS의
**EWA (local affine) projection 근사** 가 무너지는 시나리오 — 광각/fisheye/distorted
lens, rolling shutter, 강한 anisotropy — 에서 정확하게 projection을 계산하기 위해
**Kalman filter literature의 Unscented Transform (UT)** 을 가우시안 projection에
끌어와 적용한다.

원논문: Wu et al. **3DGUT: Enabling Distorted Cameras and Secondary Rays in Gaussian
Splatting**, **CVPR 2025**. NVIDIA Research.
[Project](https://research.nvidia.com/labs/toronto-ai/3DGUT/) ·
[Code](https://github.com/nv-tlabs/3dgrut)

> 같은 repo `nv-tlabs/3dgrut` 는 **3DGRT** (3D Gaussian **Ray Tracing**) 와 한 묶음으로
> 공개. 3DGUT은 rasterization, 3DGRT는 ray tracing — secondary ray (반사/굴절) 까지
> 다루는 보완 구성.

---

## 동기 — EWA splatting의 한계

Vanilla 3DGS rasterizer는 각 3D Gaussian을 screen space로 투영할 때 **카메라 projection을
local Jacobian으로 1차 선형화** 한다 (EWA splatting). 이 근사는:

1. **광각/fisheye 카메라**: projection 비선형성이 강해 1차 근사 오차 큼. 360° equirectangular
   는 EWA가 사실상 불가능.
2. **Radial distortion / 일반 lens distortion**: 같은 이유.
3. **Rolling shutter**: 픽셀마다 시간이 달라 카메라 pose가 다른데 EWA는 전 영상 동일 가정.
4. **강한 anisotropic Gaussian** (긴 Gaussian이 view 방향 가까이): projection이 곡면처럼
   휘는데 1차로 못 잡음.
5. **Off-center / large extent Gaussian**: 화면 멀리 떨어진 부분의 오차.

결과: 광각/distorted 카메라에서 floater 증가, fisheye/360 데이터에선 학습 자체 불안정.

## 핵심 아이디어 — Unscented Transform

UT는 Kalman filter 후속 EKF (Extended KF) 가 1차 선형화로 잘 안 되는 비선형성을 다루기
위해 도입된 기법:

1. 입력 분포 (3D Gaussian) 에서 **결정론적 sigma point 집합** 을 추출 (3D면 2·3+1 = 7개).
2. 각 sigma point를 **실제 비선형 함수 (= 카메라 projection)** 에 그대로 통과.
3. 통과한 점들의 weighted mean/covariance로 출력 2D Gaussian 재구성.

EKF의 Jacobian 선형화보다 **고차 정확도** (2nd order 이상 자동 포착). 미분 가능 (weight가
deterministic).

3DGS rasterizer에 적용하면:
- Sigma points 7개씩만 정확한 projection으로 forward.
- 출력 2D Gaussian의 mean/cov를 재구성 → 기존 alpha blending 그대로.
- **EWA 대비 약간의 compute 추가** (7× projection per Gaussian) 지만 정확도 큰 개선.

## 지원하는 카메라 모델

3DGUT 공식 구현에서:
- Pinhole + radial/tangential distortion (OpenCV 표준)
- Fisheye / equidistant
- Equirectangular (360°)
- Custom lens (forward-only 함수 제공하면 됨, Jacobian 불필요 — UT의 장점)
- Rolling shutter

EWA 기반 vanilla / gsplat은 위 중 pinhole + 약한 radial 정도만 안정.

## 3DGRT와의 관계

같은 repo의 **3DGRT (3D Gaussian Ray Tracing)** 는 rasterization 대신 OptiX 기반
**ray-Gaussian intersection** 으로 렌더. 장점:
- **Secondary ray** (반사, 굴절, shadow) 지원 — relighting/material editing 가능.
- Volumetric/glossy material 합성 가능.

단점:
- Rasterization보다 느림.
- 학습 루프 전체 ray tracing → 학습 시간 증가.

3DGUT (rasterization) + 3DGRT (ray tracing) 는 **같은 가우시안 표현을 공유** 하므로 학습은
3DGUT으로 빠르게, inference의 특수 효과는 3DGRT로 분리 가능.

## vs Vanilla / gsplat default / 2DGS

3DGUT은 **gsplat의 한 모드** 이므로 "별개 백엔드" 가 아니라 gsplat default (EWA) mode와
3DGUT mode 사이의 선택으로 보는 게 정확.

| 축 | Vanilla (Inria) | gsplat default (EWA) | gsplat 3DGUT mode | 2DGS (Huang) |
|---|---|---|---|---|
| Projection | EWA (1차 선형) | EWA (1차 선형) | **UT (고차)** | Ray-disk intersection |
| 카메라 모델 | Pinhole | Pinhole + 일부 distortion | **fisheye/ftheta/rolling shutter/full distortion** | Pinhole |
| Secondary ray | ✗ | ✗ | 3DGRT (별도 repo) 결합 가능 | ✗ |
| Primitive | 3D ellipsoid | 3D ellipsoid | 3D ellipsoid | 2D disk |
| Densification | DefaultStrategy 만 | Default / MCMC / absgrad | **MCMC 만** | 2DGS 자체 |
| 라이선스 | Inria (non-commercial) | BSD-3 | BSD-3 (gsplat 안) | (vanilla 기반) |
| 속도 | 기준 | 1.2~1.5× ↑ | 약간 ↓ (UT 비용) | 비슷 |
| 정확도 (광각) | 낮음 | 낮음 | **높음** | 보통 |
| 정확도 (표면) | 보통 | 보통 | 보통 | **높음** |

→ **3DGUT은 "정확한 projection" 축**, 2DGS는 "정확한 표면" 축. 직교 관계. gsplat이 3DGUT을
mode로 흡수하면서 vanilla→gsplat 마이그레이션 비용에 3DGUT 활성화가 옵션 플래그 추가로
줄어들었다.

---

## Nerfstudio / gsplat 호환성

(직접 확인됨 — gsplat repo README + `docs/3dgut.md`, 2026-05-27)

### gsplat: 정식 통합됨 (2025-04)

NVIDIA가 직접 협업해 **gsplat의 `rasterization()` 함수의 모드로 흡수**. 별도 백엔드 아닌
**옵션 플래그**:

```python
gsplat.rasterization(..., with_ut=True, with_eval3d=True, ...)
```

- `with_ut=True` — Unscented Transform으로 projection 추정
- `with_eval3d=True` — 3D 공간에서 Gaussian response 평가

학습 진입점 (gsplat 자체 예제):
```bash
python examples/simple_trainer.py mcmc --with_ut --with_eval3d ...
```

지원 카메라 모델 (gsplat API 파라미터):
- Pinhole + radial / tangential / thin_prism distortion (`radial_coeffs`,
  `tangential_coeffs`, `thin_prism_coeffs`)
- Fisheye (`camera_model="fisheye"`, `radial_coeffs`)
- F-theta (`camera_model="ftheta"`, `ftheta_coeffs`)
- Rolling shutter (`rolling_shutter`, `viewmats_rs` 두 시점의 view matrix)

### 중요 제약: **MCMC densification 만 호환**

gsplat 공식 문서 명시: *"only support MCMC densification strategy for 3DGUT"*.

- ✓ `MCMCStrategy` — 정식 호환 (splatfacto-mcmc 사상)
- ✗ `DefaultStrategy` — 미지원
- ✗ `absgrad=True` — 미지원
- ✗ AbsGS / Pixel-GS 류 gradient 변형 — 미지원

→ "3DGUT을 쓰겠다 = MCMC densifier 도 같이 받아들이겠다" 가 사실상 강제. MCMC가 본
위키의 [[Gaussian-Splatting-Floater-Removal]] §2.2 에서 floater 대응에 강력하므로 큰
손실은 아님.

### Nerfstudio splatfacto: **아직 미노출** (2026-05-27 시점)

`with_ut`, `3dgut`, `unscented` 키워드가 nerfstudio main 브랜치에 매칭 없음. 즉:

- `ns-train splatfacto-mcmc` 만으로는 3DGUT 활성화 불가.
- gsplat 자체 예제 (`gsplat/examples/simple_trainer.py mcmc --with_ut --with_eval3d`) 가
  현재 정식 진입점.
- Nerfstudio에서 쓰려면 splatfacto의 `rasterization()` 호출에 `with_ut=True,
  with_eval3d=True` 를 전달하도록 직접 패치 (수 줄 수정 수준).
- 향후 Nerfstudio에 정식 노출될 가능성 큼 (gsplat이 backend이므로).

### 캘리브레이션

3DGUT은 distortion 모델을 **적용** 만 하지 **추정** 하지 않음. Distortion 파라미터는
COLMAP 등으로 별도 획득 필요. Nerfstudio dataparser가 이미 COLMAP을 지원하므로
일반적 worflow와 호환.

### 학술 자료

- NVIDIA Tech Blog: ["Revolutionizing Neural Reconstruction and Rendering in gsplat
  with 3DGUT"](https://developer.nvidia.com/blog/revolutionizing-neural-reconstruction-and-rendering-in-gsplat-with-3dgut/)
- gsplat repo의 [`docs/3dgut.md`](https://github.com/nerfstudio-project/gsplat/blob/main/docs/3dgut.md) — 공식 사용 가이드

---

## 사용 시나리오 권장

### 3DGUT을 도입해야 하는 경우
- **광각/fisheye 카메라** (RealSense D455 그 이상, 액션캠, 드론 fisheye 등)
- **360° equirectangular** 데이터
- **Rolling shutter** 카메라 (대부분의 mobile, RealSense)
- **Lens distortion 큰** 데이터셋
- **Secondary ray** 가 필요한 응용 (relighting, glass/mirror)

### 도입할 필요 없는 경우
- 일반 pinhole + 약한 distortion 데이터셋 (Mip-NeRF 360, Tanks & Temples, ScanNet 등)
- 광각/distortion 영향이 작은 narrow-FoV 카메라
- 학습 시간이 critical하고 vanilla EWA로 충분한 품질이 나오는 경우

## 본 위키 컨텍스트

- [[Gaussian-Splatting-Robust-Input]] §A — moderate FoV / D455급 로봇 trajectory 문제에서
  광각 fisheye가 추가되면 3DGUT이 직접 도움.
- [[Gaussian-Splatting-Densification-in-Nerfstudio]] — densification 개선 기법 정리.
  3DGUT 호환 여부 별도 column 참고.
- [[Gaussian Splatting Rasterizers]] — vanilla/gsplat 본체 비교. 3DGUT은 그 외 third
  major rasterizer로 인식.

---

## Open Questions

- **MCMC가 강제 묶이는 이유의 기술적 root cause**: gsplat의 DefaultStrategy / absgrad
  가 3DGUT과 미통합인 것은 birth/death 패턴 vs split/clone 차이 때문인지, UT의 Jacobian
  부재 (UT가 본질적으로 Jacobian-free) 때문에 absgrad 자체가 정의 안 되는 건지 — 코드
  레벨 확인 필요.
- **Rolling shutter 모델링이 학습 시간을 얼마나 늘리는지** 정량 — 7× projection
  compute 외에 cache miss / memory bandwidth 영향.
- **Nerfstudio splatfacto에 with_ut가 노출될 시점**. gsplat이 backend이므로 PR 한
  번이면 들어갈 가능성 — 추적 가치.
- **2DGS + 3DGUT 결합**: 같은 gsplat 안에 두 모드가 모두 있는데 동시 활성화 가능한지,
  rolling shutter + surface alignment 결합이 의미 있는 시나리오 — fisheye 카메라로 mesh
  추출 등.
- **AbsGS / Pixel-GS / Mini-Splatting 류가 3DGUT mode에서 의미가 있는가**: 광각/distorted
  카메라에서 over-densification 패턴이 달라질 수 있음. 기존 sweep 경험이 그대로 옮겨가지
  않을 수 있다.

---

## Sources

- Wu et al. **3DGUT: Enabling Distorted Cameras and Secondary Rays in Gaussian
  Splatting**, CVPR 2025. NVIDIA.
  [Project](https://research.nvidia.com/labs/toronto-ai/3DGUT/) ·
  [Code](https://github.com/nv-tlabs/3dgrut)
- Julier & Uhlmann. **A New Extension of the Kalman Filter to Nonlinear Systems**, 1997
  (Unscented Transform 원조).
- 관련: 3DGRT — 같은 repo의 ray tracing 변종.

## Related Pages

- [[3D Gaussian Splatting]] — 본체 알고리즘
- [[Gaussian Splatting Rasterizers]] — vanilla / gsplat 비교 (3DGUT은 third major option)
- [[2D Gaussian Splatting]] — 표면 정확도 축 (직교 개선)
- [[Gaussian-Splatting-Robust-Input]] — 광각 / 로봇 카메라 시나리오
- [[Gaussian-Splatting-Densification-in-Nerfstudio]] — densification 개선, 3DGUT 호환성
