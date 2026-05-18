---
type: paper-note
pdf: ../PDFs/2024_RT-GuIDE_Real-Time_Gaussian_Splatting_for_Information-Driven_Exploration.pdf
arxiv: 2409.18122
venue: preprint (v3 Oct 2025)
year: 2024
tags: [3DGS, robotics, navigation]
---

# RT-GuIDE: Real-Time Gaussian Splatting for Information-Driven Exploration

## 한 줄 요약
SplaTAM 기반 3DGS map의 Gaussian uncertainty로 information gain을 정의하고, GPU 가속 motion primitive tree 탐색으로 실시간 active mapping/exploration을 수행.

## 원리 (Principle)
- Mapping: SplaTAM 기반 isotropic 3DGS (λ_pho=0.4, λ_geo=0.1). RGB-D 측정값으로 backprop pruning.
- Uncertainty heuristic: Gaussian mean μ의 누적 변동량 ||μ_k − μ_{k-1}|| 합으로 region uncertainty Ω_o 정의 (Fisher information의 √variance 근사). Region utility = Ω/e^d.
- Hierarchical planning:
  - High-level: voxel frontier 없이 odometry/viewpoint 노드 트리 점진 성장, Dijkstra로 high-utility 지역까지 cost-benefit path 탐색.
  - Low-level: motion primitive tree에 A* 적용, GPU 병렬로 모든 Gaussian과의 collision check (binary mask로 sparsity 활용). Ellipsoid radius·robot radius로 chance constraint.
- Information maximization: ξ(x,Ĝ) = Σ_{g∈Ĝ_H} v(x,g) − λ_ξ Σ_{g∈Ĝ_L} v(x,g) — high-uncertainty Gaussian 관측 + low-uncertainty 영역 회피.

## 결과 (Results)
- 데이터셋/실험: iTHOR(AI2-THOR) 시뮬, MP3D Unity 시뮬, 실세계 Clearpath Jackal UGV (indoor 72/189 m², outdoor 252/480 m²).
- iTHOR: PSNR 22.946 (FisherRF 24.171), t/step 0.013 s (FisherRF 1.299, Ensemble 2.667) — 정확도는 동급, 100배 이상 빠름.
- MP3D closed-loop: PSNR 16.32 vs FisherRF 15.37 vs Ensemble 10.71. Coverage 92.36%.
- Real-world Outdoor 480 m² (900 s): PSNR 20.27 (FisherRF 19.44, Ensemble 16.79), mIoU 0.174.
- GPU planner 18× speedup vs CPU (3×10⁶ Gaussian, 40×40 m).

## 한계 / Notes
- 완전 state estimation 가정 → SLAM 노이즈는 별도 처리 안 됨.
- Dynamic scene 미지원.
- Ground plane Gaussian은 noisy해서 planning 시 제거.
- Semantic feature 통합은 향후 과제.
