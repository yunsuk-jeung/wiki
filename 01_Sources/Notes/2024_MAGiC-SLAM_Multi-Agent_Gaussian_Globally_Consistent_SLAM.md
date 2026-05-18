---
type: paper-note
pdf: ../PDFs/2024_MAGiC-SLAM_Multi-Agent_Gaussian_Globally_Consistent_SLAM.pdf
arxiv: 2411.16785
venue: CVPR 2025 (preprint Nov 2024)
year: 2024
tags: [3DGS, SLAM, multi-agent, loop-closure, RGB-D]
---

# MAGiC-SLAM: Multi-Agent Gaussian Globally Consistent SLAM

## 한 줄 요약
임의 다중 에이전트를 지원하는 중앙 서버형 multi-agent 3DGS SLAM — DinoV2 기반 loop detection + FPFH/RANSAC/ICP loop registration + coarse-to-fine submap merging.

## 원리 (Principle)
- Agent side: submap 단위 RGB-D tracking + mapping. Pose Initialization은 multi-scale voxelized ICP(coarse-to-fine), 이후 frame-to-model re-rendering loss로 refine. SH 미사용.
- Submap rotation: submap 누적 frame θ_submap마다 닫고 새 submap 생성. Frustum-내 0이 아닌 opacity Gaussian만 서버로 전송 → 디스크/대역폭 절감.
- Server side: 모든 에이전트의 submap·이미지 features 저장.
  - Loop Detection: DinoV2 (작은 변종) 특징 + FAISS GPU DB로 candidate 검색, feature distance < θ_feature, 동일 agent 내 시간차 < θ_time 필터.
  - Loop Registration: FPFH + RANSAC으로 coarse → ICP fine. Source point cloud는 각 submap의 첫 input point cloud 사용 (Gaussian mean 직접 정합은 분포 차이로 불안정 → 회피).
  - PGO: 노드 = submap, 엣지 = odometry + loop, e_{ij} = log(T_{ij}⁻¹ T_i⁻¹ T_j), Gauss-Newton.
- Map merge: coarse(붙이기) → fine(rendering loss 재최적화 + zero-opacity pruning).

## 결과 (Results)
- 데이터셋: Multiagent Replica (2-agent), AriaMultiagent (3-agent, 자체 구축, Aria egocentric).
- Replica Multiagent ATE avg: 0.25 cm — CP-SLAM 1.91, Gaussian-SLAM(단일) 38.21 대비 압도.
- Aria Multiagent ATE avg: 0.90 cm.
- Replica training-view PSNR 34.26 (CP-SLAM 22.98), Depth L1 1.30 cm (CP-SLAM 22.98 cm).
- Aria novel-view PSNR 22.64.
- Runtime/메모리: tracking 0.69 s, mapping 0.71 s, map merging 167 s (CP-SLAM 1448 s), peak GPU 1.12 GiB (CP-SLAM 7.70).
- Ablation: NetVLAD 대신 DinoV2 사용 시 unseen data에 더 일반화.

## 한계 / Notes
- 1 FPS 약간 초과 — 실시간 한계.
- Spherical harmonics, color는 update 시 미수정.
- 분산이 아니라 중앙 서버 의존.
