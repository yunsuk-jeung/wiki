---
type: paper-note
pdf: ../PDFs/2025_Gaussian_Splatting_is_an_Effective_Data_Generator_for_3D_Object_Detection.pdf
arxiv: 2504.16740
venue: preprint
year: 2025
tags: [3DGS, data-augmentation]
---

# Gaussian Splatting is an Effective Data Generator for 3D Object Detection

## 한 줄 요약
OmniRe 기반 instance-aware 3DGS로 driving scene을 재구성하고, 3D asset library의 객체를 explicit geometric transform으로 삽입해 nuScenes의 카메라 3D detector(FCOS3D, SparseBEV) 학습 데이터를 증강.

## 원리 (Principle)
- **Scene model**: OmniRe로 nuScenes 비디오를 static (G^s), rigid (G^r), morphable (G^m) Gaussian node로 분해한 dynamic 3D Gaussian scene graph 구축.
- **Augmentation**: 새로운 agent G^a를 SE(3) rigid transform T_a로 drivable space(BEV roadmap 기반)에 배치. Sampling 시:
  - **Collision check** — 기존 box와 충돌하면 reject.
  - **Visibility check** — agent center를 카메라에 projection 후 r = Σ V_i / |V_i| (V_i=1 if z_i < D(u,v))로 가시 비율 측정, 임계 이하면 reject.
- **3D asset library**: 3DRealCars (car/bus/truck), CO3D v2 (bicycle/motorcycle), Sketchfab mesh를 3D-GS 파이프라인으로 reconstruction. 클래스당 ~10 instance.
- Multi-camera consistency: 같은 G^a를 6 카메라에 동일 rasterize → diffusion 기반 multi-view 합성보다 자연스러운 cross-view consistency.

## 결과 (Results)
- 데이터셋: nuScenes (700 train + 150 val).
- Monocular FCOS3D val mAP: Real(31.16) / MagicDrive(13.77) / Depth-Cond. Inpainting(26.25) / **3D-GS Augm-only 31.48**. Real+3D-GS 2× **33.20 mAP** (Real 2× 32.57 대비 +0.63).
- Multi-camera SparseBEV val mAP: Real 33.93 / **Real+3D-GS 37.17** (Real 2× 35.77 대비 +1.40). vs MagicDriveDiT 31.48.
- 클래스별 AP: 거의 모든 클래스(car 56.1, truck 29.6, bus 42.6, trailer 13.9)에서 우위.
- mATE/mASE/mAOE 모두 baseline 대비 감소.

## 분석 / Findings
- **Geometric diversity > photometric diversity**: 클래스당 1개 unique asset만 써도(3 agent/cam) FCOS3D mAP 32.96/33.20 — 다양한 asset 모두 사용한 경우와 큰 차이 없음. Pose/위치 다양성이 더 중요.
- **Pose variation**: max pose variation(random rotation)이 min variation 대비 mAOE 더 낮음 (0.4389 vs 0.4758).
- **Hard examples는 단순 random보다 일관되게 우월하지 않음** — detector loss 기반 hard mining, high occlusion 모두 효과 미지근.

## 한계 / Notes
- Photometric diversity는 3D asset library 크기로 상한이 결정됨.
- Pedestrian은 평가 제외 (morphable model 어려움).
- 3DGS는 dense reconstruction을 시작점으로 사용 — sparse-view 응용은 아님.
