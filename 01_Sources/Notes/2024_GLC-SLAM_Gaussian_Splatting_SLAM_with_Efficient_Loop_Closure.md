---
type: paper-note
pdf: ../PDFs/2024_GLC-SLAM_Gaussian_Splatting_SLAM_with_Efficient_Loop_Closure.pdf
arxiv: 2409.10982
venue: preprint (Sep 2024)
year: 2024
tags: [3DGS, SLAM, loop-closure, RGB-D]
---

# GLC-SLAM: Gaussian Splatting SLAM with Efficient Loop Closure

## 한 줄 요약
3DGS submap에 hierarchical(global+local) loop closure와 uncertainty-minimized keyframe selection을 결합한 RGB-D SLAM.

## 원리 (Principle)
- Tracking: frame-to-model coupled, alpha·inlier mask로 color+depth 손실 최소화. 등속 모션 가정으로 pose 초기화.
- Local mapping: 3DGS submap을 incremental하게 성장. 첫 keyframe을 global keyframe로 anchor. Densification mask로 미관측 영역에만 가우시안 추가.
- Uncertainty modeling: 깊이 렌더링 잔차 기반 uncertainty map U와 각 Gaussian의 ν_i를 계산. depth loss는 U로 가중.
- Uncertainty-minimized keyframe selection: 각 keyframe의 informative score s_infor = mean(ν_g) 사용 → 안정적 Gaussian을 보는 keyframe 우선 선택.
- Hierarchical loop closure: NetVLAD descriptor로 global(submap 간) + local(submap 내) 두 단계 detection. Geometry check(overlap r_o) 추가.
- PGO: Levenberg-Marquardt로 pose graph 최적화 → 각 Gaussian의 mean·rotation을 anchor keyframe pose 변환 T'T⁻¹로 직접 update (map adjustment).

## 결과 (Results)
- 데이터셋: Replica, TUM-RGBD, ScanNet.
- Tracking (ATE RMSE): Replica 평균 0.23 cm — second best 대비 26% 향상; ScanNet 평균 9.2 cm (3DGS 베이스라인 최고); TUM-RGBD 평균 2.23 cm.
- Rendering Replica: PSNR 41.07, SSIM 0.995, LPIPS 0.021 (Photo-SLAM 등 압도).
- Runtime: Mapping 18 ms/iter, Tracking 16 ms/iter — 비교군 중 최저 GPU 7.0 GiB.
- Ablation: LC와 KF selection 모두 활성화 시 ATE 0.20 cm로 최저.

## 한계 / Notes
- 매핑 hole-filling 능력 제한 → NeRF 기반 일부 대비 reconstruction에서 뒤짐.
- 실내 반복 객체(의자, 책상)로 인한 false loop를 geometry check로만 완화.
