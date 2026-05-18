---
title: Gaussian Splatting Mesh NVS Dense Init — Codex Verification
type: verification
date: 2026-05-18
verifier: Codex
target: 03_Research/Claude/Gaussian-Splatting-Mesh-NVS-Dense-Init.md
---

# Gaussian Splatting Mesh NVS Dense Init Verification

Date: 2026-05-18
Scope: `03_Research/Claude/Gaussian-Splatting-Mesh-NVS-Dense-Init.md`

## Verdict

Useful draft, but not ready as verified wiki content. The central warning that dense initialization does not automatically improve vanilla 3DGS NVS is well supported by arXiv:2603.20714, and the mesh-aware method cluster is directionally right. The main problems are mixed/mislabelled DN-Splatter metrics, a Sparse2DGS citation mismatch, and several MP-SfM hybrid pipeline recommendations stated more strongly than the available evidence supports.

## Main Issues

- `:73-77` — **DN-Splatter metrics are mixed across tables, and one value is mislabeled.** In the WACV paper's MuSHRoom mesh table, DN-Splatter reports Accuracy `0.0239`, Completion `0.0194`, Chamfer-L1 `0.0216`, NC `0.8822`, F-score `0.9243`. The page labels `0.0194` as CD/Chamfer, but it is Completion. Also, `PSNR 26.8 / SSIM 0.879` comes from a separate VR-room ablation row, not the same averaged MuSHRoom mesh result. Use `Chamfer-L1 0.0216` for the mesh comparison and keep NVS numbers tied to their table/split.
- `:19-20`, `:80-86`, `:154-156` — **Sparse2DGS supports the dense-init mesh point, but not as "dense init alone."** The CVPR 2025 paper reports DTU 3-view Chamfer `1.13` vs 2DGS `2.81`, GOF `2.82`, PGSR `2.08`, but the method is MVS initialization plus geometry-prioritized supervision/regularization/selective update. Reword "dense + clean init improves mesh" to "dense MVS init combined with geometry-prioritized 2DGS improves sparse-view DTU mesh."
- `:86`, `:258` — **The Sparse2DGS project link points to a different paper.** `https://gsisaoki.github.io/SPARSE2DGS/` is the ICIP 2025 Takama et al. paper `arXiv:2505.19854`, not Wu et al. CVPR 2025 `arXiv:2504.20378`. Replace it with the CVPR page or `github.com/Wuuu3511/Sparse2DGS`.
- `:21-22`, `:108-115`, `:196-208` — **"Mesh + NVS 둘 다 개선하려면 mesh-aware GS variant를 써야 함" is too absolute.** Sources support that 2DGS/SuGaR/DN-Splatter/Sparse2DGS target mesh geometry while preserving or sometimes improving NVS, but not a universal requirement or a head-to-head winner for all scenes. Keep as "current evidence favors mesh-aware variants when mesh quality matters."
- `:121-140` — **Scenario A is a plausible design, not a verified pipeline.** There is no checked source for `MP-SfM -> MS-GS-style augment -> DN-Splatter`. MP-SfM uses monocular depth/normal priors during SfM; MS-GS uses semantic-region mono-depth alignment; DN-Splatter uses depth/normal regularization. Calling this "3중 일관성" and saying the augmented dense cloud plays the role of sensor depth overstates the evidence.
- `:137-138` — **"MP-SfM 후 augment된 dense 점군이 sensor depth 역할" is unsupported.** DN-Splatter's sensor-depth initialization is back-projected measured depth. A mono-depth-aligned augmented point cloud from MP-SfM/MS-GS may be useful, but it is not equivalent to sensor depth without an experiment.
- `:139-140` — **DN-Splatter "partially bypasses" arXiv:2603.20714 is inference.** The 2603 paper benchmarks NVS initialization/densification interactions; DN-Splatter adds geometry priors and meshing. This is a reasonable hypothesis, not a cited result.
- `:164-177` — **Scenario C assumes method surgery that is not cited.** "MP-SfM gives accurate poses, so DUSt3R pose-free alignment can be skipped" is an implementation hypothesis. DUSt3R/VGGT/InstantSplat-style pipelines have their own alignment and optimization assumptions; skipping those steps needs a source or should be marked as untested engineering work.
- `:179-192` — **Scenario D overextends EAP-GS.** EAP-GS is verified for few-shot NVS initialization augmentation, not mesh quality. `EAP-GS -> DN-Splatter -> mesh+NVS improvement` has no direct evaluation in the checked sources.
- `:210-214` — **The "시도하지 말 것" section overreads arXiv:2603.20714.** That paper says dense initialization provides little average NVS benefit over sparse SfM under current densification strategies and fixed model budgets, while sometimes helping off-trajectory generalization. It does not prove that all `MP-SfM -> vanilla 3DGS dense init` variants should never be tried. The mesh-floater concern should be supported by SuGaR/2DGS/DN-Splatter-style geometry sources, not by 2603 alone.

