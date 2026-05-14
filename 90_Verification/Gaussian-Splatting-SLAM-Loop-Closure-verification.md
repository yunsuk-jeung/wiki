---
title: Gaussian Splatting SLAM Loop Closure — Verification
type: verification
date: 2026-05-14
verifier: Claude (Codex fallback)
fallback_reason: Codex usage limit exceeded (reset 14:13 KST). Per CLAUDE.md "Verification Rules > Fallback", Claude ran the checklist directly.
target: 03_Research/Claude/Gaussian-Splatting-SLAM-Loop-Closure.md
---

# Gaussian Splatting SLAM Loop Closure — Verification

Date: 2026-05-14
Scope: `03_Research/Claude/Gaussian-Splatting-SLAM-Loop-Closure.md`
Verifier: Claude (Codex fallback — Codex hit usage limit)

## Verdict

Draft quality, usable as a curated synthesis. 4-갈래 taxonomy (rigid submap, deformable global, anchor-frame, multi-agent) is sound and supported by source material. Technical mechanism descriptions for LoopSplat / Splat-SLAM / GRAND-SLAM are accurate to abstracts and method sections (cross-checked via WebFetch). Some overstatements and unsupported "first"/"unique" claims need qualification.

## Verified-as-is

- **LoopSplat**: arXiv 2408.10154, **3DV 2025 Oral** ✓ (GitHub README explicit, OpenReview)
- LoopSplat NetVLAD + r > 0.2 geometric overlap + rigid PGO mechanism ✓ (matches arXiv HTML)
- **Splat-SLAM**: arXiv 2405.16544, **CVPRW 2025 VOCVALC** ✓ (CVF URL path confirms)
- Splat-SLAM DSPO + proxy depth + non-rigid Gaussian deformation along optical axis ✓
- **GLC-SLAM**: arXiv 2409.10982 ✓
- **Robust GS-SLAM (Leveraging Loop Closure)**: arXiv 2409.20111 ✓; anchor-frame
  timestamp-based grouping (novel / historical) confirmed
- **GRAND-SLAM**: arXiv 2506.18885 ✓; NetVLAD + dense RGB-D registration + point-to-plane
  ICP, GTSAM PGO, SH fixed during update — all confirmed via WebFetch
- **MAC-Ego3D**: arXiv 2412.09723 ✓; intra/inter-agent Gaussian consensus confirmed
- **MAGiC-SLAM**: arXiv 2411.16785 ✓; rigid merge + non-rigid refine confirmed via survey
- **Survey on Collaborative SLAM with 3DGS**: arXiv 2510.23988 ✓

## Overstated / Unsupported

- **`:181`** "Splat-SLAM이 거의 유일하게 RGB-only로 글로벌 일관성을 푸는 사례"
  → too strong. There are other RGB-only attempts (e.g. some 3DGS-SLAM mono variants
  add loop closure via external trackers). Reword to "Splat-SLAM은 RGB-only 3DGS-SLAM에
  글로벌 일관성을 통합한 대표 사례 중 하나" or qualify with "저자 시점 기준".

- **`:198`** MAC-Ego3D "첫 real-time full-cycle multi-agent dense GS-SLAM" — author claim
  per its abstract; mark as "(저자 주장)".

- **`:65`** LoopSplat **"가장 단순하고 실시간성 좋음"** for the rigid-only category —
  needs qualification: "rigid 변환은 PGO 자체보다 가우시안 업데이트가 빠르다는 의미이며,
  end-to-end 실시간성은 submap 크기·개수 의존."

- **Trade-offs Table (`:222-228`)** is Claude's synthesis combining qualitative
  features from individual papers. No paper directly produces this table. **Add a
  label** "Claude의 합성, 단일 출처가 아님."

- **`:118`** GLC-SLAM "LoopSplat 대비 효율성 강조" — GLC-SLAM abstract claims
  efficiency improvements over baselines, but direct head-to-head with LoopSplat in
  numbers isn't quoted in the page. Mark as "저자 주장 (직접 비교 표 미인용)".

## Contradictions / Ambiguities

- **Submap rigid-only vs Robust GS-SLAM**: Robust GS-SLAM is listed in category 3
  (anchor-frame, no submap) but uses rigid transformation per Gaussian — which is
  conceptually equivalent to "rigid-only per submap" with submap size = 1 anchor frame.
  The boundary between categories 1 and 3 is fuzzy. Consider adding a note in
  category 3 explaining the conceptual link.

