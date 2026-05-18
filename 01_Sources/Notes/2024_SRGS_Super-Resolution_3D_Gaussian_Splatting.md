---
type: paper-note
pdf: ../PDFs/2024_SRGS_Super-Resolution_3D_Gaussian_Splatting.pdf
arxiv: 2404.10318
venue: preprint (v3, 2026)
year: 2024
tags: [3DGS, super-resolution]
---

# SRGS: Super-Resolution 3D Gaussian Splatting

## 한 줄 요약
2D SR prior injection 과 geometry-induced cross-view consistency regularization 으로 LR 멀티뷰만으로 HR 3DGS 를 학습하는 unified framework.

## 원리 (Principle)
- LR 입력에서 정보 부족 → 두 가지 보완 신호 결합:
  - **2D SR prior injection**: pretrained SwinIR/StableSR 가 만든 pseudo-HR 을 supervision 으로 사용.
  - **Cross-view consistency regularization**: HR render 를 downsample 해 LR GT 와 일치시키는 render-and-downsample constraint (공유 G_HR + known camera).
- v3 (2026) 에서는 SRGS 를 **통합 modular framework** 로 재정식화 → SuperGS, GaussianSR, MVGSR, 3DSR, S2Gaussian, IE-SRGS, SplatSuRe 등을 prior/consistency/objective modulation 의 instance 로 해석.
- 학습 prior: SwinIR (predictive) / StableSR (generative).

## 결과 (Results)
- 데이터셋: NeRF Synthetic, Mip-NeRF 360, Tanks & Temples, DeepBlending, LLFF (×4 / ×8 SR).
- 정량 (×4, SRGS+SwinIR): NeRF Synth PSNR 30.83 / Mip-NeRF360 26.88 / T&T 23.41 / DeepBlending 29.40 (3DGS LR baseline 대비 큰 격차).
- 비교 대상: 3DGS LR baseline, SuperGS, GaussianSR, Sequence Matters, MVGSR, 3DSR, S2Gaussian, IE-SRGS, SplatSuRe.

## 한계 / Notes
- v3 의 핵심은 새 방법 제안보다 통합적 분석·재현 — 9개 follow-up 의 main improvement axis 매핑.
- 2D SR pseudo-label 의 multi-view inconsistency 가 핵심 challenge; consistency regularizer 의 보완 효과 검증.
- λ_c 에 비교적 둔감 (안정적 hyperparameter).
