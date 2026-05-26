# Log

Append-only chronological record of wiki operations.

## Entry Format

```text
## [YYYY-MM-DD] type | title

- Action:
- Sources:
- Pages changed:
- Verification:
- Notes:
```

---

## [2026-05-26] update | Point-Augmentation §1.2 비교표 추가

- Action: `Gaussian-Splatting-Point-Augmentation.md` §1.2 (Monocular depth 기반
  augmentation) 에 "SfM + deep depth init 패턴 시나리오별 선택" 비교표 추가.
  4단계 공통 골격 (SfM → deep depth → alignment → back-project) 명시.
  표 컬럼: 시나리오 / 첫 시도 / Alignment 단위 / 모델 / 정제 전략. MS-GS,
  2D-SuGaR, Sparse2DGS, LM-Gaussian, InstantSplat/Dust-GS, DN-Splatter 행 포함.
  §0.5 counter-thesis와 cross-link. 추가로 §1.2 본문에 2D-SuGaR 항목을 신규
  진입시킴 (기존 MS-GS / Enhanced 3DGS 뒤).
- Sources: 기존 위키 paper note (MS-GS, 2D-SuGaR, Sparse2DGS, LM-Gaussian,
  Dust-GS, DN-Splatter, InstantSplat) 재인용.
- Pages changed:
  - updated: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
    (§1.2 비교표 추가 + 2D-SuGaR 진입)
- Notes: 사용자 질문 "wiki 내에서 SfM 후 deep depth로 point init 하는 기법
  검색" → "비교표 추가" 요청. 본 추가는 위키 내 정보를 신규 axis (시나리오별
  선택 기준) 로 재정리한 것이며 새 외부 source 없음.

---

## [2026-05-26] concept | Gaussian Splatting Rasterizers (vanilla vs gsplat)

- Action: 새 concept 페이지 `02_Concepts/Gaussian Splatting Rasterizers.md` 작성.
  CUDA rasterizer 구현체 비교: Inria `diff-gaussian-rasterization` (vanilla,
  SIGGRAPH 2023, non-commercial) vs Nerfstudio `gsplat` (BSD-3, JMLR 2025
  arXiv:2409.06765). 8개 섹션: 기본 정보, 수학 동등성, 성능 (gsplat 1.2~1.5×
  학습 가속), API/사용성, 호환성 함정 (vanilla baseline 재현 시 ±0.1 PSNR 차이
  가능), 선택 기준, 위키 trick 매핑 (gsplat의 `antialiased=True`/`absgrad=True`
  가 본 위키의 Mip-Splatting/AbsGS 항목을 옵션화한 부분), 기타 rasterizer
  (Brush, SuperSplat, gsplat.js, Taichi-GS 등).
- Sources: Kerbl et al. 2023 (arXiv:2308.04079), Ye et al. gsplat JMLR 2025
  (arXiv:2409.06765), 기존 위키 컨텍스트의 Mip-Splatting/AbsGS/2DGS 인용.
- Pages changed:
  - new: `02_Concepts/Gaussian Splatting Rasterizers.md` (status: draft)
  - updated: `INDEX.md` (Concepts 섹션)
  - updated: `02_Concepts/3D Gaussian Splatting.md` (Related Pages cross-link)
- Verification: 미수행. arXiv:2409.06765 (gsplat 논문) 의 venue (JMLR 2025) 와
  성능 수치 (1.2~1.5×) 는 메모리 기반 일반 경향, 정확한 벤치마크 수치는
  논문 직접 확인 필요. 라이선스 정보는 표준화된 사실.
- Notes: 사용자 질문 "glut [gsplat] 방식으로 렌더링 하는거랑 그냥 vanila 로
  렌더링 하는거랑 뭐가 달라" 에서 시작. 두 라이브러리가 같은 수학이지만
  라이선스/기능 옵션 차이가 큰 점이 산업/연구 선택에 직접 영향을 미치는
  durable 정보라 별도 entry 가치 있음. gsplat이 사실상 표준이 되어가고 있어
  trick 매핑 표가 추가 가치.

---

## [2026-05-26] update | 2D GS 페이지에 COLMAP/SfM 오해 항목 추가

