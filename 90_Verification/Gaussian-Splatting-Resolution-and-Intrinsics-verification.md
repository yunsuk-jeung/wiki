---
title: Gaussian Splatting Resolution and Intrinsics — Verification
type: verification
date: 2026-05-14
verifier: Codex
target: 03_Research/Claude/Gaussian-Splatting-Resolution-and-Intrinsics.md
---

# Gaussian Splatting Resolution and Intrinsics — Verification

Date: 2026-05-14
Scope:
- `03_Research/Claude/Gaussian-Splatting-Resolution-and-Intrinsics.md`
- related overlap in `03_Research/Claude/Gaussian-Splatting-Robust-Input.md`
- related background in `02_Concepts/3D Gaussian Splatting.md`

## Verdict

Useful draft synthesis, but not ready as verified content. The central framing
("sampling-rate mismatch links resolution, focal length, depth, and SR") is a
good organizing idea, and Mip-Splatting / Self-Calibrating GS / SplatSuRe are
mostly described correctly. The main problems are stale citations, several
overgeneralized synthesis claims, weak secondary citations for SR->SfM, and
one cross-page contradiction around SRGS sub-pixel constraints.

## Verified-As-Is

- **Mip-Splatting** (`2311.16493`, CVPR 2024): source supports artifacts under
  focal-length / camera-distance sampling-rate changes, lack of 3D frequency
  constraints, 2D dilation filter issue, 3D smoothing filter, and 2D Mip filter.
- **Self-Calibrating Gaussian Splatting** (`2502.09563`, ICCV 2025): source
  supports joint optimization of lens distortion, intrinsics, camera poses, and
  scene representation; hybrid iResNet + explicit-grid distortion field; and
  cubemap rendering for wide-FOV / fisheye inputs.
- **SplatSuRe** (`2512.02172`, CVPR 2026): source supports selective SR,
  per-Gaussian fidelity score from screen-space radius ratios, per-view weight
  maps, and combined LR / SR losses.
- **SRSplat** high-level mechanism: source supports feed-forward reconstruction
  of high-resolution 3D scenes from sparse LR views and evaluation on
  RealEstate10K, ACID, and DTU.
- **Zhang / Nobuhara / Haris SR->SfM numbers**: the reported max changes
  (-27% projection error, +310% densified points, plus -4% / +7% versus
  conventional preprocessing) match the journal abstract.

## Citation Corrections

- **`:67`, `:245-246` — No-Params citation is stale.** `arXiv:2502.19800`
  currently resolves to **TrackGS: Optimizing COLMAP-Free 3D Gaussian Splatting
  with Global Track Constraints**, journal reference **AAAI 2026**. The earlier
  "No Parameters, No Problem" title appears to be an older version / cached
  title. Body claims about optimizing intrinsics and extrinsics remain broadly
  supported, but update the title and mention global feature-track constraints.

- **`:105`, `:255-256` — SuperGS citation is stale.** Current arXiv title is
  **SuperGS: Super-Resolution 3D Gaussian Splatting Enhanced by Variational
  Residual Features and Uncertainty-Augmented Learning**. The page's
  "via Latent Feature Field" title and "Gradient-guided Selective Splitting"
  phrasing should be updated to "latent feature field + variational residual
  features + uncertainty-guided density control / loss." Gradient is still part
  of the split criterion, but it is not the main current contribution label.

- **`:111`, `:257-259` — SRSplat venue/year is wrong.** It is **AAAI-26**
  / Proceedings of AAAI, Vol. 40 No. 6, published **2026-03-14**, DOI
  `10.1609/aaai.v40i6.42499`; arXiv is `2511.12040`. Replace "AAAI 2025"
  with "AAAI 2026 Oral" or "AAAI-26."

- **`:146-147`, `:268-272` — Zhang SR->SfM source should use the journal
  version.** The page cites SSRN and ResearchGate, but there is a 2024 journal
  version: *Journal of Advanced Computational Intelligence and Intelligent
  Informatics*, Vol. 28 No. 6, pp. 1284-1298, DOI `10.20965/jaciii.2024.p1284`.
  Keep SSRN only as a preprint mirror if needed.

- **`:157`, `:273-275` — Task-aware underwater source metadata is wrong.**
  The linked MDPI article is **Electronics 2026**, Vol. 15, Article 1923,
  published **2026-05-01**, DOI `10.3390/electronics15091923`, with the longer
  title *Task-Aware Preprocessing Selection for Underwater Sparse 3D
  Reconstruction via Lightweight Machine Learning Under Grouped Evaluation
  Protocol*. The page says MDPI 2025.

## Unsupported / Overstated Claims

