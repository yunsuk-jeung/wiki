---
type: paper-note
pdf: ../PDFs/2025_GeMS_Efficient_Gaussian_Splatting_for_Extreme_Motion_Blur.pdf
arxiv: 2508.14682
venue: preprint
year: 2025
tags: [3DGS, deblurring, motion-blur, init]
---

# GeMS: Efficient Gaussian Splatting for Extreme Motion Blur

## 한 줄 요약
COLMAP/sharp-image 의존성을 제거하고 **VGGSfM** (deep SfM) + **3DGS-MCMC** + **joint Bézier trajectory–geometry 최적화**를 결합해 극심한 motion blur에서 직접 sharp 3DGS를 복원; event 보조 변형 **GeMS-E** 포함.

## 원리 (Principle)
- **VGGSfM**: deep 2D point tracking + Transformer pose estimation + differentiable BA (Theseus) — pairwise feature matching 없이 blur 강한 영상에서 pose & sparse cloud 추정.
- **3DGS-MCMC**: Gaussian을 분포 sample로 보고 SGLD (Stochastic Gradient Langevin Dynamics)로 update → heuristic densification/pruning 제거.
- **Joint trajectory–geometry optimization**: 각 blur 이미지의 카메라 motion을 **M=9차 Bézier curve** (SE(3))로 모델, `T_t = Π_j exp(C(M,j)(1−u)^{M−j}u^j · log(T_j))`. n=15 virtual sub-frame pose 샘플, 평균으로 blur 합성: `B(u) ≈ (1/n) Σ C_i(u)`. Loss `L = (1−λ)L_1 + λ L_DSSIM` (BAD-Gaussians 식).
- **GeMS-E**: 극단 blur 시 EDI로 우선 deblur한 image들로 VGGSfM init만 수행 (supervision은 여전히 원본 blurry image). 13 event bin 사용.

## 결과 (Results)
- 데이터셋: ExBluRF synthetic 8 scenes (extreme motion blur), EveGeMS (저자 합성 event dataset, ESIM으로 ExBluRF sharp frame에서 event 생성), E2NeRF real (DAVIS346, 100ms exposure, 5 scenes).
- 정량 지표 (ExBluRF synth avg, w/o events):
  - GeMS: PSNR **29.49** / SSIM **0.840** / LPIPS **0.153** — vs MPRNet 26.19/0.733/0.368, Restormer 26.83/0.756/0.324.
- w/ events: GeMS-E PSNR **31.95** / SSIM **0.908** / LPIPS **0.097** — vs E2NeRF 29.35/0.771/0.352, EBAD-NeRF 28.36/0.833/0.183, EDI+3DGS 27.55/0.830/0.232. Sharp-supervised baselines (ExBluRF* 31.15/0.834/0.162, BAD-Gaussians* 30.95/0.863/0.089)도 능가 또는 동등.
- Mean APE (camera pose): 0.0862 — ground truth에 매우 근접.
- 비교 대상: MPRNet, Restormer, EDI+3DGS, E2NeRF, EBAD-NeRF (event 계열), ExBluRF*, BAD-Gaussians* (sharp-supervised).

## 한계 / Notes
- 7k iterations만으로 학습, RTX 4090, gsplat 기반.
- VGGSfM 없이는 BAD-Gaussians/ExBluRF가 real-world severe blur에서 fail.
- 실세계 E2NeRF dataset에선 ExBluRF*/BAD-Gaussians*는 sharp init 필요로 비교 제외.
- BAD-Gaussians의 linear/spline 대비 9차 Bézier가 severe blur에서 우월.
