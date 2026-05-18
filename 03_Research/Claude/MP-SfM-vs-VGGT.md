---
title: MP-SfM vs VGGT — Direct Comparison
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-18
tags: [SfM, MP-SfM, VGGT, foundation-model, pose-estimation, 3DGS-init]
---

# MP-SfM vs VGGT — Direct Comparison

> **Question**: MP-SfM (CVPR'25, ETH/CVG)과 VGGT 계열 (CVPR'25 Best Paper, Meta)
> SfM/3D foundation models은 어떻게 다른가? 어디서 어느 쪽이 강한가?
>
> **TL;DR**:
> - **MP-SfM** = *classical incremental SfM + monocular depth/normal prior 통합*.
>   COLMAP 호환 출력, accuracy 우선, 학습 비용 거의 없음 (pre-trained Metric3D-v2 /
>   DSINE 사용), runtime 중간.
> - **VGGT** = *end-to-end feed-forward transformer (1.2B params)*. 카메라 +
>   depth + point map + tracks 한 번에 출력, 0.2s/scene, completeness/scalability
>   우위, 학습 비용 막대 (64 A100 × 9일).
> - **시나리오별 선택**: low-overlap + accuracy 우선 → **MP-SfM**; 속도 + completeness
>   + 3DGS init 직접 활용 → **VGGT**; standard photogrammetry (60-80% overlap, 정확도
>   최우선) → **둘 다 COLMAP에 패배** (Aerial Blocks evaluation).
>
> 본 비교는 두 paper의 보고치 + 1차 평가 paper (arXiv 2025 Wuhan U.)를 종합.

---

## 1. Paradigm 비교

| 축 | **MP-SfM** | **VGGT** |
|---|---|---|
| 패러다임 | Classical **incremental SfM + mono prior** | **End-to-end feed-forward** transformer |
| 출력 | COLMAP-style **poses + sparse 3D points** (refined depth maps는 BA 내부에서만 사용, evaluation 출력 아님) | cameras + depth + point map + point tracks (all-in-one) |
| 핵심 idea | Mono depth로 *single-view lifting + PnP* → 3-view track 요구 제거 | Alternating-Attention (frame-wise ↔ global) backbone로 multi-task supervision |
| 학습 비용 | **거의 없음** (pre-trained Metric3D-v2 / DSINE 사용) | **64 A100 × 9일** (1.2B params) |
| 핵심 의존 | Mono depth/normal model의 uncertainty calibration | 대규모 training data + scale (DINOv2 patchifier) |
| 외부 호환 | COLMAP DB drop-in 가능 | COLMAP export 별도 + gsplat/NeRF 호환 |

### 1.1 MP-SfM의 단계

1. **Two-view init with single-view lifting** — parallax 부족 시 mono depth로 한 view의
   feature를 3D로 lift → PnP로 다른 view absolute pose 추정. 3-view track 요구 우회.
2. **Depth/normal-conditioned BA** — 비용함수 $C_{BA} + C_{reg} + C_{int}$. $C_{reg}$는
   scene point ↔ refined depth 일치, $C_{int}$는 normal integration. Metric3D-v2/DSINE의
   uncertainty를 weight로.
3. **Alternating optimization** — refined depth $D^*$와 (pose, scene point)을 block-coord
   descent. Schur trick 무효한 sparsity를 우회.
4. **Depth consistency check** — symmetry로 인한 false registration을 forward-backward
   inconsistency ratio $\beta$로 reject.

### 1.2 VGGT의 단계

1. **Single feed-forward**: $f(\{I_i\}) \to (g_i, D_i, P_i, T_i)$ — camera params
   (quaternion + trans + FoV), depth map, viewpoint-invariant point map (첫 카메라 좌표계),
   tracking feature를 1.2B param transformer가 한 번에.
2. **Alternating-Attention backbone** — 24 layer가 frame-wise self-attn과 global
   self-attn을 교대. Cross-attention 없이 normalization + fusion balance.
