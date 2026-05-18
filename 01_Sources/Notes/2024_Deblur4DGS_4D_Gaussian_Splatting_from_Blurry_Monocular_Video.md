---
type: paper-note
pdf: ../PDFs/2024_Deblur4DGS_4D_Gaussian_Splatting_from_Blurry_Monocular_Video.pdf
arxiv: 2412.06424
venue: AAAI 2026
year: 2024
tags: [3DGS, deblurring, motion-blur]
---

# Deblur4DGS: 4D Gaussian Splatting from Blurry Monocular Videos

## 한 줄 요약
Blurry monocular video에서 카메라 + object motion 양쪽 블러를 처리하는 4D-GS — 연속 dynamic representation 추정을 "exposure time parameter 추정" 문제로 재정의.

## 원리 (Principle)
- Static `S` + canonical dynamic Gaussians `C_k` (K개 segment별) + deformation `F`로 4D scene 표현. t-th frame: `D_t = F(C_k, t)`.
- Exposure 시간을 N timestamp로 이산화 → 각 timestamp의 카메라 pose `P_{t,i}`는 MLP camera predictor + interpolation으로, dynamic Gaussian `D_{t,i}`는 인접 integer-timestamp 사이의 learnable exposure parameter `w_t`로 interpolation.
- **Blur-aware variable canonical Gaussians**: 비디오를 K개 segment로 분할 후 각 segment에서 Laplacian-variance가 가장 큰(가장 sharp한) frame을 canonical로 선택 → large motion 표현력 향상.
- Loss: `L_rec = (1−β)L1 + β L_ssim` (β=0.2) + exposure regularization `L_e = max(0, ε − w_t)` + multi-frame `L_mfc` (optical flow alignment) + multi-resolution `L_mrc` (low-res model로 self-supervision).

## 결과 (Results)
- 데이터셋: Stereo Blur Dataset (9 synthetic scenes), Redmi K50 Ultra 6개 real video, BARD-GS 12개 real video.
- 정량 지표 (합성 288×512): PSNR **27.66** / SSIM **0.935** / LPIPS **0.060** — vs 차순위 BARD-GS 26.91/0.923/0.077, DyBluRF 26.04/0.910/0.090.
- 720×1080: PSNR **27.16** / SSIM **0.927** / LPIPS **0.123**.
- 비교 대상: DeformableGS, 4DGaussians, E-D3DGS, Shape-of-Motion, SplineGS, DyBluRF, BARD-GS.

## 한계 / Notes
- Reconstruction과 GT 사이 spatial misalignment 가능 → COLMAP-Free 3DGS 따라 pose 재정렬 후 metric 계산.
- Frame interpolation, video stabilization 등 부가 task에도 적용 가능 (Gaussian filter로 pose smoothing).
- Object motion이 매우 클 때 single canonical Gaussian이 fail → BAV 도입으로 해결.
