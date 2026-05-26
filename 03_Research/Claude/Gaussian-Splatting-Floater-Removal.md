---
title: Floater Removal in 3D Gaussian Splatting
type: research
status: draft
author: Claude
date: 2026-05-22
tags: [3DGS, floater, pruning, densification, regularization, sparse-view, robust]
---
2
# Floater Removal in 3D Gaussian Splatting

> **Coverage**: 3DGS 학습 결과에서 흔히 나타나는 **floater** (허공에 떠 있는 잘못된
> gaussian) 를 줄이거나 제거하는 방법들의 카테고리별 정리. 원인 단계
> (init / densification / loss / 표현 / post-hoc) 에서 어디에 개입하는지로 구분한다.
>
> 관련 wiki: [[Gaussian-Splatting-Robust-Input]] (sparse-view / 저화질),
> [[Gaussian-Splatting-Point-Augmentation]] (init / densification),
> [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] (surface-aware 표현),
> [[3D Gaussian Splatting]] (기본 표현).

---

## 0. Floater란 무엇이며 왜 생기나

Floater = **실제 표면이 아닌 위치에 존재하면서 일부 training view의 photometric loss를
줄여주는 gaussian**. Test-time novel view에서 부유물처럼 보이거나, depth/mesh 추출 시
표면을 어지럽힌다.

원인:

1. **Under-constrained 영역**: sparse view, 가려진 영역, 하늘/배경 처럼 multi-view
   evidence가 부족한 곳에 가우시안이 자유롭게 배치된다.
2. **Densification의 over-splitting**: 큰 view-space gradient를 기준으로 split/clone을
   결정하는데, 이 기준이 floater를 만드는 위치에서도 같이 trigger된다.
3. **Photometric ambiguity**: 표면 멀리/가까이에 작은 가우시안을 놓아도 같은 view에서
   같은 픽셀 색을 낼 수 있어 (depth가 weakly constrained) optimization이 잘못된 깊이로
   수렴.
4. **Background 모호성**: bounded representation에 unbounded scene을 우겨넣으면
   원경 가우시안이 floater 형태로 들어옴.

→ 제거 전략은 "원인 단계에서 막거나, 사후에 청소하거나" 두 갈래. 가장 ROI 높은 것은
**원인 단계** 개입.

---

## 1. Vanilla 3DGS의 기본 메커니즘 (Baseline)

[Kerbl et al., SIGGRAPH 2023]에 내장된 안전장치:

- **Opacity-based pruning** — α < τ_α (보통 0.005) 인 gaussian 제거.
- **Periodic opacity reset** — N step마다 모든 opacity를 작은 값으로 reset. 필요하면
  다시 학습되고, 아니면 다음 prune에서 사라짐. floater에 매우 효과적인 단순 트릭.
- **Size pruning** — world-space scale 또는 screen-space radius가 임계치를 넘으면 제거.

이것만으로는 부족하다는 것이 후속 연구의 출발점.

---

## 2. Densification 자체를 개선 — 출처에서 막기

Floater의 상당 부분이 **잘못된 split/clone 결정**에서 시작된다는 관점.

### 2.1 Gradient 기준 개선

- **[[Pixel-GS]]** (arXiv:2403.15530) — view-space gradient를 **픽셀 영역으로 가중**.
  화면을 작게 차지하는 gaussian은 큰 gradient여도 split을 보수적으로 한다.
- **[[AbsGS]]** (arXiv:2404.10484) — 평균 gradient는 부호 상쇄로 under-densification을
  유발한다는 관찰. 절댓값 (|∇|) 기반 기준으로 교체.
- **[[Mini-Splatting]]** (arXiv:2403.14166) — depth reinitialization + simplification
  으로 가우시안 수를 줄이면서 품질 유지. 적은 수 자체가 floater 감소에 기여.
- **[[Taming-3DGS]]** (SIGGRAPH Asia 2024) — score-based densification + budget 제한.

### 2.2 확률론적 재해석

