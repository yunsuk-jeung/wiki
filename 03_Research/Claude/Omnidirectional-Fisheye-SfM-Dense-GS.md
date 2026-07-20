---
title: Omnidirectional / Fisheye SfM → Dense Reconstruction → Gaussian Splatting
type: research
status: reviewed
author: Claude
date: 2026-06-25
tags: [SfM, equirectangular, fisheye, 360, omnidirectional, panorama, Gaussian-Splatting, Insta360, dense-reconstruction]
---

# Omnidirectional / Fisheye SfM → Dense Reconstruction → Gaussian Splatting

> **Scope**: Insta360 류 360 카메라(원시 dual-fisheye 또는 stitched equirectangular)로
> **SfM → dense reconstruction** 을 하려는 사용자를 위한 연구/논문 지도. 두 축으로 정리한다.
> (A) **SfM front-end** — 360/fisheye에서 pose + sparse point를 어떻게 뽑나,
> (B) **dense + novel-view** — 그 결과를 Gaussian Splatting으로 어떻게 dense하게 복원하나.
> GS와의 연결을 우선순위로 둔다.
>
> 관련 wiki: [[3DGUT]] (distorted/fisheye/360 rasterizer — 본 주제의 핵심 연결고리),
> [[3D Gaussian Splatting]], [[Gaussian Splatting Rasterizers]],
> [[Depth-Augmented-SfM]] (perspective SfM 보강), [[Gaussian-Splatting-Point-Augmentation]].

---

## 0. 먼저: Insta360에서 "무엇을 입력으로 쓸지" 정하는 것이 9할

같은 카메라라도 파이프라인 분기점이 셋이다. 이 선택이 아래 모든 논문 선택을 좌우한다.

| 입력 표현 | 무엇인가 | SfM 적합성 | GS 적합성 |
|---|---|---|---|
| **Stitched equirectangular (ERP)** | Insta360 Studio가 합친 360 파노라마 | 전용 spherical SfM 필요 (COLMAP 기본 미지원) | OmniGS/ODGS/SC-OmniGS 등 ERP-native GS |
| **Raw dual-fisheye** | 스티칭 전 두 어안 원본 | fisheye 모델로 직접, 또는 stitching seam 회피 | Fisheye-GS / 3DGUT 직접, seam artifact 없음 |
| **Cubemap / perspective tiles** | ERP를 6면(또는 N개 핀홀 뷰)으로 reproject | **표준 COLMAP 그대로 사용 가능** (가장 실용적) | vanilla 3DGS 그대로 |

핵심 트레이드오프:
- **Cubemap→COLMAP→vanilla 3DGS** 는 "오늘 바로 되는" 경로다. 단점은 (1) 면 경계에서 매칭
  손실, (2) 한 파노라마가 6장으로 불어나 매칭 폭증, (3) stitching 왜곡이 그대로 전파.
- **ERP-native / fisheye-native** 경로는 전체 시야를 한 장으로 다뤄 정확하지만, 전용
  rasterizer/SfM이 필요하다.
- **stitching seam** 은 어디서든 화질을 갉아먹는다. 가능하면 raw fisheye를 확보하거나,
  seam-aware 방법(Seam360GS, SC-OmniGS)을 고려.

---

## A. SfM front-end — 360/fisheye에서 pose + sparse

### A.1 SphereSfM (ERP를 COLMAP 위에서) — 가장 직접적
- GitHub `json87/SphereSfM`. **COLMAP 엔진에 `SPHERE` 카메라 모델 + spherical feature
  matching** 을 추가해 ERP 영상을 incremental SfM으로 정렬.
- **dense까지 연결됨**: `sphere_cubic_reprojecter` 로 sparse model을 cubic으로 변환 → 표준
  COLMAP `patch_match_stereo` + `stereo_fusion` 으로 dense point cloud(.ply) 생성. 즉
  **SfM-MVS 워크플로에 그대로 물린다** → 그 .ply를 3DGS init으로 재사용 가능.
- fisheye/GS 직접 지원은 문서에 없음. ERP 전용.

### A.2 OpenMVG / OpenSfM (spherical 네이티브)
- **OpenMVG**: spherical 카메라 모델 지원 SfM. **OpenSfM**(Mapillary): omnidirectional
  네이티브, 대규모/드론 영상에 강함. COLMAP의 spherical 미지원을 우회하는 표준 대안.

### A.3 Cubemap/perspective 변환 후 표준 COLMAP
- ERP를 N개 핀홀 뷰로 reproject → SuperPoint+SuperGlue 등으로 매칭 → COLMAP. 가장 흔한
  실전 레시피. 정확하지만 매칭량·경계 손실 주의(§0).

