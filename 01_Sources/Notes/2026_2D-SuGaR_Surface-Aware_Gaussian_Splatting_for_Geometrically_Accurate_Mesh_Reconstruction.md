---
type: paper-note
pdf: ../PDFs/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.pdf
arxiv: 2605.00569
venue: Eurographics 2026 (Short Paper)
year: 2026
tags: [3DGS, 2DGS, SuGaR, mesh, surface-reconstruction, mono-depth, mono-normal]
---

# 2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate Mesh Reconstruction

## 한 줄 요약
2DGS에 Metric3Dv2의 monocular depth/normal prior로 초기화·정규화를 더하고 DBSCAN clustering pruning + SuGaR식 joint mesh-Gaussian refinement를 결합해 DTU mesh Chamfer 0.67로 SOTA 달성.

## 원리 (Principle)
- **Depth- and Normal-Guided 2DGS init**: SfM 외에 Metric3Dv2로 per-image mono-depth와 normal을 예측. SfM points로 per-image scale을 보정한 뒤, 이미지당 1000 픽셀(중심 50% 영역)에서 mono-depth로 3D position을 back-project하고 mono-normal로 2D Gaussian의 orientation을 초기화 (총 N_samples = min(75000, 1000·N_images)).
- **Normal prior loss**: 기존 2DGS의 rendered-vs-rendered consistency L_c에 더해 L_n = 1 − N · Ñ (Ñ은 mono-normal prior). Specular/repetitive 영역에서의 artifact 완화 (Fig. 2).
- **Clustering-based pruning (DBSCAN)**: depth-prior init가 만드는 spurious Gaussian island를 제거. 각 점에서 k=4 최근접 이웃 거리 d_i^(k)를 구해 ε = P_90({d_i^(k)})로 동적 설정, 가장 큰 cluster만 유지 (7K iter 후 1회 적용).
- **Joint mesh-Gaussian refinement (SuGaR 기반)**: TSDF + marching cubes로 coarse mesh를 추출 → 각 삼각형에 thin 3D Gaussian을 binding (barycentric 좌표). 2DGS는 scale이 2개라 추가 차원을 s_z = 10⁻³로 도입해 "Relaxed 3D" 표면 정렬 surfel 유지. Loss: L_r = L_p + γ L_Lap + δ L_m (γ=5.0, δ=0.1). 8K iter refinement (~8 min on RTX 3090).
- **Loss (init stage)**: L = L_p + λ_c L_c + λ_n L_n + λ_d L_d (λ_c=0.05, λ_n=0.1, λ_d=1000), 7K iter 후 DBSCAN pruning 적용, 총 ~30K iter.

## 결과 (Results)
- 데이터셋: DTU 15 scene (49 또는 64 image/scene, mask 사용).
- 정량 지표 (Mean Chamfer Distance, mm): **2D-SuGaR 0.67** (18.5 min) vs 2DGS 0.80 (10.9 m), GOF 0.74 (75 m), RaDe-GS 0.68 (15.5 m), SuGaR 1.33 (65 m), 3DGS 1.96, MILo 0.68 (35 m), NeuS 0.77 (>12 h). Refinement 없이도 0.72.
- Ablation (Table 2 누적): 2DGS 0.759 → +Normal Init 0.755 → +Normal Prior Loss 0.72 → +Depth Init 0.715 → +Mesh Refinement **0.674**.
- Mesh refinement primitive 비교 (Table 3): Relaxed 3D (s_z=10⁻³) 0.713 vs Strict 2D Base 0.787, Strict 2D Regularized 0.756 — 작은 3차원이 surface-normal 적응을 허용해 핵심적.

## 한계 / Notes
- DTU(controlled object)에 한정 평가, in-the-wild/unbounded scene 미실험.
- Refinement 8K iter는 4K 대비 marginal gain, 15K는 개선 없음 — diminishing return.
- Mesh refinement 단계가 다른 explicit 방법보다 시간 소요 큰 편(7.5 min 추가).
- 향후 depth-based regularization 추가와 ADC 개선이 promising direction이라 명시.
