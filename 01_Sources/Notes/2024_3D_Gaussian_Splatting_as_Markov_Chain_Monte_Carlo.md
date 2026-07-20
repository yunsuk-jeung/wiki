---
type: paper-note
pdf: ../PDFs/2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo.pdf
arxiv: 2404.09591
venue: NeurIPS 2024
year: 2024
tags: [3DGS, densification, MCMC, SGLD, regularization, floater, init-robustness]
authors: [Shakiba Kheradmand, Daniel Rebain, Gopal Sharma, Weiwei Sun, Yang-Che Tseng, Hossam Isack, Abhishek Kar, Andrea Tagliasacchi, Kwang Moo Yi]
affiliation: [UBC, Google Research, Google DeepMind, SFU, U of Toronto]
project: https://ubc-vision.github.io/3dgs-mcmc
---

# 3D Gaussian Splatting as Markov Chain Monte Carlo

## 한 줄 요약
3DGS optimization을 **Stochastic Gradient Langevin Dynamics (SGLD) = MCMC sampling** 으로 재정식화. split/clone/prune의 휴리스틱을 **probability-preserving deterministic state transition (relocation)** 으로 대체하고, opacity + covariance eigenvalue L1 regularizer로 가우시안 수 자동 절감. **Init에 둔감, floater에 강함, random init이 SfM init과 거의 동일 성능**.

## 원리 (Principle)

### 1. 3DGS = SGLD = MCMC

핵심 관찰: **표준 SGD update에 노이즈 한 항만 더하면 SGLD 가 된다**.

- 표준 3DGS SGD: `g ← g − λ_lr · ∇E[L_total(g; I)]` (eq.4)
- SGLD: `g ← g + a · ∇log P(g) + b · ε` (eq.5)
- 둘이 같아지려면 `λ_lr = -a, b = 0` — 즉 **노이즈 없는 SGLD가 3DGS**.

→ Loss를 negative log-likelihood로 해석: `G = P ∝ exp(-L_total)` (eq.6). 학습 = 분포에서 가우시안을 sampling하는 MCMC chain.

### 2. Noise term 설계 (Section 3.3)
완전한 SGLD가 되려면 노이즈를 다시 추가:
`g ← g − λ_lr·∇E[L] + λ_noise·ε` (eq.7)

**위치 노이즈만**, opacity/scale/color에는 노이즈 X (실험상 추가 시 성능 저하):
- ε_μ = λ_lr · σ(−k(t − o)) · Σ · η, η ~ N(0, I) (eq.8)
- σ: sigmoid, k=100, t=0.005 (3DGS의 default prune threshold)
- 노이즈가 **가우시안의 anisotropic Σ 따라 모양 받음** — 좁은 가우시안은 좁게, 넓은 가우시안은 넓게 탐색.
- σ(−k(t−o)): opacity > 0.005 이면 노이즈 거의 0, dead 가우시안은 강한 노이즈. **opaque Gaussian은 안정, dead Gaussian은 탐색**.

### 3. 휴리스틱 → state transition (Section 3.4) — 핵심 기여

split/clone/prune 모두 **deterministic state transition** 으로 통합. 제약: `P(g^new) ≈ P(g^old)` — MCMC chain 안 깨지게 sample probability 보존.

**Relocation 전략** (sub-optimal한 vanilla cloning 대체):
- "Dead" 가우시안 (o < 0.005) 을 살아있는 가우시안 위치로 이동.
- N-1개 dead 가우시안을 한 live 가우시안 g_N 위치로 합치되, **rendering 결과가 동일하도록** 파라미터 조정:
  - μ^new_{1,...,N} = μ^old_N (위치 통일)
  - o^new_{1,...,N} = 1 − (N√(1 − o^old_N))  ← 합성 알파가 원본과 같도록
  - Σ^new 도 closed-form 조정 (eq.9)
- **vanilla 3DGS cloning vs 기존 corrected cloning vs 본 방법** 비교 (Fig.1): 앞 두 가지는 cloning 후 렌더된 가우시안 모양이 변함 → P 보존 X. 본 방법만 모양 보존.

