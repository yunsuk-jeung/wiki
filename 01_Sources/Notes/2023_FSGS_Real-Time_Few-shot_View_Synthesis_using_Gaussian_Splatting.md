---
type: paper-note
pdf: ../PDFs/2023_FSGS_Real-Time_Few-shot_View_Synthesis_using_Gaussian_Splatting.pdf
arxiv: 2312.00451
venue: ECCV 2024
year: 2023
tags: [3DGS, sparse-view, densification, mono-depth]
---

# FSGS: Real-Time Few-shot View Synthesis using Gaussian Splatting

## 한 줄 요약
Sparse SfM points 위에서 Proximity-guided Gaussian Unpooling과 monocular depth 기반 pseudo-view 정규화로 few-shot 3DGS를 real-time(203 FPS)으로 동작시키는 프레임워크.

## 원리 (Principle)
- COLMAP의 극소 SfM 포인트로 3DGS 초기화 후, **Proximity-guided Gaussian Unpooling**: 각 Gaussian과 K=3 nearest neighbor 사이의 평균 거리를 proximity score로 정의, threshold 이상이면 두 이웃 사이 중점에 새 Gaussian을 삽입. 메쉬 subdivision에서 영감을 받은 vertex-adding 전략.
- 기존 3DGS의 view-space gradient 기반 densification이 sparse-view에서 oversmooth/overfit를 유발한다는 진단에서 출발.
- **Pseudo-view augmentation**: 인접 두 training camera를 보간한 가상 camera를 노이즈를 더해 샘플링하고 추가 supervision으로 사용.
- **Geometry guidance**: 사전학습 DPT로 monocular depth를 얻고, 절대 스케일 ambiguity를 피하기 위해 렌더된 depth와의 Pearson correlation을 손실로 사용. Differentiable depth rasterization을 alpha-blending으로 구현.
- 손실: L1 + D-SSIM + λ·Pearson depth (λ=0.05). Pseudo-view sampling은 2k iter 이후 활성화.

## 결과 (Results)
- 데이터셋: Mip-NeRF360 (12/24-view), LLFF, DTU, NeRF-Synthetic.
- Mip-NeRF360 12-view: PSNR 19.31 / SSIM 0.577 / LPIPS 0.398 (논문 Table 1). 24-view: PSNR 23.02.
- LLFF: PSNR 19.88 / SSIM 0.612 / LPIPS 0.340. DTU: PSNR 18.36 / SSIM 0.769 / LPIPS 0.201.
- 비교: 3D-GS, Mip-NeRF360, RegNeRF, SparseNeRF, DNGaussian 대비 우위. 렌더 속도 203 FPS, SparseNeRF 대비 2900× 빠름.

## 한계 / Notes
- COLMAP SfM 초기화에 의존 — extremely sparse일수록 unpooling 부담 증가.
- DPT monocular depth 품질이 prior로서의 한계가 됨 (relative depth만 사용).
- Pseudo-view interpolation은 작은 baseline 변화에만 안전.