- **`:34-36`, `:191-193` — "resolution and intrinsic cannot be separated" is
  Claude synthesis, not a direct paper result.** The formula `r ∝ f / z` is
  reasonable pinhole-camera intuition, and SplatSuRe/Mip-Splatting support
  sampling-rate reasoning, but "cannot be separated" and "methods that handle
  only one side are fragile" need qualification.

- **`:50-52` — "alias-free across diverse camera settings" is a little too
  absolute.** Mip-Splatting validates multi-scale test scenarios, but "alias-free"
  should be framed as the paper's method goal / reported result, not a universal
  guarantee for all camera changes.

- **`:63-65` — Self-Calibrating GS supports wide FOV approaching 180 degrees,
  not a hard "maximum 180°" capability statement.** Reword to "approaching
  180°" or "up to near-180° fisheye input." The distance-based cubemap sorting
  detail is plausible, but it needs an inline citation to the method section.

- **`:94-96` — SRGS "implicit sub-pixel coupling" is under-supported and
  conflicts with another local page.** `Gaussian-Splatting-Robust-Input.md`
  says SRGS uses "sub-pixel cross-view constraint"; SuperGS also describes SRGS
  as introducing sub-pixel constraints as regularization. Recheck SRGS v1/v2 and
  align both pages.

- **`:118-120` — DN-Splatter as "standard geometry-aware regularization" and
  "plug-in possible for SR pipeline" is inference.** The DN-Splatter source
  supports depth/normal priors for splatting/meshing, not a demonstrated SR
  pipeline integration. Mark this as possible reuse, not established.

- **`:141-144`, `:198-199` — Plain SR causing hallucinated details and false
  correspondences is stronger than the Zhang abstract alone.** The journal
  abstract supports "noise and resolution affect SfM" and that proposed
  SR-denoising improves SfM. It does not, by itself, prove a general
  hallucination -> SIFT/SuperPoint false-correspondence mechanism.

- **`:161` — "direct SR -> SfM paper is essentially this one" is not verified
  exhaustively.** Reword to "among the sources checked here" unless a broader
  literature search is performed.

- **`:163-170` — matcher alternatives need citations and narrower wording.**
  MSM is specifically about large-scale-difference matching. SuperPoint and
  LightGlue are strong local feature / matching systems, but the page should not
  imply each was designed primarily for large scale changes without citations.

- **`:201-203` — D455 / 87° HFOV threshold claim is unsupported.** The statement
  "vanilla 3DGS works well around D455 FoV, self-calibrating becomes valuable
  above 120°" is a practical heuristic, not supported by the cited
  Self-Calibrating GS paper. Label as heuristic or remove the numeric threshold.

- **`:205-207` — "Mip-Splatting is almost every later 3DGS-SR baseline" is too
  broad.** SplatSuRe and SuperGS include Mip-Splatting as a baseline, but "almost
  all" should be softened or backed by a systematic survey. Also, SplatSuRe
  explicitly notes Mip-Splatting can blur when trained on LR inputs, so "apply it
  first" should be framed as a baseline choice, not a safe default.

## Contradictions / Ambiguities

- **SRGS mechanism conflict:** target page says SRGS handles sub-pixel alignment
  implicitly through shared 3D coupling (`:95-96`), while Robust Input says
  "sub-pixel cross-view constraint." Current secondary discussion in SuperGS
  supports the Robust Input wording. Resolve by checking SRGS v1/v2 and using
  one phrasing across both pages.

- **TrackGS / No-Params table ambiguity:** target table says No-Params geometry
  integration is "photometric" (`:180`), but current TrackGS explicitly adds
  global feature-track constraints, 2D track loss, 3D track loss, monocular-depth
  initialization, and differentiable intrinsics. The row should not reduce it to
  photometric-only optimization.

- **Comparison table column "Geometry 통합" is overloaded.** It mixes actual
  geometry priors, screen-space sampling metrics, photometric losses, and
  external SfM dependence. Rename the column to "Geometry / sampling signal" or
  split it into two columns.

- **SR vs anti-aliasing symmetry is useful but incomplete.** Mip-Splatting
  anti-aliasing and 3DGS SR both deal with sampling rate, but they solve
  different failure modes: anti-aliasing limits excessive high-frequency content,
  while SR injects missing high-frequency supervision. Avoid implying one method
  solves both directions equally.

## Citation Quality

**Strong:**
- Mip-Splatting has arXiv + CVF CVPR 2024.
- Self-Calibrating GS has arXiv + CVF ICCV 2025.
- SplatSuRe has arXiv + project page + CVPR 2026 metadata.
- SRSplat has AAAI proceedings + DOI + arXiv.
- 3DGS concept page cites the original Kerbl et al. TOG / arXiv source.

**Weak / needs improvement:**
- Many technical bullets rely on a trailing Sources section rather than inline
  citations. For this page, inline citations are important because the methods
  are easy to confuse.
