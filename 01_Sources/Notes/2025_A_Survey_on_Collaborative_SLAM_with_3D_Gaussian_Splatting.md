---
type: paper-note
pdf: ../PDFs/2025_A_Survey_on_Collaborative_SLAM_with_3D_Gaussian_Splatting.pdf
arxiv: 2510.23988
venue: preprint
year: 2025
tags: [3DGS, survey, multi-agent]
---

# A Survey on Collaborative SLAM with 3D Gaussian Splatting

## 한 줄 요약
3DGS 를 explicit map representation 으로 사용하는 multi-robot CoSLAM (CoGS-SLAM) 의 architecture, multi-agent consistency, communication, fusion, optimization 을 체계적으로 분류한 첫 survey.

## 원리 (Principle) — 분류 체계
- **Architecture**:
  - Centralized: agent 가 server 로 keyframe/Gaussian update stream → server 가 sub-map merging, semantic extraction, global PGO 수행 (대표: HAMMER, GRAND-SLAM, MAGiC-SLAM, CP-SLAM).
  - Distributed (peer-to-peer): consensus / online distillation 으로 분산 최적화 (대표: MAC-Ego3D, MNE-SLAM, MCN-SLAM, Di-NeRF).
- **Map representation**: NeRF 류 (CP-SLAM neural point, MCN/MNE-SLAM hybrid tri-plane/grid+MLP, Di-NeRF NeRF) vs 3DGS 류 (GRAND-SLAM, HAMMER, MAC-Ego3D, MAGiC-SLAM).
- **Consistency & alignment**: geometric PGO + radiance-space coherence 의 dual consistency. 패턴: Semantic-Guided Registration (SIREN), Gaussian Consensus (MAC-Ego3D), Deformable refinement (MAGiC-SLAM).
- **Communication strategies**: 압축된 Gaussian/feature stream, asynchronous update, peer-to-peer knowledge distillation (MCN/MNE-SLAM), frustum-visible splat 전송 (MAGiC-SLAM).
- **Cross-cutting design patterns**: (i) shared Gaussian + semantic distillation, (ii) inter-agent correspondence, (iii) asynchronous fusion / PGO, (iv) compression-oriented efficiency.

## 결과 (Results)
- 정량 지표: 논문 명시 X (survey 이므로 별도 metric 보고 없음).
- 데이터셋 요약: Replica-MultiAgent, Replica-CAD (MACIM), TUM RGB-D, ScanNet, Apartment-0/1/2/3, Office-0.
- 평가 지표: ATE/RPE (trajectory), PSNR/SSIM/LPIPS (rendering), map fusion 정확도.

## 한계 / Notes
- 현재 3DGS 기반 CoSLAM 은 계산량 때문에 centralized 가 우세 — 전통 CoSLAM 의 distributed 추세와 일시적으로 역행.
- 미해결 challenge: lifelong mapping, semantic association/mapping, multi-model fusion (cross-modal robot teams), Sim2Real gap.
- 3DGS 의 explicit 특성이 map editing/transformation 에 유리 → SLAM back-end 통합이 핵심 장점.
