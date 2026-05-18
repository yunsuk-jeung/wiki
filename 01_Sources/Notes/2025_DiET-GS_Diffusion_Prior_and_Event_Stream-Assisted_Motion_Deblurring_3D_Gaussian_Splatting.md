---
type: paper-note
pdf: ../PDFs/2025_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_Splatting.pdf
arxiv: 2503.24210
venue: CVPR 2025
year: 2025
tags: [3DGS, deblurring, motion-blur]
---

# DiET-GS: Diffusion Prior and Event Stream-Assisted Motion Deblurring 3D Gaussian Splatting

## 한 줄 요약
Event stream (EDI) + pretrained diffusion prior를 모두 활용하는 2-stage motion-deblur 3DGS — 정확한 색과 fine-grained edge detail을 동시에 회복.

## 원리 (Principle)
- **Event-based Double Integral (EDI)**: `I(t+Δt) = I(t)·exp(Θ·E(t))`로 blurry image와 sharp image 관계를 event stream으로 표현 → SfM 초기화용 sharp image 추정에 사용.
- **Stage 1 (DiET-GS)** — losses:
  - `L_blur = (1−λ_1)L_1 + λ_1 L_DSSIM` (blur reconstruction).
  - `L_ev = ||Δ L̂ − ΔL||²` (event reconstruction, log-brightness 도메인).
  - `L_edi = L_edi_gray + L_edi_color + L_edi_simul`: learnable CRF로 brightness/color 분리 supervision, simulated `Î` blur로 cycle consistency.
  - `L_rsd` (Renoised Score Distillation): pretrained diffusion model을 prior로 사용, GT blurry image를 conditioning input으로 사용 (sharp latent가 unavailable).
- **Stage 2 (DiET-GS++)**: 각 Gaussian에 zero-init learnable feature `f_g ∈ R^D` 추가. `ẑ'_0 = z_0 + f_2D`로 latent residual을 3DGS feature로 직접 렌더 → diffusion prior 풀활용. Stage 1의 다른 파라미터는 freeze.

## 결과 (Results)
- 데이터셋: EvDeblur-Blender (4 synthetic scenes from DeblurNeRF, 40ms exposure, 1000FPS averaging + DVS simulator), EvDeblur-CDAVIS (5 real scenes, Color-DAVIS346 RGBG Bayer, 100ms exposure).
- 정량 지표:
  - EvDeblur-Blender: DiET-GS PSNR **26.69** / SSIM **0.8607** / LPIPS **0.1064**; DiET-GS++ MUSIQ **59.91** / CLIP-IQA **0.2960** — vs Ev-DeblurNeRF 24.76/0.8038/0.1788, E2NeRF 24.54/0.7993/0.1624, BAD-GS 22.23/0.7213/0.2012.
  - EvDeblur-CDAVIS: DiET-GS PSNR **34.22** / SSIM **0.9223** / LPIPS **0.0496**; DiET-GS++ MUSIQ **50.44** / CLIP-IQA **0.2415** — vs Ev-DeblurNeRF 32.30/0.8827/0.0571, E2NeRF 31.54/0.8687/0.1059.
- 비교 대상: MPRNet+GS, EDI+GS, EFNet+GS, BAD-NeRF, BAD-GS, E2NeRF, Ev-DeblurNeRF.

## 한계 / Notes
- Stage 1: 100k iter, Stage 2: 2k iter (~20분), RTX 6000.
- DiET-GS는 PSNR/SSIM에서 SOTA, DiET-GS++는 perceptual metric (MUSIQ, CLIP-IQA)에서 SOTA — diffusion prior가 GT 분포에서 약간 벗어나게 만들기 때문.
- Event threshold Θ는 미지 — learnable로 추정. RSD에서 sharp clean image 부재로 GT blurry image를 conditional input으로 사용한 점이 [22] 대비 challenging.
