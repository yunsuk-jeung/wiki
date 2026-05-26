---
type: paper-note
pdf: ../PDFs/2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.pdf
arxiv: 2605.00569
venue: Eurographics 2026 (Short Paper)
year: 2026
tags: [3DGS, 2DGS, SuGaR, mesh, surface-reconstruction, mono-depth, mono-normal, DBSCAN, floater]
authors: [Prajwal Gupta C. R., Divyam Sheth, Jinjoo Ha, Mirela Ostrek, Justus Thies]
affiliation: [TU Darmstadt, ELIZA, MPI for Intelligent Systems]
---

# 2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate Mesh Reconstruction

## 한 줄 요약
2DGS에 Metric3Dv2의 monocular depth/normal prior로 초기화·정규화를 더하고 DBSCAN clustering pruning + SuGaR식 joint mesh-Gaussian refinement (Relaxed 3D surfel) 를 결합해 DTU mesh Chamfer 0.67로 SOTA 달성. 4-page Eurographics Short Paper.

## 원리 (Principle)

### Pipeline
SfM → Metric3Dv2 depth/normal로 init augment → Depth/Normal-Guided 2DGS 학습 (30K iter) → 7K iter 시점 DBSCAN pruning → TSDF + marching cubes로 mesh 추출 → SuGaR식 joint refinement (8K iter, "Relaxed 3D" surfel).

### Depth & Normal-Guided 2DGS Init
- **Per-image scale correction**: Metric3Dv2의 mono-depth는 scale ambiguity 있어 SfM 점군을 reference로 scale 맞춤.
- **Sampling**: 이미지당 1000 픽셀, **2D Gaussian distribution (중심 50%)** 으로 sampling — peripheral 영역 less 중요시.
- **Back-project**: 픽셀을 corrected depth로 3D position 만들고, mono-normal로 2D Gaussian orientation 초기화, 색은 이미지에서 직접.
- **Cap**: N_samples = min(75000, 1000 × N_images).

### Loss (Init Stage)
L = L_p + λ_c L_c + λ_n L_n + λ_d L_d
- L_p: photometric (L1 + D-SSIM, 3DGS standard)
- L_c: 2DGS 원래의 **rendered depth ↔ rendered normal consistency**
- **L_n: new normal prior loss** = 1 − N·Ñ (Ñ = Metric3Dv2 normal)
- L_d: 2DGS depth distortion loss
- λ_c = 0.05, λ_n = 0.1, **λ_d = 1000** (depth distortion이 매우 강하게 weight됨)

### Clustering-based Pruning (DBSCAN)
- 7K iter 시점에서 **1회** 적용.
- min_samples = k = 4, ε = P_90({d_i^(k)}) — 각 점의 k=4-NN 거리의 90 백분위.
- **가장 큰 cluster만 retain** — "true geometry forms a single connected component" 가정.
- 목적: depth-prior init이 만든 spurious Gaussian island 제거 (ADC가 amplify하기 전에 cut).

### Mesh Extraction + Refinement (SuGaR식)
- Training view에서 depth map render → TSDF fusion → marching cubes로 coarse mesh.
- Coarse mesh의 각 삼각형에 **thin 3D Gaussian 1개**를 barycentric coordinate로 binding.
- 2DGS는 scale이 2개라 SuGaR의 3D 가우시안 binding과 호환 안 됨 → **추가 차원 s_z = 10⁻³** 도입 ("Relaxed 3D" surfel).
- Loss: L_r = L_p + γ L_Lap + δ L_m (γ=5.0, δ=0.1)
  - L_Lap: mesh Laplacian smoothing
  - L_m: mesh normal consistency
- 8K iter (~8 min on RTX 3090). 4K이면 거의 같고, 15K는 marginal — **8K가 sweet spot**.

## 결과 (Results)

### DTU 15 scene Chamfer Distance (mm, lower better)
| Method | Mean ↓ | Time ↓ |
|---|---|---|
| NeRF | 1.49 | >12h |
| VolSDF | 0.86 | >12h |
| NeuS | 0.77 | >12h |
| 3DGS | 1.96 | 11.2m |
| SuGaR | 1.33 | 65m |
| 2DGS | 0.80 | 10.9m |
| GOF | 0.74 | 75m |
| RaDe-GS | 0.68 | 11.5m |
| MILo (concurrent) | 0.68 | 35m |
| **Ours w/o refinement** | **0.72** | **10.5m** |
| **Ours (full)** | **0.67** | **18.5m** |

- **SOTA**: 0.67이 1위. RaDe-GS/MILo 0.68과 거의 동률이지만 시간 효율 좋음 (RaDe-GS 11.5m와 비교는 microscopic, MILo 35m 대비 1.9× 빠름).
- **Refinement 없이도 2nd-tier**: 0.72로 GOF (0.74), 2DGS (0.80) 능가하면서 10.5m로 가장 빠름.
- **최종 가우시안 수는 vanilla 2DGS보다 적음** (DBSCAN pruning 효과) — 메모리/렌더링 cost 측면 부가 이득.

