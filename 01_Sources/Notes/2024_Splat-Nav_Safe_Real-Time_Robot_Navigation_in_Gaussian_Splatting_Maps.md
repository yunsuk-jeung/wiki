---
type: paper-note
pdf: ../PDFs/2024_Splat-Nav_Safe_Real-Time_Robot_Navigation_in_Gaussian_Splatting_Maps.pdf
arxiv: 2403.02751
venue: T-RO 2025 (preprint v3 Jan 2025)
year: 2024
tags: [3DGS, robotics, navigation, semantic]
---

# Splat-Nav: Safe Real-Time Robot Navigation in Gaussian Splatting Maps

## 한 줄 요약
3DGS의 ellipsoid 표현을 그대로 사용해 ellipsoid-ellipsoid collision test 기반 polytope safe corridor + Bézier spline planning(Splat-Plan)과 PnP 기반 monocular localization(Splat-Loc)을 결합한 안전 navigation pipeline.

## 원리 (Principle)
- 환경 표현: 각 Gaussian의 1σ confidence ellipsoid E_j = {x | (x−μ)^T Σ⁻¹ (x−μ) ≤ χ²₃(γ)}, γ=0.2의 합집합으로 collision geometry 정의 (RGB rendering보다 depth/1σ가 실제 surface와 더 정확).
- Splat-Plan (planning):
  - Theorem 1: 두 ellipsoid 교집합 판정 — K(s) = (μ_b−μ_a)^T [Σ_a/(1−s) + Σ_b/s]⁻¹ (μ_b−μ_a) > 1 ⇔ disjoint. Bisection으로 max K(s) 계산.
  - Voxel grid 생성 → Dijkstra seed path → Corollary 5로 supporting hyperplane polytope 생성 → quadratic program으로 Bézier spline 제어점 최적화 (Bézier convex hull 성질로 corridor 내 보장).
  - GPU 병렬 collision check (수백만 Gaussian과 동시 검사).
- Splat-Loc (localization): RGB → GSplat에서 PnP 기반 pose 추정. SuperPoint+LightGlue로 keypoint 매칭, RANSAC PnP, Levenberg-Marquardt 최적화. 전역 초기화는 FPFH+RGB 증강 디스크립터로 RANSAC point-cloud registration.
- Semantic 확장: language-embedded GSplat(CLIP 등)으로 "go to the microwave" 류 open-vocabulary goal 지원.

## 결과 (Results)
- 평가: Stonehenge(합성) + Statues/Flightroom/Old Union(실세계 COLMAP).
- 안전성: Splat-Plan은 모든 시나리오에서 collision-free, 일부 point-cloud planner는 충돌/실패.
- Splat-Plan ≥ 2 Hz, Splat-Loc ≈ 25 Hz (desktop). NeRF planner 대비 order of magnitude 빠름.
- 124회 hardware drone flight: MoCap/VIO 수준 안전·속도, 단 GSplat 좌표계로의 frame alignment 없음.
- Collision geometry 정확도: GSplat mesh Chamfer 0.031 (3M vertices) vs NeRF point cloud 0.081 (4M).

## 한계 / Notes
- 정적 scene 가정. Dynamic은 §VIII에 간단 논의.
- Map은 사전 학습된 GSplat 전제(online SLAM은 외부).
- Splat-Loc의 pose 정확도는 GSplat 좌표계와 외부 VIO/MoCap 좌표계 불일치 시 추가 transform 필요.
