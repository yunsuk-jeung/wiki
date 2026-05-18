---
type: paper-note
pdf: ../PDFs/2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.pdf
arxiv: ""
venue: CVPR 2025
year: 2025
tags: [3DGS, sparse-view, init, SfM]
---

# EAP-GS: Efficient Augmentation of Pointcloud for 3D Gaussian Splatting in Few-shot Scene Reconstruction

## 한 줄 요약
SfM 단계에서 **2-view track**까지 허용하는 Attentional Pointcloud Augmentation (APA)로 sparse SfM의 약점 영역(저질감/주변부)을 보강해 3DGS few-shot 품질을 개선.

## 원리 (Principle)
- 핵심 관찰: 표준 COLMAP은 ≥3 view에서 보이는 track만 triangulate → few-shot에서 대다수 영역이 누락. 3DGS의 입력 의존성을 inadequate initialization으로 정의.
- **Attentional Pointcloud Augmentation (APA)**:
  1) 1차 COLMAP으로 coarse pointcloud X_c 와 pose P 획득.
  2) Attention region M_i = I_i \ C(π(P_i, X_c))를 DBSCAN clustering으로 정의 — 즉 기존 dense 영역 제외한 sparse·texture 약한 영역만 마스킹.
  3) M_i 안에서만 feature 추출 후 **2-view triangulation** X' = T(x_i', x_j', P_i*, P_j*)을 허용 (track length ≥ 2).
  4) X_f = X_c ∪ X_a 로 최종 pointcloud 구성.
- DetectorfreeSfM (LoFTR 류) 사용으로 texture-poor 영역에서 feature 추출 강화.
- Reconstruction stage는 vanilla 3DGS 그대로 (loss = (1−λ)L1 + λD-SSIM).

## 결과 (Results)
- 데이터셋: LLFF (3 view), Mip-NeRF360 (12 view).
- LLFF: PSNR 18.93 / SSIM 0.6399 / LPIPS 0.1792 (총 init+train 1.75min).
- Mip-NeRF360: PSNR 18.08 / SSIM 0.4998 / LPIPS 0.3696 (2.06min).
- 비교: 3DGS(14.63), DRGS(17.48), FSGS(19.10), CoR-GS(18.73) 대비 SSIM/LPIPS 우위. APA를 FSGS·CoR-GS·DRGS·3DGS에 plug-in해도 모두 향상.

## 한계 / Notes
- 2-view track은 multi-view보다 triangulation 오차 큼 — attention region 한정으로 부분적 완화.
- Test view extrapolation은 여전히 어려움 (저자 명시).
- 추가 SfM 1회 — 학습 시간 증가는 미미.