- Action: `02_Concepts/2D Gaussian Splatting.md` "자주 생기는 오해" 섹션에 5번째
  항목 추가 — "2DGS는 COLMAP 안 돌려도 된다" 오해 명시 정정. 2DGS는 3DGS와
  동일 pipeline (multi-view → COLMAP pose + SfM sparse init → ADC) 을 그대로
  사용하며, "2D" 는 primitive 차원 변경 (3D ellipsoid → 2D disk) 일 뿐 pipeline
  변경이 아님을 강조. 2D-SuGaR 논문이 직접 "2DGS is dependent on SfM" 인용.
  SfM-free 트랙 (InstantSplat/MASt3R/MonoGS-SLAM) 은 primitive 차원과 직교임을
  추가.
- Sources: arXiv:2403.17888 (Huang 2DGS), arXiv:2605.00569 (2D-SuGaR 본문 인용).
- Pages changed:
  - updated: `02_Concepts/2D Gaussian Splatting.md` (오해 #5 추가)
- Notes: 사용자 질문 "2d gs 는 그럼 colmap 같은거 안돌리는거야?" 에서 시작.
  이름의 "2D" 가 입력 차원으로 오해되기 쉬워 disambiguation 페이지 본연 목적에
  부합하는 항목.

---

## [2026-05-26] concept | 2D Gaussian Splatting disambiguation 페이지

- Action: 새 concept 페이지 `02_Concepts/2D Gaussian Splatting.md` 작성.
  "2D Gaussian Splatting" 이라는 이름이 두 별개 트랙을 동시에 가리키는 혼동을
  해소하는 disambiguation 페이지: (1) **Surface-aligned 2DGS** (Huang et al.,
  SIGGRAPH 2024, arXiv:2403.17888) — 3D scene을 2D oriented disk로 재구성, 3DGS
  후속, [[2D-SuGaR]] base. (2) **Image-domain 2D Gaussian Splatting** —
  GaussianImage / GaussianSR-2D 등, 3D 무관 이미지 평면 splatting.
  Primitive 비교표 (scale 차원, rendering 방식 등), regularization (normal
  consistency, depth distortion), 변종 (2D-SuGaR, Sparse2DGS, GOF, PGSR,
  RaDe-GS, MILo), "Relaxed 3D" trick의 일반성, 자주 생기는 오해 4개,
  disambiguation 표기 권장 포함.
- Sources: arXiv:2403.17888 (Huang 2DGS), arXiv:2403.08551 (GaussianImage),
  arXiv:2407.18046 (GaussianSR-2D). 모두 기존 위키 컨텍스트에서 확인됨.
- Pages changed:
  - new: `02_Concepts/2D Gaussian Splatting.md` (status: draft)
  - updated: `INDEX.md` (Concepts 섹션)
  - updated: `02_Concepts/3D Gaussian Splatting.md` (Related Pages cross-link
    추가 — 2D GS disambiguation, Floater-Removal)
- Verification: 미수행 (status: draft). Track 1 (Huang 2DGS) 의 paper detail
  과 Track 2 (GaussianImage, GaussianSR-2D) 의 인용은 기존 paper note 와
  Robust-Input.md §B.3 에서 검증된 표기 재사용.
- Notes: 사용자 질문 "2d GS 는 일반적인 2d gaussian splatting 이랑 뭐가 달라"
  에서 시작. 위키 내에서 두 트랙이 같은 단어로 불리는 충돌이 [[Gaussian-Splatting-Robust-Input]]
  §B.3 (GaussianSR-2D vs -3D 분리) 와 [[2D-SuGaR]] 노트에서 이미 나타남 →
  단일 disambiguation 페이지로 정리.

---

## [2026-05-22] update | 2D-SuGaR paper note 심층 분석으로 확장

- Action: `2026_2D-SuGaR_...md` paper note를 PDF 전문 (4페이지 Eurographics 2026
  Short Paper) 재독 후 심층 분석으로 확장. 기존 4-section (원리/결과/한계) 위에
  추가: (a) Pipeline 다이어그램 텍스트, (b) Loss formula 모든 컴포넌트 명시,
  (c) Ablation Table 2/3 의 Δ 분해 — Normal Prior Loss (−0.035) 와 Mesh Refinement
  (−0.041) 가 단일 기여 1·2위, Depth Init은 DTU에서 −0.005로 거의 무의미,
  (d) "Relaxed 3D" surfel (s_z=10⁻³) 의 일반성 — Strict 2D refinement는 baseline
  보다 오히려 악화 (0.787 vs 0.759), (e) DBSCAN 가정 한계 (단일 connected component
  → multi-object/unbounded scene 불가), (f) concurrent MILo / RaDe-GS / GOF 비교,
  (g) 실용 도입 가이드 (mesh quality critical 한정, NVS만이면 RaDe-GS로 충분,
  normal prior loss만 부분 차용 가능).
- Sources: PDF arXiv:2605.00569v1 (1 May 2026).
- Pages changed:
  - updated: `01_Sources/Notes/2026_2D-SuGaR_...md` (대폭 확장, 한 줄 요약 + 원리
    + 결과 표 + 한계 (저자 명시 + 본 노트 비판) + 심층 분석 + 관련 연구 비교 +
    wiki 컨텍스트 + 실용 권장)
  - updated: `01_Sources/Notes/INDEX.md` (요약 한 줄에 심층 분석 포함 명시)
  - updated: `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` (§6에서
    `arXiv:2606.x` placeholder를 실제 `arXiv:2605.00569` + Eurographics 2026
    Short Paper venue + 정량 결과로 정정)
- Verification: PDF 1차 출처 직접 인용으로 cross-check 완료. arXiv 번호, venue,
  저자, 모든 정량 수치 (Chamfer, time, ablation Δ, hyperparam λ_c/λ_n/λ_d, γ/δ,
  k=4, P_90, s_z=10⁻³, 1000 px/image, 75K cap) PDF 본문과 일치.
- Notes: 사용자 요청 "2d-sugar 다운받고 자세히 분석". PDF는 이미 로컬에 있어
  download skip. 기존 note도 이미 정확했지만 심층 분석/비판/실용 가이드 layer가
  부족해 추가.

---

## [2026-05-22] update | Point Augmentation §0.5 counter-thesis

- Action: `Gaussian-Splatting-Point-Augmentation.md` 에 §0.5 "Counter-thesis: 점이
  너무 많으면 오히려 나쁠 수 있다" 보조 섹션 추가. §0이 "점 부족" 한계를 다루는데
  반대 방향 (점 과다로 인한 성능 저하/낭비) 도 동시 성립함을 명시적으로 기록.
  근거: arXiv:2603.20714 의 Finding #1/#2/#3/#5/#6 (laser scan dense init이
  on-trajectory에서 IDHFR/MCMC 성능 저하; sparse vs dense 이득 작음; MCMC는 init
  quality에 둔감 등). 부가 메커니즘 (노이즈 영구 정착, 계산 비용, densification
  진단 능력 잠식) 정리. 본 페이지 각 방법이 이 위험에 어떻게 대응하는지
  (EAP-GS 의 region selection, Dust-GS 의 dynamic depth mask 등) cross-reference.
  Floater-Removal 페이지와 연결.
