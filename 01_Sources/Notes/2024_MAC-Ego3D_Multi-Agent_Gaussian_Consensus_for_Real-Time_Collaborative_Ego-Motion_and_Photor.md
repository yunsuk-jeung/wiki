---
type: paper-note
pdf: ../PDFs/2024_MAC-Ego3D_Multi-Agent_Gaussian_Consensus_for_Real-Time_Collaborative_Ego-Motion_and_Photor.pdf
arxiv: 2412.09723
venue: preprint (Dec 2024)
year: 2024
tags: [3DGS, SLAM, multi-agent, RGB-D]
---

# MAC-Ego3D: Multi-Agent Gaussian Consensus for Real-Time Collaborative Ego-Motion and Photorealistic 3D Reconstruction

## 한 줄 요약
Intra/Inter-Agent Gaussian Consensus라는 통일된 4단계(Selection→Association→Alignment→Optimization) 프레임으로 다중 RGB-D 에이전트가 3DGS map을 비동기 정렬하는 SLAM.

## 원리 (Principle)
- 통일 목적함수: min Σ f^{a_i}(T,M^{a_i}) + Σ g^{a_i,a_j}(T,T,M^{a_i},M^{a_j}). f = intra, g = inter consensus.
- Intra-Agent Consensus: (1) FoV·거리 기반 Gaussian Selection (M_cand). (2) 관측 Gaussian(분포 G^{a_i}_k ~ N(μ,Σ))과 후보 Gaussian 사이 spatial proximity로 association. (3) Mahalanobis 거리 최소화로 pose alignment. (4) differentiable rendering으로 local map 최적화.
- Inter-Agent Consensus: 통신 간격 T_comm마다 2D 이미지를 1D embedding(vectorize)으로 압축 → 코사인 유사도 > τ 면 overlap → Gaussian association → T^{a_i,a_j} = argmin Σ (T x - x')^T (Σ+Σ')⁻¹ (T x - x') → photometric+SSIM+geometric loss로 공동 최적화.
- 병렬화: agent별 intra 프로세스는 독립 실행, inter는 비동기 멀티프로세싱.

## 결과 (Results)
- 데이터셋: Multi-agent Replica (합성), 7-Scenes (실세계).
- Multi-agent Replica ATE avg: 0.14 cm (CP-SLAM 1.23, MAGiC 0.17 — 일부 case에서 1 order 우위).
- Replica PSNR avg 40.04 (CP-SLAM 29.33), Depth L1 0.74 mm (CP-SLAM 1.40 mm).
- 7-Scenes ATE avg 5.70 cm (CP-SLAM 일부 FAIL), PSNR avg 21.02.
- Runtime: tracking 0.02 s/frame, mapping 0.05 s/frame — CP-SLAM 대비 15배 빠름.
- Robustness: RGB+depth noise(σ=10/255, 5 mm) 하에서도 ATE 0.28 cm.

## 한계 / Notes
- 다수 방으로 확장 시 유사 패턴 association 문제는 향후 과제.
- Outdoor·unbounded 적용은 미검증 → 향후 large-scale outdoor + Gaussian compression 예정.
- Pruning algorithm(opacity/scale/elongation) 별도 제시.
