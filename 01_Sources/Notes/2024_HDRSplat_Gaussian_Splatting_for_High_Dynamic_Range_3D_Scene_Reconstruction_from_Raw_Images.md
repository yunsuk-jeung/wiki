---
type: paper-note
pdf: ../PDFs/2024_HDRSplat_Gaussian_Splatting_for_High_Dynamic_Range_3D_Scene_Reconstruction_from_Raw_Images.pdf
arxiv: 2407.16503
venue: BMVC 2024 (preprint)
year: 2024
tags: [3DGS, HDR, RAW]
---

# HDRSplat: Gaussian Splatting for High Dynamic Range 3D Scene Reconstruction from Raw Images

## 한 줄 요약
14-bit linear RAW 도메인에서 직접 3DGS 를 학습해 RawNeRF 대비 ~30x 빠르고 ≥120 FPS 로 HDR 장면을 복원.

## 원리 (Principle)
- **HDR-suited linear loss**: stop-gradient 로 스케일한 ℓ1 (median expectation) + D-SSIM. 단순 ℓ2 는 photon-shot noise 의 view-dependent 한 특성을 SH 가 학습하게 만들어 부적절 → ℓ1 사용.
- **Bayer-space denoising (Gθ)**: PMRID 사전학습 네트워크로 raw Bayer 입력의 view-dependent noise 를 사전 제거 → 깨끗한 target 으로 supervision.
- **Rasterization tuning**: scaling lr ×0.5, position lr ×0.2 로 학습률 조정 → SfM 초기 포인트가 부족한 저조도/저텍스처 영역에서 Gaussian 의 과도한 확장·이탈 억제. 외부 점 증강 없이 under-reconstruction 완화.
- Diffusion 등 학습 prior 미사용.

## 결과 (Results)
- 데이터셋: RawNeRF (12 야간 scene, 4032×3024 Bayer-RAW).
- 정량 (평균, 14-bit linear HDR space): HDRSplat PSNR 30.07 / SSIM 0.82 / LPIPS 0.25 vs RawNeRF 29.52 / 0.79 / 0.26, Raw3DGS 27.92 / 0.73 / 0.30.
- 학습 ≤15 min/scene (RawNeRF ~8 hrs), inference 120 FPS (RawNeRF ~1 FPS), Gaussian 수 ~0.35 M (Raw3DGS 1.5 M).
- 비교 대상: RawNeRF, Raw3DGS, Raw3DGS+KNN, LDR-3DGS.

## 한계 / Notes
- COLMAP SfM 의 LDR image 의존, 저조도 초기화 민감성은 여전 → COLMAP-free / depth init 가 future work.
- 외부 PMRID denoiser 와 ISP undistortion 에 의존.
- Synthetic defocus / exposure / tonemapping 등 post-capture 응용 가능.