- Sources: 2603.20714 (이미 위키 paper note 존재).
- Pages changed:
  - updated: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
    (§0.5 신규)
- Verification: 미수행. §0.5 내용은 기존 paper note (2603.20714) finding 의
  재인용 위주라 새 사실 주장은 적지만, 추후 verification 시 동일 finding 번호
  정확성 cross-check 필요.
- Notes: 사용자 질문 "gs 돌리기 전에 point 가 너무 많으면 오히려 안좋다는 얘기가
  있나?" 에서 시작. §0과의 균형을 위해 별도 sub-section으로 분리.

---

## [2026-05-22] research | Gaussian Splatting Floater Removal

- Action: 새 페이지 `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` 작성.
  3DGS에서 floater(허공에 떠있는 잘못된 가우시안)의 원인을 단계별로 분해하고
  (init / densification / loss / 표현 / post-hoc), 각 단계 개입 방법을 9개 카테고리로
  정리: vanilla 메커니즘 / densification 개선 (Pixel-GS, AbsGS, Mini-Splatting,
  Taming-3DGS, 3DGS-MCMC, Trim 3DGS) / depth-geometry prior (DNGaussian,
  Depth-Reg GS, DN-Splatter, FSGS) / visibility 일관성 / SDS-generative prior
  (SparseGS, DropGaussian) / surface-aligned 표현 (2DGS, GOF, SuGaR, PGSR) /
  robust + distractor (SpotLessSplats, Robust GS, Asymmetric Dual) / background
  modeling / post-hoc cleanup.