- **`:64`** "LoopSplat은 rigid only — deformation/re-optimization 없음" is correct for
  PGO step itself, but LoopSplat does perform standard mapping/optimization within
  each submap. Make sure the reader doesn't read it as "no optimization anywhere."

## Citation Quality

**Strong**: arXiv IDs / venues for the central papers (LoopSplat, Splat-SLAM, GLC-SLAM,
Robust GS-SLAM, GRAND-SLAM, MAC-Ego3D, MAGiC-SLAM) all verified against their
respective pages.

**Weak / Missing**:
- **IEEE Xplore 10907594** ("Gaussian Splatting SLAM Based on Loop Closure Pose
  Optimization and Comprehensive Loss Function") — listed without confirming authors,
  venue, year. Mark as **UNVERIFIED** unless the user wants me to fetch it.
- **MDPI Sensors 2026 Dynamic SLAM** — direct fetch blocked (HTTP 403). Listed but
  abstract not confirmed. Mark as **UNVERIFIED**.
- **MAGS-SLAM (arXiv:2605.10760)** — 2026 preprint, very recent; not yet peer-reviewed.
- **HAMMER** — listed without arXiv ID or citation link. Add citation or remove.

## Duplicate / Overlapping Concepts

- Categories 1 and 3 overlap conceptually (both apply rigid transforms to gaussians;
  the difference is whether the unit is a submap or a per-Gaussian anchor frame).
  Page could note the spectrum explicitly: submap-rigid → anchor-rigid → deformable →
  joint re-opt.
- **GRAND-SLAM** is listed under category 1 (rigid submap) and also in the multi-agent
  table (correctly — it's both). Reader may miss this; consider a "see also" note.

## Structural Issues

- All `[[...]]` wikilinks unresolved except `[[SLAM]]`, `[[3D Gaussian Splatting]]`,
  `[[Gaussian-Splatting-Robust-Input]]` (those have stubs/pages). Suggested stubs
  to create next: `[[Pose Graph Optimization]]`, `[[Bundle Adjustment]]`, `[[NetVLAD]]`.
- Comparison Table and Trade-offs Table are good. Open Questions section is well-formed.
- Front-matter status is `draft` — should become `reviewed` after fixes applied.

## Recommended Fixes (priority order)

1. **Add "Claude 합성" label** to Trade-offs Table (line 222 region).
2. **Soften "first / unique / 유일하게" claims** — Splat-SLAM RGB-only uniqueness,
   MAC-Ego3D "첫" claim, LoopSplat "가장 단순".
3. **Mark IEEE 10907594 and MDPI Sensors 2026 as UNVERIFIED** until detail confirmed.
4. **Note the spectrum** between rigid-submap (cat 1), anchor-frame (cat 3), and
   deformable (cat 2) so readers don't see them as fully orthogonal.
5. **Add HAMMER citation** or drop the mention.
6. **GRAND-SLAM cross-listing** clarification (in both single-agent rigid + multi-agent
   sections).

## Status

Per CLAUDE.md Fallback rule, target page should move from `draft` → `reviewed` after
fixes are applied. `verified` reserved for actual Codex / external verification.

## Sources Cross-Checked

- [LoopSplat arXiv 2408.10154](https://arxiv.org/abs/2408.10154) ·
  [GitHub (3DV 2025 Oral confirmed)](https://github.com/GradientSpaces/LoopSplat) ·
  [OpenReview](https://openreview.net/forum?id=0CNSbBa85A)
- [Splat-SLAM arXiv 2405.16544](https://arxiv.org/abs/2405.16544) ·
  [CVPRW 2025 PDF](https://openaccess.thecvf.com/content/CVPR2025W/VOCVALC/papers/Sandstrom_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians_CVPRW_2025_paper.pdf)
- [GLC-SLAM arXiv 2409.10982](https://arxiv.org/html/2409.10982v1)
- [Robust GS-SLAM arXiv 2409.20111](https://arxiv.org/html/2409.20111)
- [GRAND-SLAM arXiv 2506.18885](https://arxiv.org/html/2506.18885v1)
- [MAC-Ego3D arXiv 2412.09723](https://arxiv.org/html/2412.09723v1)
- [MAGiC-SLAM arXiv 2411.16785](https://arxiv.org/html/2411.16785v1)
- [Collaborative SLAM Survey arXiv 2510.23988](https://arxiv.org/html/2510.23988v1)
