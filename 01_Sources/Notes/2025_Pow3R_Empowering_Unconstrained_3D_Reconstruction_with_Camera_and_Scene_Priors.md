---
type: paper-note
pdf: ../PDFs/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.pdf
arxiv: 2503.17316
venue: CVPR 2025 (arXiv Mar 2025)
year: 2025
tags: [3D-reconstruction, pointmap, foundation-model, priors, depth-completion, conditioning, Pow3R, DUSt3R, naver]
authors: [Wonbong Jang, Philippe Weinzaepfel, Vincent Leroy, Lourdes Agapito, Jerome Revaud]
affiliation: [UCL, Naver Labs Europe]
project: https://europe.naverlabs.com/pow3r
code: https://github.com/naver/pow3r (inference 코드 + CVPR checkpoint 공개; 학습 코드는 미공개)
license: NAVER 자체 non-commercial 라이선스 (CC BY-NC-SA 아님 — DUSt3R/MASt3R와 다름)
---

# Pow3R: Empowering Unconstrained 3D Reconstruction with Camera and Scene Priors

## 한 줄 요약
[[2024_DUSt3R_Geometric_3D_Vision_Made_Easy|DUSt3R]]의 치명적 한계 — **test time에 알고 있는 camera intrinsic / relative pose / sparse·dense depth(RGB-D·LiDAR·SfM 점군)를 전혀 못 쓴다** — 를 푸는 모델. 임의의 priors **부분집합**(없을 수도)을 lightweight conditioning(modality별 MLP)으로 주입. 학습 중 매 iter 랜덤 부분집합을 줘서 **단일 모델이 모든 prior 조합** 에서 작동. prior 없으면 ≈DUSt3R, 있으면 DUSt3R 능가. 부산물로 **native/고해상도 처리**, **sparse→dense depth completion**, **X^{2,2} 예측으로 single-forward relative pose** 까지 획득.

## 원리 (Principle)

### 문제의식
- DUSt3R/MASt3R는 입력이 **RGB only**. 그러나 현실에선 보정된 intrinsic, RGB-D/LiDAR depth, SfM sparse 점군 등 prior가 흔히 존재. 이를 버리는 것은 낭비.
- Pow3R = "**guidance**" 개념: 모델이 *선택적으로* 3D prior를 받아 더 정확한 예측 + 새 능력.

### 아키텍처 (Fig.2, 3 — DUSt3R 위에)
- 입력 보조정보 집합 Ω ⊆ {K₁, K₂, P₁₂, D¹, D²} 의 **임의 부분집합**.
- **Encoder conditioning**: intrinsic·depth는 픽셀-정렬되므로 인코더에 주입.
  - **Intrinsics** → K⁻¹[i,j,1]로 **camera ray** 생성, ray를 patchify·embed. (crop의 principal point 정보를 담아 native-res 가능)
  - **Depth / point cloud** → sparsity mask M과 함께 D' = D/norm(D)로 정규화, [D', M]을 patchify·embed (어떤 sparsity든 처리).
- **Decoder conditioning**: relative pose P₁₂는 dense map이 아니므로 embed해서 **양쪽 decoder의 global CLS token에 더함** (translation은 t/‖t‖로 scale 정규화).
- 주입 방식: 'embed'(첫 블록 전 더하기) vs **'inject-n'**(n개 블록에 modality별 MLP). **inject-1 (첫 블록)** 이 최적, +4% params.
- **X^{2,2} 추가 head**: 이미지 2의 pointmap을 **자기 좌표계** 로도 예측 → X^{2,2}↔X^{2,1} **Procrustes** 로 relative pose를 **single forward pass** 에 추정 (DUSt3R는 PnP로 양방향 forward 필요 → Pow3R가 ~10× 빠름).

### 학습
- 매 쌍마다 **modality 개수 m을 uniform 랜덤** 선택 → 랜덤 부분집합 입력. depth는 랜덤 sparsify, intrinsic 줄 때 50% 확률 **non-centered crop**(고해상도 추론 학습).
- DUSt3R와 **동일 데이터·레시피**: 8 datasets, 8.5M pairs. 224px 3일(8×A100) → 512px 2일.

### 새 능력
- **고해상도/native-res**: crop intrinsic을 알면 centered principal point 가정이 깨져도 OK → sliding-window로 임의 해상도 pointmap, median scale로 overlap blend.
- **Depth completion**: RGB + sparse depth → dense depth.

## 결과 (Results)

### Test-time guidance 효과 (Table 1, Habitat 224px; 괄호는 modality 없음 대비)
| aux | focal acc↑ | depth τ↑ | RRA@2↑ | RTA@2↑ |
|---|---|---|---|---|
| DUSt3R (none) | 36.6 | 77.6 | 69.2 | 49.7 |
| Pow3R (none) | 39.4 | 79.4 | 71.9 | 53.8 |
| Pow3R (K₁) | 75.4 (+36) | 80.6 | 77.1 | 62.8 |
| Pow3R (D¹) | 48.9 | 89.1 (+9.7) | 82.5 | 64.9 |
| Pow3R (RT) | 48.6 | 81.6 | 92.3 (+20) | 75.7 |
| **Pow3R (all)** | **99.3** (+59.9) | **95.4** (+16) | **99.0** (+27) | **98.1** (+44) |

→ 각 prior가 해당 task에 직접 기여 + modality 간 **시너지** (intrinsic+pose가 함께일 때 최고).