- Sources: 메모리 기반 정리. SparseGS는 기존 paper note 인용. arXiv ID와 venue는
  draft 상태이며 verification에서 cross-check 예정.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` (status: draft)
  - updated: `INDEX.md` (Research section에 신규 페이지 등록)
  - updated: `03_Research/Claude/Gaussian-Splatting-Robust-Input.md` (Related Wiki
    Pages에 cross-link 추가)
- Verification: 미수행. 페이지 헤더에 `status: draft`. 다음 세션에서 Codex 또는
  Claude self-verification 후 `reviewed`로 승급 예정. 1차 체크 대상은 다수 arXiv ID
  (AbsGS, Pixel-GS, 3DGS-MCMC 등 메모리 기반) 와 venue 표기.
- Notes: 사용자 요청 ("gs 에서 floater 들 제거하는 방법들" → 별도 페이지) 으로 시작.
  Robust-Input.md에 짧은 섹션이 아니라 독립 페이지로 분리한 이유는 (a) floater 문제가
  sparse-view / 저화질 / 일반 scene 모두에 걸쳐 있어 한 페이지에 묶기 어렵고,
  (b) 원인 단계별 분해 (init → densification → loss → 표현 → post-hoc) 가 별도
  taxonomy를 요구하기 때문.

---

## [2026-05-13] research | Gaussian Splatting Deblurring

- Action: Created initial research synthesis on 3DGS deblurring (motion + defocus blur).
  Web research via WebSearch/WebFetch (Gemini CLI unavailable). 6-category taxonomy:
  per-Gaussian MLP, physical trajectory + BA, thin-lens defocus, event/diffusion prior,
  dynamic, recent late-2025.
- Sources: 15+ papers cross-checked — Deblurring 3DGS (ECCV'24), BAD-Gaussians, DeblurGS,
  DOF-GS (CVPR'25), DiET-GS (CVPR'25), BARD-GS (CVPR'25), Deblur4DGS, GeMS, BSGS,
  GS-MSDR, Unified 3DGS, Light 'em Up, DTGS.
- Pages changed:
  - new: `02_Research/Claude/Gaussian-Splatting-Deblurring.md`
  - new: `90_Verification/Gaussian-Splatting-Deblurring-verification.md`
  - updated: `.scripts/ask-codex.sh` (added `--sandbox workspace-write`)
  - updated: `.claude/settings.local.json` (allow WebSearch / WebFetch)
- Verification: Codex (codex-cli 0.130.0, gpt-5.5) — flagged overstated "first/real-time"
  claims, weak citations (Deblur-GS, DiET-GS, DoF-Gaussian), unresolved wikilinks.
  Fixes applied v2.
- Notes: Codex CLI upgraded from 0.118.0 → 0.130.0 mid-task to support gpt-5.5.

## [2026-05-14] research | Gaussian Splatting Robust Input

- Action: Created second research synthesis covering (A) moderate-FoV / RealSense-class
  robot trajectory scenarios and (B) low-quality input (low-light/RAW/HDR, noise,
  super-resolution, distractor). Excludes blur (handled separately).
- Sources: ~30 papers — MonoGS, SplaTAM, GS-ICP, Photo-SLAM, RTG-SLAM, Splat-SLAM,
  CaRtGS, MGSO, LEGS, RT-GuIDE, FSGS, Depth-Regularized GS, InstantSplat, SPC-GS,
  LM-Gaussian, DN-Splatter, ProSplat, Splat-Nav, LE3D (NeurIPS'24), HDRSplat (BMVC'24),
  GaussHDR, LL-Gaussian (ACM MM'25), Robust GS, SpotLessSplats, DenoiseSplat, DualSplat,
  SRGS, SuperGS, GaussianSR-2D (AAAI'25), GaussianSR-3D, SplatSuRe.
- Pages changed:
  - new: `02_Research/Claude/Gaussian-Splatting-Robust-Input.md`
  - new: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md`
- Verification: **Claude self-verification (Codex fallback)** — Codex hit usage limit
  mid-task. Fallback policy added to `CLAUDE.md` (System Roles > Codex; Verification
  Rules > Fallback). Self-verification cross-checked arXiv IDs / venues / authors via
  WebSearch. Fixes applied v2 (venues, author names, baseline vs FoV correction,
  GaussianSR-2D/3D disambiguation, Pennybot questions split).

## [2026-05-14] policy | Codex fallback to Claude self-verify

