---
title: SLAM
type: concept
status: draft
date: 2026-05-14
tags: [SLAM, robotics, perception, vslam, lidar-slam]
aliases: [Simultaneous Localization and Mapping]
---

# SLAM

## Summary

**Simultaneous Localization and Mapping** — 로봇이 미지의 환경에서 자신의 pose를
추정하면서 동시에 지도를 만드는 문제. 자율주행·드론·실내 모바일 로봇의 핵심 기술.

크게 입력 센서로 분류한다:
- **VSLAM** (Visual SLAM): RGB / RGB-D / stereo 카메라
- **LiDAR SLAM**: 3D point cloud
- **VIO / VI-SLAM**: 카메라 + IMU
- **Multi-sensor fusion**: V + L + I + GPS 등

## Core Concepts

### Frontend / Backend 구조

- **Frontend**: 매 프레임 feature extraction + matching, motion estimation (PnP / ICP),
  keyframe selection
- **Backend**: pose graph optimization, bundle adjustment, loop closure detection
  - **Marginalization (Schur 보수) + First-Estimate Jacobians**: 창 크기 고정 위해 오래된
    상태 제거 시 정보를 dense prior로 보존, FEJ로 관측 불가 영공간 유지. 대표:
    [[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery|Basalt (VI Mapping with NFR)]] —
    marginalization prior를 희소 비선형 factor로 무손실 변환(NFR)해 저프레임 전역 BA에 전달.

### Map representation

- **Sparse**: feature point cloud (ORB-SLAM3, VINS-Fusion)
- **Dense**: voxel grid, TSDF (KinectFusion), surfel (ElasticFusion)
- **Neural**: NeRF-SLAM, **3DGS SLAM** (SplaTAM, MonoGS, GS-ICP, Photo-SLAM 등 — 신규 트렌드)

### Key Challenges

- Drift accumulation → loop closure 필요
- Dynamic scene, transient objects
- Illumination / appearance 변화
- Computational budget (real-time)
- Map persistence / relocalization

## Modern Trends (2024-2026)

1. **Dense neural SLAM**: NeRF → 3DGS 기반 systems
   ([[Gaussian-Splatting-Robust-Input]] Part A 참고)
2. **Semantic SLAM**: SAM, CLIP embedding 결합
3. **Learning-based VIO**: DROID-SLAM 등 differentiable BA
4. **Foundation model 기반 frontend**: matching prior (LoFTR, MASt3R)

## Related Pages

- [[3D Gaussian Splatting]] — 신규 dense map representation
- [[Gaussian-Splatting-Robust-Input]] — 3DGS SLAM 시스템 비교
- [[IMU Preintegration]] — VIO 백엔드에서 IMU를 BA factor로 압축 (Basalt)
- [[NFR Mapper]] — marginalization prior → 비선형 factor 복원 후 전역 맵 최적화 (Basalt)
- [[HashBow-vs-DBoW2]] — loop-closure place recognition의 BoW 방식 비교

## Sources

- Cadena et al. **Past, Present, and Future of SLAM: Towards the Robust-Perception Age**,
  IEEE T-RO 2016. [arXiv:1606.05830](https://arxiv.org/abs/1606.05830)
- Macario Barros et al. **A Comprehensive Survey of Visual SLAM Algorithms**,
  Robotics 2022.
- Zhu et al. **3D Gaussian Splatting in Robotics: A Survey**, arXiv:2410.12262.
- Usenko et al. **Visual-Inertial Mapping with Non-Linear Factor Recovery**, IEEE RA-L 2019
  (Basalt). → [[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery|paper note]]