### Multi-view depth (Table 3, RobustMVD 평균)
- DUSt3R: rel 3.7, τ 68.2. **Pow3R w/K+RT: rel 3.2, τ 73.3** — 모든 prior로 SOTA.

### 고해상도 MVD (Table 2, sliding-window)
- Pow3R512 w/K+RT high-res: KITTI rel **4.6** τ 53.5, T&T rel **2.5** τ 82.3. naïve 고해상도 입력은 "dramatically fails" → crop intrinsic guidance 필수.

### MVS (DTU, Table 4)
| 방법 | Acc↓ | Comp↓ | Overall↓ |
|---|---|---|---|
| DUSt3R (재현) | 2.116 | 1.370 | 1.743 |
| Pow3R | 2.116 | 1.370 | 1.743 (≈DUSt3R) |
| Pow3R w/K | 1.722 | 1.119 | 1.420 |
| **Pow3R w/K+RT** | **1.384** | 0.846 | **1.115** |

→ intrinsic이 크게 도움, pose 단독은 약간 악화, **K+RT 시너지** (36% 상대 개선).

### Multi-view pose (Table 5, CO3Dv2 / RealEstate10K)
| 방법 | CO3Dv2 RRA@15 | RTA@15 | mAA(30) | RE10K mAA(30) | fps |
|---|---|---|---|---|---|
| DUSt3R (PnP) | 94.3 | 88.4 | 77.2 | 61.7 | 3.2 |
| Pow3R (Pro) | 94.6 | 90.3 | 78.1 | 66.3 | **30.9** |
| **Pow3R w/K (Pro)** | **95.0** | **92.1** | **82.2** | **72.5** | 30.1 |

→ Procrustes(Pro)로 PnP 대비 ~**10× 빠르면서** 동등~우월, intrinsic 주면 크게 향상.

### Depth completion (Fig.5)
- NYUv2 sparse depth에서 SOTA (학습 미포함인데도). KITTI MAE **< 30cm** zero-shot.

### Controllability (Fig.6) — 중요한 통찰
- **틀린** focal/pose를 일부러 주입하면, GT에 가까울 땐 따르지만 **너무 어긋나면 무시하고 confidence를 낮춤**. prior를 맹신하지 않고 RGB 증거와 견줘 "판단" → **noisy prior에 robust**.

## 한계 / Notes
- prior가 **전혀 없으면 DUSt3R와 사실상 동급** (native 성능을 잃지 않는다는 게 장점이자, prior 없을 땐 추가 이득 없음).
- 여전히 **2-view 본체** + global alignment 필요 (N-view end-to-end는 VGGT 방향).
- **MASt3R가 아니라 DUSt3R 위에 빌드** — 명시적 matching head 없음 (정밀 매칭은 MASt3R 라인).
- pose 단독 prior는 일부 task(DTU)에서 오히려 악화 — focal 해소에 도움 안 될 때.
- **License/배포**: **NAVER 자체 non-commercial 라이선스**(DUSt3R/MASt3R의 CC BY-NC-SA 4.0와 다름). github.com/naver/pow3r에 **inference 코드 + CVPR checkpoint 공개**, **학습 코드는 미공개**(이 검증 시점 기준).

## 심층 분석 (Deep Analysis)

### "versatile conditioning" 의 일반성
- 핵심 통찰: 하나의 foundation model이 **modality-agnostic** 하게 임의 prior 부분집합을 받도록 학습하면, 배포 환경(RGB-only ↔ 완전 보정 RGB-D)에 따라 모델을 바꿀 필요가 없다. NLP의 단일 LLM처럼 "하나로 다 처리"를 3D vision에 이식.
- prior를 **hard constraint가 아니라 guidance(soft)** 로 둔 게 controllability(틀린 prior 거부)의 근거 — 고전 방법(주어진 K를 그대로 신뢰)과의 결정적 차이.

### 계보·직교성
- DUSt3R(geometry) / MASt3R(matching+metric) / **Pow3R(prior conditioning)** 는 서로 **직교** 한 확장. 원리상 MASt3R + Pow3R conditioning 결합도 가능(미발표). VGGT는 N-view 축으로 직교.
- Robotics 함의: LiDAR/RGB-D/calibrated rig가 흔한 로봇에서, 그 prior를 그대로 먹여 정확도·고해상도·dense depth를 얻는 실용 경로.

## 관련 연구와의 위치
| 비교 | 차이 |
|---|---|
| **DUSt3R** | Pow3R의 베이스. Pow3R는 prior conditioning + X^{2,2} + native-res 추가. |
| **MASt3R** | matching head 라인(직교). Pow3R는 prior 라인. |
| **UniDepth / CompletionFormer** | task-specific (mono-depth+intrinsic / depth completion). Pow3R는 통합 모델로 임의 prior. |
| **VGGT** | N-view end-to-end (alignment 제거). Pow3R는 2-view + prior. |
| **MASt3R-SfM** | retrieval+BA SfM. Pow3R는 prior 활용 단일 회귀. |

## Wiki 컨텍스트 위치
- [[DUSt3R-MASt3R-Pow3R-Comparison]] — 본 3부작 직접 비교 (centerpiece)
- [[2024_DUSt3R_Geometric_3D_Vision_Made_Easy|DUSt3R]] / [[2024_MASt3R_Grounding_Image_Matching_in_3D|MASt3R]] — 형제 계보
- [[Depth-Augmented-SfM]] — depth/prior로 reconstruction 강화 카테고리
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — intrinsic·해상도 결합 맥락
