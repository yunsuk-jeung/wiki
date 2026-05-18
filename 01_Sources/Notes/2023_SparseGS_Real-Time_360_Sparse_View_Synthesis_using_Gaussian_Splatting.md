---
type: paper-note
pdf: ../PDFs/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.pdf
arxiv: 2312.00206
venue: 3DV 2025
year: 2023
tags: [3DGS, sparse-view, mono-depth, generative-prior]
---

# SparseGS: Sparse View Synthesis using 3D Gaussian Splatting

## 한 줄 요약
360도 unbounded sparse-view 3DGS에서 floater와 background collapse를 해결하기 위해 새 depth rendering, diffusion SDS, depth warping, floater pruning을 결합.

## 원리 (Principle)
- **두 가지 새 depth rendering**: (1) **Mode-selection depth** — 가장 가중치 큰 Gaussian의 깊이로 정의 (argmax T·α), (2) **Softmax-scaling depth** — softmax(β·w) 기반 미분 가능한 mode 근사. β→∞이면 mode와 같음.
- **Patch-based depth correlation loss**: Marigold monocular depth와 softmax-scaling depth를 N개 패치로 나눠 Pearson correlation으로 정렬. 절대 스케일 없이 패치 단위 구조만 일치시킴.
- **Unseen Viewpoint Regularization (UVR)**: (a) Stable Diffusion 2.1을 prior로 한 **SDS loss**가 멀리 떨어진 가상 시점에서 디테일을 보존, (b) **Depth warping loss**가 monocular depth로 가까운 시점으로 재투영해 추가 supervision을 만듦.
- **Advanced Floater Pruning**: mode-depth와 alpha-depth 차이가 클수록 floater일 가능성이 높다는 관찰로, 학습 종료 시 false-mode Gaussian을 제거.

## 결과 (Results)
- 데이터셋: Mip-NeRF360 (12/24-view), LLFF, DTU.
- Mip-NeRF360 12-view: PSNR 19.37 / LPIPS 0.398 / SSIM 0.577 (논문 Table 1). 24-view: PSNR 23.02 / SSIM 0.713.
- LLFF: PSNR 19.86 / LPIPS 0.322 / SSIM 0.668. DTU: PSNR 18.89 / SSIM 0.834.
- 비교: 3DGS, Mip-NeRF360, RegNeRF, SparseNeRF, FSGS, DNGaussian 대비 우위 (특히 360 unbounded에서).
- Ablation: Depth PCC +1.37 dB, UVR +0.33 dB, Floater Pruning +0.28 dB.

## 한계 / Notes
- Stable Diffusion SDS 비용이 크며 학습 후반(2/3 지점)부터만 활성화.
- Monocular depth 품질에 warping이 좌우됨.
- Floater pruning은 mode/alpha bimodality 가정에 의존.