### Ablation 1 — Component 누적 (Table 2)
| Added | Acc ↓ | Comp ↓ | Mean ↓ | Δ |
|---|---|---|---|---|
| 2DGS (Base) | 0.701 | 0.818 | 0.759 | — |
| + Normal Init | 0.707 | 0.803 | 0.755 | −0.004 |
| + **Normal Prior Loss** | 0.692 | 0.749 | **0.72** | **−0.035** |
| + Depth Init | 0.689 | 0.741 | 0.715 | −0.005 |
| + **Mesh Refinement** | 0.655 | 0.693 | **0.674** | **−0.041** |

→ **가장 큰 단일 기여는 Mesh Refinement (−0.041)**, 다음이 **Normal Prior Loss (−0.035)**. Depth init과 Normal init은 각각 −0.005, −0.004로 거의 무의미 (DTU 한정).

### Ablation 2 — Refinement Primitive (Table 3)
| Strategy | Mean CD ↓ |
|---|---|
| 2DGS Baseline (no refinement) | 0.759 |
| **Relaxed 3D (s_z=10⁻³, ours)** | **0.713** |
| Strict 2D (Base, no extra loss) | 0.787 ← **baseline보다 악화** |
| Strict 2D (with 2DGS regularization) | 0.756 ← baseline 수준 |

→ **Pure 2D surfel은 refinement에 너무 rigid** (mesh 표면에 묶인 surfel이 depth 축으로 drift). 작은 3차원 (10⁻³) 이 normal 미세 조정을 허용해 핵심.

## 한계 / Notes (저자 명시 + 본 노트의 비판)

### 저자가 명시
- DTU(controlled object, masked)에 한정 평가, in-the-wild/unbounded scene 미실험.
- Mesh refinement 8K iter가 다른 explicit 방법보다 시간 소요 큰 편 (+8 min).
- 4K → 8K는 의미 있지만 8K → 15K는 marginal — diminishing return.
- Future direction: depth-based regularization 강화, ADC 개선.

### 본 노트의 비판
- **DBSCAN 가정의 강함**: "true geometry = 단일 connected component" 는 DTU 단일 object에선 자연스럽지만 **multi-object scene이나 unbounded scene에선 즉시 깨짐**. Mip-NeRF 360 같은 데이터셋에 적용하면 큰 cluster 외 모든 것을 제거해 핵심 구조도 같이 날아갈 위험.
- **DBSCAN 1회 적용 (7K iter)**: 그 이후 ADC가 만드는 새 floater는 다시 안 잡힘. 주기적 적용이 더 robust할 가능성.
- **k=4, P_90 hyperparameter 민감도 미평가**: ε 결정 heuristic이 scene에 따라 얼마나 바뀌는지 ablation 없음.
- **50% center-biased sampling**: peripheral texture가 풍부한 scene (실내 wall corner 등) 에선 sub-optimal일 수 있음.
- **Depth init contribution이 거의 0 (−0.005)**: 저자는 "SfM init이 어려운 scene에선 효과적일 것" 이라 주장하지만 본 paper에선 검증 안 함. Claim에 그침.
- **Concurrent MILo와의 차별점이 약함**: 같은 Chamfer 0.68 (0.67 vs 0.68, 차이 0.01), MILo는 mesh-in-the-loop 방식. 본 paper는 time advantage가 셀링 포인트지만 RaDe-GS (11.5m, 0.68) 와 비교하면 그 우위도 약함.
- **3DGS-MCMC 같은 modern ADC와 비교 부재**: 본 논문이 해결하려는 "ADC가 spurious Gaussian을 amplify" 문제는 [[3DGS-MCMC]] 의 birth/death로도 다룰 수 있음. 직접 비교가 없어 trade-off 불명.

## 심층 분석 (Deep Analysis)

### 진짜 novel한 contribution은 무엇인가
4가지 컴포넌트 중 정말 새로운 것:

1. **L_n = 1 − N·Ñ (normal prior loss)** — 단순하지만 가장 큰 ablation 기여 (−0.035). 2DGS의 self-consistency L_c 위에 external prior를 얹은 자연스러운 확장.
2. **"Relaxed 3D" surfel for refinement** — **이 paper의 가장 일반화 가능한 insight**. 2DGS는 학습엔 좋지만 mesh refinement처럼 위치를 강제로 고정하는 단계에선 rigid함. 작은 z-extent (10⁻³) 가 normal 미세 조정 자유도를 주면서도 surface alignment 유지. **다른 2DGS 기반 mesh 방법 (RaDe-GS, GOF) 에도 적용 가능한 trick**.
3. **DBSCAN-based mid-training pruning** — 컨셉은 단순하지만 **depth-prior init이 만드는 island 제거** 라는 구체적 목적과 매칭. 다만 가정이 강함 (위 비판 참고).

다른 컴포넌트:
- **Depth init + Normal init** — Metric3Dv2 사용은 표준화된 prior 활용, 새로운 idea는 아님.
- **TSDF + marching cubes mesh extraction** — 2DGS 표준 절차.
- **SuGaR binding + Laplacian/normal loss** — SuGaR 그대로.

