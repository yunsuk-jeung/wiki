---
type: paper-note
pdf: ../PDFs/2024_Robust_Gaussian_Splatting.pdf
arxiv: 2404.04211
venue: preprint
year: 2024
tags: [3DGS, deblurring, motion-blur, defocus]
---

# Robust Gaussian Splatting

## 한 줄 요약
Hand-held phone capture의 실패 원인 3가지(motion blur, defocus blur, color inconsistency)를 3DGS 확률적 표현 내에서 closed-form covariance/opacity 보정 + RGB decoder로 통합 처리.

## 원리 (Principle)
- **Motion blur as Gaussian distribution over camera poses**: world transformation `ζ[θ^MB_π](x, ε) = R_π(exp(Σ^R_π^{1/2} ε_R) x + Σ^t_π^{1/2} ε_t) + t_π`, ε ~ N(0, I). First-order linearization으로 perturbed Gaussian의 평균/공분산 update:
  - `μ^ζ_k = R_π μ_k + t_π`,
  - `Σ^ζ_k = R_π (Σ_k + [μ_k]_× Σ^R_π [μ_k]_×^⊤ + Σ^t_π) R_π^⊤`.
  - Opacity rescaling `α_k √(det(Σ_k)/det(Σ^ζ_k))`로 total mass 보존. Per-image 6 motion-blur 파라미터만 추가.
- **Defocus blur**: CoC radius `R^π_k = A_π(ρ_π − 1/D^π_k)`, `A_π = a_π/(1 − ρ_π f_π)`. 2D screen-space covariance Σ^π_k의 대각에 `R^π_k²` offset 추가 + opacity rescaling. Per-image `θ^DB_π = (A_π, ρ_π)` 학습.
- **Color inconsistency**: per-image affine RGB decoder `Ψ_RGB[θ^CI_π](γ_π, u) = W_π Φ_RGB(γ_k, u) + q_π`. Test 시 평균 transformation은 SH에 흡수 가능.
- Camera pose도 함께 refinement (motion blur formulation이 pose error의 일반화).

## 결과 (Results)
- 데이터셋: ScanNet++ (real iPhone hand-held capture), Deblur-NeRF synthetic.
- 정량 지표: 논문 abstract에 SOTA over baselines (3DGS, MipNeRF-360) on ScanNet++ 및 Deblur-NeRF — 상세 표는 본 8페이지 추출에서 미포함 (실험 section 후반에 있음).
- 평가 프로토콜: ScanNet++의 noisy iPhone video에서 10 best test view 선택 (blurriness gradient + 0.5m/60° 이내 train view 보장), test-time pose+color drift alignment.
- 비교 대상: 3DGS, MipNeRF-360 (모두 동일 test-time adaptation 적용).

## 한계 / Notes
- 모든 보정이 **first-order Gaussian 근사** + per-image 소수 파라미터 (motion 6, defocus 2, color affine) → 3DGS의 학습/렌더 속도 거의 손실 없음.
- Test-time pose/color alignment를 모든 baseline에 동일 적용해 공정 비교.
- Aperture/focus 같은 물리 카메라 변수는 unknown으로 두고 image-specific 변수로 흡수.
- ScanNet++ 평가 프로토콜 제안 자체가 contribution 중 하나.
