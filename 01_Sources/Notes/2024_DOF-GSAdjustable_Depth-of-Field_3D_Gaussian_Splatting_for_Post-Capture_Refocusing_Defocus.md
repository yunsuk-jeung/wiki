---
type: paper-note
pdf: ../PDFs/2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.pdf
arxiv: 2405.17351
venue: preprint
year: 2024
tags: [3DGS, defocus, deblurring]
---

# DOF-GS: Adjustable Depth-of-Field 3D Gaussian Splatting

## 한 줄 요약
3DGS의 pinhole 카메라 가정을 finite-aperture **thin-lens** 모델로 확장하여 post-capture refocusing, aperture/focal-distance 조절, all-in-focus 렌더링을 모두 지원.

## 원리 (Principle)
- Thin lens 모델: focal length F, aperture diameter A, focal distance f → Circle of Confusion (CoC) radius `R^(coc) = (1/2)Q|1/z_o − 1/f|`, `Q = FA` (learnable aperture parameter).
- **Differentiable DOF rendering**: 2D screen-space Gaussian `G'_k`에 isotropic Gaussian blur kernel `G^(coc)` (CoC radius에 비례) convolution → `G''_k = G'_k ⊛ G^(coc)`. 두 Gaussian의 convolution은 또 Gaussian이라 색 구성 무결성 유지.
- View별로 learnable `{f_m, Q_m}` (per-view focal/aperture), 함께 최적화 → 정확한 capture parameter 라벨 불필요.
- **CoC-Guided Detail Enhancement**: ILN (In-Focus Localization Network, 4-layer 2D CNN)으로 in-focus mask `M*_m` 예측 → All-in-Focus image (aperture Q*=0)와 defocused image를 composite하여 detail 보존.
- Loss: `L_rec` (MSE+DSSIM) + `L_detail` + `L_mk` (mask-CoC correlation) + `L_reg` (binary regularizer).

## 결과 (Results)
- 데이터셋: Ma et al. multi-view defocus blur dataset (real + synthetic).
- 정량 지표 (600×400 All-in-Focus novel view):
  - Real: PSNR 24.12 / SSIM **0.7667** (vs PDRF 24.31/0.7559, BAGS 24.17/0.7664, Deblur-GS 24.21/0.7631).
  - Synthetic: PSNR **29.39** / SSIM **0.8914** (vs BAGS 28.89/0.8859, PDRF 29.96/0.8923).
- 고해상도 2400×1600: PSNR 23.45 / SSIM 0.7221 / 39 GB GPU mem (BAGS는 OOM 또는 166% 더 많은 메모리 필요).
- 비교 대상: NeRF, Mip-Splatting, Deblur-NeRF, DP-NeRF, PDRF, BAGS, Deblur-GS.

## 한계 / Notes
- 두 파라미터 (f, Q)로 global DOF 모델링하므로 per-pixel kernel 방식보다 flexibility는 낮지만 물리적으로 ground.
- Future: training 중 camera pose 최적화 (현재는 COLMAP pose 고정).
- 40k iterations, CUDA custom rasterizer.
