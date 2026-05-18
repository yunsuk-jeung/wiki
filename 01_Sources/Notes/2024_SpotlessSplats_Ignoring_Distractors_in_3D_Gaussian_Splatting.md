---
type: paper-note
pdf: ../PDFs/2024_SpotlessSplats_Ignoring_Distractors_in_3D_Gaussian_Splatting.pdf
arxiv: 2406.20055
venue: preprint (v2)
year: 2024
tags: [3DGS, distractor, robust]
---

# SpotLessSplats: Ignoring Distractors in 3D Gaussian Splatting

## 한 줄 요약
Stable Diffusion feature space 의 unsupervised clustering / MLP 로 transient distractor mask 를 학습해 3DGS 를 casual capture 에 robust 하게 만듦.

## 원리 (Principle)
- **Feature-space outlier detection**: RGB residual 이 아닌 pretrained text-to-image diffusion (Stable Diffusion) 의 semantic feature 에서 outlier 탐지 → 구조화된 distractor 의 spatial support 식별.
- 두 가지 mask: (1) **SLS-agg** — local feature 의 non-parametric agglomerative clustering 으로 inlier/outlier 클러스터 분류; (2) **SLS-mlp** — 작은 MLP 가 unsupervised 로 distractor feature subspace 예측.
- **Utility-Based Pruning (UBP)**: epistemic uncertainty 기반 sparsification 으로 splat 수 2–6× 축소.
- Loss 에 GLO (global appearance), warm-up scheduler, Bernoulli sampling 결합.

## 결과 (Results)
- 데이터셋: RobustNeRF, NeRF On-the-go.
- 정량 (RobustNeRF 평균, ×의 PSNR/SSIM/LPIPS): SLS-mlp w/ UBP 25.77 / 0.90 / 0.10 vs vanilla 3DGS 22.60 / 평균, RobustFilter 24.85.
- NeRF On-the-go 3 장면 평균 (Mountain/Fountain/Corner): SLS-mlp PSNR 22.93·23.19·26.74 (3DGS 대비 큰 격차).
- UBP 로 학습 ≥2× / inference 3× 속도 향상.
- 비교 대상: 3DGS, RobustFilter, NeRF-HuGS, NeRF On-the-go, MipNeRF360, RobustNeRF.

## 한계 / Notes
- text-to-image feature 의 의미 표현 한계 → soft shadow 처럼 의미 unclear 한 transient 는 미탐지.
- Distractor 와 non-distractor 가 같은 semantic class 이면서 image 상 가까울 경우 over-masking 가능.
- Phototourism 같은 long-term appearance change 보다는 casual capture 의 짧은 transient 에 초점.
