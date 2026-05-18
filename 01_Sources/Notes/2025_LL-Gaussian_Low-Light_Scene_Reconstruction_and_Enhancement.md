---
type: paper-note
pdf: ../PDFs/2025_LL-Gaussian_Low-Light_Scene_Reconstruction_and_Enhancement.pdf
arxiv: 2504.10331
venue: ACM MM 2025
year: 2025
tags: [3DGS, low-light, intrinsic]
---

# LL-Gaussian: Low-Light Scene Reconstruction and Enhancement via Gaussian Splatting for Novel View Synthesis

## 한 줄 요약
저조도 sRGB 입력에 대해 DUSt3R 기반 dense init + dual-branch (Intrinsic/Transient) Gaussian 분리 + diffusion prior 의 unsupervised 최적화로 normal-light NVS 를 달성.

## 원리 (Principle)
- **LLGIM (Low-Light Gaussian Initialization Module)**: COLMAP 이 저조도에서 실패 → DUSt3R 의 학습형 MVS dense point cloud + depth-guided stochastic pruning 으로 robust init.
- **Dual-branch decomposition**: Intrinsic Gaussian 은 reflectance R · illumination S 의 static 속성을, Transient Gaussian 은 noise/color shift 등 residual Rs 를 표현 (Retinex 류 분해).
- **Unsupervised optimization**: ℓ_recon (3DGS photometric) + ℓ_ill (illumination prior 와 γ control) + ℓ_re (residual L1) + ℓ_enh (StableSR diffusion 사전학습 모델의 color prior C_nor 사용).
- Scaffold-GS 위에 anchor-based 구조 채택.

## 결과 (Results)
- 데이터셋: 자체 LLRS (8 low-light scenes, EOS R8 + DJI Mini 3), LOM (Aleth-NeRF), LLNeRF.
- 정량 (LLRS 6 scene, SSIM/LPIPS/PSNR): Ours 0.414 / 0.595 / 18.29 (Scaffold-GS 0.334 / 0.607 / 17.59, LLNeRF 0.272 / 0.605 / 17.93, LE3D 0.244 / 0.616 / 18.18).
- LOM: Ours (LLGIM) 0.839 / 0.217 / 24.52 (Scaffold-GS 0.801 / 0.334 / 24.64).
- 학습 ~0.27 GPU h (LLNeRF 의 ~2%), 50–72 FPS (NeRF 류 대비 ~700–2000× faster).
- 비교 대상: AlethNeRF, LLNeRF, Gaussian-DK, LE3D, Scaffold-GS.

## 한계 / Notes
- 명시적 intrinsic decomposition + neural tonemap → 학습/렌더 약간 무거움.
- 극저 SNR (e.g. 거의 노이즈) 영역은 detail 회복 실패 가능.
- 메타데이터 (multi-exposure, ISO) 불필요 → 8-bit consumer sRGB 에서 작동.