### A.4 IM360 — 대규모 실내 매핑 (arXiv:2502.12545)
- 360 카메라 기반 **large-scale indoor textured mesh** 파이프라인. SfM + neural mesh
  + texture까지. Insta360로 건물 단위 실내를 도는 시나리오에 직접 대응.

### A.5 Pose-free / self-calibrating (SfM을 GS에 흡수)
- SfM을 별도로 안 돌리고 **GS 최적화 안에서 pose/intrinsic을 같이 푸는** 흐름. → §B.3
  **SC-OmniGS** 가 대표. wide-baseline·non-object-centric·노이즈 pose에 강함.

### A.6 fisheye depth prior를 [[MP-SfM]]에 넣기 (depth-augmented SfM의 fisheye 확장)

[[Depth-Augmented-SfM]] 의 anchor인 **MP-SfM** 을 fisheye/360 입력에 쓰려는 경우. 두 제약을
먼저 직시해야 한다 (코드 확인: `cvg/mpsfm`).

- **MP-SfM은 핀홀 전용** — intrinsic `[fx,fy,cx,cy]` 만 받음. fisheye/ERP 카메라 모델 미지원.
- **depth + normal 을 둘 다** prior로 소비하고 **uncertainty를 BA weight** 로 씀. normal
  integration(Cao et al.)이 depth를 conditioning → **depth만으론 부족, normal도 필요**.
- 기본 estimator = **Metric3D-v2 Giant2**(depth+normal). `mpsfm/extraction/base.py` 에서
  DSINE / DepthPro / DepthAnythingV2 로 교체 가능 — **커스텀 estimator 주입 구조는 열려 있음**.

**fisheye/wide-FoV metric depth 모델 후보:**

| 모델 | depth | normal | 카메라 | fisheye/360 | 비고 |
|---|---|---|---|---|---|
| **UniK3D** (CVPR 2025, arXiv:2503.16591, `lpiccinelli-eth/unik3d`) | metric **pointmap** | pointmap에서 유도 | **예측**(intrinsic 불필요) | large-FoV/panoramic **SOTA** | spherical 표현. UniDepth 계보. **MP-SfM 통합 최적** |
| **Depth Any Camera (DAC)** (CVPR 2025, arXiv:2501.02464, `yuliangguo/depth_any_camera`) | metric | **없음** | intrinsic 필요 | fisheye+ERP zero-shot, Metric3D-v2/UniDepth 대비 최대 +50% | normal 별도 필요 (backbone iDisc/IDiscERP) |
| **Metric3D-v2** (MP-SfM 기본) | ✔ | ✔ | 핀홀(canonical) | **wide-FoV서 열화** | 전략①과 짝 |
| 최신/검증필요 | — | — | — | — | UniDAC(2603.27105), Fisheye3R(2603.28896), DepthFisheye(fine-tune), WideDepth 벤치(2605.24074 — "모든 mono 모델 FoV↑서 열화" 입증) |

> **normal이 병목**: DAC는 normal 없음, DSINE는 핀홀. **UniK3D는 metric pointmap을 주므로
> depth+normal을 한 모델에서**(local plane-fit) 얻을 수 있어 fisheye normal 확보의 가장 깔끔한 경로.

**통합 전략 (난이도순):**
1. **코드 변경 0** — fisheye를 perspective tile/cubemap으로 reproject → **stock MP-SfM +
   Metric3D-v2**. 각 가상 뷰가 핀홀이라 Metric3D-v2/DSINE 정상 동작. WideDepth가 보이듯 mono는
   FoV 커지면 망가지므로 시야를 잘라 핀홀에 가깝게 두는 게 오히려 유리. **먼저 시도.** 단점:
   tile seam, 뷰 수 증가.
2. **native fisheye depth(UniK3D/DAC) + MP-SfM에 fisheye 카메라 모델 추가** — depth-lift /
   normal-integration / forward-backward reproject가 전부 핀홀 unprojection 가정 → fisheye
   unprojection으로 고치는 코드 작업 필요. DAC는 normal 부재(보강 필요), UniK3D는 pointmap→normal.
3. **UniK3D pointmap을 통합 prior로** — 진짜 fisheye에 가장 정답(카메라까지 self-consistent)이나
   MP-SfM 인터페이스가 depth+normal map을 기대 → pointmap→(depth,normal) 어댑터 필요. 엔지니어링 최다.

> **함정**: MP-SfM은 prior **uncertainty calibration에 의존**(원논문 한계: 대부분 모델 over-confident).
> DAC/UniK3D의 uncertainty 출력이 불명확 → native fisheye depth 주입 시 weight 보정 실패 리스크.

