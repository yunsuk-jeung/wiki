---
type: paper-note
pdf: ../PDFs/2025_SPC-GS_Gaussian_Splatting_with_Semantic-Prompt_Consistency_for_Indoor_Open-World_Free-view.pdf
arxiv: 2503.12535
venue: preprint
year: 2025
tags: [3DGS, sparse-view, semantic, init, generative-prior]
---

# SPC-GS: Gaussian Splatting with Semantic-Prompt Consistency for Indoor Open-World Free-view Synthesis from Sparse Inputs

## 한 줄 요약
Video generation (MotionCtrl) 기반 dense init + SAM2 region mask semantic-prompt consistency로 indoor sparse-view에서 RGB + open-vocabulary semantic segmentation을 동시에 제공.

## 원리 (Principle)
- **Scene-layout-based Gaussian Initialization (SGI)**: (a) MotionCtrl 비디오 생성 모델로 각 training view I_i에서 8가지 카메라 trajectory(pan/zoom/rotate) 인접 프레임 8장 생성 → 원본+생성 view 함께 COLMAP SfM. (b) View-constraint Gaussian densification으로 scene-layout point 확보. (c) Outlier Gaussian Removal: 반경 r=1 내 이웃이 P=5 미만이면 주기적으로 제거.
- **Semantic-Prompt Consistency (SPC) Regularization**:
  - **Iterative Stochastic Prompting (ISP)**: SAM2에 training view의 random point를 prompt로 던져 training+pseudo view에 걸친 region mask M_i 생성.
  - **2D View-to-View consistency** L_inter: feature/relevancy map 사이 ratio L2 + cross-entropy.
  - **2D Intra-view contrastive** L_intra: 같은 semantic label feature는 가깝게, 다른 label은 멀게 (SimCLR 류, temperature τ=0.2, patch 128×128).
  - **3D SPC**: max-weight Gaussian 사이 KL divergence loss. Region Boundary Erosion (5×5 morphological)으로 경계 ambiguity 완화.
- Total: L_C + L_S + L_GS + L_S^3d + λ(L_SPC^2d + L_SPC^3d) — 4k iter 이후 λ를 0→1로 증가.

## 결과 (Results)
- 데이터셋: Replica, ScanNet (12 training view).
- Replica: PSNR 22.011 / SSIM 0.792 / LPIPS 0.254 / mIoU 23.960 / mAcc 63.262.
- ScanNet: PSNR 22.401 / SSIM 0.741 / LPIPS 0.368 / mIoU 28.944 / mAcc 68.823.
- 비교: 3DOVS, Feature 3DGS, LangSplat, Gau-Grouping, DNGaussian, FSGS, CoR-GS 대비 SoTA. 저자 보고 3.06 dB PSNR 향상, mIoU +7.3%.

## 한계 / Notes
- MotionCtrl 비디오 생성 품질이 좌우.
- Indoor "inside-out" setup에 특화 — 대형 outdoor에는 미검증.
- CLIP-LSeg에서도 잘 일반화 (supplementary).
