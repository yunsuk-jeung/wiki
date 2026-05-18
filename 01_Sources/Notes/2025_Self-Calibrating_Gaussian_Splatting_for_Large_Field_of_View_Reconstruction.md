---
type: paper-note
pdf: ../PDFs/2025_Self-Calibrating_Gaussian_Splatting_for_Large_Field_of_View_Reconstruction.pdf
arxiv: 2502.09563
venue: preprint (v2, 2025)
year: 2025
tags: [3DGS, intrinsic]
---

# Self-Calibrating Gaussian Splatting for Large Field-of-View Reconstruction

## 한 줄 요약
Invertible ResNet + sparse grid 의 hybrid distortion field 와 cubemap resampling 으로 fisheye/광각 카메라까지 self-calibration 하며 3DGS 를 학습.

## 원리 (Principle)
- **Hybrid neural distortion field**: 전통적 polynomial (Brown-Conrady, Scaramuzza) 대신 invertible residual network 가 normalized sparse grid 위의 위치 변위를 예측 → bilinear interpolation 으로 연속 distortion field 생성. 표현력 + 효율 균형.
- **Cubemap resampling**: single-plane perspective 로 resample 하면 광각에서 stretching 심함 → cubemap 의 각 면 위에 splat 해 픽셀 density 균일화, 최대 180° FOV 지원.
- **End-to-end joint optimization**: lens distortion, intrinsics, extrinsics, 3DGS 를 raw 이미지의 photometric loss 로 동시 최적화. Pre-calibration 불필요.
- 학습 prior 없음 (geometric self-calibration).

## 결과 (Results)
- 데이터셋: FisheyeNeRF (실제 ~120° fisheye), Mitsuba 합성 180° scene, real 150° 캡처, LLFF + Lensfun 합성 distortion.
- 정량 (FisheyeNeRF 6 scene 평균): Ours SSIM 0.787 / PSNR 23.07 / LPIPS 0.151 (Fisheye-GS 0.749 / 21.94 / 0.165, ADOP-GS 0.755 / 21.92 / 0.255).
- Mitsuba synthetic (100 views, 180°): Ours 0.800 / 29.01 / 0.231 (3DGS 200 view 도 0.654 / 19.08 / 0.332).
- 비교 대상: vanilla 3DGS, 3DGS+COLMAP, ADOP-GS, Fisheye-GS.

## 한계 / Notes
- entrance pupil shift, vignetting, chromatic aberration 미모델링.
- cubemap face 경계에서 covariance 차이로 intensity 불연속 → depth → distance sort 로 완화 가능.
- iResNet 단독 / explicit grid 단독은 OOM 또는 overfitting → hybrid 가 필수임을 ablation 으로 확인.
