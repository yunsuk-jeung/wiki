---
title: Gaussian Splatting Robust Input — Verification
type: verification
date: 2026-05-14
verifier: Claude (Codex fallback)
fallback_reason: Codex usage limit exceeded (reset 14:13 KST); per CLAUDE.md "Verification Rules > Fallback", Claude ran the checklist directly.
target: 03_Research/Claude/Gaussian-Splatting-Robust-Input.md
---

# Gaussian Splatting Robust Input — Verification

Date: 2026-05-14
Scope: `03_Research/Claude/Gaussian-Splatting-Robust-Input.md`
Verifier: Claude (Codex fallback — Codex hit usage limit)

## Verdict

Draft quality, useful as a curated map of the space. Taxonomy is sound and source coverage is broad. Several items need qualification (author claims vs. observed facts), and most local wikilinks are unresolved.

## Citation Corrections / Enrichments

### LE3D
- **Venue**: NeurIPS 2024 (accepted). Page currently lists only arXiv — add NeurIPS.
- Performance numbers I wrote: "99× faster than RawNeRF, ~1.5 GPU hour, real-time rendering."
  Verified phrasing from arXiv abstract: *"reduces training time to 1% and improves rendering speed by up to 4,000× for 2K resolution"* — the page's "99×" came from an earlier WebSearch summary and should be replaced with the abstract's "training time to 1%" framing.

### HDRSplat
- **Venue**: BMVC 2024 (confirmed). Already noted.
- **Authors**: Shreyas Singh, Aryan Garg, Kaushik Mitra (IIT Madras) — add to citation.
- **Project page**: https://aryan-garg.github.io/hdrsplat/ — add as link.

### LL-Gaussian
- **Venue**: ACM MM 2025 (DOI 10.1145/3746027.3755375). Page currently only links arXiv — add ACM MM.
- **Project page**: https://sunhao242.github.io/LL-Gaussian_web.github.io/

### DenoiseSplat / DualSplat / Light 'em Up
- arXiv IDs (2603.09291, 2604.21631, 2604.24053) are **2026-Q1/Q2 papers** per arXiv YYMM convention.
  These were found via WebSearch and titles match, but they are very recent — venue (if any) likely not yet listed. Mark these explicitly as "preprint" rather than implying a venue.

### Verified-as-is (no change)
- MonoGS (CVPR 2024 Highlight) ✓
- SplaTAM ✓ (project page)
- FSGS arXiv:2312.00451 ✓
- Depth-Regularized GS arXiv:2311.13398 ✓
- HDRSplat arXiv:2407.16503 ✓
- LE3D arXiv:2406.06216 ✓
- LL-Gaussian arXiv:2504.10331 ✓
- Robust Gaussian Splatting arXiv:2404.04211 ✓
- DN-Splatter WACV 2025 ✓ (CVF PDF link)
- LEGS arXiv:2409.18108 ✓

## Unsupported / Overstated Claims

- **"D455 시나리오 권장 스택" (Part A.5)** — this is *Claude's synthesis*, not from any single paper.
  Should be explicitly labelled as opinion/recommendation, not received wisdom.
  Suggested header note: *"본 절은 본 survey 저자(Claude)의 권장 조합이며 단일 출처의 결론이 아님."*
- **"LE3D의 99× 빠른 training"** — replace with the abstract's "training time to 1%" framing (see Citation Corrections).
- **"HDRSplat의 fastest method to date" / "RawNeRF 대비 ~30×"** — these are author-reported.
  Already qualified in body but add "(저자 주장)" pattern as in the Deblurring page.
- **"GS-ICP / Photo-SLAM이 monocular과 RGB-D 양쪽 가능"** — verified via earlier search but
  cite the survey or original paper, not just the comparison table.
- **"Survey가 RGB-D / RGB / Multi-sensor / Semantic 4갈래로 분류"** — verified against
  arXiv:2410.12262 fetch ✓. No issue.

## Contradictions / Ambiguities

- Part A.5 step 1 says "DROID-SLAM 또는 ORB-SLAM3 외부 트래커" — DROID-SLAM is suggested by
  LEGS, but ORB-SLAM3 is my own addition (no cited paper using it with 3DGS in this doc).
  Either cite an actual paper using ORB-SLAM3 + 3DGS or remove the suggestion.
- "D455의 active stereo depth는 indoor 6m 이내" — D455 spec sheet lists "approximate range 0.6m – 6m"
  for the RGB-D pipeline (Intel datasheet); this is reasonable but should cite the datasheet.
