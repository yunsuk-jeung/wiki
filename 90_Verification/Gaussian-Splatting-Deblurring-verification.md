---
title: Gaussian Splatting Deblurring — Codex Verification
type: verification
date: 2026-05-13
verifier: Codex (gpt-5.5, codex-cli 0.130.0)
target: 03_Research/Claude/Gaussian-Splatting-Deblurring.md
---

# Gaussian Splatting Deblurring Verification

Date: 2026-05-13
Scope: `03_Research/Claude/Gaussian-Splatting-Deblurring.md`

## Verdict

Usable as a draft survey, but not ready as verified wiki content. The taxonomy is broadly sound, but several claims are overstated, comparison-table labels need qualification, and all local `[[...]]` wikilinks are unresolved.

## Main Issues

- `:55` — "first rasterization-based deblurring framework" is too broad. The cited paper supports "first real-time defocus deblurring framework for 3DGS," not all rasterization-based deblurring.
- `:56`, `:70`, `:147-151` — "real-time" should mean "real-time rendering claimed by authors." Do not imply real-time training or optimization.
- `:70` — BAD-Gaussians being faster and more accurate than NeRF deblur methods needs metric citation or "reported by authors."
- `:119` — BARD-GS "first attempt" is unsupported by the checked CVF abstract. Use "explicitly decomposes camera and object motion blur."
- `:157` — "all methods" use a forward blur model is overgeneralized. Event/diffusion/restoration methods add auxiliary priors.
- `:170-171` — IMU as a 2025 trend is not supported by listed sources.
- `:128-134` — "latest/recent 2025 late" is time-sensitive and incomplete as of 2026-05-13.

## Contradictions And Ambiguities

- The table marks methods "Real-Time = yes," but `:181` asks about trajectory optimization cost. Clarify rendering vs training/optimization.
- Deblurring 3DGS is listed as motion+defocus and as a unified model, but its strongest claim is MLP/covariance blur approximation, especially defocus.
- Deblur4DGS is 4D/video; general "sharp 3DGS" language should say 3DGS/4DGS where dynamic methods are included.

## Citation Quality

**Strong**: arXiv/CVF/ScienceDirect/MDPI/CAI sources verify most paper identities and high-level method claims.

**Weak**:
- Deblur-GS should cite ACM DOI `10.1145/3651301`, project page, DBLP, or official code instead of only Semantic Scholar.
- DiET-GS should cite arXiv/CVF directly, not Hugging Face as primary.
- DoF-Gaussian should use arXiv abs and CVF, not only a versioned PDF.
- Technical bullets need inline citations to exact papers/sections.
- No local source/PDF mirrors or linked local paper pages exist.

## Duplicate Or Overlapping Concepts

- BAD-Gaussians, DeblurGS, Deblur-GS, and the Canadian CAI low-pass paper overlap as exposure-time camera trajectory/joint-optimization methods.
- DOF-GS, DoF-Gaussian, and DTGS overlap as defocus/DoF methods.
- DeblurGS and Deblur-GS are separate papers with confusing names; always include authors/venue/year.
- Define "real-time rendering" once instead of repeating it as an unqualified property.

## Recommended Fixes

1. Qualify "first," "state-of-the-art," "high robustness," "more accurate," and "real-time" claims.
2. Replace weak secondary citations with primary sources.
3. Split rendering speed from optimization/training cost.
4. Resolve or remove all unresolved local wikilinks.
5. Add a coverage note saying the page is curated, not exhaustive.

## Unresolved Wikilinks

모든 `[[...]]` 링크가 매칭되는 로컬 페이지 없음 (vault는 비어있음):
`[[3D Gaussian Splatting]]`, `[[BAD-Gaussians]]`, `[[BARD-GS]]`, `[[Bundle Adjustment]]`,
`[[DOF-GS]]`, `[[Deblur4DGS]]`, `[[DeblurGS]]`, `[[Deblurring 3D Gaussian Splatting]]`,
`[[Depth of Field]]`, `[[DiET-GS]]`, `[[Diffusion Priors for 3D]]`, `[[DoF-Gaussian]]`,
`[[Event Cameras]]`, `[[NeRF Deblurring]]`, `[[SLAM]]`, `[[Thin-Lens Model]]`

## Sources Checked

- [Deblurring 3DGS](https://arxiv.org/abs/2401.00834)
- [BAD-Gaussians](https://arxiv.org/abs/2403.11831)
- [DeblurGS](https://arxiv.org/abs/2404.11358)
- [DOF-GS](https://arxiv.org/abs/2405.17351)
- [BARD-GS](https://openaccess.thecvf.com/content/CVPR2025/html/Lu_BARD-GS_Blur-Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting_CVPR_2025_paper.html)
- [DiET-GS](https://arxiv.org/abs/2503.24210)
- [Deblur4DGS](https://arxiv.org/abs/2412.06424)
- [Unified 3DGS](https://www.sciencedirect.com/science/article/pii/S2468502X25000531)
- [GeMS](https://arxiv.org/abs/2508.14682)
- [BSGS](https://arxiv.org/abs/2510.12493)
- [GS-MSDR](https://www.mdpi.com/1424-8220/25/21/6598)
- [Canadian CAI 2025 low-pass paper](https://caiac.pubpub.org/pub/tfj326sk)