**Implementation**:
- Relocation을 매 100 iter마다 실행 (training disruption 최소화).
- Target은 live 가우시안의 opacity에 비례한 multinomial sampling.
- Adam moment statistics 재설정: target (live) 것은 reset, source (dead) 것은 retain (탐색 장려).
- Gradual growth: 시작 가우시안 수에서 5%씩 늘려 cap에 도달.

### 4. Encouraging fewer Gaussians (Section 3.5)
가우시안 효율을 위해 **L1 regularization**:

L_total = (1−λ_DSSIM)·L_1 + λ_DSSIM·L_DSSIM + **λ_o·Σ|o_i|_1 + λ_Σ·Σ‖√eig_j(Σ_i)‖_1** (eq.10)

- |o_i|_1: opacity L1 — 불필요한 가우시안 자동 disappear 유도.
- √eig_j(Σ): covariance eigenvalue (= 주축 표준편차) L1 — Gaussian 부피 절감.
- λ_o = 0.01 (Deep Blending만 0.001), λ_Σ = 0.01.

### 5. Hyperparameters
- λ_noise = 5×10⁻⁴
- 위치 learning rate: 1.6e-4 → exponential decay → 1.6e-6
- 500 warmup iter 동안 relocation/growth 없음
- 100k 초기 가우시안 (random init), camera bounding box의 3배 영역에 uniform

## 결과 (Results)

### Same number of Gaussians (Table 1) — 핵심 결과
| Dataset | 3DGS Random | 3DGS SfM | **Ours Random** | **Ours SfM** |
|---|---|---|---|---|
| NeRF Synthetic | 33.42 PSNR | 33.32 | **33.80** | — |
| MipNeRF 360 | 27.89 | 29.30 | **29.72** | **29.89** |
| Tank & Temples | 21.93 | 23.67 | 24.21 | 24.29 |
| Deep Blending | 29.55 | 29.64 | 29.71 | 29.67 |
| OMMO | 28.24 | 28.83 | **29.31** | 29.52 |

**Init 무관성** — MipNeRF360에서 Ours Random 29.72 vs Ours SfM 29.89 (Δ=0.17). 3DGS는 Random 27.89 vs SfM 29.30 (Δ=1.41). **Init 의존도 거의 제거**.

### Init robustness (Table 2)
3× → 1× camera extent (init 영역 좁힘):
- 3DGS: 27.89 → **22.72** (PSNR -5.17, 큰 손상)
- Ours: 29.72 → 29.64 (-0.08, 거의 무영향)

→ 본 위키 [[Gaussian-Splatting-Point-Augmentation]] §0.5 의 "MCMC는 init에 둔감" thesis의 직접 정량 근거.

### Ablation (Table 3, MipNeRF 360 random)
| Config | PSNR | LPIPS |
|---|---|---|
| 3DGS (baseline) | 27.89 | 0.26 |
| 3DGS + our L_total regularizer | 23.84 | 0.33 ← vanilla에는 우리 regularizer가 **해롭다** |
| Ours w/ L_orig (no regularizer) | 23.90 | 0.42 ← regularizer가 필수 |
| Ours λ_noise=0 (no noise) | 27.41 | 0.26 ← 노이즈가 핵심 |
| Ours noise on ALL params | 29.11 | 0.24 |
| **Ours full** | **29.72** | **0.19** |

→ **각 컴포넌트가 분리 시 모두 손해**. SGLD 노이즈, relocation, L1 regularizer 셋이 함께 있어야만 작동.

### Limited budget (Fig.3)
가우시안 수를 100K~2M로 제한했을 때 **budget이 작을수록 3DGS 대비 PSNR gap이 커짐**. 적은 가우시안으로 더 좋은 품질 — 메모리 / 모바일 배포에 유리.

