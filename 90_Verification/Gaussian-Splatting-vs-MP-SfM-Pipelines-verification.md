---
title: Gaussian Splatting vs MP-SfM Pipelines — Codex Verification
type: verification
date: 2026-05-18
verifier: Codex
target: 03_Research/Claude/Gaussian-Splatting-vs-MP-SfM-Pipelines.md
---

# Gaussian Splatting vs MP-SfM Pipelines Verification

Date: 2026-05-18
Scope: `03_Research/Claude/Gaussian-Splatting-vs-MP-SfM-Pipelines.md`

## Verdict

Useful comparison draft, but not ready as verified wiki content. The main taxonomy is sound: compare MP-SfM+3DGS against SfM replacements, SfM-free / pose-free 3DGS, and 3DGS-side priors or initialization improvements. Most cited paper identities resolve. The main problems are a false literal statement about MP-SfM and Gaussian Splatting, stale or imprecise method details, and recommendations that should be marked as synthesis rather than source-backed conclusions.

## Main Issues

- `:27-29` — **"논문엔 Gaussian Splatting 언급 없음" is false as written.** MP-SfM does not integrate or evaluate 3DGS, but the paper does cite Kerbl et al. 3D Gaussian Splatting in the references and frames robust camera poses as useful for downstream radiance-field / NVS work. Reword to: "3DGS와 직접 결합하거나 평가하지 않음."
- `:30-32`, `:76-77` — **The ETH3D AUC numbers are valid but underspecified.** The `27.3/55.9/71.8` row is MP-SfM using SuperPoint+LightGlue correspondences in the minimal-overlap ETH3D setup. The same MP-SfM paper reports higher minimal-overlap numbers when using MASt3R or RoMa correspondences. Keep the numbers, but state the matching setup.
- `:34-37` — **MP-SfM limitations are partly source-backed, partly inferred.** The paper supports sensitivity to monocular-prior uncertainty and notes normal/depth prior issues. The speed claim versus VGGT/MASt3R-SfM needs a timing source or softer wording; MP-SfM reports component timings, not a direct wall-clock speed comparison against VGGT.
- `:50-64`, `:178-180` — **VGGT facts are mostly correct, but the MP-SfM comparison is overstated.** VGGT is feed-forward, predicts cameras/depth/point maps/tracks, supports COLMAP export, and is fast. However, MP-SfM was not directly compared against VGGT in the checked sources; MP-SfM compares against VGG-SfM and MASt3R-SfM. Replace "현재까진 가장 강함" with "MP-SfM is strongest among the baselines in its paper."
- `:59` — **"수백 초 -> 1-2초" needs citation or removal.** VGGT supports sub-second / seconds-scale inference. The "hundreds of seconds" side for MP-SfM is scene-size and implementation dependent and is not established by the cited MP-SfM paper.
- `:68-72` — **MASt3R-SfM is accurately identified, but "COLMAP drop-in" and "1,000장+" need a direct source.** The arXiv abstract supports scalable, fast, low-memory, and quadratic-to-linear retrieval complexity; the exact drop-in / 1000+ framing should cite the MASt3R-SfM project or code.
- `:78-79`, `:167`, `:202-203` — **The outdoor-vegetation recommendation is speculative.** MP-SfM's reliance on monocular priors makes vegetation/plants a plausible concern, but the draft gives no evidence that GLOMAP/MASt3R-SfM + DN-Splatter is the best alternative in that setting. Keep it as an open hypothesis, not a scenario recommendation.
- `:90-92` — **InstantSplat is stale/misdescribed.** The current local note and current arXiv version describe InstantSplat as using MASt3R-style dense geometric priors, not simply DUSt3R. If the page wants v1 behavior, cite v1 explicitly; otherwise update DUSt3R -> MASt3R and keep the "no ADC / 1000 iterations" details tied to the exact version.
- `:96-104` — **PF3plat needs one caveat.** It is pose-free and feed-forward, but the source assumes calibrated intrinsics. Add this so it is not presented as fully calibration-free like Splatt3R.
- `:126-135`, `:181-183` — **EDGS and arXiv:2603.20714 are related, not one source chain.** The "Role and Relationship..." paper supports the dense-initialization vs densification thesis. EDGS is a separate method that also removes densification through dense correspondence-based initialization. Do not imply EDGS is directly "thesis 기반" unless citing an EDGS source saying so.
- `:139-143`, `:185-186` — **DN-Splatter complementarity is plausible but unsupported.** DN-Splatter directly supports depth/normal priors inside 3DGS optimization, mainly for indoor NVS/meshing. The page should label "MP-SfM prior + DN-Splatter prior may be complementary" as synthesis, not a known pipeline result.
- `:159-169` — **Scenario recommendations are under-cited.** The rows for low-light/RAW, mobile robot SLAM, outdoor vegetation, and MP-SfM+EDGS are reasonable working hypotheses but are not backed by direct head-to-head evidence in this page.
- `:178` — **Typo / wording issue:** "일반화 raphael 대안" appears to be accidental text. Replace with "일반적 대안" or remove.

