---
title: Mesh + NVS 동시 개선 — Pointcloud Density와 MP-SfM-Based Pipeline
type: research
status: reviewed
author: Claude
verifier: Codex
date: 2026-05-18
tags: [3DGS, mesh, surface-reconstruction, MP-SfM, dense-init, NVS, 2DGS]
---

# Mesh + NVS 동시 개선 — Pointcloud Density와 MP-SfM-Based Pipeline

> **Question**: pointcloud를 더 dense하게 하면 GS 결과가 더 좋아지나? **mesh와 NVS
> 모두 좋아져야**. 데이터베이스 안의 자료로 MP-SfM 후 augment 같은 시나리오를 분석.
>
> **TL;DR**:
> - **"Dense = 무조건 더 좋다"는 거짓**. arXiv:2603.20714(Role-and-Relationship)이
>   체계적으로 보임 — 현 densification scheme은 dense init의 이점을 NVS에서 충분히
>   못 살린다.
> - **그러나 mesh에선 dense + clean이 강하게 도움**. Sparse2DGS는 MVS dense init으로
>   DTU mesh CD를 2DGS의 2.81 → **1.13** 으로 개선.
> - **Mesh + NVS 둘 다** 개선하려면 *mesh-aware GS variant*를 써야 함 — 2DGS, SuGaR,
>   2D-SuGaR, DN-Splatter, Sparse2DGS. Vanilla 3DGS + dense init만으로는 부족.
> - **MP-SfM 시나리오 권장 (Claude 합성)**:
>   - **가장 안전**: MP-SfM → MS-GS식 mono-depth-aligned 점 보강 → **DN-Splatter**
>     (depth+normal regularization + Poisson mesh)
>   - **Mesh 품질 최우선**: MP-SfM → MVS dense (CLMVSNet 등) → **Sparse2DGS**
>   - **속도 우선**: MP-SfM → DUSt3R 점군 추가 → **2DGS / 2D-SuGaR**

---

## 1. 왜 "naive dense = better"가 아닌가

