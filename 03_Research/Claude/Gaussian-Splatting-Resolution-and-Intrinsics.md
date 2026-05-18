---
title: Resolution, Intrinsics, and SR in 3D Gaussian Splatting
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-14
tags: [3DGS, super-resolution, camera-intrinsics, anti-aliasing, SfM, mip-splatting]
---

# Resolution, Intrinsics, and SR in 3D Gaussian Splatting

> **Coverage**: 3DGS에서 입력/출력 **해상도(resolution)**, **카메라 intrinsic
> (focal length, distortion)**, **scale change(zoom in/out)**, 그리고 super-resolution
> (SR) 의 상호작용을 정리. 세 개의 관련 질문에 답하는 형태로 구성:
>
> 1. SR/3DGS가 카메라 intrinsic 변화를 고려하는가? (focal length 변화, 자체 보정)
> 2. SR에 geometry 정보를 사용하는 방법은?
> 3. SR이 SfM 성능 향상에 기여하는가?
>
> 관련 일반 SR 페이지: [[Gaussian-Splatting-Robust-Input]] (B.3 절).

---

## 0. 통합 관점: "Sampling rate mismatch" (Claude 합성)

> 본 절은 본 페이지 저자(Claude)의 정성적 합성이며 단일 출처의 직접 결론이 아님.

3DGS에서 다음은 모두 같은 sampling-rate mismatch의 다른 면을 본다:

- **Anti-aliasing (Mip-Splatting 류)**: 학습 view보다 *낮은* 샘플링 rate로 렌더 시 alias
  → 과도한 고주파를 억제하는 문제.
- **Super-resolution (SRGS, SuperGS 류)**: 학습 view보다 *높은* 샘플링 rate로 렌더 시
  → 부족한 고주파 supervision을 *주입*하는 문제 (대칭이지만 같지는 않다).
- **Intrinsic 보정 (Self-Calibrating, TrackGS 류)**: 학습 시 가정한 intrinsic이
  부정확하거나 view 간 다를 때.

핀홀 카메라 직관 $r \propto f / z$ (screen-space footprint ≈ focal length ÷ depth) 가
세 시나리오에 공통 신호로 등장한다. 즉 카메라 intrinsic과 scene geometry가 함께
sampling rate를 결정. 한쪽만 다루는 방법은 다른 쪽 noise에 취약할 수 있음(저자 합성).

---

## 1. Intrinsic 변화를 고려한 3DGS

### 1.1 Mip-Splatting (CVPR 2024)

- **핵심 문제**: focal length / 카메라 거리가 학습 view와 다를 때 alias 발생.
  원인 두 가지: "(a) 3D frequency constraint 부재, (b) 2D dilation filter 사용."
- **3D Smoothing Filter**: 가우시안 크기를 학습 view들의 *maximum sampling frequency*
  에 의해 제한 → zoom-in 시 고주파 아티팩트 억제.
- **2D Mip Filter**: 기존 2D dilation 대체. screen space에서 정확히 1픽셀에 해당하는
  2D box filter 근사 → zoom-out 시 alias/dilation 억제.
- 결과 (저자 보고): 다양한 sampling rate에서 alias 감소; "alias-free"는 논문의 목표
  표현이며 보편 보장은 아님.
- **Intrinsic 변화 대응**: focal length를 변수로 학습하지는 않지만, focal 변화가 야기하는
  sampling 문제는 해결.

