---
type: paper-note
pdf: ../PDFs/2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.pdf
arxiv: 2405.16544
venue: preprint (May 2024, v1)
year: 2024
tags: [3DGS, SLAM, monocular, loop-closure]
---

# Splat-SLAM: Globally Optimized RGB-only SLAM with 3D Gaussians (arXiv v1)

## 한 줄 요약
DROID-SLAM 기반 frame-to-frame tracking + monocular depth prior로 보강된 proxy depth를 사용하는 RGB-only deformable 3DGS SLAM.

## 원리 (Principle)
- Tracking: recurrent optical flow + DSPO(Disparity, Scale and Pose Optimization) layer로 keyframe pose·disparity·monocular depth scale을 factor graph에서 공동 최적화. 로컬 BA / loop BA / global BA 모두 동일 목적함수, 그래프 구조만 상이.
- Loop closure & global BA: optical flow 평균(< τ_loop), 시간 간격(> τ_t) 두 조건 만족 시 단방향 edge 추가. 20 keyframe마다 online global BA.
- Proxy depth: multi-view consistency 통과한 inlier disparity D̃ + DPT monocular depth D^mono를 픽셀별로 융합 (high-error 지역만 mono로 보강).
- Deformable 3DGS map: keyframe pose/proxy depth 갱신 시 anchor된 Gaussian의 mean·rotation·scale을 광축 방향으로 변형 (D'(u,v)−D(u,v) 만큼 이동).

## 결과 (Results)
- 데이터셋: Replica, TUM-RGBD, ScanNet.
- Rendering on Replica (RGB-only 평균): PSNR 36.45, SSIM 0.95, LPIPS 0.06, ATE 0.35 cm — GlORIE-SLAM(31.04) / MonoGS(31.22) 대비 큰 격차.
- Reconstruction Replica: Depth L1 2.41 cm, Accuracy 2.43, Completion 3.64, Comp.Ratio 84.69 — 모든 지표 1위.
- TUM-RGBD PSNR 25.85 (avg), Depth L1 fr1/room 15.05 cm.
- Memory: Map size 6.5 MB (Replica room0), GPU 17.57 GiB, 1.24 FPS.

## 한계 / Notes
- Spherical harmonics 미적용 (메모리 vs 정확도 trade-off).
- Frame-to-frame tracking만 사용 — frame-to-model 큐 미활용.
- Proxy depth 융합이 단순(normal consistency 등 미적용).
- v1: 3DGS 기반 RGB-only에서 loop closure + proxy depth + online deformation을 모두 처음 결합.