데이터베이스 안의 핵심 증거: ["**The Role and Relationship of Initialization and
Densification in 3D Gaussian Splatting**"](https://arxiv.org/abs/2603.20714) (2026).

- 4종 init (sparse SfM / dense laser scan / dense MVS / dense monocular depth) ×
  여러 densification scheme의 체계적 벤치마크.
- 핵심 결론: *현재 densification 방식은 dense init의 이점을 비례적으로 살리지 못한다.*
  Dense init이 sparse SfM 대비 NVS 성능을 *기대만큼* 개선하지 않음.
- 시사: NVS(rendering)만 보면 vanilla 3DGS pipeline에 무조건 dense init을 주는 게
  답은 아니다. **densification scheme도 함께 바꿔야** (EDGS의 처방) 한다.

→ 이 결론은 *NVS metric* (PSNR/SSIM/LPIPS) 기준이며, **mesh quality는 별도 평가
필요**.

---

## 2. Mesh와 NVS는 *요구가 다르다*

| 측면 | NVS (rendering) | Mesh (geometry) |
|---|---|---|
| 핵심 metric | PSNR / SSIM / LPIPS | Chamfer / F-score / Normal Consistency |
| 가장 중요한 신호 | view-dependent color, alpha blending | 정확한 깊이·법선, surface alignment |
| Vanilla 3DGS | 강함 | 약함 — 가우시안이 surface에 align 안 됨 |
| Dense init 효과 | 제한적 (위 §1) | **명확히 도움** (Sparse2DGS DTU CD 2.81 → 1.13) |

3DGS의 가우시안은 *volumetric*이며 표면에 자연 정렬되지 않는다. 그래서 vanilla 3DGS
에서 단순 marching cubes/Poisson을 뽑으면 floater/오차가 많음. → **mesh-aware
GS variants**가 필요.

---

## 3. Mesh-aware GS Variants (mesh + NVS 둘 다 개선 후보)

### 3.1 [[DN-Splatter]] (WACV 2025) — 데이터베이스에 노트 있음

- **Depth + normal prior regularization** in 3DGS optimization:
  - Edge-aware depth loss (L1 + log-penalty, RGB gradient로 약화)
  - Normal alignment: 가우시안의 최소 scaling 축을 normal로 두고 Omnidata pseudo-GT와
    정렬
  - Scale loss로 disc-like surfel 유도
- **Poisson surface reconstruction** from oriented point set (depth level 9, 2M point).
- **결과** (저자 보고, Codex 검증으로 수치 정정):
  - MuSHRoom mesh **Chamfer-L1 0.0216 / Completion 0.0194 / NC 0.8822 /
    F-score 0.9243** — Splatfacto/SuGaR/2DGS 대비 모든 지표 우위.
  - PSNR 26.8 / SSIM 0.879 (NVS도 유지/개선)
  - Sensor depth init이 SfM init보다 mesh/NVS 모두 우위 — *dense + clean init의
    효과를 mesh-aware 방식에서 명확히 보여줌* (저자 ablation).
- 한계: indoor 특화, sensor depth 없으면 mono depth 품질에 의존.

### 3.2 Sparse2DGS (CVPR 2025) — 데이터베이스 외부지만 결정적 증거

- **MVS dense init + geometry-prioritized GS** for sparse-view mesh.
- 기존 2DGS의 약점 (SfM init 의존 → sparse-view에서 망가짐)을 정면 대응.
- **결과**: DTU **Chamfer 1.13** vs 2DGS 2.81 / GOF 2.82 / PGSR 2.08. 2.5× 개선.
- 시사: *dense + clean init은 mesh CD를 대폭 개선한다*는 강한 증거.
- Wu et al. (CVPR 2025) — [arXiv:2504.20378](https://arxiv.org/abs/2504.20378) ·
  [CVF](https://openaccess.thecvf.com/content/CVPR2025/papers/Wu_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_CVPR_2025_paper.pdf) ·
  [Code (Wuuu3511/Sparse2DGS)](https://github.com/Wuuu3511/Sparse2DGS).
  ※ `gsisaoki.github.io/SPARSE2DGS/` 페이지는 *별개 논문 (Takama et al., ICIP 2025
  arXiv:2505.19854)* — 이름이 같으니 주의.

### 3.3 2DGS (Foundational, SIGGRAPH 2024)

- 가우시안을 **2D oriented disk** (surfel)로 재정의 → 본질적으로 surface modeling.
- Mesh 추출 빠름·정확. 그러나 **SfM init 품질에 매우 민감** (sparse 시 망함).
- [Project](https://surfsplatting.github.io/)

### 3.4 2D-SuGaR (arXiv preprint, 2026-05)

- 2DGS + mono depth/normal init + 학습 중 regularization + 학습 후 mesh joint
  refinement.
- 2DGS의 init sensitivity를 직접 해결. *2DGS + mono prior로 mesh 품질 추가 개선*.
- **arXiv preprint** (2026-05-01 submit), 아직 peer-reviewed 아님.
  [arXiv:2605.00569](https://arxiv.org/abs/2605.00569)

### 3.5 SuGaR (CVPR 2024) — 데이터베이스 외부

- 3DGS 위에 surface alignment regularization 추가 → 빠른 mesh 추출.
- 기초 mesh-aware variant. [Code (Anttwo/SuGaR)](https://github.com/Anttwo/SuGaR)

### 3.6 정리

| 방법 | Surface 모델 | Dense init 필요? | Mesh 강점 | NVS 강점 |
|---|---|---|---|---|
| Vanilla 3DGS | volumetric | 권장 안 함 (위 §1) | 약함 | 강함 |
| SuGaR | 3D + alignment reg | medium | 중간 | 양호 |
| 2DGS | 2D disk (surfel) | 매우 권장 | 강함 | 양호 |
| 2D-SuGaR | 2D + mono prior + mesh refine | 권장 | 매우 강함 | 양호 |
| **DN-Splatter** | depth+normal regularized 3DGS | **매우 권장** | 매우 강함 (indoor) | 강함 |
| **Sparse2DGS** | 2DGS + MVS dense + geom-prior | **필수** | 매우 강함 (sparse-view) | 양호 |

---

## 4. MP-SfM 후 Pointcloud Augment 시나리오 (4개 후보)

> **Status**: 본 절의 시나리오 A–D는 *데이터베이스 안의 component 들을 조합한
> Claude의 가설적 pipeline 제안*이며, **직접 평가된 실험 결과가 아니다**. 각
> component는 자체적으로 검증됐지만 조합은 untested.

MP-SfM은 *poses + sparse 3D 점군*을 출력 (mono depth/normal prior는 SfM **내부**
입력이며 명시적 출력은 아님). 그 다음 단계에서 점군을 dense하게 만든다.

### 시나리오 A — *가장 안전, 일관성 최고*

```
MP-SfM (poses + mono depth/normal prior)
  ↓ MS-GS식 mono-depth-aligned back-projection augment
  ↓ DN-Splatter (depth+normal regularization + Poisson mesh)
  → NVS PSNR + mesh CD 둘 다 개선
```

**근거**:
- MP-SfM 자체가 mono depth/normal prior를 SfM 단계에 통합. MS-GS식 augment는
  *같은 prior*를 점군 보강에 재사용 → 일관성 보장.
- DN-Splatter는 같은 prior를 3DGS 학습에도 regularization으로 사용 → *3중 일관성*
  (SfM + augment + GS).
- DN-Splatter 자체 보고로 *sensor depth init(=dense+clean)이 SfM init보다 mesh/NVS 모두
  우위*. MP-SfM 후 augment된 dense 점군이 sensor depth 역할.
- arXiv:2603.20714의 caveat (vanilla densification은 dense init 못 살림)은 DN-Splatter의
  normal/depth regularization이 부분적으로 우회.

**Risk**: outdoor vegetation에서 MP-SfM의 normal prior 약점이 그대로 augment + GS에
전파. Indoor 권장.

### 시나리오 B — *Mesh 품질 최우선*

```
MP-SfM (poses)
  ↓ MVS dense (CLMVSNet / Patchmatch / 학습 기반 MVS)
  ↓ Sparse2DGS (MVS dense init 전제 + geometry-prioritized 2DGS)
  → Mesh CD 큰 개선, NVS는 양호
```

**근거**:
- Sparse2DGS가 DTU에서 mesh CD 1.13 (vs 2DGS 2.81) — 데이터베이스 안 mesh 결과 중
  가장 강함.
- MP-SfM의 정확한 sparse pose를 MVS init에 그대로 활용.

**Risk**: MVS와 MP-SfM 둘 다 돌리는 게 중복. *MP-SfM의 sparse 점군에서 바로 MVS로
가는 게 합리적*이지만 MP-SfM에 의존한 MVS 변형은 본 조사 시점엔 보고 없음.

### 시나리오 C — *속도 우선*

```
MP-SfM (poses)
  ↓ DUSt3R / VGGT dense pointmap fill (Dust-GS 식 global alignment)
  ↓ 2DGS or 2D-SuGaR
  → 빠른 end-to-end, mesh+NVS 양호
```

**근거**:
- MP-SfM이 정확한 pose를 줬으므로 DUSt3R의 pose-free 정렬 단계 생략 가능 → 더 빠름.
- DUSt3R/VGGT dense pointmap이 그대로 가우시안 init.
- 2D-SuGaR는 mono depth/normal로 추가 보강 → mesh quality도 좋음.

**Risk**: DUSt3R/VGGT의 dense pointmap은 *MP-SfM의 mono prior와 일치하지 않을 수 있음* —
두 prior 간 충돌 가능 (시나리오 A 대비 일관성 손해).

### 시나리오 D — *Conservative: 점군 적게 증가*

```
MP-SfM (poses + sparse 3D)
  ↓ EAP-GS식 selective augmentation (2-view track + density-aware DBSCAN region)
  ↓ DN-Splatter
  → 메모리/계산 절약 + mesh+NVS 개선
```

**근거**:
- EAP-GS의 attentional augmentation이 *균등 densify의 낭비를 피한다*.
- 점군이 적당히 dense하면 DN-Splatter의 regularization도 효과적.

**Risk**: EAP-GS는 NVS metric에서 검증된 방법이고 *mesh quality는 검증 안 됨*.

---

## 5. 권장 (Claude 합성)

질문이 "**MP-SfM 후 augment로 mesh+NVS 둘 다 개선**"이라면:

1. **첫 시도: 시나리오 A (MP-SfM → MS-GS-style augment → DN-Splatter)**
   - 데이터베이스 안에서 가장 *일관성 있는* prior 활용
   - DN-Splatter가 mesh+NVS 둘 다 보고 (MuSHRoom F-score 0.92)
   - 구현 난이도 중간
2. **Mesh 품질 극대화: 시나리오 B (MP-SfM → MVS → Sparse2DGS)**
   - DTU mesh CD 1.13 — 본 조사에서 가장 강한 mesh 결과
   - 단 MP-SfM + MVS 이중 비용
3. **속도와 일반화: 시나리오 C (MP-SfM → DUSt3R/VGGT → 2D-SuGaR)**
   - End-to-end 빠름, 다양한 시나리오 일반화

**ROI가 낮을 가능성**:
- **MP-SfM → vanilla 3DGS dense init + 별도 mesh extraction** — arXiv:2603.20714의
  결론에 직접 노출. NVS-only 관점에서 dense init의 기대 ROI 낮고, mesh는 floater
  많음. Mesh를 원하면 mesh-aware variant 필수.
- **MP-SfM → EDGS** — EDGS는 NVS 가속/품질에 좋지만 *mesh를 직접 평가하지 않음*. Mesh를
  원한다면 추가로 mesh-aware variant 필요 (e.g. EDGS-style init + DN-Splatter loss
  — untested).

---

## 6. 더 깊은 질문 / Open Issues

- **MP-SfM + Sparse2DGS의 직접 평가는 본 조사에서 없음**. 가설적 조합으로 시도해볼 만.
- **MP-SfM의 mono prior와 Sparse2DGS의 MVS 신호가 동시에 흐를 때 conflict**가 있는가?
- DN-Splatter는 indoor 특화 — outdoor에서는 어떤 mesh-aware GS가 강한가? (G3Splat,
  PGSR 등 외부 후보 검토 필요)
- arXiv:2603.20714이 *어떤 densification scheme*과 dense init 조합을 안 봤는지 —
  EDGS-style triangulated correspondence init + DN-Splatter-style regularization은
  본 paper의 design space 밖.

---

## Related Wiki Pages

- [[Gaussian-Splatting-Point-Augmentation]] — pointcloud augmentation 일반 분류
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — MP-SfM 대안 pipelines
- [[Gaussian-Splatting-Robust-Input]] — sparse-view / robust 일반
- [[3D Gaussian Splatting]] — 기본 표현

---

## Sources

### 데이터베이스 안

- **arXiv:2603.20714** — The Role and Relationship of Initialization and
  Densification in 3D Gaussian Splatting. *Dense init의 NVS 개선이 제한적*임을 보이는
  핵심 증거. [요약](../../01_Sources/Notes/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md)
- **DN-Splatter** (WACV 2025) — depth+normal prior + Poisson meshing. [요약](../../01_Sources/Notes/2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.md)
- **MP-SfM** (CVPR 2025) — mono depth/normal in incremental SfM. [요약](../../01_Sources/Notes/2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
- **MS-GS** (arXiv:2509.15548) — mono-depth-aligned augment. [요약](../../01_Sources/Notes/2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.md)
- **EAP-GS** (CVPR 2025) — attentional 2-view track augment. [요약](../../01_Sources/Notes/2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.md)
- **Dust-GS** (arXiv:2409.08613) — DUSt3R-based dense fill. [요약](../../01_Sources/Notes/2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.md)
- **InstantSplat** — MASt3R-based fast feed-forward. [요약](../../01_Sources/Notes/2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.md)
- **EDGS** — densification 제거. (Point-Augmentation §4)

### 데이터베이스 외부 (mesh 측면)

- **Sparse2DGS: Geometry-Prioritized GS for Surface Reconstruction from Sparse
  Views**, CVPR 2025.
  [arXiv:2504.20378](https://arxiv.org/abs/2504.20378) · [project](https://gsisaoki.github.io/SPARSE2DGS/)
- **2DGS: 2D Gaussian Splatting for Geometrically Accurate Radiance Fields**,
  SIGGRAPH 2024. [Project](https://surfsplatting.github.io/)
- **2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate Mesh
  Reconstruction** (2026 preprint).
  [arXiv:2605.00569](https://arxiv.org/abs/2605.00569)
- **SuGaR: Surface-Aligned Gaussian Splatting**, CVPR 2024.
  [Code](https://github.com/Anttwo/SuGaR)

---

## Verification

Codex 검증 완료 (2026-05-18, codex-cli 0.130.0, gpt-5.5) →
[[Gaussian-Splatting-Mesh-NVS-Dense-Init-verification]]
(`90_Verification/Gaussian-Splatting-Mesh-NVS-Dense-Init-verification.md`)

**적용된 수정 (v2)**:
- **DN-Splatter 수치 정정**: `Chamfer-L1 0.0194` → 실제는 *Completion* 0.0194이고
  Chamfer-L1은 0.0216. Codex가 잡아낸 핵심 사실 오류.
- **Sparse2DGS 링크 정정**: `gsisaoki.github.io/SPARSE2DGS/`는 *별개 논문* (Takama
  et al., ICIP 2025) — CVPR 2025 Wu et al.은 [github.com/Wuuu3511/Sparse2DGS](https://github.com/Wuuu3511/Sparse2DGS).
  헷갈리는 이름 주의 명시.
- **MP-SfM 출력 명확화**: poses + sparse 3D 점군이 *명시적 출력*; mono depth/normal
  prior는 SfM 내부 입력이며 명시적 export 아님.
- **시나리오 A–D는 untested hypothesis** 임을 §4 서두에서 명시.
- **"시도하지 말 것"** → "ROI가 낮을 가능성"으로 완화. Vanilla 3DGS도 자체적으론
  잘 동작하는 경우가 있음을 인정.
- 2D-SuGaR를 *peer-reviewed 아닌 arXiv preprint (2026-05-01)*임을 명시.

**남은 한계**:
- 다른 페이지(Point-Augmentation, MP-SfM-Pipelines)와 일부 중복 — 본 페이지는
  *mesh+NVS dual-output 결정 매트릭스* 역할로 유지.
- DN-Splatter, Sparse2DGS의 inline 정량은 자체 보고치 그대로; 본 페이지는 직접
  재실행하지 않음.

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2025_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_Wu.pdf](../../01_Sources/PDFs/2025_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_Wu.pdf) — arXiv:2504.20378 · [요약](../../01_Sources/Notes/2025_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_Wu.md)
- [2025_Sparse2DGS_Geometry_Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse.pdf](../../01_Sources/PDFs/2025_Sparse2DGS_Geometry_Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse.pdf) — CVF
- [2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.pdf](../../01_Sources/PDFs/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.pdf) — arXiv:2605.00569 · [요약](../../01_Sources/Notes/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.md)
- [2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.pdf) — arXiv:2603.20714 · [요약](../../01_Sources/Notes/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md)