---

## B. Dense + Novel-View — Gaussian Splatting 계열 (본론)

### B.1 ERP-native 3DGS (equirectangular 직접 입력)

가장 활발한 줄기. 공통 아이디어: EWA의 perspective 가정을 **구면 투영**으로 교체.

- **OmniGS** (Li et al., **WACV 2025**, arXiv:2404.03202) — 3D Gaussian을 **equirectangular
  screen space에 직접 splat** 하는 미분가능 omnidirectional rasterizer(GPU). 360 입력에서
  SOTA 화질 + 실시간. ERP-native GS의 레퍼런스.
- **ODGS** (Lee, Chung, Huh, K.M. Lee, **NeurIPS 2024**, arXiv:2410.20686) — 각 Gaussian에
  대해 **단위 구에 접하는 tangent plane** 을 정의하고 그 위에 표준 perspective 래스터라이즈
  후 합성. ERP에 perspective를 강제할 때의 왜곡을 기하적으로 회피. NeRF 대비 최적화/렌더
  **~100배 빠름**, roaming 대형 씬의 디테일 복원에 강함.
- **SC-OmniGS** (Huang, Chen, Li, Cheng, Braud, Zhao, Yeung, **ICLR 2025**, arXiv:2502.04734)
  — **self-calibrating**. 360 영상을 cubemap으로 쪼개지 않고 **구 전체로 다루며** 미분가능
  omnidirectional 카메라 모델로 **intrinsic + extrinsic pose + 3D Gaussian을 spherical
  photometric loss로 공동 최적화**. **노이즈 pose 또는 pose 없는** 상태, wide-baseline에서도
  복원. → Insta360 pose가 부정확하거나 없을 때 1순위 후보.
- **Seam360GS** (Shin et al., **ICCV 2025**, arXiv:2508.20080) — 실제 360 카메라의 **dual-lens
  stitching seam** 을 명시적으로 다뤄 이음매 없는 360 GS. Insta360 stitched 입력의 seam
  artifact가 거슬릴 때.
- **SPaGS** (Li et al., **Computer Graphics Forum 2025**) — spherical panorama용 fast/accurate
  3DGS.
- **360-GS** (arXiv:2402.00763) — **layout-guided**. 실내 roaming, **희소 파노라마** 입력에서
  layout prior + spherical projection으로 벽/바닥 같은 평면과 불안정 init을 보강. 입력 파노라마
  장수가 적을 때.
- **Spherical-GOF** (arXiv:2603.08503, 2026) / **CylinderSplat** (arXiv:2603.05882, 2026) —
  최신. geometry-aware panoramic Gaussian Opacity Field(표면/메시 지향), cylindrical triplane
  파노라마 NVS. *(매우 최신 — 세부는 직접 확인 권장)*

### B.2 Fisheye-native 3DGS (raw 어안 직접 입력 — 스티칭 회피)

- **Fisheye-GS** (Liao et al., 2024, arXiv:2409.04751) — fisheye **projection과 그 gradient를
  재계산** 한 경량·모듈식 GS. **undistortion 후 학습** 방식 대비 화질이 명확히 좋음(왜곡
  보정 시 주변부 손실 회피). 다른 효율적 3DGS 구현에 모듈로 끼워넣기 가능.
- **DirectFisheye-GS** (arXiv:2604.00648, 2026) — fisheye를 **native 입력**으로, cross-view
  joint optimization. Fisheye-GS의 후속 흐름. *(매우 최신)*
- **3DGUT** → [[3DGUT]] (Wu et al., **CVPR 2025**, NVIDIA, `nv-tlabs/3dgrut`). **Unscented
  Transform** 으로 fisheye/광각/distorted lens/rolling shutter/360 projection을 정확히 처리.
  벤더가 관리하는 성숙한 코드(gsplat·3dgrut)라 **실전 도입 난이도 측면에서 강력한 1순위**.
  본 vault [[Gsplat-Simple-Trainer-3DGUT-Recipes]] 에 즉시 시도 레시피 있음.

### B.3 Feed-forward / generalizable (per-scene 최적화 없이)

- **Splatter-360** (arXiv:2412.06250) — **generalizable** 360 GS. wide-baseline 파노라마
  입력→출력 end-to-end, 장면별 재학습 없이 GS 예측. 입력 뷰가 매우 적을 때.
- **PanSplat** — 4K 파노라마 feed-forward GS 합성.
- **Pose-Free Omnidirectional GS for 360 Video** (arXiv:2603.23324, 2026) — consistent depth
  prior로 360 **비디오**에서 pose 없이 GS. Insta360 워크스루 영상에 직결. *(매우 최신)*

