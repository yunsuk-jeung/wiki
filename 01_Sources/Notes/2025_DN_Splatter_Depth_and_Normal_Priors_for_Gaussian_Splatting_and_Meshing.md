---
type: paper-note
pdf: ../PDFs/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.pdf
arxiv: ""
venue: WACV 2025
year: 2025
tags: [3DGS, mono-depth, mesh]
---

# DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing

## 한 줄 요약
Sensor/monocular depth + monocular normal prior를 3DGS optimization에 정규화로 통합해 실내 texture-less 영역의 NVS와 Poisson mesh 추출 품질을 동시에 개선.

## 원리 (Principle)
- **Edge-aware depth loss**: L_D = (1/|D̂|) Σ g_rgb · log(1 + ‖D̂ − D‖_1), g_rgb = exp(−∇I). 로그 페널티가 L1/L2 대비 smoother (실험적으로 보고). RGB gradient가 큰 edge에서 regularization 약화.
- **Monocular depth alignment**: ZoeDepth/DepthAnything의 D_mono에 sparse SfM과 closed-form linear regression으로 per-image scale a, shift b 추정 후 alignment.
- **Normal prediction from Gaussians**: rotation R · OneHot(argmin(s1,s2,s3))으로 최소 scaling 축을 normal로 정의. Alpha-composited normal N̂ = Σ n̂_i α_i T_i.
- **Monocular normal regularization** L_N̂ = (1/|N̂|) Σ ‖N̂ − N‖_1 (Omnidata pseudo-GT). Total variation smoothing L_smooth로 인접 픽셀 normal smooth.
- **Scale loss** L_scale = Σ ‖argmin(s_i)‖_1로 disc-like surfel 유도.
- **Meshing**: 학습 후 train view에서 depth/normal을 back-project, oriented point set → Poisson surface reconstruction (depth level 9, 2M point).

## 결과 (Results)
- 데이터셋: MuSHRoom, ScanNet++.
- MuSHRoom mesh: Chamfer-L1 0.0194 / NC 0.8822 / F-score 0.9243 — Splatfacto(0.0652), SuGaR(0.0620), 2DGS(0.0687) 대비 우위. PSNR 26.8 / SSIM 0.879.
- ScanNet++ mesh: Chamfer-L1 0.0395 / NC 0.8316 / F-score 0.7658. MonoSDF(0.0438) 대비 chamfer 약간 우위, F-score는 SDF가 더 높음.
- ScanNet++ NVS: PSNR 25.03 / SSIM 0.858 (Table 4).
- Ablation: L_D̂ + L_N̂ + L_smooth 모두 조합 시 mesh F-score 최고. Sensor depth init가 SfM init보다 mesh/NVS 모두 우위 (Table 5: 1M point init → C-L1 0.0215).

## 한계 / Notes
- Indoor 데이터에 특화 — outdoor unbounded 미평가.
- Sensor depth (iPhone LiDAR) 없는 경우 monocular depth 품질에 의존.
- Sparse-view paper는 아님 — dense indoor에서 mesh quality 개선이 주된 기여.
