---
type: paper-note
pdf: ../PDFs/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.pdf
arxiv: 2603.20714
venue: preprint
year: 2026
tags: [3DGS, init, densification]
---

# The Role and Relationship of Initialization and Densification in 3D Gaussian Splatting

## 한 줄 요약
3DGS의 initialization (SfM/laser/stereo matching EDGS/monocular depth)과 densification (ADC/AbsGS/MCMC/IDHFR)의 상호작용을 동일 모델 크기 budget G_max 아래서 system적으로 벤치마크한 분석 페이퍼.

## 비교 설계 (Benchmark)
- **Initialization types**:
  - Sparse SfM (COLMAP) — baseline.
  - Laser scan point cloud (ScanNet++, ETH3D) — high-precision dense.
  - EDGS (RoMa dense feature matching + triangulation) — stereo matching.
  - Monocular depth init (Metric3Dv2, DINOv2-reg ViT-Large; SfM-LO-RANSAC scale align, K-means 300 cam subsample, floater removal).
- **Densification types**: AbsGS (ADC + |∇x|+|∇y| absolute sum 수정), 3DGS-MCMC (Langevin noise, fixed 5% growth), IDHFR (Edge Aware Score + dynamic growth limit G_max(t), pruning passes).
- **데이터셋**: ScanNet++ (15 scene, default + on-trajectory split), ETH3D (7 scene), Mip-NeRF 360, Tanks & Temples (14 scene). 동일 G_max budget으로 비교.

## 주요 결론 (Findings)
1. **Dense init도 densification으로 추가 개선 가능** — 정확한 dense point cloud가 있어도 densification은 여전히 유효. 단, 어떤 densification 조합에서는 dense init가 오히려 성능을 떨어뜨림.
2. **Dense init는 generalization (off-trajectory test)에 더 도움**, on-trajectory에서는 효과 미미.
3. **MCMC, IDHFR은 init quality/density에 매우 둔감** — stereo matching/monocular depth init를 추가 후처리 없이 사용 가능.
4. **모든 시나리오에서 우월한 densification은 없음** — scene 의존적.
5. **Sparse SfM 대비 dense init의 이득은 전반적으로 작음** — laser scan을 추가 도입할 가치는 제한적.
6. **Laser scan은 on-trajectory ScanNet++에서 IDHFR/MCMC 성능을 오히려 낮춤** — laser cloud의 균일 density가 textured 영역에 더 많은 Gaussian을 배치하는 densification 전략을 방해 (Fig. 3). 또한 reflective(유리창) 표면은 laser 포인트가 결여.
7. **Noise robustness**: σ = 0.01·S_scene 정도 노이즈에는 모든 densification 안정.

## 권고 (Recommendations)
- 시스템 설계 우선순위는 **robust densification ≫ 고품질 init**.
- Stereo matching (EDGS) 또는 monocular depth 같은 cheap dense prior가 init로 유망하지만, 현재 데이터에서는 큰 generalization gain 없음.
- 향후 연구는 init과 densification을 **분리해 다루지 말고**, densification을 init 특성에 맞게 tailor할 것.

## 한계 / Notes
- 평가는 모든 방법을 동일한 fixed G_max로 제약 — 큰 모델에서는 다른 결론 가능.
- IDHFR 학습 시간이 dense init에서 더 길어지는 경향 (Fig. 1 Total Train Time).
