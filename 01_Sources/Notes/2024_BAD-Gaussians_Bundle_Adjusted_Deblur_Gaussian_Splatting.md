---
type: paper-note
pdf: ../PDFs/2024_BAD-Gaussians_Bundle_Adjusted_Deblur_Gaussian_Splatting.pdf
arxiv: 2403.11831
venue: ECCV 2024
year: 2024
tags: [3DGS, deblurring, motion-blur]
---

# BAD-Gaussians: Bundle Adjusted Deblur Gaussian Splatting

## 한 줄 요약
Motion-blurred 이미지의 물리적 형성 과정을 3D-GS 학습에 통합하여, exposure 시간 내 카메라 trajectory와 Gaussian 파라미터를 jointly bundle-adjust 하는 최초의 3D-GS 기반 deblur 프레임워크.

## 원리 (Principle)
- 노출 시간 [0, τ] 내 카메라 pose를 시작/끝 pose `T_start`, `T_end` 사이의 **SE(3) linear interpolation** (Lie algebra 보간)으로 모델링.
- 노출 동안 n개의 virtual sharp image `C_i`를 미분 가능 Gaussian rasterization으로 렌더 후 평균: `B(u) ≈ (1/n) Σ C_i(u)`.
- COLMAP의 부정확한 pose/sparse cloud로 초기화 후, 입력 blur와 합성 blur 사이 photometric loss `L = (1−λ)L1 + λL_D-SSIM`로 Gaussian θ와 `T_start, T_end` 동시 최적화.
- n=10 virtual frames, camera pose lr 1e-3 → 1e-5 exponential decay.

## 결과 (Results)
- 데이터셋: Deblur-NeRF synthetic/real, BAD-NeRF synthetic 데이터셋 (camera motion blur).
- 정량 지표: 이전 NeRF deblur (BAD-NeRF, DP-NeRF, Deblur-NeRF) 대비 합성/실데이터 모두 SOTA, real-time rendering 달성 (논문에서 PSNR/SSIM/LPIPS 모두 최고 성능, 구체 수치는 합성 데이터에서 BAD-NeRF 대비 PSNR 개선 — 정확한 표 수치는 main body에 없고 supplementary로 참조).
- 비교 대상: Deblur-NeRF, DP-NeRF, BAD-NeRF (모두 implicit MLP 기반).

## 한계 / Notes
- Exposure time이 짧다고 가정 → linear interpolation으로 충분; 매우 비선형 motion에는 부적합할 수 있음.
- COLMAP이 blur 때문에 너무 적은 point를 주면 초기화가 약해짐.
- 3D-GS의 명시적 표현 덕분에 implicit NeRF deblur 대비 real-time inference 가능.
