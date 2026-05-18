---
title: Gaussian Splatting Deblurring
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-13
tags: [3DGS, deblurring, motion-blur, defocus-blur, novel-view-synthesis]
---

# Gaussian Splatting Deblurring

> **Coverage**: 큐레이팅된 survey이며 exhaustive하지 않음. 2024-01 ~ 2025-10 사이의
> 대표 논문 위주. 본문의 기법 설명은 각 논문 abstract/method section 기준이며,
> 정량 비교는 저자 보고치 — 직접 재현/벤치마크는 아님.
>
> **"Real-time" 표기 규약**: 본 문서에서 "real-time"은 *inference rendering* 만을
> 가리킨다 (저자 주장 기준). Training/optimization 비용은 별개이며,
> trajectory 적분이나 BA를 사용하는 방법들은 training이 vanilla 3DGS보다 느림.

## Summary

3D Gaussian Splatting (3DGS) 입력 이미지가 흐릴 때(motion blur / defocus blur)
재구성 품질이 급격히 떨어진다. SfM 카메라 포즈 추정 자체가 부정확해지고,
densification이 잘못된 위치에 가우시안을 생성하기 때문이다. 2024년 초부터
"blurry 입력 → sharp 3DGS" 문제를 푸는 연구가 빠르게 누적되고 있으며,
크게 **(1) blur kernel 학습 (per-Gaussian MLP)**, **(2) physical image
formation 모델링 (exposure-time camera trajectory + bundle adjustment)**,
**(3) finite-aperture / thin-lens 모델 (defocus 전용)**, **(4) auxiliary
sensor / prior (event camera, diffusion)** 의 네 갈래로 분류된다.

---

## Problem Setup

흐린 입력 이미지 $B$는 sharp latent image $I$에 blur kernel $k$가 적용된 결과로 모델링된다:

- **Motion blur**: 노출 시간 $[t_0, t_1]$ 동안 카메라(또는 object)가 움직여
  여러 sharp frame이 적분된 형태. $B = \frac{1}{N}\sum_{i=1}^N I(P_i)$,
  $P_i$는 노출 중 카메라 포즈.
- **Defocus blur**: thin-lens 모델에서 focal plane 외 픽셀이
  circle-of-confusion(CoC) 반지름만큼 퍼짐. CoC $\propto |1/z_o - 1/f|$.

흐린 입력에서 vanilla 3DGS를 학습하면:
1. SfM(COLMAP) 포즈가 noisy → 초기 점군이 부정확
2. densification이 blur 영역에서 noisy gaussian을 과다 생성
3. rendering 결과도 blur를 그대로 흉내내 sharp scene을 못 얻음

---

## Method Taxonomy

### 1. Per-Gaussian Blur Kernel Learning (MLP-based)

가우시안의 covariance/위치를 학습 가능한 offset으로 수정해 blur를 흉내내는 방식.
훈련 시에만 blur를 시뮬레이트하고, inference에서는 offset을 0으로 두어 sharp 렌더링을 얻는다.

