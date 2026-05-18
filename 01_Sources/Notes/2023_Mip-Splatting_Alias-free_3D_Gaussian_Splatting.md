---
type: paper-note
pdf: ../PDFs/2023_Mip-Splatting_Alias-free_3D_Gaussian_Splatting.pdf
arxiv: 2311.16493
venue: CVPR 2024
year: 2023
tags: [3DGS, anti-aliasing]
---

# Mip-Splatting: Alias-free 3D Gaussian Splatting

## 한 줄 요약
3D Gaussian 의 최대 주파수를 학습 view 의 Nyquist 한계로 제한하고, 2D dilation 을 2D Mip(box) filter 로 대체해 zoom-in/out 시 발생하는 dilation/erosion alias 를 제거.

## 원리 (Principle)
- **3D smoothing filter**: 각 Gaussian 의 최대 frequency 를 training view 들의 sampling rate (Nyquist) 로 closed-form 으로 band-limit. 학습 후에는 primitive 의 고유 속성으로 흡수됨.
- **2D Mip filter**: 기존 3DGS 의 screen-space 2D dilation (single pixel 근사) 을 2D Gaussian low-pass 로 대체해 물리적 image 형성 과정의 box filter 를 근사. EWA 와 달리 reconstruction 단계에서 작동.
- 추가 학습 prior 없이 3DGS 코드에 적은 변경만으로 적용 가능. Diffusion/2D SR network 사용 안 함.

## 결과 (Results)
- 데이터셋: Blender (multi-scale, single-scale), Mip-NeRF 360.
- 정량 지표 (Blender single-scale train / multi-scale test, 평균):
  PSNR 31.97 / SSIM 0.974 / LPIPS 0.024 (3DGS: 24.84 / 0.890 / 0.063).
- Mip-NeRF 360 multi-scale test PSNR 평균 27.37 (3DGS 23.25, Zip-NeRF 23.52).
- 비교 대상: 3DGS, 3DGS+EWA, Mip-NeRF, Mip-NeRF 360, Zip-NeRF, Tri-MipRF.

## 한계 / Notes
- 2D Mip filter 가 box filter 의 Gaussian 근사 → screen 상에서 Gaussian 이 작을 때 오차 발생.
- 매 m=100 iteration 마다 sampling rate 재계산 → 학습 overhead. CUDA 구현으로 완화 가능.
- 가정: training views 가 Nyquist 한계를 결정한다는 inverse rendering 관점.