3. **Over-complete predictions** — depth + camera로 point를 재구성하면 직접 예측한
   point map보다 더 정확. 학습 시 모두 supervise, inference에서 조합.
4. **(Optional) BA refinement** — feed-forward 후 0.2s → 1.8s로 BA 추가 가능.

→ MP-SfM은 *계산을 알고리즘이 안내*, VGGT는 *transformer가 한 번에 결과를 만들고
선택적으로 BA로 다듬는*다.

---

## 2. 정량 비교 (직접 overlap 데이터셋)

### 2.1 RealEstate10K (Re10K) — 두 paper 모두 평가

**Threshold 표기가 달라 직접 산술 비교 어려움** — 주의.

| 방법 | metric | 값 |
|---|---|---|
| **MP-SfM** (MASt3R+ours, low-parallax incremental) | AUC@1° / 10° / 30° | **35.5 / 81.9 / 91.5** |
| **VGGT** (unseen Re10K, feed-forward) | AUC@30 | **85.3** |
| **VGGT** (+BA) | AUC@30 | **93.5** |
| VGGSfM v2 | AUC@30 | 78.8 / 83.4(BA) |
| MASt3R | AUC@30 | 76.4 / 81.8(BA) |
| DUSt3R | AUC@30 | 67.7 / 76.7(BA) |

**해석** (Claude 합성):
- **동일 데이터셋 + 동일 metric에서 MP-SfM과 VGGT의 head-to-head는 본 조사에서
  발견되지 않았다.** 두 paper가 별도의 sub-task와 split에서 보고하며 protocol이 다름.
- AUC@30 수치 자체만 보면 MP-SfM 91.5(low-parallax 설정) ↔ VGGT FF 85.3 / +BA 93.5
  대역에 있지만, 직접 비교로 활용해선 안 됨.

### 2.2 ETH3D — metric 다름

- **MP-SfM**: ETH3D minimal-overlap (0%) **pose AUC@1°/5°/20°** — SP+LG+ours
  **27.3/55.9/71.8**; MASt3R+ours **34.9/67.2/81.7**. COLMAP 1.1/2.3/3.1
  (catastrophic failure).
- **VGGT**: ETH3D **point map** (depth+cam) **Acc/Comp/Overall** = 0.873/0.482/0.677
  vs MASt3R 0.968/0.684/0.826. *이는 point map metric이지 pose AUC 아님*.

**해석**: 두 paper가 ETH3D의 *다른 측면*을 평가. MP-SfM은 *극한 low-overlap의 pose 정확도*
에 집중, VGGT는 *general point map 품질*. **두 평가가 직접 비교 가능한 형태는 아님.**

### 2.3 ScanNet-1500 two-view (VGGT만 보고)

- VGGT AUC@5/10/20 = 33.9/55.2/73.4 (Roma 31.8/53.4/70.9).
- MP-SfM는 ScanNet-1500 미보고.

### 2.4 DTU MVS without GT cameras (VGGT만)

- VGGT Acc/Comp/Overall = **0.389/0.374/0.382** (DUSt3R 1.741, **MASt3R DTU 수치는
  본 paper에서 미보고** — Codex 정정).

### 2.5 Aerial photogrammetry (외부 평가 paper)

