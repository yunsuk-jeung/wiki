---
type: paper-note
pdf: ../PDFs/2024_MGSO_Monocular_Real-time_Photometric_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf
arxiv: 2409.13055
venue: preprint (v3 Nov 2025)
year: 2024
tags: [3DGS, SLAM, monocular]
---

# MGSO: Monocular Real-time Photometric SLAM with Efficient 3D Gaussian Splatting

## 한 줄 요약
DSO photometric SLAM의 dense pixel point cloud로 3DGS map을 초기화하여 RGB-only로 실시간·메모리 효율 dense 매핑을 수행하는 decoupled SLAM.

## 원리 (Principle)
- Decoupled 2단계 구조: tracking은 DSO(Direct Sparse Odometry) 기반 photometric pixel tracking, mapping은 3DGS.
- DSO pixel selection: 이미지 block별 최고 gradient pixel + low-gradient 보강 픽셀 추가 (3DGS 초기화에 필요한 dense·structured PC를 만들기 위해).
- Low-gradient 평탄 영역은 Delaunay triangulation으로 보간하여 깊이 부여 → flat surface도 dense하게 채움.
- 3DGS mapping: SH 미사용(RGB 직접), photometric loss = (1-λ)|I_r−I_gt|+λ SSIM. Gaussian pyramid(Photo-SLAM 방식) 점진 학습으로 속도 향상.
- Adaptive densify/prune (3DGS 원본 파라미터 유지), 1000 iter마다 splitting/cloning + low opacity prune.

## 결과 (Results)
- 데이터셋: Replica, EuRoC MAV, TUM-RGBD (모두 monocular).
- Replica 평균 PSNR 31.41, map size 4.6 MB, 30 FPS — Photo-SLAM 대비 PSNR +0.95 dB, map 5배 작음 (22.5 MB).
- EuRoC 평균 PSNR 20.44, map 8.3 MB (Photo-SLAM 18.28, 111.8 MB).
- TUM 평균 PSNR 21.26, map 2.85 MB (Photo-SLAM 19.68, 17 MB).
- Replica Aggregated: GPU 7.98 GiB, FPS >30. 진정한 real-time(>24 FPS)을 만족하는 유일 시스템.
- ATE Replica 평균 1.11 cm (Photo-SLAM 1.09).

## 한계 / Notes
- Tracking 정확도는 DSO에 종속(개선 없음).
- Loop closure 미구현 — 향후 global consistency 과제.
- 평탄 영역 깊이는 Delaunay 평균 → 곡면에서 부정확 가능.
