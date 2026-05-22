---
title: Gaussian Splatting under Challenging Input Conditions
type: research
status: reviewed
author: Claude
verifier: Claude (Codex fallback)
date: 2026-05-14
tags: [3DGS, robotics, SLAM, sparse-view, low-light, super-resolution, HDR, noise]
---

# Gaussian Splatting under Challenging Input Conditions

> **Coverage**: 큐레이팅된 survey. 로봇/SLAM 시나리오에서 자주 마주치는 두 가지
> 입력 열화 — (A) **moderate FoV + 제한된 view 다양성** (RealSense D455급
> ~85° HFOV, forward-facing 로봇 trajectory), (B) **낮은 화질** (저조도, 노이즈,
> 저해상도, HDR) — 에 대응하는 3DGS 연구 정리.
>
> Motion/defocus **blur**는 별도 문서 [[Gaussian-Splatting-Deblurring]] 참고.
>
> **"Real-time" 표기 규약**: inference rendering 기준 (저자 주장). Training 비용은 별개.

---

## Part A. Moderate FoV / 로봇 Trajectory 시나리오

### 문제 정의

RealSense D455급 카메라(~87° HFOV)를 로봇/드론에 장착해 사용하는 경우 vanilla 3DGS의
전제(다양한 시점, 충분한 parallax, 360° object-centric capture)가 깨진다:

1. **Forward-facing 단일 패스 trajectory** — 로봇이 앞으로 움직이며 촬영하면
   카메라 baseline이 광축 방향이라 parallax가 부족하다. 측면 방향 disparity가 약함.
2. **제한된 view overlap** — 카메라 회전이 적으면 같은 영역을 다양한 각도에서
   보기 어려움 → COLMAP/SfM correspondence 부족.
3. **Sparse view 효과** — 시간 sparsity는 키프레임 추출로 다루지만, 공간 sparsity는
   trajectory 자체로 결정됨.
4. **Depth uncertainty in far field** — D455의 active stereo는 **baseline 95mm + IR
   dot projector** 조합이라 멀어질수록 disparity 정밀도가 급감 (Intel 데이터시트 기준
   유효 거리 ~0.6–6m). FoV보다 baseline이 본질적 한계.

### A.1 RGB-D SLAM 계열 (RealSense-class 직접 활용)

| Method | 입력 | 특징 |
|---|---|---|
| **[[SplaTAM]]** | RGB-D | 단일 3DGS 표현으로 tracking + mapping. Silhouette/depth loss. |
| **[[MonoGS]]** (CVPR 2024 Highlight) | Monocular / RGB-D | 직접 3DGS 기반 monocular 트래킹(저자 주장: monocular SLAM 최초). Depth statistics 기반 densification. D455로 테스트. |
| **[[Gaussian-SLAM]]** | RGB-D | sub-map 기반 점진적 학습. |
| **[[GS-ICP SLAM]]** | RGB-D | tracking과 mapping decouple. monocular/RGB-D 양쪽. |
| **[[Photo-SLAM]]** | Monocular / RGB-D | ORB feature tracking + 3DGS mapping의 2-stage 구조 (MonoGS의 결합 트래킹과 대조). |
| **[[RTG-SLAM]]** | RGB-D | 대규모 실시간 재구성. |
| **[[Splat-SLAM]]** | RGB | global BA + 3DGS, RGB-only. |
| **[[CaRtGS]]** | RGB-D | computational alignment for real-time GS SLAM (RA-L). |
| **[[MGSO]]** | Monocular | photometric SLAM + 효율적 3DGS, real-time. |

**Survey**: [[3D Gaussian Splatting in Robotics A Survey]] (arXiv:2410.12262) — RGB-D /
RGB / Multi-sensor / Semantic SLAM 4갈래로 분류.

### A.2 로봇 플랫폼 + RealSense 실증 사례