### Timing (Table 4)
- 1M 가우시안 단일 iter: ours 80ms vs 3DGS 76ms (≈5% overhead, torch.multinomial 사용 — CUDA 구현 시 더 단축 가능).
- 같은 PSNR 31.7 도달 시간: 3DGS 25min vs Ours (300K cap) **21min** (가우시안 cap을 낮춰 학습 단축).
- 독립 구현 (저자 인용 [45], 즉 gsplat 통합): **training time 20% 감소, memory 65% 감소** 보고.

## 한계 / Notes (저자 명시 + 본 노트의 비판)

### 저자 명시
- torch.multinomial resampling은 CUDA 미최적화 — 5% overhead 잔존.
- Bulo et al.의 error-based densification은 orthogonal — 본 방법과 결합 가능, future work.
- 다른 모든 파라미터 (opacity, scale, color) 에 노이즈 추가하면 약간 손해 (Table 3: 29.11 vs full 29.72) — 노이즈는 **위치에만** 적용해야 함.

### 본 노트의 비판
- **휴리스틱 hyperparameter 일부 잔존**: 100 iter마다 relocation, 5% growth, k=100 sigmoid, t=0.005 prune threshold — "휴리스틱 제거" 라 했지만 SGLD 수렴 보장과 분리된 magic number들이 여전.
- **`P(g^new) ≈ P(g^old)` 가 정확 등식 아님** — 본문 인정 ("approximately preserves sample probability"). MCMC chain의 detailed balance 가정이 깨질 수 있으나 100 iter 주기로 minimal disturbance 라고 주장. Formal MCMC guarantee 없음.
- **Cloning만 다룸, split은?** — vanilla 3DGS의 split (큰 가우시안 → 작은 두 개) 는 본 framework에서 어떻게 다뤄지는지 명시 부족. "Relocation" 으로 통합되었다고 하지만 split-style 분해의 직접 대체는 안 보임. 그냥 L1 regularizer + relocation 결합으로 우회.
- **L1 regularizer가 vanilla 3DGS와는 호환 안 됨** (Table 3에서 명확) — 즉 본 방법은 **분리 도입 불가**한 패키지 deal. AbsGS/Pixel-GS 같은 다른 densifier와 결합 안 됨 → [[3DGUT]] 통합에서 MCMC만 정식 호환되는 이유와 직결.
- **NeRF Synthetic은 작은 폭** (33.42 → 33.80, Δ=0.38) — saturated regime이라 본 방법 이점 적음. 큰 효과는 unbounded scene (MipNeRF 360, OMMO) 에서.

## 심층 분석 (Deep Analysis)

### 진짜 novel한 contribution
1. **SGD = SGLD 관찰**: 수학적으로 자명하지만 3DGS에 적용한 사람이 없었음. 이론적 framing의 sleek함.
2. **Relocation의 exact closed-form** (eq.9): cloning 후 렌더가 동일하도록 opacity/covariance를 푸는 공식 — 단순한 휴리스틱 cloning과 결정적으로 다름 (Fig.1). **이 부분이 본 paper 가장 정밀한 기술 기여**.
3. **Noise scheduling**: σ(−k(t−o))·Σ — opacity-gated, covariance-shaped. Detail이 작아 보이지만 ablation에서 노이즈 없으면 -2.31 PSNR.
4. **L1 on covariance eigenvalues**: opacity L1만이 아니라 **Σ의 eigenvalue L1** 까지 추가. 부피 절감 + 효율적 사용.

### 왜 init에 둔감한가
SGLD가 본질적으로 **분포 전체를 sample**하므로 시작점이 어디든 충분히 chain을 돌리면 같은 stationary distribution. Vanilla 3DGS는 deterministic SGD라 local minimum 의존성 큼. MCMC framing이 진정한 차이.

### Floater 자연 도태 메커니즘
- Floater = likelihood 낮은 위치의 가우시안
- L1 opacity regularizer가 자체 압력
- Noise term이 floater를 "흔들어" 적절한 위치로 이동 시도
- Relocation이 dead가 된 floater를 의미 있는 위치로 재배치
- → [[Gaussian-Splatting-Floater-Removal]] §2.2 의 대표 기법인 이유.