- **[[Deblurring 3D Gaussian Splatting]]** (Lee et al., ECCV 2024, arXiv:2401.00834)
  - Per-Gaussian MLP가 `(position, rotation, scale, view_dir)`을 입력으로 받아
    rotation/scale offset을 출력. element-wise 곱으로 가우시안 covariance를 변형.
  - Blur 영역에서 covariance를 키워 blur를 흉내내고, 추론 시 원본 covariance 사용.
  - **Sparse point cloud 보완**: K-NN 기반 보조점 추가 + depth-aware pruning으로
    blurry SfM의 부족한 초기점 문제 완화.
  - 3DGS 위에 deblurring을 얹은 초기 사례 중 하나 (저자는 "real-time defocus
    deblurring framework for 3DGS"로 주장).
  - **장점**: inference 시 실시간 렌더링 유지 (저자 주장). defocus/motion 양쪽 적용 가능.
  - **한계**: blur kernel을 학습된 offset으로만 흉내내므로 심한 motion blur나 큰
    카메라 trajectory 변화는 충분히 표현 못 함.

### 2. Physical Image Formation + Camera Trajectory

노출 시간 동안의 카메라 trajectory를 명시적으로 모델링하고, 그에 따른 sharp
rendering들을 평균해 blurry render를 합성. 이를 입력 blurry image와 비교해
gaussian + camera pose를 jointly 최적화 (bundle adjustment).

- **[[BAD-Gaussians]]** (Bundle Adjusted Deblur Gaussian Splatting, Zhao et al., arXiv:2403.11831)
  - 명시적 Gaussian 표현 + 부정확한 camera pose 가정.
  - 노출 시간 내 camera motion trajectory를 학습 변수로 두고 sharp 가우시안과
    함께 jointly optimize (bundle adjustment).
  - 저자는 inference 시 실시간 렌더링 + 합성/실제 데이터셋에서 prior deblur NeRF
    대비 우수한 렌더 품질을 보고 (정확한 PSNR/LPIPS는 논문 참조).

- **[[DeblurGS]]** (Oh et al., arXiv:2404.11358)
  - 각 blurry 관측마다 **6-DoF camera motion**을 추정 후 blurry rendering을 합성.
  - **Gaussian Densification Annealing**: 학습 초기 camera motion 추정이 부정확할 때
    잘못된 위치에 가우시안이 생성되는 것을 막기 위해 densification threshold를
    점진적으로 완화. 심한 blur에 의한 SfM pose noise도 robust하게 처리.

- **Deblur-GS** (Chen & Liu, ACM I3D 2024, DOI 10.1145/3651301) — 별개 논문.
  비슷한 motion blur trajectory 모델링. 이름이 DeblurGS(Oh et al.)와 매우 비슷해 혼동 주의.

- **3DGS + Camera Pose Joint Optimization via Low-pass Filter**
  (Canadian CAI 2025) — blurry multi-view에서 low-pass filtering으로 joint opt.

### 3. Finite-Aperture / Thin-Lens (Defocus 전용)

Pinhole 모델 대신 thin-lens 모델로 defocus blur를 물리적으로 표현.

- **[[DOF-GS]]** (Wang, Chakravarthula, Chen, CVPR 2025, arXiv:2405.17351)
  - **Finite-aperture camera model**: focal length, aperture diameter, focal distance를
    학습 파라미터로 둠. Circle-of-Confusion 반지름 $R_{coc} = \frac{1}{2}Q|1/z_o - 1/f|$.
  - **Differentiable defocus rendering**: 2D-projected gaussian을 CoC 비례 isotropic
    Gaussian kernel과 convolve. 두 gaussian의 convolution은 또 가우시안이라
    수학적으로 자연스럽고 미분 가능.
  - **두 가지 rendering pass**: (a) defocused (training 매칭) (b) all-in-focus (aperture=0).
  - **In-Focus Localization Network**: CoC map을 guide로 sharp 영역 mask 예측 →
    target supervision으로 defocus inconsistency 완화.
  - Post-capture refocusing + blur removal + adjustable DoF 효과 동시 제공.

- **[[DoF-Gaussian]]** (arXiv:2503.00746) — 유사한 lens-based imaging 모델,
  learnable aperture/focus distance + per-scene depth prior 조정.

- **DTGS** (Dai et al., 2025) — Defocus-Tolerant View Synthesis (Wiley CAVW).
  defocus blurry input에서 robust 재구성.

### 4. Auxiliary Sensor & Generative Prior

- **[[DiET-GS]]** (Lee & Lee, CVPR 2025, arXiv:2503.24210)
  - **Event camera + diffusion prior** 결합. blur-free event stream의 마이크로초
    temporal resolution을 활용.
  - 2-stage training: (1) Event Double Integral (EDI) 제약으로 3DGS를 정확한 color로
    학습 (2) diffusion prior로 edge detail 향상.
  - Synthetic + real-world에서 색 정확도와 detail 양쪽 개선.

### 5. Dynamic / Multi-Blur 확장

- **[[BARD-GS]]** (Lu et al., CVPR 2025) — **Blur-Aware Reconstruction of Dynamic Scenes**.
  - Stage 1: **카메라 motion deblur** — 노출 중 카메라 trajectory 모델링.
  - Stage 2: **object motion deblur** — 각 노출 동안 3D Gaussian의 deformation field로
    object 궤적 모델링.
  - 카메라 motion blur와 object motion blur를 명시적으로 분해해 stage별로 처리하는 접근.

- **[[Deblur4DGS]]** (arXiv:2412.06424) — blurry monocular video에서 4D Gaussian
  Splatting 학습. 노출 시간 내 dynamic representation을 exposure time estimation으로
  치환.

- **Unified 3DGS for Motion + Defocus Blur Reconstruction**
  (ScienceDirect 2025) — 두 blur 타입을 통합 파이프라인에서 처리.

### 6. Extreme / Recent (late 2025)

- **GeMS** (arXiv:2508.14682) — Efficient 3DGS for Extreme Motion Blur. 극심한
  motion blur 시나리오 타겟.
- **BSGS** (arXiv:2510.12493) — Bi-stage 3DGS. space-time bi-stage optimization으로
  densification threshold를 동적 조정해 blur 영역의 premature noisy gaussian 방지.
- **GS-MSDR** (MDPI Sensors 2025) — multi-scale deblurring + super-resolution 통합.

---

## Comparison Table

"Real-Time Render"는 **inference 렌더링** 기준 (저자 주장). Training 비용은 별개로,
trajectory 적분 / BA 계열은 vanilla 3DGS보다 느리다.

| Method | Year/Venue | Blur Type | Approach | Pose Robustness | Real-Time Render (claimed) |
|---|---|---|---|---|---|
| Deblurring 3DGS | ECCV 2024 | motion + defocus | Per-Gaussian MLP offset (defocus 강점) | medium | yes |
| BAD-Gaussians | 2024 arXiv | motion | Trajectory + BA | high | yes |
| DeblurGS | 2024 arXiv | motion | 6-DoF + densification annealing | high (noisy SfM) | yes |
| DOF-GS | CVPR 2025 | defocus | Thin-lens + CoC + dual render | n/a | yes |
| DoF-Gaussian | 2025 arXiv | defocus | Lens model + depth prior | n/a | yes |
| DiET-GS | CVPR 2025 | motion | Event + diffusion prior, 2-stage | medium | yes |
| BARD-GS | CVPR 2025 | motion (dynamic) | Cam trajectory + deformation | medium | yes |
| Deblur4DGS | 2024 arXiv | motion (4D video) | Exposure time estimation | medium | yes |
| GeMS | 2025 arXiv | extreme motion | Efficient pipeline | high | yes |
| BSGS | 2025 arXiv | camera motion | Bi-stage densification | high | yes |

---

## Key Insights

1. **대부분의 방법이 "blurry render = forward blur model(sharp 3DGS)" 형식의 손실을 사용**.
   차이는 forward blur model을 어떻게 만드는가 — 학습된 covariance offset(MLP),
   exposure trajectory 적분, thin-lens convolution. 단, DiET-GS처럼 외부 prior
   (event stream, diffusion)를 추가 supervision으로 쓰는 방법은 순수 forward 모델
   계열과 결이 다르다.

2. **Pose / densification은 강하게 결합되어 있다.** 심한 blur는 SfM 포즈를 망가뜨리고,
   잘못된 포즈는 densification이 noisy gaussian을 만들게 한다. DeblurGS의 annealing,
   BSGS의 bi-stage가 이 문제에 직접 대응.

3. **Defocus와 motion blur는 근본적으로 다르다.** Defocus는 thin-lens 물리식으로
   convolution이 깔끔하게 떨어지지만(가우시안끼리), motion은 시간 적분이라 trajectory
   parameterization이 필요. 두 blur가 섞이면 통합 모델(예: Unified 3DGS, Deblurring 3DGS)이
   필요.

4. **Auxiliary signal이 점점 중요해진다.** Event camera, diffusion prior(DiET-GS)
   등이 ill-posed 문제를 보강. (IMU 활용은 SLAM 쪽에서 일반적이지만, 본 survey의
   3DGS deblurring 논문 목록에서는 직접적 사례 미확인.)

5. **Dynamic scene으로 확장이 진행 중.** BARD-GS, Deblur4DGS가 정적 가정을 깸.

---

## Open Questions

- 심한 카메라 blur + 큰 dynamic motion이 동시에 있을 때 어떤 방법이 가장 robust한가?
- Event camera 없이 diffusion prior만으로 어디까지 가능한가? (DiET-GS의 두 component ablation)
- **Training/optimization** 비용 측면에서 BAD-Gaussians 계열 trajectory 최적화는
  vanilla 3DGS 대비 얼마나 느린가? (렌더링은 실시간이지만 training은 별도)
- Robot SLAM 응용 시 [[3D Gaussian Splatting]] 기반 deblurring의 online/incremental
  변형이 존재하는가? (대부분 offline batch BA)

---

## Related Concepts

- [[3D Gaussian Splatting]] — 기본 표현
- [[NeRF Deblurring]] — 선행 연구 (Deblur-NeRF, BAD-NeRF, DP-NeRF, E-NeRF)
- [[Bundle Adjustment]] — BAD-Gaussians, DeblurGS의 핵심 기법
- [[Event Cameras]] — DiET-GS auxiliary signal
- [[Diffusion Priors for 3D]] — DiET-GS stage 2
- [[Depth of Field]] / [[Thin-Lens Model]] — DOF-GS, DoF-Gaussian
- [[SLAM]] — robot application에서의 활용 가능성

---

## Sources

### Foundational Papers (2024)

- Lee et al. **Deblurring 3D Gaussian Splatting**, ECCV 2024.
  [arXiv:2401.00834](https://arxiv.org/abs/2401.00834) ·
  [Project page](https://benhenryl.github.io/Deblurring-3D-Gaussian-Splatting/)
- Zhao et al. **BAD-Gaussians: Bundle Adjusted Deblur Gaussian Splatting**, arXiv 2024.
  [arXiv:2403.11831](https://arxiv.org/abs/2403.11831)
- Oh et al. **DeblurGS: Gaussian Splatting for Camera Motion Blur**, arXiv 2024.
  [arXiv:2404.11358](https://arxiv.org/abs/2404.11358)
- Chen & Liu. **Deblur-GS: 3D Gaussian Splatting from Camera Motion Blurred Images**,
  ACM I3D 2024 (Proc. ACM Comput. Graph. Interact. Tech.).
  [DOI:10.1145/3651301](https://doi.org/10.1145/3651301) ·
  [Semantic Scholar](https://www.semanticscholar.org/paper/Deblur-GS:-3D-Gaussian-Splatting-from-Camera-Motion-Chen-Liu/663f90827c594fbd8040951c68409ac59bcf696a)

### Defocus / DoF

- Wang, Chakravarthula, Chen. **DOF-GS: Adjustable Depth-of-Field 3D Gaussian
  Splatting for Post-Capture Refocusing, Defocus Rendering and Blur Removal**,
  CVPR 2025. [arXiv:2405.17351](https://arxiv.org/html/2405.17351) ·
  [CVF](https://openaccess.thecvf.com/content/CVPR2025/papers/Wang_DOF-GS_Adjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus_CVPR_2025_paper.pdf) ·
  [Code](https://github.com/rongduo/DOFGS_implementation)
- **DoF-Gaussian: Controllable Depth-of-Field for 3D Gaussian Splatting**, 2025.
  [arXiv:2503.00746](https://arxiv.org/abs/2503.00746)
- Dai et al. **DTGS: Defocus-Tolerant View Synthesis Using Gaussian Splatting**,
  Computer Animation and Virtual Worlds 2025.
  [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1002/cav.70045)

### 2025 CVPR / Recent

- Lu et al. **BARD-GS: Blur-Aware Reconstruction of Dynamic Scenes via Gaussian
  Splatting**, CVPR 2025.
  [CVF](https://openaccess.thecvf.com/content/CVPR2025/papers/Lu_BARD-GS_Blur-Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting_CVPR_2025_paper.pdf)
- Lee & Lee. **DiET-GS: Diffusion Prior and Event Stream-Assisted Motion
  Deblurring 3D Gaussian Splatting**, CVPR 2025.
  [arXiv:2503.24210](https://arxiv.org/abs/2503.24210) ·
  [CVF](https://openaccess.thecvf.com/content/CVPR2025/html/Lee_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_CVPR_2025_paper.html) ·
  [Code](https://github.com/DiET-GS/DiET-GS) ·
  [HF](https://huggingface.co/papers/2503.24210)
- **Deblur4DGS: 4D Gaussian Splatting from Blurry Monocular Video**, 2024.
  [arXiv:2412.06424](https://arxiv.org/html/2412.06424)
- **Unified 3D Gaussian Splatting for Motion and Defocus Blur Reconstruction**,
  ScienceDirect 2025.
  [Link](https://www.sciencedirect.com/science/article/pii/S2468502X25000531) ·
  [Project](https://sunbeam-217.github.io/Dual-blur-reconstruction/)
- **GeMS: Efficient Gaussian Splatting for Extreme Motion Blur**, 2025.
  [arXiv:2508.14682](https://arxiv.org/html/2508.14682v1)
- **BSGS: Bi-stage 3D Gaussian Splatting for Camera Motion Deblurring**, 2025.
  [arXiv:2510.12493](https://arxiv.org/html/2510.12493)
- **GS-MSDR: Gaussian Splatting with Multi-Scale Deblurring and Resolution
  Enhancement**, MDPI Sensors 2025.
  [MDPI](https://www.mdpi.com/1424-8220/25/21/6598)
- **3D Gaussian Splatting and Camera Poses Joint Optimization for Motion Blur
  Images via Low-pass Filter**, Canadian CAI 2025.
  [Link](https://caiac.pubpub.org/pub/tfj326sk/release/1)

---

## Verification

Codex 검증 완료 (2026-05-13, codex-cli 0.130.0, gpt-5.5) →
[[Gaussian-Splatting-Deblurring-verification]] (`90_Verification/Gaussian-Splatting-Deblurring-verification.md`)

**적용된 수정 (v2)**:
- 과장된 "first / state-of-the-art" 표현을 저자 주장으로 한정
- "Real-time" → "inference rendering 기준 (저자 주장)" 명시, training 비용과 분리
- Deblur-GS 1차 출처를 ACM DOI로 교체, DiET-GS arXiv/CVF로 교체
- IMU 트렌드 언급 삭제 (출처 미확인)
- BARD-GS "첫 시도" → "명시적 분해" 로 약화
- Coverage 박스, Real-time 표기 규약 추가

**남은 한계**:
- `[[...]]` 위키링크 16개 전부 미해결 (vault에 매칭 페이지 없음). 추후 [[3D Gaussian Splatting]],
  [[BAD-Gaussians]] 등 stub 페이지 생성 필요.
- 정량 비교(PSNR/LPIPS/training time)는 원논문 표를 직접 확인하지 않음.
- DTGS, Unified 3DGS, GeMS, BSGS는 abstract 수준만 확인.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2024_BAD-Gaussians_Bundle_Adjusted_Deblur_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_BAD-Gaussians_Bundle_Adjusted_Deblur_Gaussian_Splatting.pdf) — arXiv:2403.11831 · [요약](../../01_Sources/Notes/2024_BAD-Gaussians_Bundle_Adjusted_Deblur_Gaussian_Splatting.md)
- [2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.pdf](../../01_Sources/PDFs/2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.pdf) — arXiv:2405.17351 · [요약](../../01_Sources/Notes/2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.md)
- [2024_Deblur4DGS_4D_Gaussian_Splatting_from_Blurry_Monocular_Video.pdf](../../01_Sources/PDFs/2024_Deblur4DGS_4D_Gaussian_Splatting_from_Blurry_Monocular_Video.pdf) — arXiv:2412.06424 · [요약](../../01_Sources/Notes/2024_Deblur4DGS_4D_Gaussian_Splatting_from_Blurry_Monocular_Video.md)
- [2024_DeblurGS_Gaussian_Splatting_for_Camera_Motion_Blur.pdf](../../01_Sources/PDFs/2024_DeblurGS_Gaussian_Splatting_for_Camera_Motion_Blur.pdf) — arXiv:2404.11358 · [요약](../../01_Sources/Notes/2024_DeblurGS_Gaussian_Splatting_for_Camera_Motion_Blur.md)
- [2024_Deblurring_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_Deblurring_3D_Gaussian_Splatting.pdf) — arXiv:2401.00834 · [요약](../../01_Sources/Notes/2024_Deblurring_3D_Gaussian_Splatting.md)
- [2025_BARD_GS_Blur_Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_BARD_GS_Blur_Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting.pdf) — CVF · [요약](../../01_Sources/Notes/2025_BARD_GS_Blur_Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting.md)
- [2025_BSGS_Bi-stage_3D_Gaussian_Splatting_for_Camera_Motion_Deblurring.pdf](../../01_Sources/PDFs/2025_BSGS_Bi-stage_3D_Gaussian_Splatting_for_Camera_Motion_Deblurring.pdf) — arXiv:2510.12493 · [요약](../../01_Sources/Notes/2025_BSGS_Bi-stage_3D_Gaussian_Splatting_for_Camera_Motion_Deblurring.md)
- [2025_DOF_GS_Adjustable_Depth_of_Field_3D_Gaussian_Splatting_for_Post_Capture_Refocusing_Defocus.pdf](../../01_Sources/PDFs/2025_DOF_GS_Adjustable_Depth_of_Field_3D_Gaussian_Splatting_for_Post_Capture_Refocusing_Defocus.pdf) — CVF · [요약](../../01_Sources/Notes/2025_DOF_GS_Adjustable_Depth_of_Field_3D_Gaussian_Splatting_for_Post_Capture_Refocusing_Defocus.md)
- [2025_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_Splatting.pdf) — arXiv:2503.24210 · [요약](../../01_Sources/Notes/2025_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_Splatting.md)
- [2025_DoF-Gaussian_Controllable_Depth-of-Field_for_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_DoF-Gaussian_Controllable_Depth-of-Field_for_3D_Gaussian_Splatting.pdf) — arXiv:2503.00746 · [요약](../../01_Sources/Notes/2025_DoF-Gaussian_Controllable_Depth-of-Field_for_3D_Gaussian_Splatting.md)
- [2025_GeMS_Efficient_Gaussian_Splatting_for_Extreme_Motion_Blur.pdf](../../01_Sources/PDFs/2025_GeMS_Efficient_Gaussian_Splatting_for_Extreme_Motion_Blur.pdf) — arXiv:2508.14682 · [요약](../../01_Sources/Notes/2025_GeMS_Efficient_Gaussian_Splatting_for_Extreme_Motion_Blur.md)
