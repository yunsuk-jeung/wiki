---
type: paper-note
pdf: ../PDFs/2024_Splatt3R_Zero-shot_Gaussian_Splatting_from_Uncalibrated_Image_Pairs.pdf
arxiv: 2408.13912
venue: preprint
year: 2024
tags: [3DGS, sparse-view, DUSt3R, init]
---

# Splatt3R: Zero-shot Gaussian Splatting from Uncalibrated Image Pairs

## 한 줄 요약
MASt3R 위에 Gaussian head를 얹어, uncalibrated 2장의 이미지로부터 단일 forward pass에 3D Gaussian Splat을 회귀하는 pose-free, intrinsic-free feed-forward 모델.

## 원리 (Principle)
- **Architecture**: MASt3R의 frozen ViT encoder + cross-attention decoder. 기존 point/feature-matching head 외에 새 **Gaussian Head** (DPT 아키텍처)를 추가, 각 pixel당 offset Δ ∈ R³, rotation q ∈ R⁴, scale s ∈ R³, SH S ∈ R^(3×d), opacity α를 예측. Gaussian center μ = x + Δ (x는 MASt3R 예측 3D point).
- Pose/intrinsic 사용 X — MASt3R가 두 view의 pointmap을 1번째 view 좌표계에서 직접 회귀하므로 camera frame 변환 불필요.
- **Loss masking strategy**: target view를 context image frustum으로 unproject 후 reprojected depth와 GT depth 일치 + valid depth 픽셀만 supervision. Context view에서 안 보이는 영역에 대한 hallucination 강요를 방지. MSE + λ·LPIPS (λ=0.25).
- 학습 데이터: ScanNet++ (450+ indoor scene). 2000 epoch, 512×512. φ=ψ=0.7→0.3 curriculum (점진적으로 baseline 증가).

## 결과 (Results)
- 데이터셋: ScanNet++ (Close/Medium/Wide/Very Wide overlap).
- Splatt3R: Close φ=0.9 PSNR 19.66 / SSIM 0.757 / LPIPS 0.234, Very Wide φ=0.3 PSNR 19.18 / LPIPS 0.209.
- 비교 대상: MASt3R(직접 point cloud 색칠), pixelSplat(MASt3R poses) — Splatt3R가 모든 baseline에서 PSNR/LPIPS 우위.
- 속도: RTX 2080Ti에서 ~4 FPS (512×512), pose estimation 없이 0.268s/장면.

## 한계 / Notes
- ScanNet++ indoor에서 학습 — outdoor in-the-wild는 일부 케이스에서 misalignment.
- Stereo pair (2장) 전제 — N>2 확장은 future work.
- SH degree>0이면 overfit 됨 (constant color가 더 안정).