### B.4 상용 end-to-end 참고
- **Insta360 × Splatica** 파트너십(2025): 360 영상 업로드 → 자동 3DGS 씬. "연구"는 아니지만
  Insta360→GS 파이프라인이 제품화되었다는 신호. 직접 통제·연구 목적이면 위 오픈 방법 권장.

---

## C. 추천 파이프라인 (시나리오별)

1. **빠르게 결과부터 / 기존 도구 재사용** → ERP를 cubemap로 reproject → COLMAP → vanilla
   [[3D Gaussian Splatting]]. 또는 **3DGUT**로 fisheye/distorted를 직접 먹이기(undistortion 불필요).
2. **stitched ERP를 그대로, pose도 신뢰 못 함** → **SC-OmniGS** (self-calibrating, pose-free).
3. **정확한 sparse+dense .ply가 먼저 필요(다른 MVS/메시와 공유)** → **SphereSfM** (COLMAP 기반
   SfM→MVS) → 그 point cloud로 ERP-native GS(**OmniGS/ODGS**) init.
4. **raw dual-fisheye 확보 가능, seam 싫음** → **Fisheye-GS / 3DGUT** 로 어안 직접.
5. **입력 파노라마가 희소(실내 몇 장)** → **360-GS**(layout prior) 또는 feed-forward
   **Splatter-360**.
6. **대규모 실내 매핑 + 메시** → **IM360**.

> 실무 팁: stitching seam·왜곡이 최종 화질 상한을 정한다. 가능하면 raw fisheye를 확보하고,
> ERP를 써야 하면 seam-aware(SC-OmniGS/Seam360GS)나 fisheye-native를 우선. 카메라 intrinsic이
> 불확실하면 self-calibrating 계열이 BA·GS를 둘 다 안정화한다.

---

## Sources

- ODGS — arXiv:2410.20686 (NeurIPS 2024). <https://arxiv.org/abs/2410.20686>
- OmniGS — arXiv:2404.03202 (WACV 2025). <https://arxiv.org/abs/2404.03202>
- SC-OmniGS — arXiv:2502.04734 (ICLR 2025), code `chenyingshu/sc-omnigs`. <https://arxiv.org/abs/2502.04734>
- Seam360GS — arXiv:2508.20080 (ICCV 2025). <https://arxiv.org/abs/2508.20080>
- SPaGS — Computer Graphics Forum 2025. <https://onlinelibrary.wiley.com/doi/10.1111/cgf.70171>
- 360-GS — arXiv:2402.00763, code `LeoDarcy/360GS`. <https://arxiv.org/abs/2402.00763>
- Splatter-360 — arXiv:2412.06250. <https://arxiv.org/abs/2412.06250>
- Fisheye-GS — arXiv:2409.04751. <https://arxiv.org/abs/2409.04751>
- 3DGUT — Wu et al., CVPR 2025, `nv-tlabs/3dgrut`. (→ [[3DGUT]])
- SphereSfM — GitHub `json87/SphereSfM` (COLMAP 기반 ERP SfM→MVS).
- IM360 — arXiv:2502.12545.
- 최신/검증필요: Spherical-GOF (2603.08503), CylinderSplat (2603.05882), DirectFisheye-GS (2604.00648), Pose-Free Omnidir GS (2603.23324).
- **fisheye depth (§A.6)**: UniK3D — arXiv:2503.16591 (CVPR 2025), `lpiccinelli-eth/unik3d`. <https://arxiv.org/abs/2503.16591>
- DAC (Depth Any Camera) — arXiv:2501.02464 (CVPR 2025), `yuliangguo/depth_any_camera`. <https://arxiv.org/abs/2501.02464>
- MP-SfM — `cvg/mpsfm` (핀홀 전용, 기본 Metric3D-v2 depth+normal). → [[MP-SfM]], [[Depth-Augmented-SfM]]
- fisheye depth 최신/검증필요: UniDAC (2603.27105), Fisheye3R (2603.28896), WideDepth 벤치 (2605.24074), DepthFisheye (CVM 2025).
- Insta360 × Splatica — <https://www.insta360.com/blog/enterprise/insta360-splatica-gaussian-splatting-partnership.html>

## Related Pages

- [[3DGUT]] — fisheye/360/distorted rasterizer (본 주제 핵심 연결)
- [[3D Gaussian Splatting]] · [[Gaussian Splatting Rasterizers]]
- [[Gsplat-Simple-Trainer-3DGUT-Recipes]] — 3DGUT 실전 레시피
- [[Depth-Augmented-SfM]] · [[Gaussian-Splatting-Point-Augmentation]]