- **[[LEGS]]** (Yu et al., arXiv:2409.18108)
  — **Fetch 모바일 로봇 + D455 + 좌우 ZED 2** 멀티카메라.
  - 핵심 발견: "offline SfM이 카메라간 correspondence 못 찾음" → 온라인 DROID-SLAM
    pose + known extrinsics로 모든 카메라 pose 계산.
  - Drift 방지: global BA every 150 keyframes, 30fps tracking 유지.
  - Language-embedded splats (LERF 대비 3.5× 빠른 training).

- **[[RT-GuIDE]]** (arXiv:2409.18122)
  — **Clearpath Jackal + D455(매핑) + Ouster OS1 LiDAR(상태추정)**.
  - Real-time information-driven exploration. Fisher information으로 next-best-view 선택.

### A.3 Sparse-View / Limited Parallax 대응 기법

좁은 trajectory의 본질적 문제는 **parallax 부족**. 이를 보완하는 일반 기법:

- **[[FSGS]]** (arXiv:2312.00451) — Few-Shot Gaussian Splatting.
  - **Virtual view 합성**으로 학습 중 parallax 효과 복제.
  - **Monocular depth prior** 정규화로 plausible 위치에 gaussian 배치 유도.
- **[[Depth-Regularized GS]]** (arXiv:2311.13398, GitHub robot0321/DepthRegularizedGS)
  - Pre-trained MDE의 dense depth로 floater 억제.
- **[[InstantSplat]]** — feed-forward geometric prior + 3DGS, 초 단위로 sparse view 재구성.
- **[[SPC-GS]]** (arXiv:2503.12535) — 실내 sparse input 전용. Scene-layout 기반 가우시안 초기화.
- **[[LM-Gaussian]]** (arXiv:2409.03456) — large model(MDE, diffusion) prior로 sparse 학습 보강.
- **[[DN-Splatter]]** (WACV 2025) — depth + normal prior 동시 사용. RGB-D 입력에 잘 맞음.
- **[[ProSplat]]** (arXiv:2506.07670) — feed-forward, wide-baseline sparse views 타겟.
- **[[SparseGrasp]]** (arXiv:2412.02140) — 로봇 grasping용, sparse-view 빠른 재구성(240s).
- **[[Next Best Sense]]** (arXiv:2410.04680) — FisherRF로 vision+touch next-best-view 선택.

### A.4 로봇 컨텍스트 특화

- **[[Splat-Nav]]** (arXiv:2403.02751) — 3DGS map 위 안전한 trajectory planning.
  Polytope corridor + B-spline. 로봇이 이미 만든 splat을 navigation에 활용.
- **[[Physically Embodied Gaussian Splatting]]** (arXiv:2406.10788) — Gaussian-Particle
  dual 표현. 물리 시뮬레이션 가능한 GS world model.
- **[[BAGS]]** (Bundle-Adjusting Gaussian Splatting) — robot perception coursework
  프로젝트지만 BA + 3DGS 패턴 참고.

### A.5 D455 시나리오 권장 스택 (Claude의 합성 권고)

> 본 절은 위 논문들을 종합한 **저자(Claude) 본인의 권장 조합**이며, 단일 출처의 결론이 아니다.
> 구체 시스템 통합 전에 각 컴포넌트는 원논문으로 재검증 권장.

1. **Tracking**: DROID-SLAM 외부 트래커 (LEGS 패턴) → pose 안정성 확보
2. **Mapping**: GS-ICP SLAM / SplaTAM / MonoGS — RGB-D 입력 그대로 활용
3. **Densification 안정화**: depth prior 정규화 (DN-Splatter / Depth-Regularized GS 아이디어)
4. **Far-field 부족**: 회전 패턴 trajectory 또는 ZED 같은 보조 카메라 (LEGS 패턴)
5. **Loop closure**: global BA를 별도로 돌리고 splat pose만 보정 (LEGS의 150 keyframes 패턴)

---

## Part B. 낮은 화질 (저조도 / 노이즈 / 저해상도 / HDR)