- **[[3DGS-MCMC]]** (Kheradmand et al., **NeurIPS 2024**, arXiv:2404.09591)
  — 3DGS optimization을 MCMC sampling으로 재정식화. split/clone/prune이
  **relocation / birth / death** 단계로 자연스럽게 통합. floater처럼 likelihood가 낮은
  샘플은 자연 도태.
- **[[Trim 3DGS]]** (arXiv:2406.07499) — geometry 부합도가 낮은 gaussian을
  학습 중 trim. mesh/depth 정확도 향상이 주 목적이지만 floater 감소 부수효과.

---

## 3. Depth / Geometry Prior 정규화

Floater는 본질적으로 "잘못된 깊이"에 있는 점이므로 depth supervision이 가장 직접적이다.

- **[[Depth-Regularized GS]]** (Chung et al., arXiv:2311.13398) — Pre-trained MDE의
  dense depth를 정규화 신호로 사용. Few-shot 환경에서 floater 억제.
- **[[FSGS]]** (arXiv:2312.00451) — Virtual view 합성 + monocular depth prior로
  parallax 부족을 보완.
- **[[DNGaussian]]** (arXiv:2403.06912) — **Hard + soft depth regularization** 동시 사용.
  Sparse-view 전용으로 floater 제거 효과 보고.
- **[[DN-Splatter]]** (WACV 2025) — depth + **normal** prior를 함께. surface alignment
  자체가 floater를 줄임.
- **[[LM-Gaussian]]** (arXiv:2409.03456) — large model (MDE, diffusion) prior로
  sparse-view 학습 보강.
- **[[OracleGS]]** — generative prior를 sparse-view GS에 적합화.

**Vanilla SfM sparse depth도 무료 신호**: SfM 점이 있는 픽셀에서 rendered depth를 그
값에 맞추는 손실 (e.g. SplatFacto-W의 sparse depth loss) 도 floater 감소에 효과적.

---

## 4. Visibility / Multi-view Consistency

Floater는 **소수 view에서만 visible**한 경향이 있다. 이를 직접 판정 기준으로.

- **Visibility-aware pruning** — 누적 contribution이 K개 미만 view에서만 일어난 gaussian
  → 제거.
- **Reachability / NN-distance filter** — SfM 점이나 dense init 점에서 일정 거리 이상
  떨어진 gaussian → 의심 후 제거 (post-hoc).
- **Cross-view photometric consistency loss** — 동일 표면점이라면 여러 view에서 색이
  일관해야 한다는 가정. floater는 일관성 깨짐 → 페널티.

### 4.1 Mip-Splatting의 간접 효과

- **[[Mip-Splatting]]** (Yu et al., CVPR 2024, arXiv:2311.16493) — 3D smoothing filter
  로 가우시안 최소 frequency를 Nyquist로 묶음. Floater 전용은 아니지만 작은 floater
  (under-sampled aliasing) 를 통계적으로 줄임.

---

## 5. Score Distillation / Generative Prior (Sparse-view 특화)

Test view에서 floater가 보이지만 train view에서는 안 보이는 비대칭이 문제. → train에서
보지 못한 view에서 "이 그림이 자연스러운가" 를 2D diffusion에게 물어 페널티.

- **[[SparseGS]]** (Xiong et al., **3DV 2025**, arXiv:2312.00206)
  - **Mode-depth vs alpha-depth bimodality**가 floater 신호라는 직접적인 발견.
    학습 종료 시 mode-depth ≠ alpha-depth 인 false-mode gaussian을 정밀 pruning.
  - **Unseen Viewpoint Regularization (UVR)**: Stable Diffusion 2.1 SDS + depth
    warping loss로 unseen view 디테일 보존.
  - Floater 전용으로 가장 명시적인 설계. 자세한 결과는 paper note 참고:
    [요약](../../01_Sources/Notes/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.md).
- **[[DropGaussian]]** (arXiv:2504.00773, CVPR 2025) — 학습 중 일부 gaussian을 stochastic
  하게 drop. dropout-style regularization으로 sparse-view 일반화 + floater 감소.

---

## 6. Surface-Aligned 표현 (구조적으로 floater 감소)