## Unsupported / Overstated Claims

- `:15-18` — The three "most likely alternatives" are author synthesis. They should be introduced as a recommendation, not as a literature consensus.
- `:57` — "COLMAP-free dense NVS에서 SOTA" is VGGT-X's own project/preprint claim. It is acceptable with a VGGT-X citation, but should not be treated as independently established.
- `:60-61` — "VGGT가 low-overlap에서 경쟁력 있음" is plausible, but the checked VGGT sources do not establish a direct low-overlap comparison against MP-SfM.
- `:93-95` — "low-overlap에서 DUSt3R/MASt3R가 잘 동작하는 한" is conditional synthesis. Good as a caveat, not a supported conclusion.
- `:163` — "MP-SfM이 이 영역의 SOTA pose" should be limited to the MP-SfM paper's evaluated baselines and datasets.
- `:165` — "VGGT + AnySplat" as the speed-first recommendation needs a direct AnySplat timing/source citation.
- `:181-183` — "MP-SfM의 진정한 약점은 SfM 자체가 아니라 densification" overstates the evidence. MP-SfM has no 3DGS stage; densification is a downstream 3DGS bottleneck, not an MP-SfM weakness.
- `:188-191` — "VGGT initialization + incremental BA refinement is the most promising future direction" is a reasonable research hypothesis, not a cited result.

## Contradictions / Ambiguities

- The page says MP-SfM has no Gaussian Splatting mention (`:29`) but the MP-SfM source list/reference trail includes 3D Gaussian Splatting. The correct distinction is "not integrated/evaluated."
- InstantSplat is called DUSt3R-based in this page (`:88-91`) while the local paper note in `01_Sources/Notes/2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.md` describes the current version as MASt3R-based.
- "SfM 단계 자체를 건너뛰기" groups together different assumptions: InstantSplat still performs global alignment and per-scene optimization; PF3plat is pose-free but assumes intrinsics; Splatt3R is two-view uncalibrated feed-forward; MVSplat assumes posed sparse multi-view input. Split by assumptions: unposed, uncalibrated, posed sparse-view, and COLMAP-free optimization.
- "3DGS 측면 강화" mixes prior regularization, initialization replacement, and appearance/sparse-view methods. DN-Splatter, MS-GS, LM-Gaussian, Initialize-to-Generalize, and EDGS do not all solve the same failure mode.
- The page references direct comparison/evaluation (`:261-265`) via an aerial-blocks paper, but that source evaluates DUSt3R/MASt3R/VGGT reconstruction, not MP-SfM+3DGS pipeline quality.

## Citation Quality

**Strong / verified enough**

- MP-SfM identity, venue, method scope, ETH3D minimal-overlap numbers, dependency on monocular-prior uncertainties, and RealEstate10K/low-parallax comparisons.
- VGGT identity, CVPR 2025 Best Paper claim from the project page, feed-forward outputs, under-one-second / seconds-scale reconstruction claim, and COLMAP export / gsplat integration from the GitHub README.
- VGGT-X project claims: memory-efficient VGGT, adaptive global alignment, robust 3DGS training, 1000+ image scale, and dense COLMAP-free NVS framing.
- MASt3R-SfM identity and abstract-level claims: scalable, fast, low-memory, and quadratic-to-linear retrieval complexity.
- PF3plat identity, ICML 2025/project status, pose-free feed-forward 3DGS framing, and RealEstate10K/ACID/DL3DV evaluation.
- MVSplat, Splatt3R, MV-DUSt3R+, InstantSplat, DN-Splatter, MS-GS, LM-Gaussian, Initialize-to-Generalize, and initialization-vs-densification identities resolve against local notes and/or primary pages.

