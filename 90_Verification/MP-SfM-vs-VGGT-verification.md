---
title: MP-SfM vs VGGT — Codex Verification
type: verification
date: 2026-05-18
verifier: Codex
target: 03_Research/Claude/MP-SfM-vs-VGGT.md
---

# MP-SfM vs VGGT Verification

Date: 2026-05-18
Scope: `03_Research/Claude/MP-SfM-vs-VGGT.md`

## Verdict

Useful direct-comparison draft, but not ready as verified wiki content. The high-level distinction is right: MP-SfM is an incremental SfM system with monocular surface priors, while VGGT is a feed-forward 3D foundation model that predicts cameras, depth, point maps, and tracks. The main problems are unsupported direct-ranking language, a DTU/ETH3D metric mix-up, overbroad runtime claims, and a few downstream 3DGS/intrinsic claims that need tighter wording.

## Main Issues

- `:21`, `:62`, `:132-138` — **VGGT runtime numbers are real but context is missing.** The VGGT paper reports about 0.2s for 10-frame Re10K/CO3D camera evaluation on one H100, and Table 9 reports 8.75s / 40.63GB for 200 frames for the feature backbone at 336x518. The aerial-blocks paper reports 24s for 38 images on its setup. Do not collapse these into a universal "0.2s/scene" or "x10-100 vs MP-SfM" claim.
- `:77-89` — **Re10K comparison is not a direct head-to-head.** MP-SfM reports AUC@1/10/30 on its low-parallax incremental setup; VGGT reports AUC@30 for 10 random frames, with and without BA. The page correctly warns about this, but then still reads the numbers as a scenario comparison. Keep only "not directly comparable; VGGT+BA and MP-SfM are in the same broad performance band on different protocols."
- `:93` — **The SP+LG ETH3D minimal-overlap number is wrong.** MP-SfM Table 1 reports SP+LG+ours `27.3/55.9/71.8` for AUC@1/5/20, not `23.5/55.9/71.8`. The MASt3R+ours `34.9/67.2/81.7` number is correct.
- `:108`, `:181` — **DTU and ETH3D MASt3R numbers are mixed.** VGGT DTU no-GT-camera result is `0.389/0.374/0.382`, and DUSt3R no-GT-camera overall is `1.741`. The `MASt3R 0.826` number belongs to VGGT Table 3 on ETH3D point-map estimation, not DTU. In DTU Table 2, MASt3R is shown with known GT cameras and overall `0.374`, so it is not a fair no-GT-camera baseline.
- `:112-114` — **Internal contradiction:** "둘 다 포함 안 됨" conflicts with the next clause saying VGGT is compared. Reword to "MP-SfM은 포함 안 됨; VGGT는 비교됨."
- `:117` — **"accuracy 92% reduction" is over-specific for the listed row.** For Dataset-1 38 images, VGGT Acc `1.122m` vs COLMAP^HR `0.064m` is about a 94% lower mean distance. The 92% wording appears as paper-level prose for another 38-image case / broader comparison. Use "substantially lower error" unless the exact table and percentage are stated.
- `:133`, `:137` — **MP-SfM 38-image runtime is estimated, not sourced.** The MP-SfM paper gives component timings and prior extraction cost (`0.65s/image` depth+normal, `0.12s/image` sky masks), but does not provide a direct 38-image wall-clock comparison to VGGT. Mark the MP-SfM entry as "not reported; component timings only."
- `:148-153`, `:202-204` — **"MP-SfM gives poses only" is too strong.** The paper optimizes refined depth maps internally and shows dense reconstructions from those maps in the supplement. The safe statement is: "the COLMAP-like SfM product is poses + sparse structure; no paper-evaluated VGGT-style dense point-map export or 3DGS initialization is reported."
- `:149` — **VGGT does not generally learn principal point in the paper parameterization.** VGGT predicts camera intrinsics/extrinsics, but the paper parameterizes camera as quaternion, translation, and FoV, assuming the principal point is at the image center. Change "focal/principal 학습 가능" to "FoV/focal-like intrinsics predicted; principal point assumed centered in the paper."
- `:174-181` — **Scenario recommendations overstate evidence.** There is no MP-SfM vs VGGT direct benchmark. The rows for "수십~수백 장 sparse", "outdoor vegetation", "3DGS dense init", and "GT 카메라 없음 + MVS 품질" should be framed as decision heuristics, not verified winners.