표현 자체를 표면 근처로 평탄화하면 부유 가능 공간이 줄어든다.

- **[[2D Gaussian Splatting]]** (Huang et al., SIGGRAPH 2024, arXiv:2403.17888)
  — disk 형태 2D primitive. ray-disk intersection으로 명확한 surface 정의. floater가
  설 자리가 줄어든다.
- **[[GOF]]** (Gaussian Opacity Fields, arXiv:2404.10772) — opacity field로 level-set
  추출. surface 밖의 가우시안은 contribution이 작아 자연 도태.
- **[[SuGaR]]** (Guédon & Lepetit, CVPR 2024, arXiv:2311.12775) — surface 부근으로
  flatten하는 regularization. mesh 추출이 주 목적이지만 floater 감소 부수효과.
- **[[PGSR]]** (Chen et al., arXiv:2406.06521) — planar-based, 강한 geometric 손실.
- **[[Sparse2DGS]]** — geometry-prioritized 2DGS, sparse-view 표면 복원에 floater 적음.
- **[[2D-SuGaR]]** (Gupta et al., **Eurographics 2026 Short Paper**, arXiv:2605.00569)
  — 2DGS + Metric3Dv2 depth/normal prior + DBSCAN cluster pruning + SuGaR식 joint
  mesh-Gaussian refinement (Relaxed 3D surfel, s_z=10⁻³). DTU Chamfer 0.67로 SOTA
  (2DGS 0.80, GOF 0.74, RaDe-GS/MILo 0.68 대비). 본 페이지에선 surface-aligned +
  cluster pruning 결합 사례. 자세한 분석은
  [요약](../../01_Sources/Notes/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.md).

[[Gaussian-Splatting-Mesh-NVS-Dense-Init]] 페이지에 surface-aware variant의 mesh/NVS
trade-off가 정리되어 있다.

---

## 7. Robust Optimization / Distractor 제거

Floater 중 일부는 **transient object** (지나가는 사람/차) 나 **outlier pixel** 때문에
발생.

- **[[SpotLessSplats]]** (Sabour et al., ACM TOG, arXiv:2406.20055) — pre-trained
  feature + robust optimization으로 transient pixel 마스킹.
- **[[Robust Gaussian Splatting]]** (arXiv:2404.04211) — blur + imperfect pose + color
  inconsistency 통합 처리. floater의 indirect cause인 pose noise까지 흡수.
- **[[Asymmetric Dual 3DGS]]** (arXiv:2506.03538) — in-the-wild robust rendering.
- **[[DualSplat]]** (arXiv:2604.21631, 2026 preprint) — pseudo-mask bootstrapping으로
  transient/reconstruction의 circular dependency 해결.

Robust loss 자체 (L1 dominant + Charbonnier 등) 도 outlier 픽셀이 floater로 fit 되는
것을 줄인다.

---

## 8. Background Modeling

Unbounded scene을 bounded GS로 그대로 학습하면 원경이 floater 형태로 들어옴.

- **NeRF++ / Mip-NeRF 360 의 contracted space** 아이디어를 GS에 차용 — Mip-NeRF 360
  스타일 contraction으로 원경을 작은 부피로 매핑.
- **Sky / background sphere**: 무한 원경 전용 가우시안 그룹을 분리.
- **Anti-aliased rendering** (Mip-Splatting) — 원경의 작은 floater를 줄임.

---

## 9. Post-hoc Cleaning

학습 끝난 뒤 정리. 표현/optimization은 그대로 두고 결과 .ply만 청소.

- **Connected-component / DBSCAN clustering** — 메인 cluster에서 떨어진 작은 cluster
  → 제거.
- **NN-distance filter** — 평균 nearest-neighbor 거리가 일정 배수 이상인 점 → 제거.
- **Per-Gaussian visibility test** — training set 전체에서 한 번도 의미있게 contribute
  못한 가우시안 → 제거.
- **Mask 기반 영역 제거** — SAM/SAM2로 floater 영역 마스킹 후 그 안에 있는 가우시안 제거.
- **Depth re-projection 검증** — 추정 depth와 alpha-blended depth 차이가 큰 가우시안
  제거 (SparseGS의 bimodality와 같은 발상).

