---
type: paper-note
pdf: ../PDFs/2025_TrackGS_Optimizing_COLMAP-Free_3D_Gaussian_Splatting_with_Global_Track_Constraints.pdf
arxiv: 2502.19800
venue: AAAI 2026
year: 2025
tags: [3DGS, intrinsic]
---

# TrackGS: Optimizing COLMAP-Free 3D Gaussian Splatting with Global Track Constraints

## 한 줄 요약
Feature track 으로 만든 global 3D anchor (track Gaussian) 와 2D/3D track loss 로 카메라 intrinsics/extrinsics 와 3DGS 를 단일 end-to-end 로 jointly 최적화하는 COLMAP-free 파이프라인.

## 원리 (Principle)
- **Track Gaussians**: 이미지 간 feature correspondence 로 global track 을 추출하고, 해당 3D track point 에 anchored 된 Gaussian 부분집합을 도입.
- **2D track loss (ℓ_t2d)**: track Gaussian 의 reprojection 과 track pixel 사이 오차 → multi-view geometric consistency.
- **3D track loss (ℓ_t3d)**: rendered depth 로부터 back-project 한 3D 점과 track Gaussian 위치의 거리 penalty → 표면 정렬.
- **Differentiable intrinsics**: focal length 등 K 까지 chain rule 로 gradient → bundle adjustment + 3DGS 학습 통합. 어떤 사전 카메라 정보도 불필요.

## 결과 (Results)
- 데이터셋: Tanks & Temples (Church/Horse/Ignatius/Ballroom), CO3D-V2 (4 scene), 자체 Synthetic (4 scene, complex motion).
- 정량 (T&T 평균, PSNR/SSIM/LPIPS): Ours 27.81 / 0.83 / 0.16 vs CF-3DGS 22.61 / 0.66 / 0.36, SFGS 24.04 / 0.62 / 0.28.
- Pose 정확도 (CO3D-V2 ATE, 평균): Ours 0.001 vs CF-3DGS 0.010, SFGS 0.018.
- Synthetic FoV 오차 (4 scene): Ours 0.013° vs CF-3DGS 0.271° (focal 추정).
- 비교 대상: CF-3DGS, SFGS, COLMAP+3DGS.

## 한계 / Notes
- 외부 feature correspondence (e.g. SuperGlue) 와 monodepth 에 의존.
- per-view intrinsics, distortion, dynamic scene 미지원 → future work.
- 복잡한 camera trajectory 에서 photometric 만 사용하는 CF-3DGS·SFGS 보다 강건.
