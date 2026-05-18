---
type: paper-note
pdf: ../PDFs/2025_Initialize_to_Generalize_A_Stronger_Initialization_Pipeline_for_Sparse-View_3DGS.pdf
arxiv: 2510.17479
venue: preprint
year: 2025
tags: [3DGS, sparse-view, init, SfM]
---

# Initialize to Generalize: A Stronger Initialization Pipeline for Sparse-View 3DGS

## 한 줄 요약
"Initialization이 성능 상한을 결정, regularization은 그 안에서만 개선"이라는 통제 실험 → low-frequency-aware SfM + 3DGS Self-Initialization + Point-Cloud Regularization 3단 init 파이프라인을 제안.

## 원리 (Principle)
- **Empirical study**: Init_v6/v12/vall (SfM에 사용된 view 수)를 controlled variable로 두고 FSGS, CoR-GS, DropGaussian, 3DGS 비교 → regularization은 init level 안에서 small lift, 최종 PSNR band는 init strength에 의해 결정됨.
- **(1) Low-Frequency-Aware SfM**: Sobel gradient 기반 high-frequency mask로 I_mask 생성. 원본+마스킹 2N view를 함께 SfM에 투입, EAP-GS와 달리 track length ≥ 2를 처음부터 허용하여 균일 분포의 dense point cloud 확보.
- **(2) 3DGS Self-Initialization**: SH degree 0, downsample image로 light-weight first-pass 3DGS를 학습 후 각 Gaussian center μ와 DC color를 새로운 point cloud P_1로 채취. Photometric supervision을 3D point로 변환.
- **(3) Point-Cloud Regularization**: P_init = P_0 ∪ P_1에 3단계 cleaning — (a) single-view supported point는 multi-view neighbor에 가까운 top-20%만 유지, (b) K=1000 K-means clustering으로 중심 근처 30% 유지(나머지 70% 제거), (c) PCA normal cosine 유사도 ≥ 0.2 일관성 필터.

## 결과 (Results)
- 데이터셋: Mip-NeRF360 (12-view), LLFF (3-view).
- Mip-NeRF360: PSNR 19.77 / SSIM 0.5892 / LPIPS 0.3374 (10m48s, 5k iter). +DropGS: 20.07 / 0.5992 / 0.3276 (10k iter).
- LLFF: PSNR 19.60 / SSIM 0.6681 / LPIPS 0.1852.
- 비교: 3DGS, FSGS, CoR-GS, EAP-GS, DropGS 모두 outperform. Ablation: Low-Frequency-Aware SfM +0.73 dB, 3DGS Self-Init +0.17 dB, regularization 단계 추가로 +0.31 dB.

## 한계 / Notes
- First-pass 3DGS 추가 학습 비용 — 그러나 EAP-GS와 시간 유사.
- "Initialization > regularization" 결론은 본 실험 환경(12-view Mip-NeRF360)에 한정될 수 있음.
- DropGS와 결합 시 추가 이득 — orthogonal한 접근.
