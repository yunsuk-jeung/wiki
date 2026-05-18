---
type: paper-note
pdf: ../PDFs/2025_Splat_SLAM_Globally_Optimized_RGB_only_SLAM_with_3D_Gaussians_CVPRW.pdf
arxiv: 2405.16544
venue: CVPRW 2025
year: 2025
tags: [3DGS, SLAM, monocular, loop-closure]
---

# Splat-SLAM: Globally Optimized RGB-only SLAM with 3D Gaussians (CVPRW)

## 한 줄 요약
arXiv v1과 동일한 RGB-only deformable 3DGS SLAM의 CVPRW 정식 버전 — DSPO + proxy depth + online Gaussian deformation 조합.

## 원리 (Principle)
- Tracking: recurrent optical flow + DSPO layer (DBA + mono-depth scale/shift 정렬) — disparity, scale, pose를 factor graph에서 alternating 최적화.
- Loop closure: optical flow 평균 임계치·시간 간격 조건으로 loop edge 추가, active keyframe만 함께 최적화. 20 KF마다 global BA.
- Proxy depth: multi-view inlier depth D̃ + DPT mono depth D^mono 픽셀별 융합. Eq. (10)대로 invalid 영역만 mono 보강.
- Deformable 3DGS: keyframe pose/proxy depth 변화에 따라 anchor된 Gaussian의 mean·rotation·scale을 광축 방향 보정.
- v1과 동일 파이프라인. 저자 구성: ETH Zürich + Google + INSAIT + TU München.

## 결과 (Results)
- 데이터셋: Replica, TUM-RGBD, ScanNet.
- Rendering on Replica (RGB-only 평균): PSNR 36.45, SSIM 0.95, LPIPS 0.06; ATE 0.35 cm.
- Reconstruction Replica: Depth L1 2.41 cm, Accuracy 2.43, Completion 3.64, Comp.Ratio 84.69 %.
- ScanNet tracking 평균 7.5 cm (HI-SLAM 7.4와 동급); TUM-RGBD 평균 2.1 cm로 RGB-D 방법보다 우위인 케이스 다수.
- Memory: Map 6.5 MB, GPU 17.57 GiB, 1.24 FPS.

## 한계 / Notes
- 버전 차이: arXiv v1과 알고리즘 동일, 저자 명단·실험 표 일부 보강, 출판 venue가 CVPRW 2025.
- Spherical harmonics 미적용, normal consistency 미융합.
- 향후 과제: quadric surface 기반 정규화.
