---
type: paper-note
pdf: ../PDFs/2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.pdf
arxiv: 2403.20309
venue: preprint
year: 2024
tags: [3DGS, sparse-view, init, DUSt3R, SfM]
---

# InstantSplat: Sparse-view SfM-free Gaussian Splatting in Seconds

## 한 줄 요약
COLMAP/SfM과 ADC 제거 — MASt3R 기반 dense stereo prior + Gaussian Bundle Adjustment로 pose-free sparse-view 3DGS를 수 초 내 학습.

## 원리 (Principle)
- **SfM-free pipeline**: MASt3R로 pair-wise pixel-aligned pointmap과 confidence를 예측, focal averaging(Weiszfeld)으로 단일 초점거리 안정화, MASt3R의 global alignment로 dense pointcloud 형성.
- **Co-visible Geometry Initialization**: 모든 view의 pointmap을 합치면 중복 — view confidence 상위부터 cross-view depth ambiguity 체크로 redundant 포인트를 마스킹. M_j = 1 if |D_proj,j − D_orig,j| < θ.
- **Gaussian Bundle Adjustment (GauBA)**: differentiable rasterizer를 통해 photometric error를 G와 camera pose T 모두에 backprop 하는 end-to-end joint optimization. ADC(Adaptive Density Control) 제거.
- **Confidence-aware optimizer**: O_norm = (1 − sigmoid(O_init))·β 로 low-confidence 포인트에 더 큰 learning rate.
- Test view pose는 추가 photometric optimization으로 정렬. Ours-S 200 iter, Ours-XL 1000 iter.

## 결과 (Results)
- 데이터셋: Tanks and Temples, MVImgNet (각 3/6/12-view).
- Tanks 3-view: SSIM 0.7624 / LPIPS 0.1844 / ATE 0.0191 (Ours-S, 7.5s). Ours-XL 12-view: SSIM 0.8785 / LPIPS 0.1068 / ATE 0.0101 (44.3s).
- MVImgNet 12-view (XL): SSIM 0.7321 / LPIPS 0.2421 / ATE 0.0164.
- 비교: COLMAP+3DGS, COLMAP+FSGS, NoPe-NeRF, CF-3DGS, NeRFmm 모두 outperform. 3-view 기준 COLMAP+3DGS 대비 SSIM 0.3755→0.7624. 학습 시간 20× 단축.

## 한계 / Notes
- 수백 장 dense view 환경에서는 MVS prior가 한계 (수백 view에서 LPIPS는 CF-3DGS 0.09 vs Ours 0.10으로 유사).
- MASt3R 품질에 의존, 학습 시 ADC 부재로 fine detail densification 부족 가능.
- 12-view까지 검증.
