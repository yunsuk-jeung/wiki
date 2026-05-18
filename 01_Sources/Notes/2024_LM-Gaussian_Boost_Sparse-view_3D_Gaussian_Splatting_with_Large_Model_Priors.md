---
type: paper-note
pdf: ../PDFs/2024_LM-Gaussian_Boost_Sparse-view_3D_Gaussian_Splatting_with_Large_Model_Priors.pdf
arxiv: 2409.03456
venue: preprint
year: 2024
tags: [3DGS, sparse-view, init, DUSt3R, generative-prior, mono-depth]
---

# LM-Gaussian: Boost Sparse-view 3D Gaussian Splatting with Large Model Priors

## 한 줄 요약
DUSt3R(stereo prior) + Marigold(depth) + ControlNet(diffusion repair) + video diffusion을 통합해 360도 sparse-view 3DGS를 실패 초기화·overfit·detail loss 세 문제에 대해 동시에 보강.

## 원리 (Principle)
- **Background-Aware Depth-guided Initialization**: DUSt3R pointmap을 monocular depth (Marigold)로 정제. Foreground/background median-depth로 분리하여 confidence threshold τ_bg < τ_fg를 따로 적용. Geometry-based cleaning은 cross-view reprojection (|Z_r − Z_q'| > τ_1 ∧ η_q − η_r > τ_2) 으로 floater 제거.
- **Multi-modal Regularized Gaussian Reconstruction**: photometric L1+SSIM, multi-scale Pearson depth loss(global+local patches, Marigold prior), cosine-constrained normal loss, weighted virtual-view loss(point-rendered RGB 가이드).
- **Iterative Gaussian Refinement**: ControlNet+LoRA 기반 Gaussian Repair Model이 blurry 렌더링을 sharp 이미지로 변환, pseudo-GT로 재학습. ζ iter마다 반복.
- **Scene Enhancement**: Zeroscope-XL video diffusion (denoising strength 0.1)로 camera trajectory에 따른 frame consistency 강화.

## 결과 (Results)
- 데이터셋: Tanks and Temples, Mip-NeRF360, LLFF (4/8/16 views).
- Tanks 16-view: PSNR 20.54 / SSIM 0.6875 / LPIPS 0.2300. MipNeRF360 16-view: PSNR 19.22 / SSIM 0.5800 / LPIPS 0.3000.
- 비교: FreeNeRF, SparseNeRF, DNGaussian, Scaffold-GS, Splatfield, CoR-GS, InstantSplat 대비 모든 view setting에서 1위.
- A6000 GPU, 6000 iter 학습 (Gaussian repair 2000 step).

## 한계 / Notes
- Pipeline이 매우 무겁고 large model 4종 의존 (DUSt3R, Marigold, ControlNet, Zeroscope).
- Diffusion repair는 hallucination 위험 — original input fidelity가 trade-off.
- LLFF 정량 결과는 본문에 명시 X (실험 셋팅에는 포함).
