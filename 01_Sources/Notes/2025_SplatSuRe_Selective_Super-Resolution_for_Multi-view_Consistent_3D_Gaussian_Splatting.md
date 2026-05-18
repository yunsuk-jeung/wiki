---
type: paper-note
pdf: ../PDFs/2025_SplatSuRe_Selective_Super-Resolution_for_Multi-view_Consistent_3D_Gaussian_Splatting.pdf
arxiv: 2512.02172
venue: CVPR 2026 (preprint)
year: 2025
tags: [3DGS, super-resolution]
---

# SplatSuRe: Selective Super-Resolution for Multi-view Consistent 3D Gaussian Splatting

## 한 줄 요약
LR view 중 close-up view 가 이미 갖고 있는 high-frequency 단서를 활용해, undersampled 영역에만 SR pseudo-label 을 선택적으로 주입함으로써 multi-view 일관성을 보존.

## 원리 (Principle)
- **Per-Gaussian fidelity score**: 각 Gaussian 의 모든 train view 에서 screen-space radius r_t^i 의 ratio (max/현재) 를 sigmoid 로 매핑 (k=0.05). ratio < τ 이면 다른 view 가 더 높은 해상도로 본 것이므로 점수 ↑, 즉 LR supervision 으로 충분.
- **Per-view weight map W_t**: weight = (1 − Render(score_G)) + Render(1_{M(t)}). max-radius view 또는 3 view 이하 관측 Gaussian 은 weight 0. → undersampled 영역에서만 SR loss 강화.
- **Selective SR training**: ℓ = (1−γ) ℓ_LR + γ ℓ_SR, 여기서 ℓ_SR 은 W_t 로 spatially weighted. ℓ_LR 은 HR render 의 downsample 과 LR GT 사이의 일관성 유지.
- 학습 prior: pretrained StableSR (또는 SwinIR) 의 SR image. SRGS unified framework 의 "selective supervision" instance.

## 결과 (Results)
- 데이터셋: Tanks & Temples (×4, 19 scene), Deep Blending, Mip-NeRF 360.
- 정량 (T&T): Ours+StableSR SSIM 0.784 / PSNR 23.81 / LPIPS 0.272 / FID 37.72 (SRGS+StableSR 0.771 / 23.32 / 0.286 / 49.11, 3DGS LR 0.669 / 19.41 / 0.350).
- DeepBlending: 0.872 / 29.01 / 0.306; Mip-NeRF 360: 0.740 / 26.34 / 0.323 (Mip-splatting 가 부분적으로 더 우수).
- 비교 대상: 3DGS(LR), 3DGS+StableSR, Mip-splatting, SRGS+StableSR.

## 한계 / Notes
- LR 로 이미 잘 제약된 영역의 추가 SR refinement 는 보수적으로 skip → high-contrast 경계에서 detail loss 가능.
- 단일 upsampling scale; multi-scale 확장은 future work.
- ratio threshold τ=1.1 권장; τ→∞ 는 SRGS, τ=0 은 3DGS 와 동치.
