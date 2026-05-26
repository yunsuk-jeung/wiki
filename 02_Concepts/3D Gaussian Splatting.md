---
title: 3D Gaussian Splatting
type: concept
status: draft
date: 2026-05-14
tags: [3DGS, novel-view-synthesis, rendering, neural-rendering]
aliases: [3DGS, Gaussian Splatting]
---

# 3D Gaussian Splatting

## Summary

3D Gaussian Splatting (3DGS)은 장면을 수백만 개의 **anisotropic 3D Gaussian primitive**로
표현하고, 미분 가능한 **rasterization** (tile-based splatting)으로 렌더링하는
novel-view-synthesis 방법이다. NeRF 계열의 volumetric ray marching을 대체해
**실시간 렌더링** (≥30fps, 종종 100fps+) 과 **수분~수십분 학습**을 동시에 달성한 것이
핵심 기여.

원논문: Kerbl et al. **3D Gaussian Splatting for Real-Time Radiance Field Rendering**,
SIGGRAPH 2023. [Project](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) ·
[arXiv:2308.04079](https://arxiv.org/abs/2308.04079)

## Core Concepts

각 Gaussian은 다음 파라미터를 가진다:

- **Position** $\mu \in \mathbb{R}^3$ — 중심 좌표
- **Covariance** $\Sigma \in \mathbb{R}^{3\times 3}$ — 모양/회전 (positive semi-definite,
  실제로는 scaling vector $s \in \mathbb{R}^3$와 quaternion rotation $q$로 분해해 저장)
- **Opacity** $\alpha \in [0,1]$
- **Color** — view-dependent하게 **Spherical Harmonics (SH)** 계수로 표현 (보통 degree 3)

렌더링은 각 Gaussian을 카메라 좌표계로 투영해 2D Gaussian으로 만들고, depth 순으로
**alpha blending** (forward EWA splatting 변형).

학습은 photometric loss (L1 + D-SSIM)로 SGD; **adaptive density control**로 학습 중에
Gaussian을 split / clone / prune 한다.

## Key Properties

| Property | 3DGS | NeRF (vanilla) |
|---|---|---|
| Rendering | rasterization, real-time | volumetric, slow |
| Representation | explicit point primitives | implicit MLP |
| Training time | minutes | hours |
| Memory | 100s MB ~ GB (dense) | 10s MB |
| Editing | 직접 조작 쉬움 | 어려움 |

## Related Pages

- [[2D Gaussian Splatting]] — surface-aligned 변종 (Huang 2024) 및 image-domain 2D GS 와의 disambiguation
- [[Gaussian Splatting Rasterizers]] — vanilla (Inria) vs gsplat (Nerfstudio) 구현체 비교
- [[Gaussian-Splatting-Deblurring]] — motion/defocus blur 입력 대응
- [[Gaussian-Splatting-Robust-Input]] — 화질 저하 / 로봇 trajectory 대응
- [[Gaussian-Splatting-Floater-Removal]] — floater 원인과 제거 방법 카테고리별 정리
- [[SLAM]] — 3DGS 기반 dense SLAM (SplaTAM, MonoGS 등)

## Sources

- Kerbl, Kopanas, Leimkühler, Drettakis. **3D Gaussian Splatting for Real-Time Radiance
  Field Rendering**, SIGGRAPH 2023. [arXiv:2308.04079](https://arxiv.org/abs/2308.04079)
- [Awesome 3D Gaussian Splatting (MrNeRF)](https://mrnerf.github.io/awesome-3D-gaussian-splatting/)
  — 분야 전반 추적용
