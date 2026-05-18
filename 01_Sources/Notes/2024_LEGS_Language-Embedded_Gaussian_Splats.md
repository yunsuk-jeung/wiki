---
type: paper-note
pdf: ../PDFs/2024_LEGS_Language-Embedded_Gaussian_Splats.pdf
arxiv: 2409.18108
venue: preprint (Sep 2024)
year: 2024
tags: [3DGS, semantic, robotics, mapping]
---

# LEGS: Language-Embedded Gaussian Splats — Incrementally Building Room-Scale Representations with a Mobile Robot

## 한 줄 요약
이동 로봇이 large-scale indoor 환경을 traverse 하면서 multi-camera RGB-D stream으로 3DGS 기하·외관 + CLIP 언어 feature field를 online incremental하게 학습해 open-vocabulary object query를 지원하는 mapping system.

## 원리 (Principle)
- 하드웨어: Fetch mobile base에 Realsense D455(전방) + 좌/우 ZED 2 stereo 카메라. 카메라 간 extrinsics는 CAD-based pose matching으로 알려져 있음.
- Multi-Camera Reconstruction: 한 카메라(좌측 Zed)에서 DROID-SLAM으로 단일 stream pose 추정 → CAD extrinsic으로 나머지 카메라 pose 산출 → 모두 Splatfacto(Nerfstudio) training set에 incremental 추가.
- Incremental 3DGS Construction + Global BA: Splatfacto 기반, 새 keyframe마다 deprojected depth 500 픽셀에서 Gaussian 초기화. 매 150 keyframe마다 DROID-SLAM 전역 BA 수행 후 모든 prior pose를 3DGS에 반영(누적 pose drift 보정).
- Language-Embedded Gaussian Splatting: LERF 스타일 multi-scale CLIP supervision, 단 NeRF의 volume sampling 대신 hashgrid F_lang(x̄, s)=MLP(hash(x̄), s)을 Gaussian mean에서 직접 평가. Nerfstudio tile rasterizer로 feature image rasterize, gradient backprop. Query 시 CLIP relevancy를 Gaussian mean에 argmax해 3D 위치 추출(volume rendering 불필요).
- 학습 후 ~50 Hz 1080p inference로 빠른 query.

## 결과 (Results)
- 평가: 4개 실내(Office Kitchen / Dining Area / Workspace / Grocery Store Testbed), 각 15 query 객체.
- Object recall (LERF vs LEGS): Kitchen 9/15 vs 10/15, Dining 11/15 vs 11/15, Workspace 10/15 vs 9/15, Grocery 12/15 vs 10/15 → 비슷한 정확도.
- 평균 train time: LERF 44 min vs LEGS 12 min → 3.5× faster.
- BA Ablation (PSNR w/o BA → w/ BA): D435 18.6 → 22.7, D455 20.0 → 23.5, Zed 2 19.2 → 23.8. BA가 모든 카메라에서 품질 개선.
- Multi-camera 구성이 single-camera 대비 floor-level 객체(wet floor sign, trash chute)까지 커버.
- 정성적: small/색이 배경과 비슷한 객체("scissors", "paper roll")는 localization 실패. 최대 ~66% query accuracy 보고.

## 한계 / Notes
- Static 환경 가정.
- Fetch caster stiction으로 인한 image blur → Gaussian 품질 저하 보고, 향후 frontier-based 자율 trajectory 도입 예정.
- 단 몇 view에서만 보인 obstacle은 floater artifact 발생.
- LERF 한계 상속: 작은/멀리 있는 객체, 배경과 유사한 색의 객체에 약함, semantic false-positive 가능.
- Dynamic scene 미지원, 정량 query accuracy 표는 일부 환경별만 표시(나머지 정량값 논문 명시 X).