Post-hoc은 단독으로는 약하지만 **diagnostic + 다른 방법의 fallback** 으로 유용.

---

## Comparison: 상황별 first-line 선택

| 상황 | 첫 시도 | 백업 / 보강 |
|---|---|---|
| Full-view, 일반 scene인데 floater가 거슬림 | 3DGS-MCMC | Mip-Splatting, Trim 3DGS |
| Sparse-view (수~수십 장) | SparseGS (SDS + bimodality pruning) | DNGaussian, FSGS |
| Sparse-view + 표면 정확도까지 필요 | 2DGS / Sparse2DGS | + DN-Splatter (depth+normal) |
| RGB-D / depth 신호 있음 | DN-Splatter, Depth-Regularized GS | sparse depth loss 추가 |
| Densification 자체가 과다하게 split | AbsGS / Pixel-GS / Mini-Splatting | budget control (Taming-3DGS) |
| Transient object / in-the-wild | SpotLessSplats, Asymmetric Dual 3DGS | DualSplat |
| Unbounded outdoor 원경 floater | Mip-Splatting + contracted space | sky/background sphere |
| Mesh 추출 시 floater가 mesh를 망침 | SuGaR, PGSR, GOF | Trim 3DGS post-process |
| 학습 끝났는데 .ply에 floater | NN-distance + connected-component cleanup | visibility test |

---

## Key Insights

1. **가장 ROI 높은 처방은 densification 자체를 바꾸는 것.** 3DGS-MCMC, AbsGS,
   Mini-Splatting 계열은 "한 줄 교체"로 floater를 크게 줄인다. 다른 방법과 직교적이라
   먼저 시도하기 좋다.

2. **Sparse-view에서는 unseen-view supervision이 본질적.** Train view만으로는 floater의
   비정상성을 측정할 방법이 없다. SparseGS의 SDS / DNGaussian의 depth regularization
   처럼 **train view 밖의 신호**가 핵심이다.

3. **표현 변경 (2DGS / GOF) 은 가장 강력하지만 비용이 큼.** 기존 파이프라인을 그대로
   못 쓰고, mesh/normal/aniso 처리가 다르다. mesh가 downstream에서 중요하면 도입할 가치.

4. **Floater 정의 자체가 도구마다 다르다.** 어떤 논문은 "small isolated cluster" 만,
   어떤 논문은 "wrong-depth gaussian" 모두를. 평가 metric (LPIPS / depth error / mesh
   chamfer) 에 따라 효과적인 방법이 다르다.

5. **Surface-aligned 표현 + robust loss + post-hoc cleanup** 의 조합이 실용적으로 가장
   robust. 단일 silver bullet에 의존하지 말 것.

---

## Open Questions

- Floater의 양과 분포를 **표준적으로 정량화**하는 metric이 부재. PSNR/LPIPS는 floater에
  덜 민감하며, depth/normal error도 surface 근처만 측정. 별도 floater-aware metric이
  필요.
- 학습 중 **early-stage floater 진단**이 가능한가? Optimization 곡선에서 floater 형성을
  미리 감지하면 densification scheme을 동적으로 바꿀 수 있다.
- 3DGS-MCMC의 ablation에서 **opacity reset과 MCMC death가 어느 정도 중복되는지** 명확치
  않음. 둘을 동시에 쓰면 over-pruning 위험.
- 2DGS 같은 surface-aligned 표현이 floater에 강한 것은 사실이나, **얇은 구조나 식물처럼
  진짜 부유스러운 구조**까지 함께 잃을 수 있다. trade-off 정량화 필요.

---

## Sources

### Densification 개선
- Zhang et al. **Pixel-GS: Density Control with Pixel-aware Gradient**, arXiv:2403.15530.
- Ye et al. **AbsGS: Recovering Fine Details for 3DGS**, arXiv:2404.10484.
- Fang & Wang. **Mini-Splatting: Representing Scenes with a Constrained Number of
  Gaussians**, arXiv:2403.14166.
