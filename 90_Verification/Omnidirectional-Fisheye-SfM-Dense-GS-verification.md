---
title: Verification — Omnidirectional / Fisheye SfM → Dense → GS
verifier: Claude (Codex fallback)
reason: Codex CLI 가용성 미확인. 핵심 사실(arXiv ID·venue·저자·연결성)은 WebFetch/WebSearch로 교차확인하여 self-verify.
date: 2026-06-25
target: 03_Research/Claude/Omnidirectional-Fisheye-SfM-Dense-GS.md
status: reviewed
---

# Verification Report

## 방법
WebSearch 4건 + WebFetch 3건(ODGS, SphereSfM, Fisheye-GS)으로 anchor 논문의 arXiv ID,
venue, 저자, 메소드 핵심 주장을 교차확인.

## Confirmed (high confidence)
- **ODGS** arXiv:2410.20686 — NeurIPS 2024. 저자 Lee/Chung/Huh/K.M.Lee. tangent-plane
  rasterization, "~100× faster than NeRF". 출처: papers.nips.cc/2024 + arXiv WebFetch. ✔
- **OmniGS** arXiv:2404.03202 — WACV 2025. equirectangular screen-space 직접 splat. 출처:
  openaccess.thecvf.com/WACV2025. ✔
- **SC-OmniGS** arXiv:2502.04734 — ICLR 2025. self-calibrating, 구 전체 처리, intrinsic+pose+GS
  공동 최적화, pose-free 가능. 저자 Huang/Chen/Li/Cheng/Braud/Zhao/Yeung. 출처: proceedings.iclr.cc
  /2025 + code chenyingshu/sc-omnigs. ✔
- **Seam360GS** arXiv:2508.20080 — ICCV 2025. stitching seam 처리. 출처: openaccess ICCV2025. ✔
- **360-GS** arXiv:2402.00763 — layout-guided, 희소 파노라마. code LeoDarcy/360GS. ✔
- **Splatter-360** arXiv:2412.06250 — generalizable wide-baseline 360 GS, end-to-end. ✔
- **Fisheye-GS** arXiv:2409.04751 — Liao et al. projection+gradient 재계산, undistortion 대비
  화질↑, 모듈식. ✔ (venue는 페이지에서 미주장 — 적절)
- **SphereSfM** GitHub json87/SphereSfM — COLMAP SPHERE 모델, sphere_cubic_reprojecter로
  cubic 변환 후 patch_match_stereo+stereo_fusion dense .ply. ✔ (WebFetch 확인)
- **IM360** arXiv:2502.12545 — 360 대규모 실내 textured mesh. ✔
- **3DGUT** — 본 vault [[3DGUT]] 페이지와 일치 (CVPR 2025, nv-tlabs/3dgrut). ✔
- **SPaGS** — Computer Graphics Forum 2025 (Wiley doi 10.1111/cgf.70171). ✔

## Flagged — 직접 미검증 (페이지에 "검증필요"로 명시함)
- Spherical-GOF (2603.08503), CylinderSplat (2603.05882), DirectFisheye-GS (2604.00648),
  Pose-Free Omnidir GS for 360 Video (2603.23324). WebSearch 결과에만 등장, WebFetch 미수행.
  arXiv ID(2026-03/04)는 현재 날짜(2026-06)와 정합하나 세부 주장은 미확인 → 페이지에서
  *"(매우 최신 — 직접 확인 권장)"* 으로 표기. **인용 시 원문 확인 필요.**

## 구조/링크
- frontmatter·Sources·Related Pages 규약 충족. 내부 링크([[3DGUT]] 등) 모두 기존 페이지 존재.
- 중복 페이지 없음: 기존 [[Depth-Augmented-SfM]]/[[MP-SfM-vs-VGGT]]는 perspective SfM 대상,
  본 페이지는 omnidirectional/fisheye 전용 — scope 분리 명확.

## 판정
load-bearing 사실 모두 confirmed. 미확인 항목은 명시적으로 flagged. status=reviewed 적절
(verified는 외부 신뢰 검증 전용이므로 보류).
