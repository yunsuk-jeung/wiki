---
type: paper-note
pdf: ../PDFs/2024_Deblurring_3D_Gaussian_Splatting.pdf
arxiv: 2401.00834
venue: ECCV 2024
year: 2024
tags: [3DGS, deblurring, defocus, motion-blur]
---

# Deblurring 3D Gaussian Splatting

## 한 줄 요약
3D-GS에 작은 MLP를 붙여 각 Gaussian의 covariance/position을 변형해 blur를 시뮬레이션 — 학습 시에만 MLP 사용, 추론 시 원본 3D-GS와 동일하여 **>800 FPS** real-time deblur rendering.

## 원리 (Principle)
- Defocus blur: MLP `F_θ(γ(x_j), r_j, s_j, γ(v)) → (δr_j, δs_j)` — Gaussian의 rotation/scale에 곱해 dispersion 확대로 neighboring pixel interference 모델링. `r̂_j = r_j · min(1.0, λ_s δr_j + (1−λ_s))`, scaling factor도 동일 방식 (≥1로 clip).
- Camera motion blur: MLP가 position offset δx도 추가 출력 → M개 auxiliary Gaussian set 생성, 각각 rasterize 후 평균: `I_b = (1/M) Σ I_i`.
- 추론 시 MLP 미사용 → original Gaussian만 rasterize → real-time.
- **Sparse point cloud 보완**: SfM cloud에 KNN interpolated color로 random 추가 점 N_p (최대 200,000) — far-plane densification.
- **Depth-aware pruning**: pruning threshold `t_p`를 depth로 scale (`1/w_p`) → far 영역의 Gaussian 보존.

## 결과 (Results)
- 데이터셋: Deblur-NeRF benchmark (real defocus 10 scenes, real camera motion blur 10 scenes).
- 정량 지표:
  - Real defocus avg: PSNR **23.85** / SSIM **0.7471** (FPS **804**) — vs Deblur-NeRF 23.46/0.7777 (<1 FPS), PDRF-10 23.71/0.7473 (804 FPS), Sharp-NeRF, NeRF, 3D-GS.
  - Real motion blur avg: PSNR **26.61** / SSIM **0.8224** (FPS **961**) — vs Deblur-NeRF 25.63/0.7775, PDRF-10 25.98/0.7249.
- 비교 대상: NeRF, 3D-GS, Restormer+3D-GS, Deblur-NeRF, Sharp-NeRF, DP-NeRF, PDRF.

## 한계 / Notes
- Defocus에서 PSNR은 PDRF와 비슷하지만 SSIM에서 SOTA, motion blur에서는 PSNR/SSIM 모두 SOTA.
- MLP는 image-space가 아닌 Gaussian의 geometry-space에서 동작하는 점이 핵심 — rasterization 호환.
- Limitation: Volume rendering 기반 NeRF deblur의 MLP를 직접 가져올 수는 없음 (rasterization과 비호환).
