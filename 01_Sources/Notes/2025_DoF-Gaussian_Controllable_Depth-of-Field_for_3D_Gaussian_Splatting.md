---
type: paper-note
pdf: ../PDFs/2025_DoF-Gaussian_Controllable_Depth-of-Field_for_3D_Gaussian_Splatting.pdf
arxiv: 2503.00746
venue: CVPR 2025
year: 2025
tags: [3DGS, defocus, deblurring]
---

# DoF-Gaussian: Controllable Depth-of-Field for 3D Gaussian Splatting

## 한 줄 요약
Shallow DoF (bokeh) 입력에서 sharp 3DGS를 복원하면서 aperture/focus/CoC shape까지 post-capture 제어 가능한 lens-based 3DGS 프레임워크.

## 원리 (Principle)
- Lens model: CoC radius `r(d) = A|1/F − 1/d|`, learnable aperture `A`, focus distance `F`.
- **Lens-based imaging process** (Algorithm 1): pixel별로 neighborhood traversal하면서 `Func(d, |i−j|) = 1/2 + 1/2·tanh(α(r(d)−l))`로 smooth confuse function 적용 → 미분가능 bokeh 렌더. Gamma `γ` 처리 (`C* = (C^γ ...)^{1/γ}`).
- **Per-Scene Depth Priors**: 단일 monocular depth 네트워크를 COLMAP sparse depth로 silog loss `L_silog = (1/2M)Σ(log(e^s D_pred) − log(D_sparse))²` fine-tune → pseudo-GT `D_pred`. Depth loss `L_depth = ||D − D_pred||²` + normal consistency `L_normal`.
- **Defocus-to-Focus Adaptation**: t iter 이후 `Ψ(x) = 1/(1+e^{−a(x−b)})` (a=15, b=0.3, `x=|1/F−1/d|`) step-like reweighting → sharp 영역 emphasize. Aperture pixel-wise reweight `A' = A·Ψ`.
- Loss: `L = Ψ⊙(L_rec + w_d L_depth) + w_n L_normal`, w_d=0.01, w_n=0.05.

## 결과 (Results)
- 데이터셋: Deblur-NeRF (defocus, 10 scenes), Real Forward Facing, T&T_DB, 자체 synthetic dataset (focus position/aperture 라벨 보유).
- 정량 지표 (Deblur-NeRF defocus 평균은 표에서 scene별 제시): Cake PSNR 26.83 / SSIM **0.808** / LPIPS **0.101** (vs BAGS 27.21/0.818/0.108), Coral PSNR **20.37** / SSIM 0.630 / LPIPS **0.109**, Cups PSNR 26.01 / SSIM 0.817 / LPIPS **0.100** — 대부분 SSIM/LPIPS top-2.
- 자체 synthetic refocusing dataset: PSNR **28.70** / SSIM **0.864** / LPIPS **0.095**, δ_A **0.126** / δ_F **0.079** (vs DoF-NeRF 25.59/0.788/0.207/0.196/0.256).
- All-in-Focus (Real Forward Facing / T&T_DB): PSNR **27.81** / SSIM **0.902** / LPIPS 0.117 (vs Mip-Splatting 27.05/0.893/0.115).
- 비교 대상: Deblur-NeRF, DoF-NeRF, DP-NeRF, BAGS, Deblurring 3DGS, Mip-Splatting.

## 한계 / Notes
- Lens model, depth prior, defocus-to-focus 모두 ablation에서 효과 검증 (full 23.97 vs no-lens 21.31).
- Sparse depth direct supervision은 오히려 더 나쁨 → fine-tuned depth prior 필요.
- Mip-Splatting 기반, 30k iter.
- Applications: aperture/focus/zoom 변경, CoC shape (원/오각형/육각형) 변경 등.