> [Project](https://niujinshuchong.github.io/mip-splatting/) · [arXiv:2311.16493](https://arxiv.org/abs/2311.16493)

### 1.2 Self-Calibrating Gaussian Splatting (arXiv:2502.09563)

- **자체 보정**: 학습 중 intrinsic(focal length, distortion) + extrinsic을 photometric
  loss로 함께 최적화.
- **Distortion parameterization**: **iResNet** (Invertible Residual Network)이 sparse
  control grid에 displacement vector를 예측 + bilinear interpolation으로 continuous
  distortion field 생성. iResNet은 control point에서만 동작해 계산 효율.
- **광각 처리**: planar projection 대신 **cubemap resampling** (6× 90° FoV plane).
  **near-180° FoV (fisheye 수준) 까지 지원** — "approaching 180°"가 논문 표현.
  depth 기반 정렬 대신 *카메라로부터 거리* 기준 정렬로 cubemap face 경계 일관성 유지.

### 1.3 TrackGS (arXiv:2502.19800, AAAI 2026)

> 같은 arXiv ID `2502.19800`이 한때 "No Parameters, No Problem"으로 불렸으나 현 버전 제목은
> **TrackGS: Optimizing COLMAP-Free 3D Gaussian Splatting with Global Track Constraints**.

- intrinsic + extrinsic 모두 없이 3DGS 학습 (COLMAP-free).
- **Global feature track 제약** (2D track loss + 3D track loss) + monocular depth
  initialization + **differentiable intrinsics** 결합.
- 핵심 기여: intrinsic의 gradient를 backprop에 통합해 focal length 등 파라미터 함께 학습.

### 1.4 SplatSuRe의 sampling ratio (intrinsic의 암묵적 통합)

SplatSuRe는 SR 방법이지만 intrinsic을 **암묵적으로 활용하는 깔끔한 예**:

- 각 가우시안의 **screen-space footprint** 반지름 $r$을 모든 학습 view에서 계산.
- 비율 $\rho_i = r_{max} / r_{min}$이 SR fidelity score의 핵심.
- $r \propto f / z$ (focal length ÷ depth) — focal length와 depth가 자연스럽게 한 식에
  들어감.
- **저자의 통찰**: *"짧은 거리 / 긴 focal로 찍은 LR view가 먼 거리 HR view보다 fine
  detail을 더 가질 수 있다"* → SR은 절대 해상도가 아닌 **상대 sampling rate**로 판단해야.

---

## 2. Geometry 정보를 이용한 3DGS Super-Resolution

### 2.1 SRGS (arXiv:2404.10318)

- **Render-and-downsample consistency**: HR로 렌더 → LR로 다운샘플 → 원본 LR과 매칭
  (L1 + D-SSIM).
- **공유 3D 가우시안 표현**이 cross-view geometric coupling을 자연스럽게 만든다 — 한
  view의 inconsistency가 다른 view 렌더에도 자동 페널티로 작용.
- 카메라 intrinsic은 *알려진 것으로 가정* (standard 3DGS pipeline 전제).
- **Sub-pixel cross-view constraint**: HR 공간 최적화 + 여러 LR view의 sub-pixel
  정보를 활용 (논문 abstract 표현, [[Gaussian-Splatting-Robust-Input]] 페이지와 동일
  표기).

### 2.2 SplatSuRe (arXiv:2512.02172)

- **Selective SR**: 모든 영역에 일률적으로 SR 안 씀.
- 위 1.4의 sampling ratio + sigmoid (threshold τ, smoothness k) → per-Gaussian fidelity
  score. 높을수록 LR로 잘 supervise되므로 SR 영향 ↓, 낮으면 SR로 보강.
- **Mixed-resolution input** 처리: pixel-wise weight map으로 LR loss + SR loss 결합.

### 2.3 SuperGS (arXiv:2410.02571)

> 현재 arXiv 제목은 **"SuperGS: Super-Resolution 3D Gaussian Splatting Enhanced by
> Variational Residual Features and Uncertainty-Augmented Learning"**.

- **Coarse-to-fine 2단계**: LR로 1단계 가우시안 학습 → 그 결과를 SR 최적화의 시작점.
- **Latent feature field + variational residual features** + **uncertainty-augmented
  learning / loss**. Gradient는 여전히 split criterion의 일부지만 메인 contribution
  라벨은 variational residual + uncertainty.

### 2.4 SRSplat (AAAI 2026 / arXiv:2511.12040)

- **Feed-forward**: per-scene 최적화 없이 sparse multi-view LR → HR 3D 한 번에.
- Cross-resolution / cross-dataset generalization 강조 (RealEstate10K, ACID, DTU).
- 정식 published: AAAI Vol. 40 No. 6, 2026-03-14, DOI `10.1609/aaai.v40i6.42499`.

### 2.5 보조: Geometry prior로 정규화 (엄밀히는 SR 전용은 아님)

- **DN-Splatter** (WACV 2025): depth + normal prior로 가우시안 위치/회전 정규화.
  본 페이지의 인용 시점에 *SR 파이프라인 통합 사례가 검증된 것은 아님* — geometry-aware
  정규화의 한 예로서 SR과 결합 가능성을 제기하는 수준.
- **G3Splat** (arXiv:2512.17547): pose-free generalizable splatting + geometric prior.

---

## 3. SR이 SfM 성능을 향상시키는가?

### 3.1 직접 사례: Zhang, Nobuhara, Haris

**"Adding Noise to Super-Resolution Training Set: A Method to Make Super Resolution
Denoisable and Better for Structure from Motion Preprocessing"**

- 핵심 아이디어: LR 학습 이미지를 SR + denoise로 동시 보정 후 SfM (COLMAP) 입력으로.
- 두 학습 방식 비교:
  1. **add-noise-before-downsampling** (NbD)
  2. **downsample-before-adding-noise** (DbN)
- 보고치 (전처리 없는 baseline 대비):
  - mean projection error **−27%**
  - 3D densified points **+310%**
  - 기존 SR 전처리 대비도 각 −4%, +7% 추가 개선.

**왜 noise injection이 필요한가** (저자 합성 해석 — 논문 abstract는 noise/resolution이
SfM에 영향 + 제안 방법이 SfM 개선을 보고하는 수준에서 멈춤; SIFT/SuperPoint
hallucination 메커니즘은 본 페이지의 일반화):
plain SR 모델이 hallucination을 만들면 descriptor 단계에서 가짜 detail이 매칭에
잡힐 수 있다 (가설). Noise-aware training은 SR이 hallucinate 대신 real detail에 집중
하도록 유도하는 것으로 해석.

> **1차 출처**: Zhang, Nobuhara, Haris. *JACIII* Vol. 28 No. 6, pp. 1284-1298, 2024.
> [DOI 10.20965/jaciii.2024.p1284](https://doi.org/10.20965/jaciii.2024.p1284) ·
> [Fuji Press](https://www.fujipress.jp/jaciii/jc/jacii002800061284/)
> · preprint mirrors: [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4429469).

### 3.2 일반화된 교훈: Task-aware preprocessing

수중 영상 처리 연구 등에서 반복적으로 관찰:

- "Visually enhanced ≠ feature matching improved." 시각적으로 깨끗해 보이는 SR이라도
  feature descriptor에 도움이 안 될 수 있음.
- 결론: SR을 SfM 전처리로 쓸 땐 **task-aware (matching-aware) 학습** 필수.

> **Task-Aware Preprocessing Selection for Underwater Sparse 3D Reconstruction via
> Lightweight Machine Learning Under Grouped Evaluation Protocol**, MDPI *Electronics*
> Vol. 15 Article 1923, 2026-05-01. DOI 10.3390/electronics15091923.
> [Link](https://www.mdpi.com/2079-9292/15/9/1923)

### 3.3 간접 보완

본 조사 범위 내에서 "SR → SfM 직접 개선" 1차 사례는 Zhang et al.이 대표적이며,
**간접 경로**가 더 흔하다:

- **Multi-scale feature matching** (SuperPoint, ALIKED, LightGlue) — scale 차이가 큰
  이미지에서도 잘 매칭하도록 설계 → SR 없이도 효과 비슷.
- **MSM (Multi-Scale Matching)** — 여러 scale에서 keypoint 추출 + composite descriptor.
- **Dense CNN features** (DenseSfM) — SIFT 대신 dense feature로 COLMAP 개선.

→ SR은 *입력 측에서* 해상도를 올리는 접근이고, 위 방법들은 *매칭 측에서* scale invariance를
강화하는 접근. 두 방향이 상보적이며, 실제로는 **noise-aware SR + 강력한 feature matcher**
조합이 최선.

---

## Comparison Table

> Claude 합성. "Geometry/sampling signal" 열은 (1) 명시적 geometry prior (depth/normal)
> (2) screen-space sampling 지표 (3) photometric 일관성 셋을 모두 포함하므로 정확한
> 비교를 위해선 원논문을 참조.

| 측면 | 방법 | 주 메커니즘 | Intrinsic 통합 | Geometry / sampling signal |
|---|---|---|---|---|
| Anti-alias under intrinsic change | **Mip-Splatting** | 3D smoothing + 2D Mip | implicit (sampling rate) | sampling freq 한계 |
| Intrinsic self-calibration | **Self-Calibrating GS** | iResNet distortion + cubemap | **explicit** (jointly opt) | depth-aware sorting |
| COLMAP-free 학습 | **TrackGS** | global track + diff intrinsic | **explicit** | 2D/3D track loss + mono depth init |
| Selective SR | **SplatSuRe** | sampling ratio per Gaussian | **implicit via $f/z$** | screen-space footprint |
| Cross-view SR | **SRGS** | render-and-downsample | given | shared 3D + sub-pixel constraint |
| Coarse-to-fine SR | **SuperGS** | variational residual + uncertainty | given | latent feature field |
| Feed-forward SR | **SRSplat** | sparse multi-view inference | given | learned |
| SR → SfM 전처리 | **Zhang et al.** | noise-aware SR training | given | (외부 SfM에 의존) |

---

## Key Insights (Claude 합성)

1. **3DGS에서 resolution과 intrinsic은 강하게 결합되어 있다.** Screen-space footprint
   $r \propto f / z$가 SR/anti-aliasing/intrinsic-calibration의 공통 신호로 자주 등장.
   한쪽만 다루는 방법이 자동으로 망가지진 않지만, 다른 쪽의 noise가 클 때 fragile해질
   수 있음(가설).

2. **"절대 해상도" 보다 "상대 sampling rate" 가 중요.** SplatSuRe의 통찰: 거리·focal에 따라
   LR도 충분히 dense할 수 있음. 무조건 SR을 적용하는 게 아니라 *부족한 곳*만.

3. **SR을 SfM에 쓰려면 noise-aware로 학습해야 한다.** Zhang et al.이 noise-injection의
   효과를 정량 보고. plain SR이 false correspondence를 늘린다는 일반 메커니즘은 본
   페이지의 해석/가설이며 별도 검증 필요.

4. **Self-calibration은 광각/왜곡 큰 카메라에 특히 가치 있음.** D455급 (~87° HFOV)
   정도까진 vanilla 3DGS도 잘 동작하는 경향이 있지만 fisheye 수준에서는
   Self-Calibrating GS의 cubemap 접근이 유리 (실용적 휴리스틱이며 cited paper의
   직접 결론은 아님).

5. **Mip-Splatting은 다수 후속 3DGS-SR 연구의 baseline.** Anti-aliasing과 SR은 sampling
   rate 양 방향의 문제이지만 동일하게 풀리지는 않음. 또한 SplatSuRe 등은 Mip-Splatting이
   LR 학습 시 blur를 유발할 수 있다고 보고 — "안전한 default"가 아니라 시나리오에 맞는
   선택이 필요.

---

## Open Questions

- **SplatSuRe의 sampling ratio**를 SR뿐 아니라 **densification adaptive control**에
  쓰면 어떨까? (sampling rate 부족한 영역에 우선 split.)
- **Noise-aware SR for 3DGS**: Zhang et al.은 SfM 전처리에만 적용. SR 출력을 3DGS
  학습 입력에 직접 넣을 때도 같은 noise-aware 학습이 필요한가?
- **Cross-resolution capture** (한 장면을 LR + 일부 HR로 mixed-captured) 가 운영적으로
  현실적인 시나리오인데, SplatSuRe 외에 본격적으로 다룬 연구가 적음. open.
- **Intrinsic + SR 동시 처리**: Self-Calibrating GS + SRGS를 합친 end-to-end 시스템은
  아직 안 보임. 자체 보정된 intrinsic으로 footprint를 정확히 계산 → 더 정확한 SR
  fidelity 추정이라는 자연스러운 결합이 가능할 듯.

---

## Related Wiki Pages

- [[Gaussian-Splatting-Robust-Input]] — 일반 robust input (저조도, 노이즈, 저해상도, SR
  요약)
- [[3D Gaussian Splatting]] — 기본 표현
- [[SLAM]] — SfM과 closely related
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — SfM/SLAM에서 intrinsic 보정의 응용
- [[Bundle Adjustment]] · [[NetVLAD]] (stub 예정)

---

## Sources

### Intrinsic 변화 / Anti-aliasing

- Yu et al. **Mip-Splatting: Alias-free 3D Gaussian Splatting**, CVPR 2024.
  [Project](https://niujinshuchong.github.io/mip-splatting/) ·
  [arXiv:2311.16493](https://arxiv.org/abs/2311.16493)
- **Self-Calibrating Gaussian Splatting for Large Field of View Reconstruction**,
  arXiv:2502.09563. [HTML](https://arxiv.org/html/2502.09563v1)
- **TrackGS: Optimizing COLMAP-Free 3D Gaussian Splatting with Global Track
  Constraints**, AAAI 2026. [arXiv:2502.19800](https://arxiv.org/abs/2502.19800)
  *(arXiv ID는 한때 "No Parameters, No Problem" 제목으로도 알려졌음 — 동일 ID
  최신 버전 = TrackGS.)*

### Geometry-aware Super-Resolution

- **SRGS: Super-Resolution 3D Gaussian Splatting**, arXiv:2404.10318.
  [HTML](https://arxiv.org/html/2404.10318)
- **SplatSuRe: Selective Super-Resolution for Multi-view Consistent 3DGS**.
  [Project](https://splatsure.github.io/) ·
  [arXiv:2512.02172](https://arxiv.org/html/2512.02172)
- **SuperGS: Super-Resolution 3DGS Enhanced by Variational Residual Features
  and Uncertainty-Augmented Learning**, arXiv:2410.02571.
  [abs](https://arxiv.org/abs/2410.02571)
- **SRSplat: Feed-Forward Super-Resolution Gaussian Splatting from Sparse
  Multi-View Images**, **AAAI 2026** (Vol. 40 No. 6, DOI
  [10.1609/aaai.v40i6.42499](https://doi.org/10.1609/aaai.v40i6.42499)).
  [arXiv:2511.12040](https://arxiv.org/abs/2511.12040) ·
  [AAAI proceedings](https://ojs.aaai.org/index.php/AAAI/article/view/42499)
- Turkulainen et al. **DN-Splatter: Depth and Normal Priors for Gaussian
  Splatting and Meshing**, WACV 2025.
  [PDF](https://openaccess.thecvf.com/content/WACV2025/papers/Turkulainen_DN-Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing_WACV_2025_paper.pdf)
- **G3Splat: Geometrically Consistent Generalizable Gaussian Splatting**,
  arXiv:2512.17547 (2025 preprint).

### SR → SfM

- Zhang, Nobuhara, Haris. **Adding Noise to Super-Resolution Training Set: A
  Method to Make Super Resolution Denoisable and Better for Structure from
  Motion Preprocessing**, **JACIII** Vol. 28 No. 6, pp. 1284-1298, 2024.
  DOI [10.20965/jaciii.2024.p1284](https://doi.org/10.20965/jaciii.2024.p1284) ·
  [Fuji Press](https://www.fujipress.jp/jaciii/jc/jacii002800061284/) ·
  preprint mirror [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4429469)
- **Task-Aware Preprocessing Selection for Underwater Sparse 3D Reconstruction
  via Lightweight Machine Learning Under Grouped Evaluation Protocol**,
  MDPI *Electronics* Vol. 15 Article 1923, 2026-05-01.
  DOI [10.3390/electronics15091923](https://doi.org/10.3390/electronics15091923).
- **MSM: a scaling-based feature matching algorithm for images with large-scale
  differences** (multi-scale matching, SR 대안 경로).
  [Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/17538947.2025.2543562)

### Background (참고)

- COLMAP — [docs](https://colmap.github.io/) ·
  Schönberger & Frahm, **Structure-from-Motion Revisited**, CVPR 2016.
- Lindenberger et al. **LightGlue: Local Feature Matching at Light Speed**,
  ICCV 2023.

---

## Verification

Codex 검증 완료 (2026-05-14, codex-cli 0.130.0, gpt-5.5) →
[[Gaussian-Splatting-Resolution-and-Intrinsics-verification]]
(`90_Verification/Gaussian-Splatting-Resolution-and-Intrinsics-verification.md`)

**적용된 수정 (v2)**:
- **`No-Params` arXiv:2502.19800 → 현 버전 `TrackGS` (AAAI 2026)** 로 표기 갱신.
  같은 ID가 옛 "No Parameters, No Problem"으로 알려졌음을 노트.
- **SuperGS 제목/메커니즘 업데이트**: "Enhanced by Variational Residual Features
  and Uncertainty-Augmented Learning" 으로 정정. Gradient는 split criterion의 일부.
- **SRSplat venue 갱신**: AAAI 2025 → **AAAI 2026** (Vol. 40 No. 6, arXiv:2511.12040,
  DOI 10.1609/aaai.v40i6.42499).
- **Zhang et al. 1차 출처**: SSRN → **JACIII 2024** (DOI 10.20965/jaciii.2024.p1284)로 갱신.
- **Task-aware MDPI**: 2025 → **MDPI Electronics 2026** (DOI 10.3390/electronics15091923).
- **SRGS sub-pixel constraint** 표기를 [[Gaussian-Splatting-Robust-Input]]과 일치
  ("sub-pixel cross-view constraint")시키고 contradiction 해소.
- **Section 0, Comparison Table, Key Insights**에 "Claude 합성" 명시.
- 과장된 표현 완화: "alias-free 보편 보장 아님", "approaching 180° FoV", "분리할 수
  없다 → 강하게 결합되어 있다", "Mip-Splatting almost all baselines → 다수",
  "noise injection 메커니즘"은 가설/해석임을 명시.
- DN-Splatter "SR plug-in 가능" → "검증된 통합 사례 아님" 으로 정확화.
- D455 / 120° FoV 임계는 휴리스틱임을 명시.
- Comparison Table "Geometry 통합" 열 → "Geometry / sampling signal"로 의미 분리 안내.

**남은 한계**:
- `[[Bundle Adjustment]]`, `[[NetVLAD]]` 등 stub 미생성.
- 일부 method-specific bullet은 trailing Sources에 의존 — inline citation 보강 가능.
- arXiv version-specific 링크 (v1/v2) 일부만 적용.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2023_Mip-Splatting_Alias-free_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2023_Mip-Splatting_Alias-free_3D_Gaussian_Splatting.pdf) — arXiv:2311.16493 · [요약](../../01_Sources/Notes/2023_Mip-Splatting_Alias-free_3D_Gaussian_Splatting.md)
- [2024_SRGS_Super-Resolution_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2024_SRGS_Super-Resolution_3D_Gaussian_Splatting.pdf) — arXiv:2404.10318 · [요약](../../01_Sources/Notes/2024_SRGS_Super-Resolution_3D_Gaussian_Splatting.md)
- [2024_SuperGS_Super-Resolution_3D_Gaussian_Splatting_Enhanced_by_Variational_Residual_Features_a.pdf](../../01_Sources/PDFs/2024_SuperGS_Super-Resolution_3D_Gaussian_Splatting_Enhanced_by_Variational_Residual_Features_a.pdf) — arXiv:2410.02571 · [요약](../../01_Sources/Notes/2024_SuperGS_Super-Resolution_3D_Gaussian_Splatting_Enhanced_by_Variational_Residual_Features_a.md)
- [2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.pdf](../../01_Sources/PDFs/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.pdf) — CVF · [요약](../../01_Sources/Notes/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.md)
- [2025_SRSplat_Feed-Forward_Super-Resolution_Gaussian_Splatting_from_Sparse_Multi-View_Images.pdf](../../01_Sources/PDFs/2025_SRSplat_Feed-Forward_Super-Resolution_Gaussian_Splatting_from_Sparse_Multi-View_Images.pdf) — arXiv:2511.12040 · [요약](../../01_Sources/Notes/2025_SRSplat_Feed-Forward_Super-Resolution_Gaussian_Splatting_from_Sparse_Multi-View_Images.md)
- [2025_Self-Calibrating_Gaussian_Splatting_for_Large_Field_of_View_Reconstruction.pdf](../../01_Sources/PDFs/2025_Self-Calibrating_Gaussian_Splatting_for_Large_Field_of_View_Reconstruction.pdf) — arXiv:2502.09563 · [요약](../../01_Sources/Notes/2025_Self-Calibrating_Gaussian_Splatting_for_Large_Field_of_View_Reconstruction.md)
- [2025_SplatSuRe_Selective_Super-Resolution_for_Multi-view_Consistent_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_SplatSuRe_Selective_Super-Resolution_for_Multi-view_Consistent_3D_Gaussian_Splatting.pdf) — arXiv:2512.02172 · [요약](../../01_Sources/Notes/2025_SplatSuRe_Selective_Super-Resolution_for_Multi-view_Consistent_3D_Gaussian_Splatting.md)
- [2025_TrackGS_Optimizing_COLMAP-Free_3D_Gaussian_Splatting_with_Global_Track_Constraints.pdf](../../01_Sources/PDFs/2025_TrackGS_Optimizing_COLMAP-Free_3D_Gaussian_Splatting_with_Global_Track_Constraints.pdf) — arXiv:2502.19800 · [요약](../../01_Sources/Notes/2025_TrackGS_Optimizing_COLMAP-Free_3D_Gaussian_Splatting_with_Global_Track_Constraints.md)