- Action: Added explicit fallback policy so missing/limited Codex never causes silent
  skipping of verification. Claude runs the same checklist and writes to the same
  `90_Verification/` path with `verifier: Claude (Codex fallback)`.
- Pages changed:
  - updated: `CLAUDE.md` (System Roles > Codex, Verification Rules > Fallback)
  - new: `~/.claude/projects/.../memory/feedback_codex_fallback.md` + `MEMORY.md`
- Notes: Status of self-verified pages is `reviewed`, not `verified` (verified reserved
  for actual Codex / trusted external verification).

## [2026-05-14] stubs | Concepts and Project stubs

- Action: Created stub pages for high-traffic wikilinks referenced from the two
  research syntheses.
- Pages changed:
  - new: `02_Concepts/3D Gaussian Splatting.md`
  - new: `02_Concepts/SLAM.md`
  - new: `04_Projects/Pennybot/bear_vslam.md`
  - updated: `INDEX.md` (added Concepts / Research / Projects / Verification sections
    + Known Inconsistencies note)
- Notes: `02_Concepts/` and `04_Projects/` follow current CLAUDE.md structure.
  Existing `02_Research/` and `10_Wiki/` are leftover from older structure; needs
  reconciliation (see INDEX.md > Known Inconsistencies).

## [2026-05-18] research | MP-SfM vs VGGT direct comparison

- Action: Focused 2-method comparison page contrasting paradigm
  (incremental BA + mono prior vs end-to-end feed-forward transformer),
  outputs, quantitative results where direct overlap exists (Re10K,
  ETH3D), scaling/runtime, training cost, 3DGS downstream integration,
  and per-scenario recommendations.
- Pages changed:
  - new: `03_Research/Claude/MP-SfM-vs-VGGT.md`
  - new: `90_Verification/MP-SfM-vs-VGGT-verification.md`
  - updated: `INDEX.md`
- Verification: Codex (gpt-5.5) caught and fixed:
  - MP-SfM ETH3D SP+LG row: 23.5/55.9/71.8 → 27.3/55.9/71.8 (Table value)
  - DTU vs ETH3D metric mix-up: MASt3R 0.826 was ETH3D not DTU
  - VGGT intrinsics: predicts FoV with centered principal point (not
    free focal/principal)
  - MP-SfM output nuance: poses + sparse 3D; refined depth maps are
    internal to BA, not exposed as VGGT-style init
  - Runtime numbers now have hardware/protocol qualifiers
  - Scenario table explicitly framed as decision heuristic (no
    head-to-head benchmark exists)

## [2026-05-18] research | Mesh + NVS joint improvement — dense init & MP-SfM scenarios

- Question: pointcloud를 dense하게 만들면 GS+mesh 둘 다 좋아지나? MP-SfM 후
  augment 시나리오 분석.
