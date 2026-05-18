---
type: paper-note
pdf: ../PDFs/2024_3D_Gaussian_Splatting_in_Robotics_A_Survey.pdf
arxiv: 2410.12262
venue: preprint v2 (Dec 2024)
year: 2024
tags: [3DGS, robotics, survey]
---

# 3D Gaussian Splatting in Robotics: A Survey

## 한 줄 요약
로보틱스에서의 3DGS 연구를 "Application of 3DGS"와 "Advance of 3DGS" 두 축으로 체계화한 서베이. 응용(scene understanding/interaction)과 표현 개선(adaptability/efficiency)을 분류 + 데이터셋·메트릭 정리.

## 원리 (Principle / Taxonomy)
1. Application of 3DGS in Robotics
   - 3.1 Scene Understanding
     - 3.1.1 Reconstruction: Static (indoor/outdoor; Single / Hybrid / Neural-field Gaussian) vs Dynamic (Time-varying / Deformation-based / 4D Gaussian).
     - 3.1.2 Segmentation & Editing: Semantic labels / Feature embedding / MLP 기반 표현 + Multi-view consistency(Prior / Contrastive Learning / 3D Spatial Association). Object editing, Scene style editing 포함.
     - 3.1.3 SLAM: Visual SLAM(RGB-D vs RGB), Multi-sensor Fusion SLAM(LiDAR / Image-depth estimation), Semantic SLAM(color-based vs feature-based).
   - 3.2 Scene Interaction
     - 3.2.1 Manipulation: Single-stage(grasping) vs Multi-stage(dynamic 3DGS world model).
     - 3.2.2 Navigation: Localization(known map-based vs relative pose regression) + Path Planning(active vs non-active).

2. Advance of 3DGS in Robotics
   - 4.1 Adaptability: Large-Scale(Block separation, Level-of-Detail), Motion-Blurred(physical modeling vs implicit modeling).
   - 4.2 Efficiency: Memory Efficiency(pruning / vector quantization / anchor-based / low-dimensional compression), Few-Shot(sparse SfM 보완 + 추가 prior).

3. Datasets & Metrics
   - SLAM: Replica, ScanNet, TUM RGB-D. 메트릭: Depth L1, ATE RMSE, FPS, mIoU, PSNR, SSIM, LPIPS.
   - 그 외 perception/manipulation/navigation 별 데이터셋·메트릭 정리.

4. Challenges / Future Directions: depth 부정확성 대응, large-scale unbounded scene, dynamic·outdoor SLAM, 효율 storage, semantic+geometric jointly 등.

## 결과 (Results)
- 100+ 작품을 chronological timeline(Fig. 3·5·7·9·11)으로 정리. 각 분야 대표 Table(예: TABLE 1 정적 reconstruction, TABLE 2 동적, TABLE 3 segmentation, …)로 입력 modality·기법 축으로 매트릭스 정리.
- SLAM 챕터에서 SplaTAM, Gaussian-SLAM, MonoGS, Photo-SLAM, MGS-SLAM, MotionGS, Splat-SLAM, LoopSplat, MM3DGS, MM-Gaussian, SemGauss-SLAM, NEDS-SLAM, GS³LAM, LEGS 등을 분류 위치까지 매핑.
- Replica 등 표준 데이터셋에서의 정량 비교는 본문에서 인용(개별 값은 원논문 표 참조; 서베이 자체의 새 측정 X).

## 한계 / Notes
- 서베이 — 새 알고리즘이나 자체 실험 없음. 인용 정확도는 원논문 책임.
- 작성 시점(2024 말) 기준이라 그 이후 발표(예: CVPR 2025 일부) 미포함 가능.
- Perception 항목은 scene segmentation 외 별도 3DGS perception 작품이 거의 없어 다루지 않음.
- 분류 체계 위주이므로 알고리즘 디테일은 얕음 — 깊이 있는 비교는 각 sub-section 인용 원문 필요.