## Unsupported / Overstated Claims

- `:54-59` — Vanilla 3DGS being weak for direct mesh extraction is supported by SuGaR/2DGS-style sources, but "floater/오차가 많음" needs a direct citation near the claim.
- `:76-77` — "dense + clean init의 효과를 mesh-aware 방식에서 명확히 보여줌" should be tied specifically to DN-Splatter's sensor-depth ablation and indoor MuSHRoom setting.
- `:96-99` — 2D-SuGaR is a May 1, 2026 arXiv preprint. The abstract supports monocular depth/normal priors, depth-guided initialization, degenerate-Gaussian pruning, DTU SOTA mesh, and preserved NVS. Treat "very strong" as author-reported preprint evidence, not established consensus.
- `:129`, `:151`, `:168`, `:185` — The arrows saying "NVS PSNR + mesh CD 둘 다 개선", "Mesh CD 큰 개선", "mesh+NVS 양호", and "mesh+NVS 개선" are not verified for the proposed MP-SfM hybrids. Change to "expected / hypothesis / needs evaluation."
- `:199-208` — The ranked recommendations are explicitly labelled Claude synthesis, which helps, but they still read like actionable conclusions. Add "no direct MP-SfM hybrid benchmark found" immediately before the list.

## Contradictions / Ambiguities

- `:121` says MP-SfM outputs "poses + sparse 3D only", while `:126` says "MP-SfM (poses + mono depth/normal prior)" and `:133-136` says the same prior is reused through augment and DN-Splatter. Clarify that MP-SfM uses priors internally; unless retained/exported and reused deliberately, they are not the normal pipeline output.
- `:110` lists vanilla 3DGS dense init as "권장 안 함", but arXiv:2603.20714 is subtler: dense init can help generalization and densification can still improve dense initializations, yet average benefit over sparse SfM is small with current strategies. Reword to "not sufficient by itself / low ROI for NVS-only vanilla 3DGS."
- `:43-44` correctly says mesh quality requires separate evaluation, but later `:137-140` uses a NVS densification caveat to justify a mesh-aware pipeline bypass. Keep NVS and mesh evidence separated.
- `:80-86` and `:256-258` conflate two Sparse2DGS works through the wrong project link: Wu et al. CVPR 2025 (`arXiv:2504.20378`) and Takama et al. ICIP 2025 (`arXiv:2505.19854`).

## Citation Quality

**Strong / verified enough**

- arXiv:2603.20714 directly supports the claim that current densification methods often fail to take full advantage of dense initialization and often do not significantly improve over sparse SfM initialization for NVS.
- Sparse2DGS CVPR 2025 supports MVS-initialized sparse-view surface reconstruction and the DTU 3-view `1.13` Chamfer claim.
- 2DGS sources support the 2D oriented disk / surface-element framing and the motivation that 3DGS is weak for accurate surface representation.
- SuGaR sources support surface-alignment regularization, Poisson mesh extraction, and joint mesh/Gaussian refinement.
- DN-Splatter supports depth/normal priors, Poisson meshing from oriented points, indoor focus, and sensor-depth initialization improving mesh/NVS over COLMAP SfM initialization in its ablation.
- MP-SfM, MS-GS, EAP-GS, Dust-GS, InstantSplat, and arXiv:2603.20714 identities resolve against local notes and/or primary sources.

**Weak / missing**

- Add a direct DN-Splatter CVF citation near the metrics; the local source note currently repeats the Chamfer/Completion mix-up.
- Fix the Sparse2DGS project link and cite the CVPR OpenAccess page or official code for Wu et al.
- Add direct arXiv/DOI links for 2DGS and SuGaR in addition to project/code links.
- Mark 2D-SuGaR as an arXiv preprint submitted on 2026-05-01; do not present it as peer-reviewed.
- Add a direct EDGS citation if EDGS remains in the "do not try" / densification-removal discussion.
- `[[DN-Splatter]]` is an unresolved wikilink locally; the related overview pages resolve, but method-level pages do not.
- The MP-SfM hybrid scenarios need either direct experimental citations or explicit "untested proposal" labels.