- Key findings:
  - arXiv:2603.20714 — naive dense init은 NVS에서 underutilized.
  - Sparse2DGS (Wu CVPR'25) — MVS dense init이 DTU mesh CD를 2DGS 2.81 → 1.13
    으로 2.5× 개선 (mesh에서는 dense+clean이 명확히 효과).
  - Mesh+NVS 둘 다 원하면 mesh-aware GS variant (DN-Splatter, 2DGS, SuGaR,
    2D-SuGaR, Sparse2DGS) 필수.
- 권장 시나리오 (Claude 합성, untested hypothesis):
  - A: MP-SfM → MS-GS식 mono-depth augment → DN-Splatter
  - B: MP-SfM → MVS dense → Sparse2DGS (mesh 극대화)
  - C: MP-SfM → DUSt3R/VGGT → 2DGS / 2D-SuGaR (속도)
  - D: MP-SfM → EAP-GS selective → DN-Splatter (메모리 절약)
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Mesh-NVS-Dense-Init.md`
  - new: `90_Verification/Gaussian-Splatting-Mesh-NVS-Dense-Init-verification.md`
  - new: 2 paper notes (Sparse2DGS Wu CVPR'25, 2D-SuGaR preprint)
  - new: 2 PDFs in 01_Sources/PDFs/ (gitignored)
  - updated: INDEX.md, log.md
- Verification: Codex (gpt-5.5) caught (a) DN-Splatter metric mix-up:
  Chamfer-L1 was actually 0.0216, 0.0194 is Completion (corrected);
  (b) Sparse2DGS project link was wrong (gsisaoki page is a different ICIP'25
  paper, not Wu's CVPR'25); fixed with Wu github + CVF link. Scenario
  hypotheses now explicitly labelled untested.

## [2026-05-18] tooling | arXiv manifest cache for fetch-pdfs.py

- Action: Added `.arxiv-manifest.json` cache in `01_Sources/PDFs/` mapping
  arXiv id → filename. On subsequent runs the script honors the cache so
  arXiv API rate-limiting no longer recreates placeholder filenames for
  already-resolved papers.
- Pages changed:
  - updated: `.scripts/fetch-pdfs.py` (manifest load/save + cache hit path)
  - new: `01_Sources/PDFs/.arxiv-manifest.json` (53 entries, backfilled
    from existing annotations + manually renamed PDFs)
  - re-annotated all 7 research docs with stable PDF + 요약 links

## [2026-05-18] research | MP-SfM + 3DGS vs alternative pipelines

- Action: New research synthesis comparing MP-SfM (CVPR'25) + 3DGS to
  alternative pipelines — VGGT/VGGT-X, MASt3R-SfM, GLOMAP, InstantSplat,
  PF3plat (ICML'25), MV-DUSt3R+, Splatt3R, MVSplat, EDGS,
  DN-Splatter/MS-GS/LM-Gaussian. Decision matrix per scenario.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-vs-MP-SfM-Pipelines.md`
  - new: `90_Verification/Gaussian-Splatting-vs-MP-SfM-Pipelines-verification.md`
  - new: 4 paper notes in `01_Sources/Notes/` for MP-SfM, VGGT, PF3plat,
    and the DUSt3R/MASt3R/VGGT evaluation paper
  - new: 4 PDFs in `01_Sources/PDFs/` (gitignored)
  - updated: `INDEX.md`, both `01_Sources/{PDFs,Notes}/INDEX.md`
- Verification: Codex (gpt-5.5). Flagged: typo "raphael", InstantSplat is
  now MASt3R-based not DUSt3R, "no GS mention" wording, MP-SfM-vs-VGGT
  ranking claims overreach without head-to-head, "MP-SfM 진정한 약점"
  over-attributes downstream 3DGS densification weakness to MP-SfM. Fixes
  applied v2 with synthesis labels.

## [2026-05-18] tooling | Add 요약 (note) links to research-doc PDF section

- Action: Extended `.scripts/fetch-pdfs.py` `annotate_doc` to also link to
  the matching paper note in `01_Sources/Notes/<same-stem>.md` when it
  exists. Each entry in the `## Local PDFs` section now ends with
  `· [요약](note-path)` if a note exists.
- Re-annotated all 6 research docs.
- Pages changed:
  - updated: `.scripts/fetch-pdfs.py`
  - updated: all `03_Research/Claude/Gaussian-Splatting-*.md` (Local PDFs
    section re-generated with 요약 links)

## [2026-05-18] notes | Per-paper key-point notes for 52 PDFs

- Action: Created one paper-note per local PDF in `01_Sources/Notes/`,
  focused on **원리 (principle) + 결과 (results)**. Dispatched 4 parallel
  Agents to read PDFs and write notes.
- Pages changed:
  - new: 52 files in `01_Sources/Notes/<stem>.md` (one per PDF in
    `01_Sources/PDFs/`)
  - new: `01_Sources/Notes/INDEX.md` (auto-generated, year-grouped, with
    한 줄 요약 per entry)
  - updated: `INDEX.md` (vault root) — added "Paper Notes" section
- Notes:
  - Each note has frontmatter (`type: paper-note`, pdf path, arXiv id,
    venue, year, tags) + `한 줄 요약` + `원리 (Principle)` + `결과 (Results)`
    + `한계 / Notes`.
  - 6 duplicate `arXivNNNNNNNNN.pdf` files were removed before
    summarization (placeholders from earlier API rate-limit fallback).
  - Quantitative numbers are cited verbatim from each paper's tables /
    text. Where a number was not explicitly stated, notes write
    "논문 명시 X".
  - Survey papers (3DGS in Robotics, Collaborative SLAM) summarize the
    taxonomy rather than method.

## [2026-05-18] tooling | Local PDF mirror via official open-access sources

- Action: Added `.scripts/fetch-pdfs.py` (+ thin `.sh` wrapper) to download
  PDFs cited in each research doc from official open-access sources only —
  arXiv, CVF Open Access. (MDPI / AAAI parsers can be extended later.)
  Filenames follow `YYYY_<sanitized title>.pdf`. Auto-generates
  `01_Sources/PDFs/INDEX.md` and appends a `## Local PDFs` section to the
  research doc with relative links.
- Pages changed:
  - new: `.scripts/fetch-pdfs.py`, `.scripts/fetch-pdfs.sh`
  - new: `.scripts/rename-arxiv-placeholders.py` (one-off helper)
  - new: `.gitignore` (excludes `01_Sources/PDFs/*.pdf`; INDEX kept)
  - new: `01_Sources/PDFs/INDEX.md` (auto-generated)
  - updated: each of the 5 research docs gets a `## Local PDFs` footer
- Notes:
  - Sci-Hub was explicitly NOT used. All ~58 PDFs come from arXiv pdf
    endpoints and CVF Open Access — papers behind hard paywalls (e.g.
    IEEE Xplore 10907594, Wiley CAVW) are left for manual addition and
    logged in `01_Sources/PDFs/_unavailable.md`.
  - PDFs themselves are gitignored — re-fetchable from official sources via
    the script.
  - arXiv API rate-limited some titles to placeholder names on first pass;
    placeholders were renamed via `.scripts/rename-arxiv-placeholders.py`
    (and a few manually).

## [2026-05-18] research | 3DGS Point / Point-Cloud Augmentation

- Action: Research synthesis answering "are there cases where points are
  augmented when applying 3DGS?". Reorganized into four primary categories
  after Codex verification: (1) initialization augmentation (SfM-track,
  monocular-depth, simple geometric), (2) feed-forward Gaussian-center
  prediction (MVS, DUSt3R, VGGT), (3) training-time densification control,
  (4) densification replacement via dense init.
- Sources: ~20 papers — EAP-GS (CVPR'25), Initialize-to-Generalize, Point
  Cloud Densification for 3DGS, Dense 3DGS Init (Eurographics), MS-GS,
  Enhanced 3DGS (MDPI), LE3D, Deblurring 3DGS, MVSplat (ECCV'24 Oral),
  InstantSplat, Dust-GS, Splatt3R, MV-DUSt3R+, AnySplat (SIGGRAPH Asia'25),
  Taming 3DGS, GradiSeg (LA-KNN source), EDGS (CVPR'26), "Role and
  Relationship" (arXiv:2603.20714), OracleGS, SparseGS, LM-Gaussian, Gaussian
  Splatting as Data Generator.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
  - new: `90_Verification/Gaussian-Splatting-Point-Augmentation-verification.md`
  - updated: `INDEX.md`
- Verification: **Codex (gpt-5.5)** caught major errors in v1: EAP-GS was
  incorrectly attributed to ZoeDepth+attention (actually DetectorFreeSfM +
  density-aware DBSCAN region selection); Dust-GS "Gaussian Process prior"
  was wrong expansion (correct: Gradient Profile Prior); AnySplat is
  VGGT-based not DUSt3R lineage; taxonomy mixed init augmentation with
  feed-forward NVS methods. Fixes applied v2 with restructured 7-section
  taxonomy.

## [2026-05-14] research | 3DGS Resolution / Intrinsics / SR / SfM

- Action: New research synthesis answering three follow-up questions on the SR
  section of `Gaussian-Splatting-Robust-Input.md`: (1) intrinsic-aware SR/3DGS,
  (2) geometry-aware SR, (3) does SR improve SfM?
- Sources: Mip-Splatting (CVPR'24), Self-Calibrating GS (ICCV'25), TrackGS
  (AAAI'26), SplatSuRe (CVPR'26), SRGS, SuperGS, SRSplat (AAAI'26), G3Splat,
  DN-Splatter, Zhang/Nobuhara/Haris (JACIII'24), Task-Aware Preprocessing
  (MDPI'26), MSM scaling-based matching, COLMAP / LightGlue / SuperPoint
  background.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Resolution-and-Intrinsics.md`
  - new: `90_Verification/Gaussian-Splatting-Resolution-and-Intrinsics-verification.md`
  - updated: `INDEX.md` (Research + Verification sections)
- Verification: **Codex (gpt-5.5)** — limit had reset. Flagged stale citations:
  arXiv 2502.19800 retitled to TrackGS (AAAI'26), SuperGS retitled, SRSplat is
  AAAI 2026 not 2025, Zhang et al. has a JACIII 2024 journal version, MDPI
  task-aware is 2026. Resolved cross-page SRGS sub-pixel contradiction with
  Robust-Input. Fixes applied v2.

## [2026-05-14] research | 3DGS SLAM Loop Closure

- Action: Research synthesis on how loop closing is handled in 3D Gaussian
  Splatting SLAM systems. 4-갈래 taxonomy: (1) submap + rigid PGO, (2) deformable
  global map, (3) anchor-frame per-Gaussian, (4) multi-agent / collaborative.
- Sources: ~12 papers — LoopSplat (3DV'25 Oral), Splat-SLAM (CVPRW'25), GLC-SLAM,
  Robust GS-SLAM by Loop Closure (2409.20111), GRAND-SLAM, MAC-Ego3D, MAGiC-SLAM,
  HAMMER, MAGS-SLAM, Collaborative SLAM Survey (2510.23988), MDPI Dynamic SLAM,
  IEEE 10907594.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-SLAM-Loop-Closure.md`
  - new: `90_Verification/Gaussian-Splatting-SLAM-Loop-Closure-verification.md`
  - updated: `INDEX.md` (Research + Verification sections)
- Verification: **Claude self-verification (Codex fallback)** — Codex still over
  limit. Cross-checked 9 arXiv IDs + venues (LoopSplat 3DV'25 Oral, Splat-SLAM
  CVPRW'25 VOCVALC, etc.) via WebSearch. Flagged MDPI 2026 Dynamic SLAM and
  IEEE 10907594 as UNVERIFIED; HAMMER cited via survey only. Fixes applied v2
  (overstatement softening, category 3 spectrum note, UNVERIFIED labels,
  GRAND-SLAM cross-listed in multi-agent section).

## [2026-05-14] cleanup | Remove company/product-specific scope from vault

- Action: User clarified that this wiki is general-knowledge only — Pennybot /
  bear_vslam / Bear Robotics-specific references were not requested and should
  not be in the vault. Removed all such content.
- Pages changed:
  - removed: `04_Projects/Pennybot/bear_vslam.md` and `04_Projects/Pennybot/` dir
  - updated: `02_Concepts/3D Gaussian Splatting.md` (dropped bear_vslam Related link)
  - updated: `02_Concepts/SLAM.md` (dropped bear_vslam Related link)
  - updated: `03_Research/Claude/Gaussian-Splatting-Robust-Input.md` (removed
    Pennybot-split note in Open Questions, removed bear_vslam from Related,
    added v3 verification note about scope cleanup)
  - updated: `INDEX.md` (Projects section → empty, with scope note)
- Notes: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md` was
  left untouched — its Codex-suggested "move to `04_Projects/Pennybot/`"
  recommendation is now obsolete but historically accurate at verification
  time. Memory updated with the general-knowledge-only preference.

## [2026-05-14] migration | Align disk with CLAUDE.md directory structure

- Action: Brought on-disk layout in line with CLAUDE.md (`02_Concepts/`,
  `03_Research/`, `04_Projects/`, `05_Meta/`). Resolves the "Known Inconsistencies"
  flagged in the prior stub entry.
- Pages changed:
  - moved: `02_Research/` → `03_Research/` (contains `Claude/` and `Gemini/` subdirs;
    files inside unchanged in content)
  - removed: empty `10_Wiki/{Concepts,Papers,People,Projects,Topics}/` and `10_Wiki/`
  - new: `05_Meta/` (placeholder, empty)
  - updated: `INDEX.md` (Research path → `03_Research/Claude/`, removed Known
    Inconsistencies, added Meta section)
  - updated: `.scripts/ask-gemini.sh` (output path `02_Research/` → `03_Research/`)
  - updated: `.claude/gemini-researcher.md` (write target updated; `10_Wiki/` mention
    replaced with current Claude-curated dirs)
  - updated: `90_Verification/Gaussian-Splatting-Deblurring-verification.md`
    (`target` / `Scope` paths)
  - updated: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md`
    (`target` / `Scope` paths)
- Notes: Historical log entries from 5/13 and earlier 5/14 still reference
  `02_Research/...` — those are accurate at the time of the action per
  CLAUDE.md "Never rewrite previous logs" rule; do not retroactively rewrite.
  Future references should use the new paths.
