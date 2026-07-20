---
title: DUSt3R MASt3R Pow3R Comparison — Codex Verification
type: verification
date: 2026-06-05
verifier: Codex
target: 03_Research/Claude/DUSt3R-MASt3R-Pow3R-Comparison.md
---

# DUSt3R / MASt3R / Pow3R Comparison Verification

Date: 2026-06-05
Scope: `03_Research/Claude/DUSt3R-MASt3R-Pow3R-Comparison.md` plus the three per-paper source notes and relevant adjacent VGGT / UseGeo notes.

## Verdict

Strong comparative draft, but not fully verified as written. Most architecture, training-data, and benchmark numbers trace back to the local PDFs. The main fixes needed are license/code availability, overgeneralizing MASt3R as a global-alignment method, one DTU ratio error, and several synthesis claims that should be marked as interpretation rather than paper conclusions.

## Main Issues

- `:29`, `:54`, `:152`, `:160` — **Pow3R license is wrong/outdated.** DUSt3R and MASt3R official repos are CC BY-NC-SA 4.0, but the current official `naver/pow3r` repo uses a custom NAVER non-commercial license, not CC BY-NC-SA. Keep the practical conclusion as "non-commercial", but do not claim all three share the same CC license. Also update the Pow3R source note `:11`, `:92`.
- `:53` — **Pow3R code/checkpoint availability is outdated.** The page says "project page / repo 확인"; the official `naver/pow3r` repo now exists and provides a CVPR checkpoint. Training code is still TODO, so distinguish "inference code + checkpoint released" from "training code released."
- `:28`, `:161` — **"All three = 2-view body + global alignment" overgeneralizes MASt3R.** The MASt3R paper explicitly restricts itself to the binocular case and says it does not use DUSt3R global alignment in that paper. Its DTU MVS result is from full-resolution matching + triangulation, while MASt3R-SfM is the later pipeline with sparse global alignment / BA.
- `:72`, `:145` — **MASt3R DTU Chamfer ratio is wrong.** MASt3R overall `0.374` vs DUSt3R `1.741` is about 21% of DUSt3R, or ~4.7x lower error, not "about 1/2." This same claim appears in `01_Sources/Notes/2024_MASt3R_Grounding_Image_Matching_in_3D.md:62` and `01_Sources/Notes/INDEX.md:73`.
- `:47` — **Pow3R metric-scale wording is unsupported.** The paper normalizes depth priors (`D/norm(D)`) and pose translation, and says the output is unscaled. "Depth prior can inject scale" should be removed or replaced with "depth priors guide relative geometry/depth completion"; add a source before claiming metric scale.
- `:113` — **"same setup" is partly true but still cross-paper.** The pose and DTU tables mix MASt3R-paper numbers with Pow3R-paper reproduced baselines. The caution is good, but the table heading should say "same benchmark/protocol where available", not imply a single shared codebase/table.

## Unsupported / Overstated Claims

- `:11`, `:135` — "orthogonal extensions" and "MASt3R-style matching + Pow3R-style conditioning could be combined" are reasonable synthesis, not a published result. Keep, but label as wiki synthesis.
- `:11` — "all Naver Labs Europe" is slightly imprecise: DUSt3R includes Aalto affiliation and Pow3R includes UCL. Use "Naver Labs-led / Naver Labs lineage" if the point is provenance.
- `:61` — "camera model as learned soft prior" and the robustness list for textureless / non-Lambertian / low-overlap are interpretive. Directionally consistent with DUSt3R framing, but should be marked as analysis rather than direct paper wording.
- `:78` — "wrong prior is ignored / confidence lowered" is supported by Pow3R controllability experiments, but only for tested false focal/pose cases. Avoid generalizing to all noisy priors.
- `:111` — "Pow3R가 prior로 SOTA" should be scoped to the reported multi-view depth/depth-completion settings. It is not a blanket SOTA claim across all reconstruction tasks.
- `:154` — robotics recommendation is plausible engineering guidance, not evaluated in the three papers. Mark it as application inference.

## Contradictions / Ambiguities

- `:49` vs `:147` — MASt3R is described as having coarse-to-fine high-resolution support, then later grouped with DUSt3R as "512-limited." Clarify the distinction: MASt3R supports high-resolution matching via 512px crops; Pow3R supports native/high-resolution pointmap regression with crop intrinsics.
- `:28` vs `:127` — The page says all three use global alignment, then later correctly assigns sparse global alignment + BA to MASt3R-SfM. Keep global alignment as DUSt3R/Pow3R/MASt3R-SfM context, not MASt3R-base common DNA.
- `:47` vs Pow3R paper — The comparison hints depth priors provide scale, while the paper says depth and pose inputs are normalized and the output is unscaled.
- `:54`, `:160` vs Pow3R repo — The comparison says common CC BY-NC-SA; official Pow3R repo says custom NAVER non-commercial license.
- `01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md:4` has empty `arxiv`, but the paper resolves as `arXiv:2507.14798`.

