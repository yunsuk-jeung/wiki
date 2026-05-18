---
type: paper-note
pdf: ../PDFs/2025_BARD_GS_Blur_Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting.pdf
arxiv: 2503.15835
venue: CVPR 2025
year: 2025
tags: [3DGS, deblurring, motion-blur]
---

# BARD-GS: Blur-Aware Reconstruction of Dynamic Scenes via Gaussian Splatting

## 한 줄 요약
Dynamic scene의 motion blur를 **camera-induced + object-induced** 두 종류로 명시적으로 분리해 순차적으로 처리하는 2-stage 3DGS 프레임워크.

## 원리 (Principle)
- Stage 1 — Camera motion deblur: 각 real camera `P̃_i`에 learnable delta로 시작/끝 pose `P^0_i, P^n_i` 학습, 그 사이를 `so(3)` manifold linear interpolation (PyPose)으로 n+1개 virtual pose 생성. Virtual sharp images를 평균 → blurry image 합성: `B̂_i = (1/(n+1)) Σ I^j_i(P^j_i, G^static_c)`. Dynamic mask `M_d` (Track-Anything)로 dynamic 픽셀 제외.
- Stage 2 — Object motion deblur: Deformation field MLP `F_θ(γ(x), γ(t)) → (δx, δr, δs)`로 canonical dynamic Gaussian을 timestep별 변형. Exposure 내 virtual timestamp `{t^j_i}`을 uniform 샘플 → virtual dynamic Gaussian 평균.
- **Track loss** `L_track = Σ ||x^gt_i − x_i||_1`: BootsTAPIR 2D track + Depth-Anything backproject로 3D pseudo-GT trajectory → deformation 초기 안정화.
- Loss: `L_render` (L1) over non-dynamic / over full image (stage 2).
- DepthAnything depth로 dynamic Gaussian 초기화 (camera motion stage 후 얻은 pose 기반).

## 결과 (Results)
- 데이터셋: Synthesized blurry (HyperNeRF 3 scenes + Dycheck 4 scenes, RIFE로 240fps interpolation 후 평균), 자체 수집 real-world (12 scenes, dual-GoPro 1/24s blurry + 1/240s sharp, timecode sync).
- 정량 지표 (synth deblurring): PSNR **28.75** / SSIM **0.8414** / LPIPS **0.2343** / LV **65.31** / MUSIQ 57.03 — vs DyBluRF 23.82/0.6900/0.4714/10.73/32.95, 4DGS+MPRNet 28.17/0.8335/0.2641/47.74/54.00, D3DGS+MPR 27.98/0.8372/0.3289.
- 정량 (real shift-invariant NVS): SI-PSNR **25.13** / SI-SSIM **0.8508** / SI-LPIPS **0.1567** / LV **96.42** / MUSIQ 54.29 — DyBluRF (20.57/0.7614/...) 및 4DGS, D3DGS 대비 압도적.
- 비교 대상: DyBluRF (NeRF-based dynamic+blur), D3DGS, 4DGaussians (+ MPRNet 2D pre-deblur).

## 한계 / Notes
- 80k iterations: 10k camera deblur → 30k까지 deformation+track loss, 이후 track loss 제거.
- Real dataset에선 dual-GoPro timecode sync로 GT sharp 확보 — 데이터셋 공개.
- Ablation: track loss / dynamic deblur / static deblur 모두 핵심.
- Virtual view 수가 너무 많으면 오히려 성능 저하.
