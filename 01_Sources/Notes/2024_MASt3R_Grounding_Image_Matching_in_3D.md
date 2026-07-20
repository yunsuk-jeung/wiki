---
type: paper-note
pdf: ../PDFs/2024_MASt3R_Grounding_Image_Matching_in_3D.pdf
arxiv: 2406.09756
venue: ECCV 2024 (arXiv Jun 2024)
year: 2024
tags: [image-matching, pointmap, foundation-model, localization, metric-depth, MASt3R, DUSt3R, naver]
authors: [Vincent Leroy, Yohann Cabon, Jerome Revaud]
affiliation: [Naver Labs Europe]
project: https://github.com/naver/mast3r
license: CC BY-NC-SA 4.0 (non-commercial)
---

# Grounding Image Matching in 3D with MASt3R

## 한 줄 요약
[[2024_DUSt3R_Geometric_3D_Vision_Made_Easy|DUSt3R]] 위에 **dense local feature head (d=24, InfoNCE matching loss)** 와 **metric-scale 예측** 을 더해 "매칭을 2D가 아니라 3D 문제로" 푸는 모델. DUSt3R pointmap 매칭의 낮은 정밀도를 보완하고, **fast reciprocal matching (O(kWH), ~64× 빠름)** + **coarse-to-fine** 으로 고해상도까지 처리. Map-free localization에서 **VCRE AUC를 2등 대비 30%p (절대) 끌어올림**, median translation error 2m → **36cm**. "MASt3R" = **M**atching **A**nd **St**ereo **3**D **R**econstruction.

## 원리 (Principle)

### DUSt3R 대비 추가 (Fig.2의 파란 부분)
1. **Matching head (local feature)** — 각 픽셀에 d=24 차원 local descriptor D¹, D² 회귀. 2-layer MLP + GELU + unit-norm.
2. **Matching loss (InfoNCE, eq.10)** — ground-truth 대응점에 대해 cross-entropy. **회귀(L_regr)가 아니라 분류** 라서 "정확히 그 픽셀"을 맞추도록 강제 (근처 픽셀로는 보상 없음) → 고정밀 매칭. 총 손실 L = L_conf + β·L_match (β=1).
3. **Metric prediction** — GT가 metric이면 scale normalization을 끔 (z := ẑ) → 매칭/localization에 필요한 metric scale 직접 출력.

### Fast reciprocal matching (Sec 3.3, Fig.3)
- Naïve reciprocal NN은 O(W²H²) → 고해상도에서 치명적으로 느림.
- **반복적 sub-sampling**: 초기 k 픽셀 (grid)에서 출발, NN으로 두 이미지 사이를 왕복(cycle)하며 수렴한 reciprocal pair만 수집·고정, 미수렴 픽셀만 다음 iter로. 약 5 iter면 거의 수렴.
- **O(kWH)**, naïve 대비 ~64× 빠름. 놀랍게도 **정확도도 향상** (전체 대응집합 M의 부분집합만 쓰지만 outlier filtering 효과). k=3000 기본.
- d=24 feature는 K-d tree가 차원의 저주로 비효율 → **FAISS** 사용.

### Coarse-to-fine matching (Sec 3.4)
- ViT는 attention의 quadratic 비용 + test-time 큰 해상도 일반화 약점 → 512px 제한.
- 고해상도: ① downscale 매칭으로 coarse 대응, ② 512px window crop들(50% overlap)을 greedy하게 90% coverage까지 선택, ③ 각 window 쌍에 MASt3R 재실행 + fast reciprocal NN, ④ full-res 좌표로 매핑·병합.

### 학습
- DUSt3R checkpoint에서 초기화. ViT-L enc / ViT-B dec. **14개 데이터셋**, epoch당 650k pairs, 35 epochs, cosine schedule lr 1e-4, d=24, β=1. Random crop (homography로 principal point 보존) — coarse-to-fine 학습 정합성.

## 결과 (Results)