### gsplat / [[3DGUT]] 호환의 의미
gsplat에 MCMCStrategy 로 정식 통합, 3DGUT mode가 **MCMC만 호환** (다른 densifier 미지원). 본 paper의 패키지 deal 성격 (regularizer + relocation + noise 셋이 묶여야 함) 이 이유. AbsGS 같은 gradient-criterion densifier는 본 framework와 분리 가능한 plug-in이 아님.

### 한계의 실용적 의미
- **고품질 mesh 추출 목적이면 별도** ([[2D-SuGaR]], GOF 등) 결합 어려움 — 표면 정렬 손실은 본 framework와 호환 미검증.
- **Sparse-view 시나리오는 본 paper에서 미검증** — SparseGS의 SDS 같은 unseen view supervision과 결합되었을 때 효과 불명.
- **광각/fisheye 시나리오** 에선 3DGUT mode와 결합이 유일한 호환 densifier라는 점 자체가 큰 advantage.

## 관련 연구와의 위치

| 비교 대상 | 차이 |
|---|---|
| **Vanilla 3DGS** | ADC 휴리스틱 (split/clone/prune) → MCMC state transition 으로 대체 |
| **AbsGS / Pixel-GS** | gradient criterion 수정. orthogonal axis — 본 방법은 sampling framework 자체 변경. **호환 불가**. |
| **Mini-Splatting** | depth reinit + simplification. 가우시안 수 절감 목적은 비슷, 메커니즘 다름. |
| **Taming-3DGS** | score-based + budget control. 본 방법은 SGLD + L1 regularizer로 자동 budget. |
| **Bulo et al. (concurrent)** | error-based densification. 본 paper가 orthogonal로 인정, future work으로 combination 제안. |
| **EDGS** | densification 제거 + dense init. 본 paper는 densification 자체 유지하되 framework 변경. |

## Wiki 컨텍스트 위치
- [[Gaussian-Splatting-Floater-Removal]] §2.2 (확률론적 재해석) — 대표 entry
- [[Gaussian-Splatting-Densification-in-Nerfstudio]] §Tier 1a — `splatfacto-mcmc` 정식 method
- [[Gaussian-Splatting-Point-Augmentation]] §0.5 — "init에 둔감" thesis의 정량 근거 (Table 2 ablation)
- [[3DGUT]] — 광각/fisheye/rolling shutter mode와 유일하게 호환되는 densifier
- [[Gaussian Splatting Rasterizers]] — gsplat의 `MCMCStrategy`로 통합
- [Role and Relationship of Init and Densification](2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md) — Finding #3에서 MCMC가 init 품질에 둔감하다는 후속 정량 확인

## 실용 권장

**도입 즉시 권장 시나리오**:
- 새 GS 프로젝트 시작 — vanilla 3DGS의 휴리스틱 튜닝 시간 절감.
- Init이 sparse하거나 random init만 가능 (SfM 빈약).
- 가우시안 수 제약 (메모리, 모바일).
- 광각/fisheye/rolling shutter ([[3DGUT]] mode 필수 시) — 유일 호환 densifier.
- Floater 빈발 환경.

**도입 보류**:
- Vanilla 3DGS 결과를 micro-level 정확히 재현해야 하는 baseline 비교.
- AbsGS / Pixel-GS / Mini-Splatting 등 다른 densifier trick 조합이 이미 sweep되어 있는 setup — 본 방법은 그것들과 호환 X, 처음부터 재튜닝 필요.
- Mesh 품질이 critical하고 2DGS/SuGaR/GOF 결합이 필요한 경우 — 호환성 검증 안 됨.

**튜닝 priority**:
1. `cap_max` (최대 가우시안 수) — quality/메모리 trade-off의 1번 knob.
2. λ_noise (default 5×10⁻⁴) — scene에 따라 조정.
3. λ_o, λ_Σ — Deep Blending류 작은 scene이면 λ_o 낮춤.
4. Relocation 주기 (default 100 iter) — 거의 robust.
