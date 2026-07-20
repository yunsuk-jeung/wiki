---
type: paper-note
pdf: ../PDFs/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf
arxiv: 2507.14798
venue: 2025 (Wuhan U. / Taylor & Francis OA)
year: 2025
tags: [evaluation, DUSt3R, MASt3R, VGGT, photogrammetry, aerial]
---

# An Evaluation of DUSt3R/MASt3R/VGGT 3D Reconstruction on Photogrammetric Aerial Blocks

## 한 줄 요약
UseGeo aerial dataset에서 DUSt3R/MASt3R/VGGT vs COLMAP을 image 개수·overlap 별로 비교 — 학습기반은 sparse/low-overlap에서만 우위, 표준 photogrammetry에서는 COLMAP이 여전히 우월.

## 원리 (Principle)
- 비교 페이퍼이므로 method 대신 비교 설계 요약.
- **데이터**: UseGeo Dataset-1/2/3 (urban/peri-urban, GSD ≈ 2cm, LiDAR GT), 각 1/2/5/10/38 images subset, 추가로 191 images scalability, 그리고 70/55/40/25/10% overlap experiments.
- **방법 비교**: DUSt3R(ViT-Large encoder+ViT-Base decoder+DPT), MASt3R(CatMLP+DPT, global alignment 사용), VGGT(ViT-L unified, task-specific heads), COLMAP^LR(512px)/COLMAP^HR(원본).
- **메트릭**: Point cloud accuracy(σ_MEAN, vertical distance), completeness(1m threshold ratio), camera position ΔC (Euclidean), orientation α (quaternion angle), success rate(inlier: <1m & <10°).
- 모든 학습기반은 512/518 px로 rescale (GPU 제약).

## 결과 (Results)
- 데이터셋: UseGeo Dataset-1/2/3 (829 high-res images, 60-80% overlap), + OSU 자체 1190 image UAV case study.
- 정량 지표 (Table 3, Dataset-1, 38 images): MASt3R Acc 0.436m / Comp 78.90%, VGGT 1.122/74.96, COLMAP^HR 0.064/59.74. → MASt3R/VGGT는 completeness ↑(+19% 평균), COLMAP^HR은 accuracy ↑(92% error reduction).
- Sparse(1-2 images): COLMAP 실패, DUSt3R/MASt3R/VGGT만 reconstruct (Acc up to 0.4m).
- Low-overlap 10% (Table 4, Dataset-1): VGGT Acc/Comp 1.589/58.59, COLMAP^HR 0.917/8.12 — 학습기반이 completeness +50% 우위.
- Pose success rate (Table 7): DUSt3R/MASt3R/VGGT 모두 100% 복원 but inlier 기준 0%. COLMAP^HR success 51-85%, inlier 11-64%.
- Scalability 191 images: VGGT Acc 2.936-5.991m, COLMAP^HR 0.123-0.876m. VGGT는 정렬 inconsistency(중복 건물).
- Runtime (38 img): VGGT 24s, MASt3R 208s, DUSt3R 191s, COLMAP^HR 2349s → VGGT는 COLMAP^HR의 ~1%.
- 비교 대상: DUSt3R vs MASt3R vs VGGT vs COLMAP^LR vs COLMAP^HR.

## 결론 / 한계 / Notes
- **결론**: 표준 photogrammetric workflow(60-80% overlap)에선 COLMAP이 robust·정확함 — 학습기반은 대체 불가.
- 학습기반은 (a) 매우 sparse view (1-2장 또는 10% overlap), (b) facade gap mesh completion, (c) historical/multi-date sparse archives에서 보완재로 가치.
- VGGT는 학습기반 중 유일하게 100-images급 scalability + 가장 신뢰할만한 pose 추정. BA로 refinement 가능한 initial pose 제공 가능.
- 한계: 모든 방법이 512/518 px input에서 평가됨 — high-res 입력 처리 불가가 학습기반의 가장 큰 제약. MASt3R/VGGT는 epipolar/multi-view consistency 없어 dense하지만 less accurate. AerialMegaDepth 같은 finetuned variant는 fair comparison 위해 제외.