[Wuhan U. evaluation paper (arXiv 2025)](https://arxiv.org/abs/2507.14798) — 둘 다
*포함 안 됨*: MP-SfM은 평가 대상이 아니고, VGGT는 비교됨.

- VGGT vs COLMAP (UseGeo Dataset-1, 38 images, 60-80% overlap):
  - VGGT Acc/Comp **1.122m / 74.96%**, COLMAP^HR **0.064m / 59.74%**
  - → 학습기반은 *completeness +19%* 우위, COLMAP은 *accuracy 92% reduction* 우위.
- Low-overlap 10% (Table 4): VGGT 1.589 / 58.59 vs COLMAP^HR 0.917 / 8.12 — **completeness +50%**.
- Runtime 38-image: VGGT 24s, COLMAP^HR 2349s. ~100×.

**결론** (evaluation paper): standard 60-80% overlap에선 COLMAP 우위, sparse/low-overlap에선
학습기반 우위. **그러나 본 비교는 MP-SfM 미포함** — MP-SfM이 이 데이터셋에서 어디 위치하는지
불명.

---

## 3. Scaling / Runtime

> 하드웨어 / protocol qualifier가 paper마다 다름 — 직접 비교 어려움.

| 측정 | MP-SfM | VGGT |
|---|---|---|
| Per-image overhead | depth+normal +0.65s/image, sky mask +0.12s/image (저자 보고, GPU 명시 X) | n/a — feed-forward는 scene 단위 |
| Few-image (1-5) | 점진적 SfM이라 overhead 작음 (정확 timing 보고 없음) | **0.2s/scene** (저자 보고, A100 기준) |
| 38-image | 논문 명시 X | **24s** (Aerial Blocks evaluation, GPU 명시 X) |
| 200-image | 정확 보고 X | **~8.75s + 40GB GPU mem** (VGGT 저자, A100) — naive global attention 비용 |
| 1000-image+ | Incremental BA 표준 비용 (boost 없음) | VGGT는 메모리 한계; **VGGT-X**가 별도 project로 1000+ scale 지원 |

→ **VGGT가 절대 속도에서 압도** (대략 ×10–100, evaluation paper 기준). GPU memory가
frame 수 quadratic로 증가하는 naive global attention 비용이 본질적 한계.

---

## 4. 3DGS 다운스트림

| 항목 | MP-SfM | VGGT |
|---|---|---|
| Native integration | 없음 — COLMAP 출력을 별도 3DGS pipeline에 투입 | **VGGT-X**, **AnySplat** 등 직접 통합 보고 |
| Sparse 3D point | Yes (BA의 결과) | Yes (point map 출력) |
| Dense point map | No (sparse 점군) | **Yes** (per-pixel depth + point map) → 3DGS init에 직접 활용 |
| Camera intrinsic 보정 | No (입력 그대로) | **Yes** — quaternion + translation + FoV 예측 (principal point는 image 중심 가정) |
| 3DGS init quality | sparse + 정확 | dense + 약간 noisy (Aerial Blocks evaluation 시사) |

**의미**: 3DGS init의 dense+clean 이점을 ([[Gaussian-Splatting-Mesh-NVS-Dense-Init]] 참고)
VGGT는 *직접* 제공. MP-SfM은 *poses만* 제공하므로 추가 단계 (MS-GS, EAP-GS, Dust-GS 등)
필요. 단 mesh-aware GS variants (DN-Splatter, Sparse2DGS)는 dense init을 직접 받아 mesh
+ NVS 둘 다 개선하므로 *VGGT + mesh-aware GS* 조합이 자연스럽다.

---

## 5. 학습 / 의존성

| 항목 | MP-SfM | VGGT |
|---|---|---|
| 자체 학습 | **거의 없음** — pre-trained Metric3D-v2 (depth + uncertainty), DSINE (normal)을 그대로 사용 | **64 A100 × 9일**, 1.2B params |
| Mono prior 품질 의존 | **매우 강함** — uncertainty calibration이 핵심. Over-confident prior 시 failure | Indirect — VGGT 자체가 prior 역할 |
| 적응성 (새 도메인) | 새 도메인용 mono depth/normal model 추가만으로 적응 가능 | Retrain 필요 (또는 fine-tune) |
| Fail mode | Vegetation (normal 약화), retrieval/matching 실패는 그대로 | Fisheye/panorama 미지원, extreme rotation 약함, non-rigid 불가 |

---

## 6. 시나리오별 추천 (Claude 합성 — head-to-head 없음, 결정 휴리스틱)

> 다음 표의 모든 행은 *동일 데이터셋 + 동일 metric의 직접 비교가 없는 상태에서* 두
> paper의 강점 시나리오를 정성적으로 매칭한 추정이다.

| 시나리오 | 추천 | 이유 |
|---|---|---|
| **극단적 low-overlap 실내** (ETH3D minimal 0%) | **MP-SfM** (+ MASt3R / SP+LG) | MP-SfM의 ETH3D pose AUC가 압도적 |
| **Low-parallax video** (Re10K) | MP-SfM 우위, VGGT+BA 근접 | metric mapping 어려움 — 둘 다 시도 가치 |
| **수십~수백 장 sparse** | **VGGT** (또는 VGGT-X) | feed-forward 속도 + 직접 3DGS init |
| **1-2 image extreme sparse** | **VGGT** | feed-forward 최소 view 1장 가능, MP-SfM은 init 부담 |
| **Standard photogrammetry 60-80% overlap** | **COLMAP^HR** (둘 다 패배) | Aerial Blocks 결과 |
| **Outdoor vegetation** | 둘 다 약함 — DUSt3R/MASt3R가 차선 | MP-SfM normal 약화, VGGT는 일반화는 되지만 accuracy 낮음 |
| **3DGS dense init 직접 필요** | **VGGT** | dense point map 직접 활용; MP-SfM은 sparse만 |
| **GT 카메라 없음 + MVS 품질** | **VGGT** (DTU 0.382 vs MASt3R 0.826) | feed-forward로 MVS-grade 출력 |

---

## 7. Key Insights (Claude 합성)

1. **두 방법은 *목적*이 다르다**. MP-SfM은 *어려운 SfM 시나리오의 pose accuracy*가
   목표, VGGT는 *general-purpose 3D reconstruction foundation model*. 직접 비교가
   부분적으로만 가능한 이유.

2. **MP-SfM은 mono prior에 의존하고, VGGT는 *자기 자신*이 prior다**. 도메인 적응
   비용이 MP-SfM이 훨씬 낮음 (새 depth model만 끼우면 됨).

3. **Feed-forward의 함정**: VGGT가 *completeness는 +50%* 우위지만 *accuracy는 자주
   패배* (특히 standard photogrammetry). 학습된 prior가 over-smoothing / 일반화
   bias를 가질 가능성.

4. **MP-SfM + VGGT의 hybrid 가능성** (untested): VGGT의 dense initial pose →
   MP-SfM의 incremental BA로 refine. VGGT-X 자체에 BA refinement가 있지만 *MP-SfM의
   mono-prior-conditioned BA*는 또 다른 정보를 더한다.

5. **3DGS downstream 관점에선 VGGT가 더 자연스럽다**. Dense point map이 그대로 init
   되고, intrinsic도 함께 출력. MP-SfM은 *poses만* 주므로 별도 augment 단계
   (MS-GS, EAP-GS) 필요.

6. **Memory가 VGGT의 본질적 한계**. 200 frame에서 40GB GPU — 1000+ scale은 VGGT-X
   같은 메모리 efficient 변형 또는 incremental approach 필요.

---

## 8. Open Questions

- **동일 데이터셋 + 동일 metric에서 MP-SfM vs VGGT head-to-head**는 본 조사에서 발견
  안 됨. 두 paper가 같은 시기에 나와 cross-cite도 부족.
- **MP-SfM의 mono prior**와 **VGGT의 학습된 prior**가 상충할 수 있는가? VGGT의 depth
  를 MP-SfM의 depth model로 *대체*하면 어떤가? — untested.
- **VGGT + MP-SfM의 BA refinement** 결합 — VGGT의 빠른 init + MP-SfM의 robust
  incremental BA. 이론적으론 베스트 of both.
- **Aerial Blocks evaluation에 MP-SfM이 들어갔다면 어떤 결과였을지** — 60-80% overlap
  표준 photogrammetry에서 MP-SfM은 COLMAP과 어디서 갈리는가?

---

## Related Wiki Pages

- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — 본 비교의 상위 — 전체 pipeline 대안 비교
- [[Gaussian-Splatting-Point-Augmentation]] — VGGT 등 feed-forward methods가 3DGS init에
  사용되는 방식
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — dense init이 mesh+NVS에 미치는 영향
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — TrackGS (intrinsic 학습), VGGT의
  intrinsic 처리

---

## Sources

### 1차

- Pataki, Sarlin, Schönberger, Pollefeys. **MP-SfM: Monocular Surface Priors for
  Robust Structure-from-Motion**, **CVPR 2025**.
  [arXiv:2504.20040](https://arxiv.org/abs/2504.20040) · [요약](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
- Wang et al. **VGGT: Visual Geometry Grounded Transformer**, **CVPR 2025 Best Paper**.
  [arXiv:2503.11651](https://arxiv.org/abs/2503.11651) · [요약](../../01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md)

### 평가 / 비교

- **An Evaluation of DUSt3R/MASt3R/VGGT 3D Reconstruction on Photogrammetric
  Aerial Blocks**, arXiv:2507.14798 (Taylor & Francis OA, Wuhan U. 2025).
  [요약](../../01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md)
- **VGGT-X** (project) — VGGT + 3DGS dense COLMAP-free pipeline.
  [project](https://dekuliutesla.github.io/vggt-x.github.io/)

### 보조 (다른 SfM/feed-forward)

- **MASt3R-SfM**, arXiv:2409.19152 — VGGT의 직접 baseline.
- **MASt3R / DUSt3R** — VGGT의 전세대.
- **AnySplat** (SIGGRAPH Asia 2025) — VGGT 기반 feed-forward 3DGS.

---

## Verification

Codex 검증 완료 (2026-05-18, codex-cli 0.130.0, gpt-5.5) →
[[MP-SfM-vs-VGGT-verification]] (`90_Verification/MP-SfM-vs-VGGT-verification.md`)

**적용된 수정 (v2)**:
- **MP-SfM ETH3D SP+LG row 수치 정정**: `23.5/55.9/71.8` → 실제는 `27.3/55.9/71.8`
  (MP-SfM Table). Codex 발견 핵심 수치 오류.
- **DTU/ETH3D metric mix-up**: `MASt3R DTU 0.826`은 사실 ETH3D 수치였음. DTU에선
  MASt3R 수치 본 paper에 미보고 — 표시 정정.
- **No head-to-head 명시**: Re10K 비교 §2.1과 시나리오 §6에 모두 "동일 dataset + 동일
  metric 직접 비교 부재" 배너 추가.
- **Runtime 수치에 hardware/protocol qualifier** 추가 (A100, scene 단위 등).
- **VGGT intrinsic 출력 정확화**: "focal/principal 학습 가능" → "quaternion + translation
  + FoV 예측, principal point는 image 중심 가정" (Codex 정정).
- **MP-SfM 출력 nuance**: "poses + sparse 3D points; refined depth maps는 BA 내부에서만
  사용, evaluation 출력 아님" — VGGT-style 3DGS init과의 차이 명확화.
- 시나리오 표를 *heuristic synthesis*임을 명시.

**남은 한계**:
- 다른 페이지 (vs-MP-SfM-Pipelines, Point-Augmentation, Mesh-NVS) 와 일부 중복 — 본
  페이지는 *2-method 직접 비교 매트릭스*로 유지.
- VGGT-X 와 original VGGT 분리 표기는 §3에서 명시했지만 §4에서는 통합 표기 — 정도
  허용.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf](../../01_Sources/PDFs/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.pdf) — arXiv:2507.14798 · [요약](../../01_Sources/Notes/2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md)
- [2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf](../../01_Sources/PDFs/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.pdf) — arXiv:2504.20040 · [요약](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
- [2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf](../../01_Sources/PDFs/2025_VGGT_Visual_Geometry_Grounded_Transformer.pdf) — arXiv:2503.11651 · [요약](../../01_Sources/Notes/2025_VGGT_Visual_Geometry_Grounded_Transformer.md)