## Duplicate / Overlapping Concepts

- Sections `1` and `4` duplicate the dense-initialization / densification-replacement thesis already covered in `Gaussian-Splatting-Point-Augmentation.md` and `Gaussian-Splatting-vs-MP-SfM-Pipelines.md`.
- Sections `3.1`, `3.3`, and `3.5` summarize DN-Splatter, 2DGS, and SuGaR as method cards. Consider moving detailed method summaries to method/source notes and keeping this page focused on mesh+NVS decision logic.
- Scenarios A/D duplicate MS-GS, EAP-GS, and DN-Splatter material from `Gaussian-Splatting-Point-Augmentation.md`, `Gaussian-Splatting-Robust-Input.md`, and `Gaussian-Splatting-Resolution-and-Intrinsics.md`.
- Scenario C duplicates the DUSt3R/VGGT/feed-forward NVS discussion from `Gaussian-Splatting-vs-MP-SfM-Pipelines.md` and `Gaussian-Splatting-Point-Augmentation.md`.
- The core message "dense init alone is not enough" appears in the TL;DR, Section 1, Section 2 table, Section 3.6 table, Section 5, and the "do not try" list. Consolidate to one thesis section plus short references elsewhere.

## Recommended Fixes

1. Correct DN-Splatter numbers: use `Chamfer-L1 0.0216`, keep `0.0194` as Completion, and separate mesh-table metrics from VR-room NVS ablation metrics.
2. Replace the Sparse2DGS project link with the CVPR 2025 page or `github.com/Wuuu3511/Sparse2DGS`; do not mix it with the ICIP 2025 Takama et al. Sparse2DGS page.
3. Add a short "Supported findings vs untested pipeline proposals" divider before Section 4.
4. Reword all scenario arrows as hypotheses unless backed by direct pipeline evaluation.
5. Clarify MP-SfM's outputs: poses and sparse structure are the SfM output; monocular depth/normal priors are internal inputs unless explicitly exported/reused.
6. Soften "do not try vanilla dense init" to "low expected ROI for NVS-only vanilla 3DGS; mesh still needs geometry-aware extraction/regularization."
7. Replace unresolved method wikilinks with source links or create method stubs intentionally.

## Sources Checked

- Target page: `03_Research/Claude/Gaussian-Splatting-Mesh-NVS-Dense-Init.md`
- Local notes for arXiv:2603.20714, DN-Splatter, MP-SfM, MS-GS, EAP-GS, Dust-GS, and InstantSplat.
- Local verification reports for `Gaussian-Splatting-Point-Augmentation.md`, `Gaussian-Splatting-vs-MP-SfM-Pipelines.md`, and `Gaussian-Splatting-Resolution-and-Intrinsics.md`.
- [The Role and Relationship of Initialization and Densification in 3D Gaussian Splatting](https://arxiv.org/abs/2603.20714)
- [DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing](https://openaccess.thecvf.com/content/WACV2025/html/Turkulainen_DN-Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing_WACV_2025_paper.html)
- [Sparse2DGS: Geometry-Prioritized Gaussian Splatting for Surface Reconstruction from Sparse Views](https://openaccess.thecvf.com/content/CVPR2025/html/Wu_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_CVPR_2025_paper.html)
- [Sparse2DGS: Sparse-View Surface Reconstruction using 2D Gaussian Splatting with Dense Point Cloud](https://arxiv.org/abs/2505.19854) — checked because the target links its project page by mistake.
- [2D Gaussian Splatting for Geometrically Accurate Radiance Fields](https://arxiv.org/abs/2403.17888) and [project page](https://surfsplatting.github.io/)
- [SuGaR project page](https://anttwo.github.io/sugar/) and [CVPR 2024 paper](https://openaccess.thecvf.com/content/CVPR2024/papers/Guedon_SuGaR_Surface-Aligned_Gaussian_Splatting_for_Efficient_3D_Mesh_Reconstruction_and_CVPR_2024_paper.pdf)
- [2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate Mesh Reconstruction](https://arxiv.org/abs/2605.00569)