## Unsupported / Overstated Claims

- `:22-24` — "low-overlap + accuracy 우선 -> MP-SfM; speed + completeness + 3DGS init -> VGGT; standard photogrammetry -> 둘 다 COLMAP에 패배" is a useful heuristic, but it merges three different evidence bases. MP-SfM is not in the aerial-blocks evaluation, and VGGT is not in the MP-SfM low-overlap benchmark.
- `:37`, `:163` — "MP-SfM training cost almost none" is reasonable if it means no new MP-SfM model training, but the wording should note dependency on pretrained Metric3D-v2 / DSINE / MASt3R and uncertainty calibration.
- `:39` — "VGGT COLMAP export + gsplat/NeRF compatibility" is supported by the VGGT GitHub README, not by the paper alone. Add that citation near the claim.
- `:65` — The "algorithm guides computation vs transformer does it at once" contrast is interpretive. Fine as synthesis, but not a source claim.
- `:121-123` — The aerial evaluation supports COLMAP for standard high-overlap photogrammetry and learning-based methods as complements in sparse/low-overlap cases. It does not say MP-SfM would lose there.
- `:137` — "VGGT가 절대 속도에서 압도 (x10-100)" is plausible against many optimization-heavy baselines, but not verified against MP-SfM. Use sourced runtime rows without a ratio.
- `:155` — "VGGT + mesh-aware GS naturally improves mesh + NVS" is a hypothesis. VGGT provides dense geometry useful for initialization, but the page does not cite a direct VGGT + DN-Splatter/Sparse2DGS evaluation.
- `:165` — "new domain adaptation only requires a new mono depth/normal model" underplays MP-SfM's dependency on calibrated uncertainties, retrieval/matching quality, and camera assumptions.
- `:176-177` — "VGGT for tens/hundreds sparse" and "VGGT for 1-2 image extreme sparse" should distinguish reconstruction completeness from metric accuracy. A one-image VGGT output is necessarily prior-driven, not SfM-verified geometry.
- `:179` — "Outdoor vegetation -> DUSt3R/MASt3R 차선" is not established. MP-SfM's vegetation/normal weakness is source-backed; the proposed alternative is not.
- `:198-200`, `:217-218` — "VGGT dense initial pose -> MP-SfM incremental BA refine" is explicitly untested, but "best of both" language is too confident. MP-SfM is not simply a generic BA module; integration would require correspondences, priors, camera conventions, and uncertainty handling.

## Contradictions / Ambiguities

- The page says the comparison uses "direct overlap dataset" (`:69`) but later admits no same-split / same-metric head-to-head (`:88-89`, `:213-214`). Rename the section to "overlapping but non-identical reported benchmarks."
- MP-SfM is described as "poses + sparse 3D" (`:35`) and later "poses만" (`:153`, `:203`). Use one precise description: COLMAP-style poses + sparse structure are the reported downstream product; refined depth maps are optimized internally.
- The page treats "dense point map" as a direct 3DGS-init advantage for VGGT. This is true directionally, but should be separated from "clean dense initialization"; aerial evaluation suggests learned point maps can be complete but less accurate than COLMAP.
- VGGT-X and VGGT are sometimes merged. Original VGGT has memory scaling limits around hundreds of frames; VGGT-X is a later dense-NVS project/preprint claiming 1000+ scale and 3DGS integration.
- Aerial-blocks results are used both as a VGGT-vs-COLMAP photogrammetry result and as part of MP-SfM-vs-VGGT decision logic. Keep the second use clearly labelled as inference because MP-SfM was not evaluated.

## Citation Quality

**Strong / verified enough**

