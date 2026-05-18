---
type: paper-note
pdf: ../PDFs/2024_LoopSplat_Loop_Closure_by_Registering_3D_Gaussian_Splats.pdf
arxiv: 2408.10154
venue: 3DV 2025 (preprint Aug 2024)
year: 2024
tags: [3DGS, SLAM, loop-closure, RGB-D]
---

# LoopSplat: Loop Closure by Registering 3D Gaussian Splats

## 한 줄 요약
3DGS submap을 직접 정합(register)하여 loop edge constraint를 만드는 coupled RGB-D SLAM 시스템.

## 원리 (Principle)
- Coupled SLAM: 3DGS submap 단위로 frame-to-model tracking + dense mapping (Gaussian-SLAM 기반).
- Loop detection: NetVLAD 글로벌 디스크립터로 keyframe 자기/교차 유사도 측정 + geometric overlap(r > 0.2)으로 false loop 억제.
- 3DGS Registration: 전통적 FPFH+ICP 대신 두 submap의 viewpoint 간 keyframe localization으로 정의. NetVLAD top-k viewpoint 선택 → differentiable rasterization으로 rendering loss 최소화 → multi-view pose 최적화 + rotation averaging으로 rigid SE(3) 추정.
- Loop edge constraint를 pose graph에 추가, robust line-process 기반 PGO 수행 후 submap 단위 R, t로 Gaussian mean·공분산 일괄 갱신 (deformation 없음, rigid).

## 결과 (Results)
- 데이터셋: Replica, ScanNet, ScanNet++, TUM-RGBD.
- Tracking (ATE RMSE): Replica 평균 0.26 cm (3DGS 베이스라인 최고), ScanNet 평균 6.9 cm, TUM-RGBD 평균 3.33 cm, ScanNet++ 평균 2.05 cm.
- Rendering: Replica PSNR 36.63, ScanNet PSNR 24.92 (3DGS 베이스라인 최고).
- 비교: SplaTAM, MonoGS, Gaussian-SLAM, Loopy-SLAM, GO-SLAM 대비 정확도·메모리 모두 우위. embedding size SplaTAM 대비 8배 작음, peak GPU 7.0 GiB.
- Loop edge 등록은 Loopy-SLAM(FPFH+ICP) 대비 8배 이상 빠름.

## 한계 / Notes
- RGB-D 가정. Spherical harmonics 미사용 (메모리 절감).
- ScanNet GT pose의 정확도 한계로 일부 시각적으로는 GT보다 좋게 보임을 저자도 언급.
- 핵심 통찰: 3DGS의 미분가능 렌더링 자체가 registration 도구가 될 수 있음 (point cloud 기법 부적합).
