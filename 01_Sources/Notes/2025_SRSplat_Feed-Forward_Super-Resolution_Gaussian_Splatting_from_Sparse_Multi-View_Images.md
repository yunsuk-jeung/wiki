---
type: paper-note
pdf: ../PDFs/2025_SRSplat_Feed-Forward_Super-Resolution_Gaussian_Splatting_from_Sparse_Multi-View_Images.pdf
arxiv: 2511.12040
venue: AAAI 2026
year: 2025
tags: [3DGS, super-resolution]
---

# SRSplat: Feed-Forward Super-Resolution Gaussian Splatting from Sparse Multi-View Images

## 한 줄 요약
Sparse · LR 이미지만으로 단일 forward pass 에 HR 3DGS 를 만드는 feed-forward 프레임워크. MLLM+diffusion 으로 만든 HR reference twin 과 texture-aware density control 로 부족한 high-frequency 정보를 보완.

## 원리 (Principle)
- **Reference Gallery**: 입력 LR 들로 GPT-4o (MLLM) 가 의미적 description 생성 → 사전학습 diffusion (FLUX.1 Kontext) 이 scene 의 HR reference twin 합성 → scene-specific gallery.
- **Reference-Guided Feature Enhancement (RGFE)**: shared CNN encoder 로 LR ↔ reference twin multi-scale feature → coarse-to-fine matching → LR feature 에 high-frequency 정보 융합.
- **Pixel-aligned Gaussian decoder**: 강화된 feature 에서 픽셀당 Gaussian 1개 예측 (depth + opacity MLP + SH/scale/rotation).
- **Texture-Aware Density Control (TADC)**: Sobel-based GT texture richness 를 perceptron 로 학습, texture-rich 영역에 추가 dense Gaussian 을 densification network 로 생성.

## 결과 (Results)
- 데이터셋: RealEstate10K, ACID (train+test), DTU (cross-dataset).
- 정량 (RealEstate10K, 1/4 res): PSNR 23.99 / SSIM 0.802 / LPIPS 0.189 vs pixelSplat 22.80 / 0.720 / 0.358, MVSplat 22.20 / 0.719 / 0.262, TranSplat 22.53 / 0.727 / 0.256.
- ACID 1/4 res: 25.62 / 0.757 / 0.218.
- Cross-dataset (Re10k→ACID): 25.55 / 0.754 / 0.226.
- Inference 0.2 s (per-scene SRGS 300 s).
- 비교 대상: pixelSplat, MVSplat, TranSplat, SRGS, SRGS+FSGS.

## 한계 / Notes
- Reference twin 품질이 MLLM·diffusion 에 의존 → 도메인 외 scene 일관성 위험.
- 학습 cost (5×RTX4090, 10k iter, ~2일) 높음.
- per-pixel single Gaussian 가정 → texture-rich 영역은 TADC 로만 보완.