- Mallick et al. **Taming 3DGS: High-Quality Radiance Fields with Limited Resources**,
  SIGGRAPH Asia 2024.
- Kheradmand et al. **3D Gaussian Splatting as Markov Chain Monte Carlo**,
  **NeurIPS 2024**, arXiv:2404.09591.
- Fan et al. **Trim 3D Gaussian Splatting for Accurate Geometry Representation**,
  arXiv:2406.07499.

### Depth / Geometry Prior
- Chung et al. **Depth-Regularized Optimization for 3DGS in Few-Shot**,
  arXiv:2311.13398.
- Zhu et al. **FSGS: Real-Time Few-shot View Synthesis using GS**, arXiv:2312.00451.
- Li et al. **DNGaussian: Optimizing Sparse-View 3DGS with Global-Local Depth
  Normalization**, arXiv:2403.06912.
- Turkulainen et al. **DN-Splatter: Depth and Normal Priors for GS and Meshing**,
  WACV 2025.
- **LM-Gaussian**, arXiv:2409.03456.

### Sparse-view / SDS / Generative
- Xiong et al. **SparseGS: Real-Time 360° Sparse View Synthesis using GS**,
  **3DV 2025**, arXiv:2312.00206.
  [PDF](../../01_Sources/PDFs/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.pdf)
  · [요약](../../01_Sources/Notes/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.md)
- **DropGaussian: Structural Regularization for Sparse-view GS**, CVPR 2025,
  arXiv:2504.00773.

### Surface-aligned
- Huang et al. **2D Gaussian Splatting for Geometrically Accurate Radiance Fields**,
  SIGGRAPH 2024, arXiv:2403.17888.
- Yu et al. **Gaussian Opacity Fields (GOF)**, arXiv:2404.10772.
- Guédon & Lepetit. **SuGaR: Surface-Aligned GS**, CVPR 2024, arXiv:2311.12775.
- Chen et al. **PGSR: Planar-based GS Reconstruction**, arXiv:2406.06521.
- **Sparse2DGS** (Wu et al., 2025) — geometry-prioritized 2DGS for sparse-view surface.

### Robust / Distractor
- **Robust Gaussian Splatting**, arXiv:2404.04211.
- Sabour et al. **SpotLessSplats: Ignoring Distractors in 3DGS**, ACM TOG,
  arXiv:2406.20055.
- **Asymmetric Dual 3DGS for Robust In-the-Wild Rendering**, arXiv:2506.03538.
- **DualSplat** (pseudo-mask bootstrapping), arXiv:2604.21631 (2026 preprint).

### Anti-aliasing / Filtering
- Yu et al. **Mip-Splatting: Alias-free 3D Gaussian Splatting**, CVPR 2024,
  arXiv:2311.16493.

---

## Related Wiki Pages

- [[Gaussian-Splatting-Robust-Input]] — sparse-view / 저화질 입력 일반
- [[Gaussian-Splatting-Point-Augmentation]] — init / densification 개선
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — surface-aware variant 결정 매트릭스
- [[3D Gaussian Splatting]] — 기본 표현

---

## Verification

미수행 (status: draft). Codex 검증 또는 Claude self-verification (Codex fallback) 을
별도 세션에서 실행 후 status를 `reviewed`로 승급 예정. 우선 점검 대상:

- arXiv ID 정확성 (특히 AbsGS 2404.10484, Pixel-GS 2403.15530, 3DGS-MCMC 2404.09591,
  Trim 3DGS 2406.07499, DNGaussian 2403.06912, PGSR 2406.06521, DropGaussian
  2504.00773 — 메모리 기반이라 cross-check 필요)
- venue 표기 (Taming-3DGS SIGGRAPH Asia 2024, SparseGS 3DV 2025, DropGaussian
  CVPR 2025)
- SparseGS의 "mode-depth vs alpha-depth bimodality" 설명이 paper note와 일치하는지
- 2D-SuGaR arXiv ID는 미확정 placeholder. 실제 ID 확인 필요.
