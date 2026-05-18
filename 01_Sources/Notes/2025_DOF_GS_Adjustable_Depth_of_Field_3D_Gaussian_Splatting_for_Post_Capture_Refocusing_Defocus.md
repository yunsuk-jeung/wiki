---
type: paper-note
pdf: ../PDFs/2025_DOF_GS_Adjustable_Depth_of_Field_3D_Gaussian_Splatting_for_Post_Capture_Refocusing_Defocus.pdf
arxiv: 2405.17351
venue: CVPR 2025
year: 2025
tags: [3DGS, defocus, deblurring]
---

# DOF-GS: Adjustable Depth-of-Field 3D Gaussian Splatting (CVPR 2025)

## 한 줄 요약
[2024_DOF-GS preprint](2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.md)의 CVPR 2025 게재 버전 — finite-aperture thin-lens 카메라 모델과 CoC-guided detail enhancement로 post-capture refocusing/aperture 제어 + AiF rendering 지원.

## 원리 (Principle)
- Thin lens 모델: CoC radius `R^(coc) = (1/2)Q|1/z_o − 1/f|`, `Q = FA` (learnable per-view aperture parameter).
- **Differentiable DOF rendering**: projected 2D Gaussian `G'_k`에 isotropic Gaussian blur kernel `G^(coc)` (Σ^(coc) = aI, `a = (1/(2π·1/4))(R^(coc))²`) convolution → 두 Gaussian의 convolution은 또 Gaussian이라 color 무결성 유지.
- View별 learnable `{f_m, Q_m}` 동시 최적화 (`min Σ L_rec(Ĩ_m, I_m)`, L_rec = MSE + DSSIM).
- **CoC-Guided Detail Enhancement**: ILN (4-layer 2D CNN with Sigmoid) → 렌더된 defocus image / depth / CoC map / view PE / pixel PE를 입력으로 in-focus mask `M*_m` 출력. AiF image (Q*=0)와 defocus image를 mask로 composite하여 `L_detail` 계산.
- 추가 loss: mask-CoC Pearson correlation `L_mk`, binary regularizer `L_reg = −M*_m log(M*_m)`.

## 결과 (Results)
- 데이터셋: Ma et al. multi-view defocus dataset (real + synthetic).
- 정량 지표 (600×400 All-in-Focus NVS):
  - Real: PSNR 24.12 / SSIM **0.7667** (vs PDRF 24.31/0.7559, BAGS 24.17/0.7664).
  - Synthetic: PSNR **29.39** / SSIM **0.8914** (vs PDRF 29.96/0.8923, BAGS 28.89/0.8859).
- 2400×1600: PSNR 23.45 / SSIM 0.7221 / 39 GB GPU mem.
- 비교 대상: NeRF, Mip-Splatting, Deblur-NeRF, DP-NeRF, PDRF, BAGS, Deblur-GS.

## 한계 / Notes
- 2024 preprint와 동일 방법론, CVPR 2025 카메라-ready 버전 (페이지 21297~).
- Two-parameter global DOF는 per-pixel kernel보다 flexibility는 낮지만 물리적 ground.
- Future: training-time camera pose optimization.
- 40k iterations, CUDA custom rasterizer.
