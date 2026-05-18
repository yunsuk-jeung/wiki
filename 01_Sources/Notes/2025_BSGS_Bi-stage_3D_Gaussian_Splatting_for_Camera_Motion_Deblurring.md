---
type: paper-note
pdf: ../PDFs/2025_BSGS_Bi-stage_3D_Gaussian_Splatting_for_Camera_Motion_Deblurring.pdf
arxiv: 2510.12493
venue: ACM MM 2025
year: 2025
tags: [3DGS, deblurring, motion-blur]
---

# BSGS: Bi-stage 3D Gaussian Splatting for Camera Motion Deblurring

## 한 줄 요약
Camera pose refinement과 **Global Rigid Transformation** (Gaussian 점 자체의 SE(3) 변환)을 두 단계로 분리해, BAD-GS류의 pose-only 최적화의 sensitivity를 완화한 motion-blur deblur 프레임워크.

## 원리 (Principle)
- Blur model: `B̂ = Σ w_i · C_i`, `w_i` learnable. Camera trajectory `T_t = T_start · exp((t/τ) log(T_start^-1 T_end))` (linear/cubic spline/Bézier 선택).
- **Stage I — Camera Pose Refinement**: trajectory `(T_start, T_end)`만 최적화하여 거친 정렬. Covariance term은 무시하고 mean μ에만 chain rule 적용 → 계산량 절감.
- **Stage II — Global Rigid Transformation**: Stage I의 midpoint pose를 고정, Gaussian 점 자체에 learnable global SE(3) `M_trans`를 곱함. Final formulation: `K T μ → K T (M_trans μ)`.
- **Subframe Gradient Aggregation (max-pooling)**: subframe별 gradient `∇μ_i`들 중 magnitude 최대를 직접 채택 (평균이 아닌) → multi-subframe gradient conflict 해결.
- **Space-Time Coupling Densification**: near-field (작은 depth) Gaussian의 densification threshold τ_s를 키워 premature split 억제, far-field는 낮춤. Time-aware τ_t(t): Stage I 선형 감쇠, Stage II 지수 감쇠. 최종 τ̂ = τ_s · τ_t(t).

## 결과 (Results)
- 데이터셋: Real-motion-blur (Deblur-NeRF), ExBluRF real, ExBluRF synthetic.
- 정량 지표 (deblurring):
  - ExBluRF real avg: 다섯 scene 전부 SOTA. 예: Bench PSNR **29.16** (vs BAD-GS 27.27), Camellia 29.04, Jars **31.27**, Sunflowers **33.21**.
  - Synthetic avg 예: Cozyroom PSNR **32.13** / SSIM **0.915** / LPIPS **0.076** (vs Deblur-GS 31.77/0.902/0.087).
- Novel view synthesis (Real Motion Blur): PSNR **27.04** / SSIM **0.874** / LPIPS **0.122** — vs BAD-GS 26.93/0.835/0.098 (LPIPS는 BAD-GS 우위).
- Primitive 수 대폭 감소: Camellia에서 BSGS 13,446 vs Deblur-GS 132,406 / BAD-GS 225,213.
- 비교 대상: 3DGS, Deblur-NeRF, BAD-NeRF, ExBluRF, Deblur-GS, BAD-GS.

## 한계 / Notes
- Max-pooling aggregation이 average/top-K 보다 우수.
- ExBluRF data의 심한 hand-shake blur에서 BAD-NeRF의 linear trajectory가 실패하는 반면 BSGS는 robust.
- N=21 subframe, RTX 3090.