### Map-free localization (Table 2, test set) — 대표 성과
| 방법 | VCRE AUC ↑ | Pose AUC ↑ | Median trans. err |
|---|---|---|---|
| LoFTR+KBR | 0.634 | 0.295 | ~2 m |
| DUSt3R | 0.697 | 0.394 | 0.97 m |
| **MASt3R (auto)** | 0.933 | 0.740 | **0.36 m** |
| **MASt3R (direct reg.)** | **0.941** | **0.777** | 0.42 m |

→ 2등(LoFTR+KBR) 대비 **VCRE AUC +30%p (절대)**. matching이 direct regression보다 pose에서 우월 (median rot 3.0° vs 10.8°, Table 1).

### Multi-view pose (CO3Dv2 / RealEstate10K, Table 3, 10 frames)
| 방법 | CO3Dv2 RRA@15 | RTA@15 | mAA(30) | RE10K mAA(30) |
|---|---|---|---|---|
| DUSt3R | 94.3 | 88.4 | 77.2 | 61.2 |
| **MASt3R** | **94.6** | **91.9** | **81.8** | **76.4** |

### Visual localization (Table 4, Aachen Day-Night / InLoc)
- **Aachen top40**: Day 82.2/93.9/99.5, Night 75.4/91.6/100.
- **InLoc top40**: DUC1 **56.1/79.3/90.9**, DUC2 **71.0/87.0/91.6** — InLoc에서 SOTA 크게 능가. top1만으로도 robust.

### MVS (DTU, zero-shot, Table 3e)
- MASt3R Acc **0.403** / Comp **0.344** / Overall **0.374** mm — DUSt3R overall(1.741)의 **약 1/4.7 (≈4.7× 낮은 Chamfer)**. zero-shot인데 domain-trained 방법과 경쟁.

## 한계 / Notes
- **여전히 2-view 본체** — multi-view SfM은 [[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM]]에서 별도 구축.
- **512px 제한** → coarse-to-fine 우회, 약간의 정밀도 손실.
- **Test-time prior 주입 불가** (DUSt3R와 동일 한계) → Pow3R가 해결.
- **License CC BY-NC-SA 4.0** — 상용 불가.
- Metric scale은 학습 데이터의 metric 여부에 의존.

## 심층 분석 (Deep Analysis)

### "매칭을 3D 문제로" 의 의미
- 고전 매칭은 2D 픽셀 대응만 보지만, 대응은 본질적으로 epipolar로 pose·geometry와 묶인 **3D 문제**. DUSt3R가 3D pointmap을 회귀하면서 이미 강한 3D grounding을 가졌고, MASt3R는 그 위에 **명시적 매칭 학습** 을 얹어 robustness(DUSt3R)+정밀도(매칭)를 동시에 확보.
- ablation: matching loss만 학습(III)하면 pose 정확도 악화 → 3D reconstruction task가 매칭을 돕고, metric depth가 매칭을 돕는 **상호 시너지**.

### fast reciprocal matching이 정확도까지 올리는 이유
- 전체 대응집합 M이 아니라 cycle-수렴한 부분집합만 채택 → 구조적으로 **outlier가 걸러진** subset. 속도(64×)와 정확도를 동시에.

### 계보에서의 위치
- DUSt3R(geometry foundation) → **MASt3R(matching+metric)** → MASt3R-SfM(retrieval+BA로 SfM 완성), Splatt3R(+GS head), Pow3R(+prior conditioning).

## 관련 연구와의 위치
| 비교 | 차이 |
|---|---|
| **DUSt3R** | matching head·metric·fast NN·coarse-to-fine 추가. |
| **LoFTR / SuperGlue** | 2D dense/keypoint 매칭. MASt3R는 3D-grounded라 극단 viewpoint(최대 180°)에 강함. |
| **Pow3R** | MASt3R가 아니라 DUSt3R 위에 빌드. prior conditioning 방향. |
| **MASt3R-SfM** | MASt3R를 multi-view SfM 파이프라인으로 확장. |
| **Splatt3R** | MASt3R + Gaussian head로 feed-forward 3DGS. |

## Wiki 컨텍스트 위치
- [[DUSt3R-MASt3R-Pow3R-Comparison]] — 본 3부작 직접 비교 (centerpiece)
- [[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM]] — 본 모델의 SfM 확장
- [[MP-SfM-vs-VGGT]] / [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — downstream 맥락