### B.1 저조도 / Raw / HDR

저조도 환경에서는 ISP 후처리된 sRGB가 정보 손실이 크다. RAW 14-bit 이미지를 직접
사용하거나 retinex 기반 분해로 노이즈/노출을 분리.

- **[[LE3D]]** (Jin et al., NeurIPS 2024, arXiv:2406.06216)
  - 노이즈 많은 RAW 이미지에서 직접 3DGS 학습. Multiple exposure 불필요.
  - **Cone Scatter Initialization**으로 저조도 SfM의 distant view 추정 부정확 보완.
  - SH → **Color MLP**로 RAW linear color space 표현.
  - 저자 보고: RawNeRF 대비 training time **1%**로 감소, 2K 해상도 기준 렌더링 FPS
    최대 **4,000×** 향상. Real-time rendering + HDR + refocus + tone mapping 가능.

- **[[HDRSplat]]** (Singh, Garg, Mitra — IIT Madras, BMVC 2024, arXiv:2407.16503)
  - 14-bit linear RAW에서 3DGS 학습. 어두운 영역 + 거의 포화된 밝은 영역 동시 추출.
  - Linear HDR space 손실 함수. 저자 보고: RawNeRF 대비 ~30× 빠른 학습 (≤15분/scene),
    ≥120fps 추론 (저자 주장 기준).

- **[[GaussHDR]]** — HDR Gaussian Splatting via unified 3D + 2D local tone mapping.

- **[[LL-Gaussian]]** (Sun et al., ACM MM 2025, arXiv:2504.10331) — Low-Light **sRGB**
  전용 (RAW 불필요). LLGIM(MVS 기반 초기 점군) + reflectance/illumination 분해 +
  diffusion prior 활용. 저자 보고: NeRF 대비 inference 2,000× 빠름, training 2%.

- **"Light 'em Up": Few-shot Low-light 3DGS** (arXiv:2604.24053, **2026 preprint**) —
  멀티스케일 explicit Retinex illumination decoupling. Few-shot + low-light 결합.

### B.2 노이즈 / Distractor 제거

- **[[Robust Gaussian Splatting]]** (arXiv:2404.04211)
  - blur(motion + defocus) + imperfect pose + color inconsistency 통합 처리.
  - 색일관성 보정 mechanism 포함. 화질 저하의 여러 요인을 한 프레임워크에서.

- **[[DenoiseSplat]]** (arXiv:2603.09291, **2026 preprint**) — feed-forward GS, noise-
  corrupted **픽셀** 입력 타겟. Gaussian/Poisson/speckle/salt-pepper noise 합성 벤치.

- **[[SpotLessSplats]]** (ACM TOG, arXiv:2406.20055) — pre-trained 일반 feature + robust
  optimization으로 **transient distractor**(움직이는 사람 등) 무시. "in the wild" 캡처에 강함.

- **[[DualSplat]]** (arXiv:2604.21631, **2026 preprint**) — pseudo-mask bootstrapping.
  **transient object와 reconstruction이 circular dependency**인 문제를 해결.
  SAM2 + photometric residual 결합.

- **[[Asymmetric Dual 3DGS]]** (arXiv:2506.03538) — Robust neural rendering "in the wild".

### B.3 저해상도 / Super-Resolution

LR 입력에서 HR novel view를 합성하거나, training 이미지가 LR이어도 sharp 3DGS를 얻는 문제.

- **[[SRGS]]** (arXiv:2404.10318) — Super-Resolution 3DGS. HR 공간 최적화 + sub-pixel
  cross-view constraint.
- **[[SuperGS]]** (arXiv:2410.02571) — latent feature field + gradient-guided splitting.
  LR 입력 → HR novel view.
- **[[GaussianSR-2D]]** (AAAI 2025, arXiv:2407.18046) — **2D** Gaussian splatting을
  활용한 arbitrary-scale **image** SR (3D 장면 SR 아님). 픽셀을 연속 gaussian field로.