### "Relaxed 3D" insight의 일반성
ablation Table 3이 보여주는 강한 메시지: **"표현이 너무 정확히 표면이면 mesh refinement가 망가진다"**. 직관적으로:
- 진짜 2D primitive는 mesh 삼각형에 못 박힌 채 in-plane만 움직일 수 있어, normal 방향 미세 보정이 불가능.
- 작은 ε-extent를 주면 그 방향의 gradient가 살아 normal 조정 가능, 그러면서도 ε이 작아 표면 정렬은 유지.

이는 **"thin = good" 가 아닐 수 있다**는 더 일반적인 신호. 표면 표현의 trade-off 설계 (PGSR, GOF, 2DGS 등) 에 영향을 줄 수 있는 finding.

### Floater 측면의 의의
[[Gaussian-Splatting-Floater-Removal]] 카테고리로 보면:
- **§3 Depth/Normal prior** (Metric3Dv2 + L_n) — 잘 알려진 갈래.
- **§6 Surface-aligned** (2DGS base) — floater 설 자리 자체를 좁힘.
- **§9 Post-hoc-ish cleaning** (DBSCAN at 7K iter) — 정확히는 mid-training이지만 발상은 post-hoc clustering과 동일.

→ **세 카테고리를 결합한 사례** 라는 점이 의미 있음. 단일 메커니즘이 아니라 다층 방어. DTU 단일 object 시나리오에선 효과적이지만 unbounded scene에선 §9 가정이 깨지므로 일반화 한계.

### 시간 효율의 진짜 의미
RaDe-GS (0.68, 11.5m) vs Ours (0.67, 18.5m) — quality는 0.01 차이, 시간은 +7m. 실용적으로 "0.01 mm Chamfer를 7분 더 들여 살 가치"가 있는지가 도입 기준. **Mesh quality 절대값이 critical한 경우** (asset creation, 정밀 측정) 만 유효. NVS rendering이 목적이라면 RaDe-GS나 2DGS w/ normal prior만으로 충분.

## 관련 연구와의 위치

### vs MILo (concurrent, NeurIPS/TOG 2025)
- 둘 다 mesh-aware GS, 둘 다 DTU 0.68 vs 0.67 동률.
- MILo: "Mesh in the loop" — mesh를 학습 루프에 포함.
- 2D-SuGaR: mesh 추출 후 별도 refinement.
- 시간: MILo 35m vs 2D-SuGaR 18.5m → 2D-SuGaR가 빠르지만 quality 거의 동일.
- 디자인 철학 차이: tight integration (MILo) vs sequential decoupling (2D-SuGaR).

### vs RaDe-GS (arXiv:2406.01467)
- RaDe-GS는 **rasterized depth로 GS를 mesh-aware** 하게 만듦 (Gaussian → depth raster).
- 0.68 Chamfer, 11.5m로 거의 best Pareto 점.
- 2D-SuGaR는 +0.01 quality, +7m 비용으로 RaDe-GS를 누르는 것이 본 paper의 셀링 포인트지만 marginal.

### vs GOF (arXiv:2404.10772)
- GOF는 opacity field level-set 추출 → unbounded scene에 강함.
- DTU에선 0.74로 2D-SuGaR보다 떨어지지만 unbounded scene 강점은 2D-SuGaR가 못 다룸.

### vs 원조 SuGaR
- 원조 SuGaR는 3DGS 위에서 surface alignment loss + mesh refinement.
- 2D-SuGaR는 base를 2DGS로 바꿔 더 좋은 init geometry를 확보 + DBSCAN pruning + Relaxed 3D refinement.
- 효과: SuGaR 1.33 → 2D-SuGaR 0.67 (2× 개선).

## Wiki 컨텍스트 위치
- [[Gaussian-Splatting-Floater-Removal]] §6 (surface-aligned) 항목으로 등재됨.
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] 의 mesh-aware variant 결정 매트릭스에 후속 추가 후보.
- [[Gaussian-Splatting-Point-Augmentation]] §1.2 (mono-depth augmentation) + §0.5 (counter-thesis: 선별된 dense의 중요성) 의 사례 — DBSCAN pruning이 정확히 "depth prior가 만든 noise 점을 정제" 하는 행위.

## 실용 권장

**도입할 만한 경우**:
- Mesh 절대 품질이 critical (digital asset, 정밀 reverse engineering).
- DTU 같은 controlled object capture.
- 학습 시간 30분 이내 예산 + RTX 3090 이상 GPU.

**도입하지 말 것**:
- Unbounded outdoor scene (DBSCAN 단일 cluster 가정 깨짐).
- Multi-object scene (마찬가지).
- NVS rendering만 목적이고 mesh가 필요 없으면 — RaDe-GS / 2DGS + Mip-Splatting만으로 충분.

**부분 차용**:
- **Normal prior loss (L_n = 1 − N·Ñ)** 는 어디든 끼워 넣을 수 있음. Metric3Dv2 호출 비용만 추가하면 다른 2DGS 파이프라인에 +0.03 ~ +0.04 Chamfer 개선 기대.
- **"Relaxed 3D" surfel for binding** 은 SuGaR / mesh-binding 메커니즘 사용하는 다른 방법에도 일반화 가능.
