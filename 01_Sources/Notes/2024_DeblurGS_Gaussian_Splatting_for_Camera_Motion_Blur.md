---
type: paper-note
pdf: ../PDFs/2024_DeblurGS_Gaussian_Splatting_for_Camera_Motion_Blur.pdf
arxiv: 2404.11358
venue: preprint
year: 2024
tags: [3DGS, deblurring, motion-blur]
---

# DeblurGS: Gaussian Splatting for Camera Motion Blur

## 한 줄 요약
COLMAP의 부정확한 pose 초기화 상황에서도 동작하는 최초 3D-GS deblur 프레임워크 — 6-DoF camera motion을 Bézier curve로 추정하고 **Gaussian Densification Annealing**으로 안정 학습.

## 원리 (Principle)
- Camera trajectory를 **9차 Bézier curve** (Lie algebra se(3)에서) — ExBluRF식으로 parameterize. Exposure 동안 N=21 sub-frame pose 샘플.
- Blur 합성: 각 sub-frame `P̂_i`에서 3DGS rasterize 후 평균, gamma correction `γ(x) = x^{1/2.2}` 적용: `B̂(G) = γ((1/N)Σ R_G(P̂_i))`.
- **Sub-frame alignment parameter ν**: trajectory 위에서 어떤 위치를 샘플링할지 학습 (uniformly spacing의 ill-posedness 해결).
- **Gaussian Densification Annealing**: densification threshold θ를 초기에 높게 → 점진적으로 낮춤. Camera motion이 수렴한 뒤에야 fine-detail densify → 부정확한 위치에 Gaussian 생성 방지.
- Loss: `L = L_rgb + λ L_smooth` (λ=0.05 → 0.01), `L_smooth`는 인접 sub-frame rendering간 L2 차이.

## 결과 (Results)
- 데이터셋: Real Motion Blur (Deblur-NeRF), ExBlur (CP=clean pose, NP=noisy pose), Synthetic Extreme Blur.
- 정량 지표:
  - Real Motion Blur: PSNR **26.28** / SSIM **0.862** / LPIPS **0.086** (vs ExBluRF 25.93/0.775/0.198, BAD-NeRF 22.59/0.633/0.252).
  - Synthetic Extreme Blur: PSNR **30.23** / SSIM **0.890** / LPIPS **0.078** (vs ExBluRF 27.81/0.823/0.227).
  - ExBlur-NP (noisy COLMAP poses): PSNR **30.11** / SSIM **0.768** — 유일하게 noisy pose에서도 동작.
- 비교 대상: 3DGS, Deblur-NeRF, BAD-NeRF, ExBluRF.

## 한계 / Notes
- 150k iterations, single RTX 4090.
- Ablation: smooth loss, densification annealing, ν, gamma 각각 필수.
- Smartphone (Galaxy S22 Ultra) 30fps 4–6초 hand-held 영상에서도 sharp 재구성 시연.