- **[[GaussianSR-3D]]** (arXiv:2406.10111) — **3D** GS SR with 2D diffusion priors.
  (이름이 같지만 별개 논문 — 인용 시 항상 2D/3D 명시.)
- **[[SplatSuRe]]** — selective, geometry-aware SR으로 multi-view 일관성 확보.

### B.4 일반 보조 prior (저화질 입력 보완에 두루 쓰임)

- **Monocular depth prior** (Depth-Anything V2 등) — 노이즈/sparse view 보강.
- **2D diffusion prior** — texture hallucination, SR.
- **Optical flow / event stream** — motion 정보 보강 (DiET-GS 참고: [[Gaussian-Splatting-Deblurring]]).

---

## Comparison: 어떤 문제에 어떤 방법?

| 입력 조건 | 첫 시도 후보 | 백업 / 보강 |
|---|---|---|
| 좁은 forward trajectory + 충분한 view 수 | MonoGS / GS-ICP SLAM (RGB-D) | depth prior 정규화 추가 |
| Sparse view (수~수십 장) + parallax 부족 | FSGS, InstantSplat | DN-Splatter (depth+normal) |
| 멀티카메라 mobile robot (D455 + 측면) | LEGS 패턴 (DROID + global BA + extrinsics) | RT-GuIDE의 active selection |
| 저조도 / 노이즈 (RAW 사용 가능) | LE3D, HDRSplat | Color MLP, Cone Scatter init |
| 저조도 + sparse view | "Light 'em Up" (Retinex + few-shot) | LL-Gaussian |
| 픽셀 노이즈 (sRGB) | DenoiseSplat, Robust GS | — |
| Transient distractor (움직이는 사람/물체) | SpotLessSplats, DualSplat | Asymmetric Dual 3DGS |
| 저해상도 입력 → HR rendering | SRGS, SuperGS | GaussianSR(3D) with 2D diffusion |
| Motion / defocus blur | [[Gaussian-Splatting-Deblurring]] 참고 | — |

---

## Key Insights

1. **로봇 trajectory + moderate FoV의 핵심 병목은 SfM의 부족한 correspondence와
   forward-baseline parallax 부족**. 해결책은 (a) 외부 tracker(DROID-SLAM 등)로 pose를
   풀고, (b) depth prior로 gaussian 배치를 정규화, (c) 가능한 한 측면 카메라 추가.

2. **RGB-D 입력은 ill-posedness를 크게 줄인다.** D455의 active stereo depth는
   indoor 6m 이내에서 잘 동작하므로 SplaTAM/GS-ICP 계열에 자연스럽다. RGB-only는
   monocular depth prior 의존도 높음.

3. **저화질 입력은 표현 공간 자체를 바꿔야 효과 큼.** LE3D/HDRSplat이 RAW linear 공간에서
   학습하는 이유. sRGB로 컨버트된 후엔 노이즈 + 정보 손실이 이미 박혀 있어 후처리만으로
   복구 어려움.

4. **"Robust GS"는 통합 접근을 시도 중.** Robust Gaussian Splatting, SpotLessSplats,
   Asymmetric Dual 3DGS 모두 blur+pose+color+transient를 함께 다룸. 실제 로봇 데이터처럼
   여러 열화가 섞이는 시나리오에 적합.

