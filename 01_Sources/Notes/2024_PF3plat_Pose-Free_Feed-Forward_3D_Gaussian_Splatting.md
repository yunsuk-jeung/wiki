---
type: paper-note
pdf: ../PDFs/2024_PF3plat_Pose-Free_Feed-Forward_3D_Gaussian_Splatting.pdf
arxiv: 2410.22128
venue: ICML 2025
year: 2024
tags: [3DGS, pose-free, feed-forward, NVS, sparse-view]
---

# PF3plat: Pose-Free Feed-Forward 3D Gaussian Splatting for Novel View Synthesis

## 한 줄 요약
Unposed sparse 이미지에서 monocular depth + visual correspondence로 coarse alignment 후 lightweight refinement로 pixel-aligned 3DGS를 한 번의 feed-forward로 생성.

## 원리 (Principle)
- **Coarse alignment**: pretrained mono-depth (UniDepth/Piccinelli)로 초기 D_i, correspondence(RoMa-style Lindenberger)로 robust solver로 초기 pose P_i를 한 번에 얻어 pixel-aligned Gaussian centers의 misalignment를 완화.
- **Fine alignment — depth refinement**: depth feature F_i를 self-attention Transformer T_depth가 처리해 pixel-wise offset Δδ_i 예측. D̂_i = D_i + Δδ_i. Depth network는 fine-tune 안 함 → forgetting 회피.
- **Pose refinement**: refined depth로 P_ij 재계산 후 power-iteration synchronization → 절대 pose, 그리고 Plücker embedding + pose token P_CLS로 self/cross-attention하여 ΔR, Δt 예측.
- **Geometry-aware confidence**: plane-sweeping multi-view cost volume C^multi와 mono-depth one-hot guidance cost volume C^guide를 cross-attention으로 aggregate, softmax max → S^geo. Gaussian의 opacity/cov/color prediction에 conditioning.
- **Losses**: photometric (L2+SSIM+LPIPS) + 2D-3D consistency (Huber on reprojection) + 3D-3D consistency (corresponding Gaussian center distance) — gradient를 depth/pose로 흘려보내는 feedback loop.

## 결과 (Results)
- 데이터셋: RealEstate10K, ACID, DL3DV (모두 large-scale, indoor+outdoor).
- RealEstate10K avg: PSNR 23.589 / LPIPS 0.181 / SSIM 0.782 / Rot Avg 1.756° / Trans Avg 9.474 (CoPoNeRF 19.536 / 0.499 — 4 dB 향상).
- ACID avg: PSNR 22.440 / LPIPS 0.323 / SSIM 0.649. Pose-free 모두 능가.
- DL3DV small/large: PSNR 19.822 / 22.668, Rot 4.338°/3.448° (CoPoNeRF PSNR 15.509/17.586, 5 dB 향상).
- Cross-dataset(Re10K→DL3DV): PSNR 21.532, CoPoNeRF 16.330.
- Speed: 2/6/12 view 0.390/0.392/0.394s — InstantSplat(53s) 대비 압도, +TTO 24s.
- 비교: DBARF, FlowCAM, CoPoNeRF, InstantSplat, CF-3DGS, PixelSplat/MVSplat(GT pose).

## 한계 / Notes
- ACID dynamic/large-scale에서는 MASt3R 대비 약간 뒤짐 — depth network가 metric depth 추정에 어려움.
- Robust solver를 매 pairwise 조합에 돌려야 해서 N=12에서 DBARF보다 느릴 수 있음. Rendering은 0.00247s/view.
- Coarse alignment 품질에 의존, depth network 직접 fine-tune은 발산 유발.
- (0) baseline은 median에서 final보다 좋아 — 학습 기반과 robust solver의 trade-off 잔존.
