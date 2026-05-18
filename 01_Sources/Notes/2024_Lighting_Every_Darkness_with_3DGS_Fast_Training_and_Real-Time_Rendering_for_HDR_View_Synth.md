---
type: paper-note
pdf: ../PDFs/2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.pdf
arxiv: 2406.06216
venue: preprint
year: 2024
tags: [3DGS, HDR, low-light, RAW]
---

# LE3D: Lighting Every Darkness with 3DGS — Fast Training and Real-Time Rendering for HDR View Synthesis

## 한 줄 요약
야간 RAW 이미지 기반 HDR view synthesis 를 3DGS 로 가능케 하기 위해 Cone Scatter Init, Color MLP, depth-distortion / near-far regularization 을 도입.

## 원리 (Principle)
- **Cone Scatter Initialization (CSI)**: COLMAP SfM 이 야간 distant view 에서 빈약 → 각 카메라 pose 의 cone 내 random sampling 으로 distant 영역 point cloud 보강.
- **Color MLP**: SH 는 RAW linear color space 표현 capacity 부족 → 작은 MLP 가 primitive-aware color bias 와 함께 RAW 선형 색을 출력.
- **Depth distortion + near-far regularization**: refocus 등 downstream task 를 위해 weight 가 surface 에 모이도록, dN/dF 가 d 에 정렬되도록 강제.
- RawNeRF 의 stop-grad scaled ℓ2 loss 채택.

## 결과 (Results)
- 데이터셋: RawNeRF dataset (야간 RAW).
- 정량 (RAW space, ablated 평균): LE3D PSNR 61.08 / SSIM 0.998; sRGB PSNR 24.70 / SSIM 0.608 / LPIPS 0.507.
- 학습 ~1.5 GPU hours (RawNeRF 의 1%), rendering ~100 FPS (RawNeRF 대비 ~4000×).
- 비교 대상: LDR-NeRF, LDR-3DGS, RawNeRF, RawGS(자체 baseline).

## 한계 / Notes
- Color MLP 의 random init 으로 multi-run 변동 가능 (안정성 검증).
- ablation 으로 CSI · Color MLP · regularizer 각각 기여 확인.
- HDR tonemap, refocus, exposure variation 등 real-time downstream 가능.
