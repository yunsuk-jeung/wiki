---
type: paper-note
pdf: ../PDFs/2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf
arxiv: 2503.11651
venue: preprint
year: 2025
tags: [feed-forward, 3D-reconstruction, transformer, DUSt3R, multi-view]
---

# VGGT: Visual Geometry Grounded Transformer

## 한 줄 요약
1~수백 장 입력을 한 번의 feed-forward로 처리해 camera, depth, point map, point track을 동시에 출력하는 large transformer — DUSt3R/MASt3R/VGGSfM의 iterative optimization을 대체.

## 원리 (Principle)
- **Single feed-forward, multi-task**: f((I_i)) → (g_i, D_i, P_i, T_i). camera params(quaternion+trans+FoV), depth map, viewpoint-invariant point map(첫 카메라 좌표계), tracking feature를 한 모델이 동시 예측.
- **Alternating-Attention (AA) backbone**: L=24개 layer가 frame-wise self-attention과 global self-attention을 교대 — cross-attention 없이 frame normalization과 global fusion을 balance. DINO patchify, ~1.2B params.
- **Camera/DPT heads**: camera token + register token으로 camera head 4-layer self-attn + linear regress. DPT head로 dense depth/point map + aleatoric uncertainty Σ^D, Σ^P (DUSt3R 스타일).
- **Over-complete predictions**: depth+camera로 point를 재구성하면 직접 예측한 point map보다 더 정확 — 학습 시 모두 supervise하지만 inference에서 조합.
- **Tracking**: CoTracker2 모듈 T가 dense tracking feature를 받아 keypoint track 예측. End-to-end joint training (Huber + aleatoric + binary cross-entropy).

## 결과 (Results)
- 데이터셋: Co3Dv2, RealEstate10K, ScanNet-1500, DTU, ETH3D, GSO, TAP-Vid(Kinetics/RGB-S/DAVIS).
- Camera pose AUC@30: Re10K(unseen) 85.3 (FF) / 93.5 (+BA), CO3Dv2 88.2 / 91.8 — VGGSfM v2(78.8/83.4), MASt3R(76.4/81.8), DUSt3R(67.7/76.7) 능가, runtime 0.2s (BA시 1.8s).
- DTU MVS (no GT cam): Acc/Comp/Overall = 0.389/0.374/0.382 (DUSt3R 1.741, MASt3R 0.826).
- ETH3D point map (depth+cam): 0.873/0.482/0.677 vs MASt3R 0.968/0.684/0.826, 0.2s.
- ScanNet-1500 two-view AUC@5/10/20 = 33.9/55.2/73.4 (Roma 31.8/53.4/70.9).
- GSO NVS feed-forward: PSNR 30.41 / SSIM 0.949 / LPIPS 0.033.
- TAP-Vid: CoTracker+Ours RGB-S AJ/δ_avg/OA = 72.1/84.0/91.6.

## 한계 / Notes
- Fisheye/panorama 미지원, extreme rotation에서 성능 저하, substantial non-rigid 변형 불가.
- 200 frame에서 ~40GB GPU mem, ~8.75s — naive global attention 비용 문제.
- 64 A100 9일 학습. DINOv2 patchifier가 14×14 conv보다 안정적.
- Camera/depth/point map/track을 동시에 학습하는 multi-task가 point map accuracy를 향상시킴(ablation: camera 빼면 0.901→1.042 Acc).