## Citation Quality

**Strong / verified enough**

- DUSt3R pointmap representation, CroCo initialization, confidence-aware loss, 8.5M pairs, global alignment using 3D projection error, 40ms/H100, CO3Dv2/RE10K pose table, and DTU `2.677/0.805/1.741`.
- MASt3R local descriptor head (`d=24`), InfoNCE matching loss, metric-prediction loss change, fast reciprocal NN (`O(kWH)`, ~64x), coarse-to-fine matching, Map-free results, CO3Dv2/RE10K pose results, and DTU `0.403/0.344/0.374`.
- Pow3R optional priors `{K1,K2,D1,D2,P12}`, inject-1 conditioning, `X^{2,2}` head, Procrustes speed numbers, high-resolution crop-intrinsic strategy, RobustMVD average `3.2/73.3`, DTU `1.384/0.846/1.115`, NYUv2 SOTA wording, and KITTI MAE `<30cm`.
- UseGeo/COLMAP caveat is directionally supported: learned methods help sparse/low-overlap cases but do not replace standard high-overlap photogrammetry.

**Weak / missing**

- Add exact table references in the comparison page, not just source-note links: DUSt3R Tables 2/4; MASt3R Tables 2/3/4; Pow3R Tables 1-5; UseGeo Tables 3/4/7.
- Add official repository/license links for DUSt3R, MASt3R, and Pow3R in the source notes or comparison table.
- Add `arXiv:2507.14798` to the UseGeo note metadata.
- Avoid using source-note synthesis as if it were paper evidence. The "orthogonal axes" framing is useful but should be explicitly attributed to wiki synthesis.

## Duplicate / Overlapping Concepts

- Sections 1 and 3 repeat much of the DUSt3R / MASt3R / Pow3R source notes. The comparison page should keep only the cross-model deltas and link out for full per-paper mechanics.
- The benchmark tables duplicate the source notes. This is acceptable as the centerpiece comparison, but make the comparison table the canonical cross-paper table and keep the per-paper notes as raw evidence.
- The VGGT / MASt3R-SfM / UseGeo rows overlap with `MP-SfM-vs-VGGT.md` and `Gaussian-Splatting-vs-MP-SfM-Pipelines.md`. Keep them as short pointers here.
- "Orthogonal axes" appears in the comparison page, Pow3R note, and `log.md`; consolidate to one explicit synthesis statement to avoid making it look like a paper claim.

## Recommended Fixes

1. Replace the shared-license rows with: DUSt3R/MASt3R = CC BY-NC-SA 4.0; Pow3R = NAVER custom non-commercial license; all are non-commercial for deployment purposes.
2. Update Pow3R code status: official `naver/pow3r`, inference code + CVPR checkpoint released, training code not released as of this check.
3. Rewrite the common-DNA global-alignment bullet to distinguish DUSt3R/Pow3R from MASt3R-base and MASt3R-SfM.
4. Correct MASt3R DTU wording to "~4.7x lower overall Chamfer than DUSt3R" or "overall 0.374 vs 1.741."
5. Remove "depth prior injects metric scale" for Pow3R unless a source is added.
6. Add table/source references beside the benchmark numbers.
7. Label the decision guide and orthogonal-extension thesis as wiki synthesis.

## Sources Checked

- Local target: `03_Research/Claude/DUSt3R-MASt3R-Pow3R-Comparison.md`
- Local notes/PDFs:
  - `01_Sources/Notes/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.md`
  - `01_Sources/PDFs/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.pdf`
  - `01_Sources/Notes/2024_MASt3R_Grounding_Image_Matching_in_3D.md`
  - `01_Sources/PDFs/2024_MASt3R_Grounding_Image_Matching_in_3D.pdf`
  - `01_Sources/Notes/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.md`
  - `01_Sources/PDFs/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.pdf`
  - `01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md`
  - `01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md`
- Official/source links:
  - [DUSt3R arXiv](https://arxiv.org/abs/2312.14132), [DUSt3R GitHub](https://github.com/naver/dust3r), [DUSt3R LICENSE](https://raw.githubusercontent.com/naver/dust3r/main/LICENSE)
  - [MASt3R arXiv](https://arxiv.org/abs/2406.09756), [MASt3R GitHub](https://github.com/naver/mast3r), [MASt3R LICENSE](https://raw.githubusercontent.com/naver/mast3r/main/LICENSE)
  - [Pow3R arXiv](https://arxiv.org/abs/2503.17316), [Pow3R GitHub](https://github.com/naver/pow3r), [Pow3R LICENSE](https://raw.githubusercontent.com/naver/pow3r/main/LICENSE), [Pow3R README](https://raw.githubusercontent.com/naver/pow3r/main/README.md)
  - [UseGeo DUSt3R/MASt3R/VGGT evaluation arXiv](https://arxiv.org/abs/2507.14798)
