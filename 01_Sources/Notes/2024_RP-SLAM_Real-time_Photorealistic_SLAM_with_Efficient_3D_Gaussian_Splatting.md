---
type: paper-note
pdf: ../PDFs/2024_RP-SLAM_Real-time_Photorealistic_SLAM_with_Efficient_3D_Gaussian_Splatting.pdf
arxiv: 2412.09868
venue: preprint (Dec 2024)
year: 2024
tags: [3DGS, SLAM, monocular, RGB-D]
---

# RP-SLAM: Real-time Photorealistic SLAM with Efficient 3D Gaussian Splatting

## 한 줄 요약
Quadtree 적응 sampling + KNN Gaussian filtering + dynamic keyframe window + monocular keyframe initialization을 결합한 decoupled 3DGS SLAM.

## 원리 (Principle)
- Decoupled: tracking은 ORB-SLAM3 사용, mapping은 3DGS (MonoGS 기반).
- Efficient Incremental Mapping:
  - Quadtree adaptive sampling: 각 cell 내 gradient variance V(C) > τ_h면 분할, c_th까지 재귀 → texture rich 영역에 집중 sampling. cell size c={4,8,16}로 quality/속도 trade-off.
  - KNN-based filtering: 새 Gaussian G_new를 기존 k=3 nearest neighbor와 비교, dist(G_new,G_i) < λr_i면 redundant로 폐기 → primitive 수 절감.
- Dynamic Keyframe Window: 매 iteration K = {K_new} ∪ k_1 co-visible + k_2 random non-co-visible 동적 구성 → forgetting 완화.
- Monocular Keyframe Initialization: ORB-SLAM3 sparse PC를 anchor로 초기 Gaussian 생성 → 초기 iteration으로 좀 더 정확한 depth 산출 후 본 mapping 시작 (MonoGS의 random init 한계 보완).
- Loss: L_pho + λ_iso L_iso (mono), L_pho + L_geo + L_iso (RGB-D), SH degree 0.

## 결과 (Results)
- 데이터셋: Replica, TUM-RGBD, ScanNet++.
- Replica mono 평균 PSNR 35.31, model 11.3 MB, 17.3 FPS (Photo-SLAM 33.30/22.5MB/35.9, MonoGS 27.38/16.2MB).
- Replica RGB-D 평균 PSNR 37.12, model 10.0 MB (SplaTAM 34.11/22.5MB).
- TUM mono PSNR 21.89 (3.8 MB), RGB-D PSNR 23.09.
- ScanNet++ RGB-D PSNR 29.01 (training view), 25.75 (novel view) — SplaTAM/RTG-SLAM 압도, model 25.3 MB.
- Ablation: MKI+EIM+DKW 모두 적용 시 PSNR 37.74 vs baseline 34.87.

## 한계 / Notes
- Loop closure 미적용.
- Adaptive cell size c는 dataset별 수동 조정 필요(Replica/TUM c=8, ScanNet++ c=4).
- Monocular case에서 sparse PC 품질에 의존.
