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
- [[bear_vslam]] — Pennybot 자체 VSLAM 모듈

## Sources

- Cadena et al. **Past, Present, and Future of SLAM: Towards the Robust-Perception Age**,
  IEEE T-RO 2016. [arXiv:1606.05830](https://arxiv.org/abs/1606.05830)
- Macario Barros et al. **A Comprehensive Survey of Visual SLAM Algorithms**,
  Robotics 2022.
- Zhu et al. **3D Gaussian Splatting in Robotics: A Survey**, arXiv:2410.12262.
