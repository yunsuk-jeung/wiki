---
type: paper-note
pdf: ../PDFs/2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.pdf
arxiv: 2409.08613
venue: preprint
year: 2024
tags: [3DGS, sparse-view, init, DUSt3R, mono-depth]
---

# Dense Point Clouds Matter: Dust-GS for Scene Reconstruction from Sparse Viewpoints

## 한 줄 요약
DUSt3R 기반 dense pointmap 초기화 + dynamic depth mask + Gradient Profile Prior로 sparse-view 3DGS의 초기화 의존성을 해결.

## 원리 (Principle)
- "Dense point clouds matter"라는 가설 — sparse SfM 대신 **DUSt3R**로 multi-view pointmap을 회귀하고, Weiszfeld algorithm으로 초점거리 추정 후 global registration으로 dense init pointcloud 생성.
- **Dynamic depth mask**: far-distance threshold s_f = q_b + (μ_D / √(μ_D² + σ_D²)) · Δq 로 동적 계산, 멀리 있는 배경 노이즈를 마스킹.
- **Depth Correlation Loss**: 렌더 depth와 reference depth 패치 사이 Pearson correlation (절대 스케일 무시).
- **Gradient Profile Prior (GPP) loss**: depth gradient profile alignment로 edge sharpness 강화.
- **3D smoothing filter** 사용으로 Gaussian 크기 제약. Loss = L_RGB + λ_depth·L_depth + λ_GPP·L_GPP. 1000 iter 학습.

## 결과 (Results)
- 데이터셋: Mip-NeRF360, BungeeNeRF (8 input views).
- Mip-NeRF360 8-view: PSNR 12.58 / SSIM 0.210 / LPIPS 0.583. BungeeNeRF: PSNR 18.60 / SSIM 0.567 / LPIPS 0.346.
- 비교: 3DGS (PSNR 9.89), SparseGS (12.43), InstantSplat (12.55), Mip-Splatting (10.43) 대비 우위.
- Ablation: Depth correlation, 3D smoothing, dynamic depth mask 모두 PSNR 기여.

## 한계 / Notes
- PSNR 절대값은 낮음 — 매우 도전적인 8-view 설정.
- DUSt3R 품질에 의존, 학습 시간/품질의 정량 비교 부족.
- "Dense matters"라는 주장은 InstantSplat 등에서도 공유되는 통찰.