- MP-SfM identity, CVPR 2025 venue, monocular depth/normal prior integration, two-view lifting, depth/normal-conditioned BA, depth consistency check, reliance on calibrated prior uncertainty, vegetation normal-estimation caveat, and prior-extraction timings.
- MP-SfM ETH3D minimal-overlap numbers and RealEstate10K low-parallax numbers, after correcting SP+LG `27.3/55.9/71.8`.
- VGGT identity, CVPR 2025 Best Paper status, feed-forward outputs, 1.2B parameters, 64 A100 x 9 days training, alternating-attention backbone, Re10K/CO3D camera-pose numbers, ETH3D point-map numbers, ScanNet-1500 matching numbers, DTU no-GT-camera VGGT/DUSt3R numbers, and runtime/memory table context.
- Aerial-blocks paper scope, UseGeo setup, 38-image Dataset-1 VGGT/COLMAP^HR Acc/Comp numbers, 10% overlap completeness contrast, 38-image runtime, and "learning-based complements rather than replaces COLMAP" conclusion.
- VGGT-X project claims as project/preprint claims: memory-efficient VGGT, adaptive global alignment, robust 3DGS training, 1000+ image scale, and dense COLMAP-free NVS framing.

**Weak / missing**

- Add the VGGT GitHub README citation for COLMAP export, optional BA script, and gsplat/NeRF compatibility.
- Add a direct AnySplat citation if it remains evidence for VGGT-native 3DGS integration.
- Add a direct VGGT-X arXiv/project citation next to `:146` and `:250-251`; make clear it is a later project, not the original VGGT paper.
- Add exact table references or notes for the aerial-blocks percentages; otherwise avoid computed percentages.
- Scenario table rows need citations per row or an explicit "decision heuristic; no head-to-head" banner.

## Duplicate / Overlapping Concepts

- The MP-SfM/VGGT high-level contrast duplicates `Gaussian-Splatting-vs-MP-SfM-Pipelines.md` sections on VGGT/VGGT-X and feed-forward vs incremental trade-offs.
- The 3DGS downstream section duplicates `Gaussian-Splatting-Point-Augmentation.md` for feed-forward point-map / Gaussian-center prediction and `Gaussian-Splatting-Mesh-NVS-Dense-Init.md` for dense init vs mesh/NVS consequences.
- The scenario table duplicates the scenario recommendations in `Gaussian-Splatting-vs-MP-SfM-Pipelines.md`, but with a narrower MP-SfM-vs-VGGT focus. Keep this page as the numeric comparison matrix and link out for broader pipeline recommendations.
- The "hybrid VGGT + MP-SfM BA" open question appears here and in the broader pipeline page. It only needs one canonical formulation, with this page linking to it or marking it as an open research direction.

## Recommended Fixes

1. Correct the MP-SfM ETH3D SP+LG row to `27.3/55.9/71.8`.
2. Fix the DTU/ETH3D metric mix-up: remove `MASt3R 0.826` from the DTU comparison.
3. Replace direct ranking statements with "no same-dataset, same-metric MP-SfM vs VGGT head-to-head found."
4. Add hardware/protocol qualifiers to every runtime number.
5. Reword VGGT intrinsics to FoV/focal-like prediction with centered-principal-point assumption.
6. Clarify MP-SfM output: reported downstream SfM output is poses + sparse structure; refined depth maps are internal / not evaluated as VGGT-style 3DGS init.
7. Mark the scenario table as a heuristic synthesis, not verified recommendations.
8. Keep VGGT-X and original VGGT separate in scaling and 3DGS integration claims.

## Sources Checked

- Local target: `03_Research/Claude/MP-SfM-vs-VGGT.md`
- Local notes/PDFs:
  - `01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md`
  - `01_Sources/PDFs/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf`
  - `01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md`
  - `01_Sources/PDFs/2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf`
  - `01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md`
  - `01_Sources/PDFs/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf`
- Web / primary pages:
  - [MP-SfM arXiv:2504.20040](https://arxiv.org/abs/2504.20040)
  - [VGGT arXiv:2503.11651](https://arxiv.org/abs/2503.11651)
  - [VGGT project page](https://vgg-t.github.io/)
  - [facebookresearch/vggt README](https://github.com/facebookresearch/vggt)
  - [CVPR 2025 Best Papers and Best Demos](https://cvpr.thecvf.com/Conferences/2025/BestPapersDemos)
  - [An Evaluation of DUSt3R/MASt3R/VGGT 3D Reconstruction on Photogrammetric Aerial Blocks](https://arxiv.org/abs/2507.14798)
  - [VGGT-X project page](https://dekuliutesla.github.io/vggt-x.github.io/)
