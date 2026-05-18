---
type: paper-note
pdf: ../PDFs/2025_GRAND-SLAM_Local_Optimization_for_Globally_Consistent_Large-Scale_Multi-Agent_Gaussian_SLA.pdf
arxiv: 2506.18885
venue: preprint (Jun 2025)
year: 2025
tags: [3DGS, SLAM, multi-agent, loop-closure, RGB-D]
---

# GRAND-SLAM: Local Optimization for Globally Consistent Large-Scale Multi-Agent Gaussian SLAM

## 한 줄 요약
Submap-local 좌표계 + ICP 기반 inter/intra-agent loop closure로 대규모 outdoor까지 확장한 multi-agent 3DGS SLAM.

## 원리 (Principle)
- Submap-local 최적화: 각 submap을 local frame(identity at first KF)에서 빌드. World-origin 대신 local 좌표에서 R,t 추정 — 회전 grad imbalance 회피, 대규모/outdoor에서 안정.
- Tracking: 2단계. (1) hybrid color-depth odometry로 거친 T_{i-1,i} 추정 → (2) frame-to-model rendering loss로 local frame refinement.
- Submap building: KF 누적 translation/rotation 임계치 초과 시 새 submap 생성, alpha mask·error inlier mask로 외란 영역 무시.
- Loop closure: NetVLAD로 intra-agent(자기 DB) + inter-agent(타 agent DB) 후보 검색. Coarse hybrid registration → fine point-to-plane ICP (fitness f, RMSE ρ로 필터). 양호한 loop만 PGO에 추가.
- Distributed PGO: 노드 = submap origin pose T^g_{a,l}, 엣지 = tracking + intra + inter loop edges. SE(3) log map norm을 information matrix로 가중, GTSAM + Levenberg-Marquardt.
- Map merge: 최적화된 T^g_{a,l}로 Gaussian mean/공분산을 global frame으로 R,t 변환 (color/SH 미수정).

## 결과 (Results)
- 데이터셋: Multiagent Replica (실내), Kimera-Multi Outdoor (1.85 km).
- Single-agent Replica ATE: 평균 0.27 cm (MAGiC-SLAM 0.50, Gaussian-SLAM 38.21).
- Multi-agent Replica ATE: 평균 0.25 cm — MAGiC 0.17 대비 비슷, 다른 multi-agent 압도.
- Kimera-Multi Outdoor ATE: 평균 4.99 m — Gaussian-SLAM 316.92 / MAGiC 60.79 대비 91% 감소.
- Replica PSNR 27.44 (avg), Kimera-Multi PSNR 41.35 (MAGiC 34.26) — 28% 향상 (저자 보고).

## 한계 / Notes
- 실시간 미보장 (논문 명시 X). 두 RTX 3090, 24 GB VRAM 사용.
- Spherical harmonics 미재계산.
- 향후 compression으로 메모리·통신 부담 절감 예정.