**Weak / missing**

- Add a direct GLOMAP citation if it remains a recommended alternative.
- Add direct EDGS project/arXiv citation instead of only cross-referencing another wiki page.
- Add direct AnySplat project/arXiv/ACM citation near the recommendation, not only a DOI in the source list.
- Add direct LE3D / low-light citation for the low-light/RAW recommendation.
- Add direct DROID-SLAM and Splat-SLAM citations for the mobile robot SLAM recommendation.
- Add a primary source for Enhanced 3DGS, preferably the MDPI/Sensors page or DOI.
- Add a citation for the "An Evaluation of DUSt3R/MASt3R/VGGT..." paper only where its actual scope is used; it does not verify MP-SfM+3DGS alternatives.

## Duplicate / Overlapping Concepts

- Sections `2.1`, `2.3`, and `2.4` duplicate the feed-forward / pose-free cluster already covered in `Gaussian-Splatting-Point-Augmentation.md`: InstantSplat, MV-DUSt3R+, MVSplat, Splatt3R, and AnySplat.
- Section `3.1` duplicates the dense-initialization / densification-replacement discussion in `Gaussian-Splatting-Point-Augmentation.md`.
- Sections `3.2` and `3.3` overlap with the sparse-view / robust-input and resolution/intrinsics pages, especially DN-Splatter, MS-GS, and LM-Gaussian.
- The dense-init/densification idea appears four times: summary (`:16-18`), MP-SfM weakness (`:38-39`), EDGS section (`:126-135`), and Key Insight 3 (`:181-183`). Consolidate it into one "downstream 3DGS initialization/densification risk" section.
- "COLMAP-free", "SfM-free", "pose-free", and "feed-forward" are treated as near-synonyms. They should be separated because their assumptions differ substantially.

## Recommended Fixes

1. Reword the MP-SfM scope statement: "does not integrate/evaluate 3DGS" instead of "no Gaussian Splatting mention."
2. Add matching/setup labels to all MP-SfM AUC numbers.
3. Replace direct MP-SfM-vs-VGGT ranking claims with "no direct head-to-head found."
4. Update InstantSplat to the current MASt3R-based description, or explicitly cite an older DUSt3R version.
5. Mark scenario table and Key Insights as "Claude synthesis / hypothesis" where there is no direct pipeline evaluation.
6. Split alternative pipelines by assumptions: SfM replacement, COLMAP-export geometry model, pose-free but calibrated, uncalibrated feed-forward, and 3DGS-side optimization.
7. Add missing primary citations for GLOMAP, EDGS, AnySplat, LE3D, DROID-SLAM, Splat-SLAM, and Enhanced 3DGS.
8. Move duplicated method summaries to the relevant existing wiki pages and keep this page as a decision matrix with links.

## Sources Checked

- [MP-SfM: Monocular Surface Priors for Robust Structure-from-Motion](https://www.demuc.de/papers/pataki2025mpsfm.pdf)
- [VGGT: Visual Geometry Grounded Transformer](https://arxiv.org/abs/2503.11651) and [project page](https://vgg-t.github.io/)
- [facebookresearch/vggt README](https://github.com/facebookresearch/vggt)
- [VGGT-X project page](https://dekuliutesla.github.io/vggt-x.github.io/)
- [MASt3R-SfM: a Fully-Integrated Solution for Unconstrained Structure-from-Motion](https://arxiv.org/abs/2409.19152)
- [InstantSplat: Sparse-view Gaussian Splatting in Seconds](https://arxiv.org/abs/2403.20309)
- [PF3plat: Pose-Free Feed-Forward 3D Gaussian Splatting](https://arxiv.org/abs/2410.22128)
- [MVSplat project page](https://donydchen.github.io/mvsplat/)
- Local notes/PDFs for Splatt3R, DN-Splatter, MS-GS, LM-Gaussian, Initialize-to-Generalize, and The Role and Relationship of Initialization and Densification in 3D Gaussian Splatting.