- SRGS and SuperGS arXiv pages have changed over time. Cite version-specific
  arXiv links (`v1`, `v2`, `v3`) when describing a version-specific method.
- SSRN / ResearchGate should not be primary citations when a journal version
  exists.
- MDPI underwater preprocessing citation has wrong year and incomplete title.
- No local source mirrors or paper notes exist, so future readers must rely on
  live external URLs.

## Duplicate / Overlapping Concepts

- **Robust Input B.3 vs this page Section 2:** both summarize SRGS, SuperGS, and
  SplatSuRe. Keep the Robust Input page as a short taxonomy and make this page
  the authoritative deep page for resolution / intrinsics / SR.
- **GaussianSR disambiguation already exists in Robust Input but is absent here.**
  This page does not discuss GaussianSR-2D vs GaussianSR-3D, which is fine, but
  if it later adds GaussianSR, reuse the 2D/3D naming convention from Robust
  Input.
- **SfM preprocessing overlaps with SLAM / Robust Input.** Keep SR->SfM here only
  insofar as it affects resolution and intrinsics. General SLAM robustness should
  stay in `Gaussian-Splatting-Robust-Input.md` or `SLAM.md`.
- **SplatSuRe appears twice in the target page** (intrinsics implicit integration
  and SR method). That is acceptable, but add a short "same method, two lenses"
  note to avoid the reader seeing it as two separate concepts.

## Structural Issues

- Front matter status remains `draft`, which is appropriate until fixes are
  applied.
- Unresolved local wikilinks in the target page: `[[Bundle Adjustment]]`,
  `[[NetVLAD]]`. Other target-page wikilinks resolve to existing local pages.
- The page is a good synthesis but has no "author synthesis" markers. Add labels
  for sections that are not direct source claims, especially Section 0, the
  comparison table, and Key Insights.
- The Sources list is broad but not version-aware. Add arXiv version links where
  titles/mechanisms have drifted.

## Recommended Fixes

1. Update stale citations: TrackGS (`2502.19800`, AAAI 2026), SuperGS current
   title/mechanism, SRSplat AAAI-26, Zhang JACIII DOI, MDPI Electronics 2026.
2. Resolve the SRGS sub-pixel contradiction between this page and Robust Input.
3. Add "Claude synthesis" labels to Section 0, Comparison Table, and Key
   Insights.
4. Soften D455 / 120° FoV, "almost all baselines," "cannot be separated," and
   "direct SR->SfM only one paper" claims.
5. Replace weak secondary citations with primary source links and add inline
   citations near method-specific bullets.
6. Rename or split the comparison table's "Geometry 통합" column.
7. Create stubs or remove wikilinks for `[[Bundle Adjustment]]` and `[[NetVLAD]]`.

## Sources Cross-Checked

- [3D Gaussian Splatting for Real-Time Radiance Field Rendering](https://arxiv.org/abs/2308.04079)
- [Mip-Splatting arXiv 2311.16493](https://arxiv.org/abs/2311.16493) and
  [CVPR 2024 CVF page](https://openaccess.thecvf.com/content/CVPR2024/html/Yu_Mip-Splatting_Alias-free_3D_Gaussian_Splatting_CVPR_2024_paper.html)
- [Self-Calibrating Gaussian Splatting arXiv 2502.09563](https://arxiv.org/abs/2502.09563) and
  [ICCV 2025 CVF page](https://openaccess.thecvf.com/content/ICCV2025/html/Deng_Self-Calibrating_Gaussian_Splatting_for_Large_Field-of-View_Reconstruction_ICCV_2025_paper.html)
- [TrackGS / arXiv 2502.19800](https://arxiv.org/abs/2502.19800)
- [SRGS arXiv 2404.10318](https://arxiv.org/abs/2404.10318)
- [SplatSuRe arXiv 2512.02172](https://arxiv.org/abs/2512.02172) and
  [project page](https://splatsure.github.io/)
- [SuperGS arXiv 2410.02571](https://arxiv.org/abs/2410.02571)
- [SRSplat AAAI proceedings](https://ojs.aaai.org/index.php/AAAI/article/view/42499) and
  [arXiv 2511.12040](https://arxiv.org/abs/2511.12040)
- [G3Splat arXiv 2512.17547](https://arxiv.org/abs/2512.17547)
- [Zhang, Nobuhara, Haris JACIII 2024](https://www.fujipress.jp/jaciii/jc/jacii002800061284/)
- [Zhang, Nobuhara, Haris SSRN preprint](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4429469)
- [MSM: scaling-based feature matching](https://www.tandfonline.com/doi/full/10.1080/17538947.2025.2543562)
- [Task-aware underwater preprocessing, MDPI Electronics 2026](https://www.mdpi.com/2079-9292/15/9/1923)