5. **Survey**: [[3D Gaussian Splatting in Robotics A Survey]] (arXiv:2410.12262)와
   [MrNeRF awesome-3DGS list](https://mrnerf.github.io/awesome-3D-gaussian-splatting/)가
   추적용으로 유용.

---

## Open Questions

- D455 같은 active stereo의 depth noise가 GS SLAM에 미치는 영향은 정량적으로 어디까지?
  Outdoor / 표면 반사가 강한 floor에선 depth가 누락되는데 그때 fallback은?
- 조명이 변하는 시나리오 (외부 조도 vs 실내 형광등 혼합)에서 색 일관성
  처리(Robust GS의 color inconsistency 모듈)가 효과적인가?
- RAW 캡처가 불가능한 운영 환경에서, sRGB + LL-Gaussian 같은
  enhancement-during-training 방식이 RAW 기반 LE3D/HDRSplat의 차선책으로 충분한가?

---

## Sources

### Robot SLAM with 3DGS

- Matsuki et al. **Gaussian Splatting SLAM (MonoGS)**, CVPR 2024 (Highlight, Best Demo).
  [Project](https://rmurai.co.uk/projects/GaussianSplattingSLAM/) ·
  [Code](https://github.com/muskie82/MonoGS)
- Keetha et al. **SplaTAM: Splat, Track & Map 3D Gaussians for Dense RGB-D SLAM**.
  [Project](https://spla-tam.github.io/)
- Yugay et al. **Gaussian-SLAM: Photo-realistic Dense SLAM**.
  [OpenReview](https://openreview.net/forum?id=sbkKi8snqH)
- **GS-ICP SLAM** / **Photo-SLAM** / **RTG-SLAM** — see survey.
- **Splat-SLAM: Globally Optimized RGB-only SLAM**, arXiv:2405.16544.
  [HTML](https://arxiv.org/html/2405.16544v1)
- Feng et al. **CaRtGS: Computational Alignment for Real-Time GS SLAM**, RA-L.
  [Code](https://github.com/DapengFeng/cartgs)
- **MGSO: Monocular Real-time Photometric SLAM with Efficient 3DGS**, arXiv:2409.13055.
  [HTML](https://arxiv.org/html/2409.13055v3)
- **RP-SLAM: Real-time Photorealistic SLAM with Efficient 3DGS**, arXiv:2412.09868.
  [HTML](https://arxiv.org/html/2412.09868v1)
- Zhu et al. **3D Gaussian Splatting in Robotics: A Survey**, arXiv:2410.12262.
  [HTML](https://arxiv.org/html/2410.12262v2)
- [Awesome NeRF and 3DGS SLAM (3D-Vision-World)](https://github.com/3D-Vision-World/awesome-NeRF-and-3DGS-SLAM)

### Mobile Robot + RealSense

- Yu et al. **LEGS: Language-Embedded Gaussian Splats**, arXiv:2409.18108. (Fetch + D455)
  [HTML](https://arxiv.org/html/2409.18108)
- **RT-GuIDE: Real-Time GS for Information-Driven Exploration**, arXiv:2409.18122.
  (Jackal + D455 + Ouster) [HTML](https://arxiv.org/html/2409.18122v1)

### Sparse-View / Few-Shot / Depth Prior

- Zhu et al. **FSGS: Real-Time Few-shot View Synthesis using GS**, arXiv:2312.00451.
  [HTML](https://arxiv.org/html/2312.00451)
- Chung et al. **Depth-Regularized Optimization for 3DGS in Few-Shot**, arXiv:2311.13398.
  [Code](https://github.com/robot0321/DepthRegularizedGS)
- **InstantSplat: Sparse-view GS in Seconds**.
  [Project](https://instantsplat.github.io/)
- **SPC-GS: Indoor Open-World from Sparse Inputs**, arXiv:2503.12535.
  [HTML](https://arxiv.org/html/2503.12535)
- **LM-Gaussian: Boost Sparse-view GS with Large Model Priors**, arXiv:2409.03456.
  [HTML](https://arxiv.org/html/2409.03456v2)
- Turkulainen et al. **DN-Splatter: Depth and Normal Priors for GS and Meshing**,
  WACV 2025.
  [PDF](https://openaccess.thecvf.com/content/WACV2025/papers/Turkulainen_DN-Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing_WACV_2025_paper.pdf)
- **ProSplat: Feed-Forward 3DGS for Wide-Baseline Sparse Views**, arXiv:2506.07670.
- **SparseGrasp: Robotic Grasping via Sparse-View Semantic GS**, arXiv:2412.02140.
- **Next Best Sense: Vision+Touch with FisherRF for 3DGS**, arXiv:2410.04680.

### Robot Navigation / Embodied

- Chen et al. **Splat-Nav: Safe Real-Time Robot Navigation in GS Maps**, arXiv:2403.02751.
  [HTML](https://arxiv.org/html/2403.02751v1)
- **Physically Embodied Gaussian Splatting**, arXiv:2406.10788.
  [Project](https://embodied-gaussians.github.io/)

### Low-Light / Raw / HDR

- Jin et al. **LE3D: Lighting Every Darkness with 3DGS**, **NeurIPS 2024**.
  [arXiv:2406.06216](https://arxiv.org/abs/2406.06216) ·
  [Code](https://github.com/Srameo/LE3D)
- Singh, Garg, Mitra (IIT Madras). **HDRSplat: GS for HDR 3D Reconstruction from
  Raw Images**, **BMVC 2024**.
  [arXiv:2407.16503](https://arxiv.org/abs/2407.16503) ·
  [Project](https://aryan-garg.github.io/hdrsplat/) ·
  [Code](https://github.com/shreyesss/HDRSplat)
- **GaussHDR: HDR GS via Unified 3D and 2D Local Tone Mapping**.
  [Project](https://liujf1226.github.io/GaussHDR/)
- Sun et al. **LL-Gaussian: Low-Light Scene Reconstruction and Enhancement**,
  **ACM MM 2025** ([DOI:10.1145/3746027.3755375](https://doi.org/10.1145/3746027.3755375)).
  [arXiv:2504.10331](https://arxiv.org/abs/2504.10331) ·
  [Project](https://sunhao242.github.io/LL-Gaussian_web.github.io/)
- **Light 'em Up: Few-Shot Low-Light 3DGS with Retinex Decoupling**,
  arXiv:2604.24053 (2026 preprint).

### Robust / Noise / Distractor

- **Robust Gaussian Splatting**, arXiv:2404.04211. (blur + pose + color)
  [HTML](https://arxiv.org/html/2404.04211v1)
- Sabour et al. **SpotLessSplats: Ignoring Distractors in 3DGS**, ACM TOG / arXiv:2406.20055.
  [PDF](https://arxiv.org/pdf/2406.20055)
- **DenoiseSplat: Feed-Forward GS for Noisy 3D**, arXiv:2603.09291 (2026 preprint).
- **DualSplat: Robust 3DGS via Pseudo-Mask Bootstrapping**, arXiv:2604.21631 (2026 preprint).
- **Asymmetric Dual 3DGS for Robust In-the-Wild Rendering**, arXiv:2506.03538.

### Super-Resolution

- **SRGS: Super-Resolution 3DGS**, arXiv:2404.10318.
- **SuperGS: SR 3DGS via Latent Feature Field**, arXiv:2410.02571.
- **GaussianSR-2D: High Fidelity 2D Gaussian Splatting for Arbitrary-Scale Image SR**,
  AAAI 2025 / arXiv:2407.18046. (2D image SR — 3D scene SR 아님)
- **GaussianSR-3D: 3D Gaussian Super-Resolution with 2D Diffusion Priors**,
  arXiv:2406.10111. (3D scene SR — 위와 별개 논문, 같은 약명에 주의)
- **SplatSuRe: Selective Super-Resolution for Multi-view Consistent 3DGS**.
  [Project](https://splatsure.github.io/)

---

## Related Wiki Pages

- [[Gaussian-Splatting-Deblurring]] — motion/defocus blur 전용 (별도 문서)
- [[Gaussian-Splatting-Floater-Removal]] — floater 원인과 제거 방법 카테고리별 정리
- [[3D Gaussian Splatting]] — 기본 표현
- [[SLAM]] · [[RGB-D]] · [[RealSense]]

---

## Verification

Claude self-verification 완료 (Codex fallback, 2026-05-14) →
[[Gaussian-Splatting-Robust-Input-verification]] (`90_Verification/Gaussian-Splatting-Robust-Input-verification.md`)

**Fallback 사유**: Codex 사용량 한도 초과 (오후 14:13 KST 리셋). `wiki/CLAUDE.md`의
"Verification Rules > Fallback" 규정에 따라 Claude가 직접 같은 체크리스트로 검증.

**적용된 수정 (v2)**:
- LE3D **NeurIPS 2024** venue 추가, "99×" → "training time 1%, FPS 4,000×"로 교정
- HDRSplat 저자(Singh, Garg, Mitra — IIT Madras) + project page 추가
- LL-Gaussian **ACM MM 2025** venue + project page 추가
- 2026-Q1/Q2 arXiv ID들(2603/2604.x)을 "2026 preprint"로 명시
- Part A.5 "권장 스택"을 Claude의 합성 권고로 명시
- "narrow FoV → far depth" → baseline 95mm 한계로 재서술
- MonoGS "최초의 monocular 3DGS SLAM" → "저자 주장" 표기
- ORB-SLAM3 mention 제거, Photo-SLAM은 "ORB feature tracking + 3DGS mapping" 명시
- GaussianSR 동명이인 논문 → GaussianSR-2D / GaussianSR-3D로 명시 분리
- Distractor vs 픽셀 노이즈 행을 Comparison Table에서 분리

**적용된 수정 (v3, 2026-05-14)**:
- 회사/제품 특화 컨텍스트(Pennybot, bear_vslam) 전면 제거 — 본 vault는
  general knowledge 전용. 관련 stub `04_Projects/Pennybot/`도 삭제.

**남은 한계**:
- `[[...]]` 위키링크 일부 미해결 (`[[RGB-D]]`, `[[RealSense]]` 등). 추후 stub 생성.
- 정량 비교(PSNR/LPIPS/training time)는 원논문 표 직접 확인 아닌 abstract/문서 기준.
- Codex 정식 검증은 한도 리셋 후 별도로 한 번 더 돌리면 신뢰도↑.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2023_FSGS_Real-Time_Few-shot_View_Synthesis_using_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2023_FSGS_Real-Time_Few-shot_View_Synthesis_using_Gaussian_Splatting.pdf) — arXiv:2312.00451 · [요약](../../01_Sources/Notes/2023_FSGS_Real-Time_Few-shot_View_Synthesis_using_Gaussian_Splatting.md)
- [2024_3D_Gaussian_Splatting_in_Robotics_A_Survey.pdf](../../01_Sources/PDFs/2024_3D_Gaussian_Splatting_in_Robotics_A_Survey.pdf) — arXiv:2410.12262 · [요약](../../01_Sources/Notes/2024_3D_Gaussian_Splatting_in_Robotics_A_Survey.md)
- [2024_HDRSplat_Gaussian_Splatting_for_High_Dynamic_Range_3D_Scene_Reconstruction_from_Raw_Images.pdf](../../01_Sources/PDFs/2024_HDRSplat_Gaussian_Splatting_for_High_Dynamic_Range_3D_Scene_Reconstruction_from_Raw_Images.pdf) — arXiv:2407.16503 · [요약](../../01_Sources/Notes/2024_HDRSplat_Gaussian_Splatting_for_High_Dynamic_Range_3D_Scene_Reconstruction_from_Raw_Images.md)
- [2024_LEGS_Language-Embedded_Gaussian_Splats.pdf](../../01_Sources/PDFs/2024_LEGS_Language-Embedded_Gaussian_Splats.pdf) — arXiv:2409.18108 · [요약](../../01_Sources/Notes/2024_LEGS_Language-Embedded_Gaussian_Splats.md)
- [2024_LM-Gaussian_Boost_Sparse-view_3D_Gaussian_Splatting_with_Large_Model_Priors.pdf](../../01_Sources/PDFs/2024_LM-Gaussian_Boost_Sparse-view_3D_Gaussian_Splatting_with_Large_Model_Priors.pdf) — arXiv:2409.03456 · [요약](../../01_Sources/Notes/2024_LM-Gaussian_Boost_Sparse-view_3D_Gaussian_Splatting_with_Large_Model_Priors.md)
- [2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.pdf](../../01_Sources/PDFs/2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.pdf) — arXiv:2406.06216 · [요약](../../01_Sources/Notes/2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.md)
- [2024_MGSO_Monocular_Real-time_Photometric_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_MGSO_Monocular_Real-time_Photometric_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf) — arXiv:2409.13055 · [요약](../../01_Sources/Notes/2024_MGSO_Monocular_Real-time_Photometric_SLAM_with_Efficient_3D_Gaussian_Splatting.md)
- [2024_RP-SLAM_Real-time_Photorealistic_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_RP-SLAM_Real-time_Photorealistic_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf) — arXiv:2412.09868 · [요약](../../01_Sources/Notes/2024_RP-SLAM_Real-time_Photorealistic_SLAM_with_Efficient_3D_Gaussian_Splatting.md)
- [2024_RT-GuIDE_Real-Time_Gaussian_Splatting_for_Information-Driven_Exploration.pdf](../../01_Sources/PDFs/2024_RT-GuIDE_Real-Time_Gaussian_Splatting_for_Information-Driven_Exploration.pdf) — arXiv:2409.18122 · [요약](../../01_Sources/Notes/2024_RT-GuIDE_Real-Time_Gaussian_Splatting_for_Information-Driven_Exploration.md)
- [2024_Robust_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_Robust_Gaussian_Splatting.pdf) — arXiv:2404.04211 · [요약](../../01_Sources/Notes/2024_Robust_Gaussian_Splatting.md)
- [2024_Splat-Nav_Safe_Real-Time_Robot_Navigation_in_Gaussian_Splatting_Maps.pdf](../../01_Sources/PDFs/2024_Splat-Nav_Safe_Real-Time_Robot_Navigation_in_Gaussian_Splatting_Maps.pdf) — arXiv:2403.02751 · [요약](../../01_Sources/Notes/2024_Splat-Nav_Safe_Real-Time_Robot_Navigation_in_Gaussian_Splatting_Maps.md)
- [2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.pdf](../../01_Sources/PDFs/2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.pdf) — arXiv:2405.16544 · [요약](../../01_Sources/Notes/2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.md)
- [2024_SpotlessSplats_Ignoring_Distractors_in_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_SpotlessSplats_Ignoring_Distractors_in_3D_Gaussian_Splatting.pdf) — arXiv:2406.20055 · [요약](../../01_Sources/Notes/2024_SpotlessSplats_Ignoring_Distractors_in_3D_Gaussian_Splatting.md)
- [2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.pdf](../../01_Sources/PDFs/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.pdf) — CVF · [요약](../../01_Sources/Notes/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.md)
- [2025_LL-Gaussian_Low-Light_Scene_Reconstruction_and_Enhancement.pdf](../../01_Sources/PDFs/2025_LL-Gaussian_Low-Light_Scene_Reconstruction_and_Enhancement.pdf) — arXiv:2504.10331 · [요약](../../01_Sources/Notes/2025_LL-Gaussian_Low-Light_Scene_Reconstruction_and_Enhancement.md)
- [2025_SPC-GS_Gaussian_Splatting_with_Semantic-Prompt_Consistency_for_Indoor_Open-World_Free-view.pdf](../../01_Sources/PDFs/2025_SPC-GS_Gaussian_Splatting_with_Semantic-Prompt_Consistency_for_Indoor_Open-World_Free-view.pdf) — arXiv:2503.12535 · [요약](../../01_Sources/Notes/2025_SPC-GS_Gaussian_Splatting_with_Semantic-Prompt_Consistency_for_Indoor_Open-World_Free-view.md)