- The opening problem statement says "narrow FoV일수록 멀리 있는 객체의 depth가 stereo로 풀기 어렵다" —
  this is generally true for narrow baseline, but D455 has a moderately wide FoV (~87°);
  the relevant constraint is **baseline (95mm)** more than FoV. Reword to avoid implying
  FoV is the limit.

## Duplicate / Overlapping Concepts

- **MonoGS** and **Photo-SLAM** both listed as monocular options — distinguish more clearly:
  MonoGS = direct 3DGS-based tracking; Photo-SLAM = ORB-feature tracking + 3DGS mapping
  (two-stage).
- **GaussianSR (2D, AAAI 2025)** and **GaussianSR (3D, arXiv:2406.10111)** are two different
  papers with the same name — disambiguate explicitly: "GaussianSR-2D" vs "GaussianSR-3D" or
  cite full title every time.
- **DenoiseSplat** (feed-forward, noise) and **SpotLessSplats** (distractor removal) and
  **DualSplat** (transient objects) overlap as "robust to corrupted inputs" methods.
  Comparison table should disambiguate: noise-corrupted pixels vs transient objects in scene.

## Structural Issues

- Front-matter is fine. The "Real-time" 표기 규약 box is reused from the Deblurring page —
  good consistency.
- All `[[...]]` wikilinks unresolved (vault has no matching pages). Same situation as the
  Deblurring page. Consider creating stubs for the highest-traffic concepts:
  `[[3D Gaussian Splatting]]`, `[[SLAM]]`, `[[bear_vslam]]`, `[[RealSense]]`.
- Comparison Table at the bottom is helpful, but the column "백업 / 보강" mixes generic
  prior (depth) with specific methods — make explicit which row is "additional supervision"
  vs "alternative method."
- The Open Questions reference Pennybot — verify this is desired in a vault-level page or
  whether it should move to a project page under `04_Projects/`. Per CLAUDE.md's anti-bloat
  rules, Pennybot-specific speculation may belong in a separate `04_Projects/Pennybot/`
  page rather than a general survey.

## Citation Quality

**Strong**: arXiv/CVF/BMVC/NeurIPS/ACM links resolve and titles match. LEGS and
RT-GuIDE robot platform claims are sourced from the papers' own descriptions
(found in WebSearch summaries — full PDF verification would strengthen).

**Weak / Missing**:
- LE3D NeurIPS 2024 acceptance not cited.
- HDRSplat authors and project page not in citation.
- LL-Gaussian ACM MM venue not cited.
- D455 6m range claim has no datasheet link.
- "Photo-SLAM uses ORB features" — no inline citation.
- The 5-step "권장 스택" has no source attribution (it's synthesis — should say so).

## Recommended Fixes (priority order)

1. **Add venue corrections** for LE3D (NeurIPS 2024), HDRSplat (BMVC 2024 + authors + project),
   LL-Gaussian (ACM MM 2025).
2. **Label Part A.5 as Claude's synthesis** (not received wisdom).
3. **Disambiguate GaussianSR-2D vs GaussianSR-3D** in body and table.
4. **Reword "narrow FoV → far depth"** statement to refer to baseline, not FoV.
5. **Either cite ORB-SLAM3 + 3DGS or drop it** from the D455 stack.
6. **Mark 2603 / 2604 IDs as "preprint, not yet peer-reviewed"** to signal recency.
7. **Update LE3D "99×" → "training time to 1%"** to match abstract.
8. **Consider moving Pennybot Open Questions** to a future `04_Projects/Pennybot/` page.

## Status Update Recommendation

Per CLAUDE.md Fallback rule, this page's status should be set to **`reviewed`** (not
`verified`) once the above fixes are applied. `verified` is reserved for actual Codex /
external verification.

## Sources Cross-Checked (this verification)

- LE3D venue: NeurIPS 2024 — [GitHub Srameo/LE3D](https://github.com/Srameo/LE3D),
  [HF paper page](https://huggingface.co/papers/2406.06216)
- HDRSplat: [BMVC 2024 proceedings](https://bmvc2024.org/proceedings/22/),
  [Project](https://aryan-garg.github.io/hdrsplat/)
- LL-Gaussian: [ACM MM 2025 DOI](https://doi.org/10.1145/3746027.3755375)
- DenoiseSplat / DualSplat / Light 'em Up arXiv pages confirmed existence; venue TBD.
- Other arXiv IDs verified via direct arXiv URL responses.
