---
type: paper-note
pdf: ../PDFs/2025_OracleGS_Grounding_Generative_Priors_for_Sparse-View_Gaussian_Splatting.pdf
arxiv: 2509.23258
venue: preprint
year: 2025
tags: [3DGS, sparse-view, generative-prior, MVS]
---

# OracleGS: Grounding Generative Priors for Sparse-View Gaussian Splatting

## 한 줄 요약
"Propose-and-validate" — 3D-aware diffusion(SEVA)이 합성 novel view를 propose하고, MVS 모델(VGGT)의 global-attention map을 3D-aware uncertainty oracle로 사용해 uncertainty-weighted loss로 3DGS를 최적화.

## 원리 (Principle)
- 기존 generative prior는 완전하지만 부정확, regressive(MVS)는 정확하지만 불완전 — 두 접근을 합치는 framework.
- **Stage 1 (Propose)**: SEVA(Stable-Virtual-Camera) 3D-aware diffusion으로 query camera pose에서 dense synthetic view I_j' 생성.
- **Stage 2 (Validate)**: VGGT MVS의 transformer global-attention map (layer 0, 22)을 weighted aggregate해 per-pixel uncertainty U_j = Σ w_l · Ψ^(l)(I_j' | C_k). 높을수록 multi-view evidence 강함.
- **Stage 3 (Uncertainty-Enforced Optimization)**: 
  - GT view에는 standard L_GT = L_photo + λ_depth(t) L_depth (Depth-Anything V2 mono depth, hierarchical 3DGS 방식).
  - Synthetic view에는 L_synth = (1−λ'_ssim−λ_LPIPS)·‖U_j⊙(I_j'−I_j')‖_1 + λ'_ssim·‖(1−SSIM)⊙U_j‖_1 + λ_LPIPS · Ū_j · LPIPS — uncertainty가 낮으면 가중치 감소.
  - 3DGS-MCMC base + opacity/scale reg.
- **Progressive Augmentation**: Beta(α=2, β=4) 분포로 synthetic view sampling 확률을 시간에 따라 변조 — 초기에는 GT 중심, 중기에 synthetic 비중 상승, 후기에 GT 회귀.

## 결과 (Results)
- 데이터셋: Mip-NeRF360 (12/24-view), NeRF Synthetic (8-view).
- Mip-NeRF360 12-view: PSNR 20.32 / SSIM 0.596 / LPIPS 0.350 (Table 1).
- Mip-NeRF360 24-view: PSNR 23.72 / SSIM 0.723 / LPIPS 0.244.
- NeRF Synthetic 8-view: PSNR 24.75 / SSIM 0.905 / LPIPS 0.067 (SSIM/LPIPS 최고, PSNR은 DropGaussian 25.42 대비 2위).
- 비교: CoR-GS, CoMapGS, DropGaussian, FSGS, SparseGS 등 대비 12-view에서 1위.

## 한계 / Notes
- Pipeline 무거움: SEVA + VGGT + 3DGS-MCMC + Depth-Anything V2.
- 24-view에서는 DropGaussian과 차이가 좁아짐 — generative prior의 한계 효용은 데이터 부족 영역에 있음.
- Attention layer 선택(0, 22)은 supplementary 분석에 의존.
