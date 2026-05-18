---
type: paper-note
pdf: ../PDFs/2024_SuperGS_Super-Resolution_3D_Gaussian_Splatting_Enhanced_by_Variational_Residual_Features_a.pdf
arxiv: 2410.02571
venue: preprint
year: 2024
tags: [3DGS, super-resolution]
---

# SuperGS: Super-Resolution 3D Gaussian Splatting Enhanced by Variational Residual Features and Uncertainty-Augmented Learning

## 한 줄 요약
Coarse 단계의 latent feature field 와 fine 단계의 variational residual feature + uncertainty-guided densification/loss 로 HRNVS 를 안정화.

## 원리 (Principle)
- **Two-stage coarse-to-fine**: coarse 단계에서 LR view 만으로 hash-grid 기반 feature field 학습 → fine 단계 init.
- **Variational residual feature**: 각 Gaussian 에 f_res = f_μ + ε·exp(f_σ), ε~N(0,1) 의 잠재 residual 부착 → variance f_σ 가 uncertainty 역할.
- **Multi-view joint learning**: 일관된 view 의 gradient 합산하고 불일치 view 의 gradient 는 상쇄시키도록 묶어 SISR pseudo-label noise 완화.
- **Uncertainty-guided density control / loss**: U(p) > τ_u 인 영역만 추가 densification, ℓ_sr 에 (1-σ(U)) 가중 적용해 신뢰 영역에 SR supervision 집중.
- 학습 prior: pretrained SISR (SwinIR) 의 pseudo-HR image.

## 결과 (Results)
- 데이터셋: Mip-NeRF 360 (1/8→1/2), Deep Blending (1/4→1/1), Tanks & Temples (480×270→1920×1080), NeRF Synthetic (200×200→800×800).
- 정량 (×4 HRNVS): Mip-NeRF360 PSNR 27.12 / SSIM 0.768 / LPIPS 0.262, Deep Blending 29.77 / 0.899 / 0.268, T&T 21.19 / 0.695 / 0.364, NeRF Synth 30.89 / 0.949 / 0.056.
- 비교 대상: 3DGS, 3DGS-SwinIR, Mip-splatting, NeRF-SR, FastSR-NeRF, GaussianSR, SuperGaussian, SRGS.

## 한계 / Notes
- SISR pseudo-label 품질이 최종 quality 좌우 → 학습 시간 증가.
- per-scene 학습 필요 (generalizable 아님).
- uncertainty map 과 error map 의 강한 상관 확인 → 모델링 효과 검증.
