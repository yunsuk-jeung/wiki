---
type: paper-note
pdf: ../PDFs/2025_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_Wu.pdf
arxiv: 2504.20378
venue: preprint
year: 2025
tags: [3DGS, 2DGS, sparse-view, surface-reconstruction, MVS, mesh]
---

# Sparse2DGS: Geometry-Prioritized Gaussian Splatting for Surface Reconstruction from Sparse Views

## 한 줄 요약
Sparse-view 환경에서 MVS(CLMVSNet) point cloud로 2DGS를 초기화하고, color/feature를 고정한 geometry-prioritized 학습과 reparameterization-based disk regularization, selective Gaussian update를 결합해 3-view DTU mesh reconstruction의 SOTA를 달성.

## 원리 (Principle)
- **MVS initialization**: unsupervised MVS인 CLMVSNet으로 depth map을 예측하고 back-projection으로 dense point cloud를 만들어 2DGS의 init로 사용 (SfM init의 sparsity 문제 해결).
- **Geometrically Enhanced Supervision**: CLMVSNet FPN의 8-channel feature f를 각 Gaussian에 부여하고 RGB color c와 함께 splatting. 학습 동안 c, f를 **고정**해 sparse-view에서의 appearance overfitting을 방지하고 geometry에 집중. cosine similarity 기반 L_fea로 rendered feature 감독.
- **Direct Gaussian Primitive Regularization (DGPR)**: 각 disk Gaussian에서 표준 N(0,I) 샘플 Z'를 Z = p + LZ' (L = RS)로 변환해 R/S/p를 point-set으로 reparameterize. 이 point들을 source/target view에 투영하고 cross-view MVS feature consistency loss L_df로 regularize. Rendered normal n에 대한 L_dn = 1 − R[:,2]ᵀn 보조 손실 추가.
- **Selective Gaussian Update (SGU)**: 기존 ADC 대신, rendered depth/normal로부터 patch-based NCC를 계산해 Gaussian primitive의 NCC_G와 rendered NCC_R을 비교, NCC_R이 더 좋으면 rendered depth로 3D 위치를 재투영해 Gaussian position을 100 step마다 update.
- **Loss**: L = L_rgb + λ1 L_d + λ2 L_n + λ3 L_dr + λ4 L_fea (λ = 1000, 0.05, 1, 0.2).

## 결과 (Results)
- 데이터셋: DTU 15 scene (view 23/24/33, 3-view), BlendedMVS (정성적).
- 정량 지표 (DTU mean Chamfer Distance, mm): **Sparse2DGS 1.13** vs 2DGS 2.81, GOF 2.82, PGSR 2.08, SparseNeuS 1.27, NeuSurf 0.99, C2F2Neus 1.11, Sparsecraft 1.05.
- Init ablation (Table 3): 3-view SfM init 2.81 → 49-view SfM 1.65 → CLMVSNet point cloud 1.27 → +본 방법 **1.13**.
- 학습 시간: 10 min, SparseNeuS 25 min 대비 **2× 빠름**, NeuSurf 10 h 대비 **60× 빠름**.
- Module ablation (Table 2): baseline 2.813 → +MVS init 1.273 → +fixed color 1.212 → +feat. splatting 1.201 → +DGPR 1.142 → +SGU **1.125**.

## 한계 / Notes
- Occlusion 영역에서 MVS feature matching이 실패하면 본 방법으로 error가 전파되어 성능 저하 (저자 명시).
- Color/feature를 고정해 사용 — appearance learning은 희생되고 geometry에 특화.
- Fixed color가 SH=1/2/3보다 mesh accuracy에서 우위 (Table 4: avg 1.21 vs 1.27).
- Disk sampling 수 K는 9→81에서 작은 개선만 (1.145 → 1.139, Table 6).
