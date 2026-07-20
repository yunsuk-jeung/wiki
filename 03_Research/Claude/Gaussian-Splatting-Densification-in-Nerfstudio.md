---
title: Densification Improvements in gsplat + Nerfstudio
type: research
status: draft
author: Claude
date: 2026-05-27
tags: [3DGS, densification, nerfstudio, gsplat, plugin, splatfacto]
---

# Densification Improvements in gsplat + Nerfstudio

> **Scope**: gsplat 백엔드를 쓰는 Nerfstudio (splatfacto 계열) 환경에서 **densification
> 품질을 개선** 하는 기법들의 실용 정리. 우선순위는 **(a) gsplat 호환 + (b) 공개 코드
> 보유** — 즉 "오늘 바로 시도 가능" 한 것부터. 부가로 **(c) [[3DGUT]] (NVIDIA) 호환
> 가능성** 도 각 Tier마다 명시 — 광각/fisheye/rolling-shutter 시나리오에서 3DGUT으로
> 마이그레이션할 때 어떤 densifier가 따라갈 수 있는지.
>
> 관련 wiki: [[Gaussian Splatting Rasterizers]] (vanilla vs gsplat),
> [[3DGUT]] (NVIDIA의 UT 기반 rasterizer, 광각/distorted 카메라),
> [[Gaussian-Splatting-Floater-Removal]] §2 (densification 개선 카테고리),
> [[Gaussian-Splatting-Point-Augmentation]] §3 (training-time densification control).

---

## 0. 왜 densification 개선이 결정적인가

3DGS의 photometric quality, floater 양, GPU memory, 학습 시간 모두 **adaptive density
control (ADC) 의 split/clone/prune 정책** 에 직접 좌우된다. Init 양보다 ADC가 더 결정적이라는
정량 근거는 ["Role and Relationship of Init and Densification"
(arXiv:2603.20714)](../../01_Sources/Notes/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md) 에서 — MCMC/IDHFR
densifier는 init 품질에 거의 둔감한 반면, default ADC는 매우 민감.

→ gsplat + Nerfstudio 사용자가 단일 변경으로 가장 큰 효과를 보는 지점이 densifier 교체.

---

## Tier 1 — Drop-in (CLI 플래그 또는 config 한 줄)

추가 코드 없음. Nerfstudio 표준 명령어로 켤 수 있는 것.

### 1a. `splatfacto-mcmc` — 3DGS-MCMC 정식 method

```bash
ns-train splatfacto-mcmc --data <dataset>
```

- **출처**: Kheradmand et al., **NeurIPS 2024**, arXiv:2404.09591.
- **원리**: split/clone/prune을 **MCMC sampling의 relocation/birth/death** 로 재정식화.
  Likelihood 낮은 샘플 자연 도태 → floater 감소, init 품질에 둔감.
- **코드**: [gsplat의 `MCMCStrategy`](https://github.com/nerfstudio-project/gsplat/blob/main/gsplat/strategy/mcmc.py),
  Nerfstudio의 [splatfacto_mcmc](https://github.com/nerfstudio-project/nerfstudio/blob/main/nerfstudio/models/splatfacto.py)
  로 통합.
- **튜닝**: `cap_max` (최대 가우시안 수) 가 핵심 knob. 메모리/품질 trade-off.
- **권장**: **첫 번째 시도**. 단일 옵션 변경 대비 ROI 가장 큼.

### 1b. AbsGS — `absgrad=True`

- **출처**: Ye et al., arXiv:2404.10484.
- **원리**: ADC의 grow 기준을 mean gradient → **absolute gradient** 로 변경. 부호 상쇄로
  인한 under-densification 완화.
- **gsplat 통합**: `DefaultStrategy(absgrad=True)`. splatfacto config에서 `pipeline.model.strategy.absgrad=True`.
- **주의**: 더 공격적이므로 `grow_grad2d_threshold` 를 vanilla보다 약간 올려야 비슷한
  가우시안 수 유지.

### 1c. Mip-Splatting — `antialiased=True`

- **출처**: Yu et al., CVPR 2024, arXiv:2311.16493.
- **원리**: 3D smoothing filter로 가우시안 최소 frequency를 Nyquist에 묶음.
  Densification 직접 변경은 아니지만 **작은 floater (under-sampled aliasing) 통계적 감소**
  → ADC 안정성 향상.
- **gsplat**: `rasterization(..., antialiased=True)`. Nerfstudio splatfacto 기본 활성화
  여부는 버전 의존 — 확인 후 명시적 켜기.
- **주의**: 잎/철망 같은 얇은 구조에선 detail이 뭉개질 수 있음.

### 1d. Default Strategy hyperparam sweep

`DefaultStrategy` 가 노출하는 knob (gsplat 0.1.x 기준):

| Param | 효과 |
|---|---|
| `grow_grad2d` | split 기준 (낮추면 공격적) |
| `grow_scale3d` | clone vs split 결정 scale 임계 |
| `prune_opa` | opacity prune 기준 (높이면 공격적 prune) |
| `reset_opa_every` | opacity reset 주기 (짧을수록 floater 청소 잦음) |
| `refine_start_iter`, `refine_stop_iter`, `refine_every` | densification 윈도우 |

→ MCMC 안 쓰는 경우라도 위 5개 sweep이 가장 직접적 개선. Scene별 의존성 큼.

---

## Tier 2 — Nerfstudio 플러그인 (`pip install` 또는 method-template)

Custom 코드 거의 없이 method 등록만 하면 됨.

### 2a. DN-Splatter — depth + normal prior

- **출처**: Turkulainen et al., WACV 2025. [arXiv:2403.17822](https://arxiv.org/abs/2403.17822).
- **원리**: sensor/monocular depth + monocular normal prior를 학습 손실에 통합.
  Densification 자체는 vanilla지만 **prior가 잘못된 split을 억제** 해 결과적으로 floater 감소.
- **공식 코드**: [maturk/dn-splatter](https://github.com/maturk/dn-splatter) — Nerfstudio
  method로 등록됨 (`ns-train dn-splatter`).
- **권장**: RGB-D 환경 또는 실내 textureless scene에서 큰 효과.

### 2b. Splatfacto-W (in-the-wild)

- **원리**: appearance embedding으로 photometric inconsistency 흡수. Densification 자체보단 ADC 안정성 향상 (transient distractor가 outlier split을 trigger하는 것 방지).
- **코드**: Nerfstudio 정식 method. `ns-train splatfacto-w-light` 또는 full version.
- **권장**: 야외/in-the-wild 데이터, 조명/사람 변화 있을 때.

### 2c. SpotLessSplats

- **출처**: Sabour et al., ACM TOG, arXiv:2406.20055.
- **원리**: pre-trained feature + robust mask로 transient pixel을 학습에서 제외.
  Floater 원인의 하나인 distractor를 ADC가 fitting 못하게 막음.
- **공식 코드**: [lilygoli/SpotLessSplats](https://github.com/lilygoli/SpotLessSplats) —
  Nerfstudio plugin 형태로 제공.
- **권장**: in-the-wild + 사람/차 등 움직이는 객체 환경.

### 2d. Splatfacto-big

- 큰 scene용 hyperparam preconfigure (init Gaussian 수, refinement 윈도우 등).
- 메모리 충분하면 대형 scene에서 detail 누락 줄임.
- 정식 method.

---

## Tier 3 — 공개 코드 있음, gsplat strategy로 light 통합 필요

이 tier부터는 Python 1~수십 줄 정도 작성이 필요. gsplat의 `Strategy` 인터페이스가
`step_pre_backward`, `step_post_backward` hook을 노출해 custom densifier를 끼우기 비교적 쉬움.

### 3a. Trim 3DGS

- **출처**: arXiv:2406.07499.
- **원리**: Geometry 부합도 낮은 가우시안을 학습 중 trim. 단순 opacity prune보다 정교
  (visibility, normal 일관성 등 다중 기준).
- **공식 코드**: [YuxueYang1204/TrimGS](https://github.com/YuxueYang1204/TrimGS) —
  vanilla rasterizer 기준이라 gsplat 어댑트 필요.
- **통합 비용**: `Strategy` subclass에 trim 로직 1~2 함수 작성.

### 3b. Mini-Splatting

- **출처**: arXiv:2403.14166.
- **원리**: **Depth-based reinitialization + simplification** 으로 가우시안 수 자체를
  줄이면서 품질 유지. 메모리 절감.
- **공식 코드**: [fatPeter/mini-splatting](https://github.com/fatPeter/mini-splatting)
  (PyTorch).
- **통합 비용**: reinit 단계가 ADC와 충돌하지 않게 schedule 조정 필요.

### 3c. Taming-3DGS

- **출처**: SIGGRAPH Asia 2024.
- **원리**: **Score-based densification + budget 제한**. 가우시안 수 한도 안에서 가장
  의미 있는 곳에 집중.
- **공식 코드**: [humansensinglab/taming-3dgs](https://github.com/humansensinglab/taming-3dgs).
- **통합 비용**: score 계산이 forward pass 의존 → gsplat strategy의 backward hook과 조율.

### 3d. Pixel-GS

- **출처**: arXiv:2403.15530.
- **원리**: view-space gradient를 **픽셀 영역으로 가중**. 화면 작은 가우시안의 split 보수화.
  AbsGS와 다른 축 (사상은 비슷한 문제 해결).
- **공식 코드**: [zhengzhang01/Pixel-GS](https://github.com/zhengzhang01/Pixel-GS).
- **통합 비용**: gradient weighting을 strategy 내부에서 적용.

### 3e. DropGaussian

- **출처**: CVPR 2025, arXiv:2504.00773.
- **원리**: 학습 중 일부 가우시안 **stochastic drop** — dropout-style regularization. Sparse-view
  일반화 + floater 감소.
- **코드 공개**: 확인 필요. 단순 mask multiplication 패턴이라 직접 구현 1~2시간.

---

## Tier 4 — Sparse-view 특화 (RGB-D / 일반 NVS 아닌 시나리오 한정)

### 4a. SparseGS

- **출처**: 3DV 2025, arXiv:2312.00206.
- **원리**: **Mode-depth vs alpha-depth bimodality** 기반 floater pruning (가장 명시적인
  floater-specific densification 제어) + SDS unseen viewpoint regularization.
- **공식 코드**: [ForMyCat/SparseGS](https://github.com/ForMyCat/SparseGS) — vanilla
  rasterizer 기반.
- **통합 비용**: bimodality pruning 로직만 gsplat strategy로 포팅하면 부분 효과.
  SDS 부분은 diffusion 모델 호출이라 별도.
- **자세히**: [paper note](../../01_Sources/Notes/2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.md).

---

## 권장 도입 순서 (실용 스택)

1. **Baseline 교체**: `ns-train splatfacto-mcmc` — Tier 1a. 즉시 효과.
2. **옵션 두 줄 추가**: `antialiased=True`, `absgrad=True` (MCMC와 충돌 없는 한). Tier 1b/1c.
3. **Scene별 hyperparam sweep**: grow/prune threshold, reset_opa 주기. Tier 1d.
4. **표면 품질 critical** 이면 **DN-Splatter** plugin 추가. Tier 2a.
5. **In-the-wild / transient distractor** 있으면 SplatfactoW + SpotLessSplats. Tier 2b/2c.
6. **메모리 압박** 이면 Mini-Splatting 또는 Taming-3DGS 패턴 차용. Tier 3b/3c.
7. **Sparse-view 시나리오** 면 SparseGS bimodality pruning 포팅. Tier 4a.

스택의 핵심은 **Tier 1만으로도 vanilla 대비 큰 폭 개선**. Tier 3~4는 명확한 문제 진단 후 도입.

---

## 흔히 빠지는 함정

### MCMC + 기존 opacity reset 중복
MCMC는 자체 death 메커니즘이 있어 opacity reset이 중복 작용 → over-pruning 위험. `splatfacto-mcmc`
default는 reset 비활성. 직접 strategy 조합 시 `reset_opa_every=None` 확인.

### AbsGS + 낮은 grow threshold = 메모리 폭발
AbsGS는 더 많은 split을 trigger. vanilla 기준의 `grow_grad2d` 임계치를 그대로 두면
가우시안 수 폭발. **임계치를 1.5~2× 정도 올린 상태에서 시작** 권장.

### DN-Splatter sensor depth 의존성
Monocular fallback도 되지만 sensor depth가 있을 때 효과가 훨씬 큼. RGB-D 환경이 아니면
ROI 제한적 — 그 경우는 Metric3Dv2 같은 별도 mono-depth pipeline 필요 (DN-Splatter는 자동
호출 안 함).

### Mip-Splatting + 얇은 구조 detail 손실
3D smoothing filter가 잎/철망 등 얇은 표면을 뭉갬. 그 시나리오에선 `antialiased=False` 또는
filter size를 줄이는 방향.

### Splatfacto-big의 cap_max
큰 scene에서 cap이 부족하면 자동 stop. 메모리 충분하면 cap 늘려 detail 회복 가능.

### gsplat vs vanilla checkpoint 미세 차이
[[Gaussian Splatting Rasterizers]] §5 참고. Published 3DGS baseline 정확 재현이 필요한
실험은 gsplat 결과 그대로 비교하면 ±0.1 PSNR 차이로 인한 오해석 위험.

---

## 3DGUT 호환성 매트릭스

**정정 (2026-05-27)**: 이전 버전은 "3DGUT은 gsplat과 별개 백엔드" 라고 잘못 적었음.
실제로는 **2025-04부터 NVIDIA가 협업해 gsplat의 한 모드로 정식 통합**됨. 자세히는
[[3DGUT]] 페이지 참고.

활성화: `gsplat.rasterization(..., with_ut=True, with_eval3d=True)`. 학습 entry:
```bash
python gsplat/examples/simple_trainer.py mcmc --with_ut --with_eval3d ...
```

### 결정적 제약: **MCMC densification 만 호환**

gsplat 공식 문서 명시: *"only support MCMC densification strategy for 3DGUT"*.
즉 3DGUT 모드를 켜는 순간 `MCMCStrategy` 이외의 densifier (DefaultStrategy, AbsGS,
Mip-Splatting의 antialiased filter 등) 는 사용 불가.

### Tier별 호환성

| Tier | 기법 | gsplat default | gsplat + 3DGUT mode |
|---|---|---|---|
| 1a | 3DGS-MCMC (`MCMCStrategy`) | ✓ 정식 | **✓ 정식** — 3DGUT의 유일한 정식 densifier |
| 1b | AbsGS (`absgrad=True`) | ✓ 옵션 | ✗ **공식 미지원**. UT가 Jacobian-free라 gradient 정의 자체가 달라질 가능성 (확인 필요). |
| 1c | Mip-Splatting (`antialiased=True`) | ✓ 옵션 | △ 공식 미지원이지만 UT 자체가 sub-pixel 정확도를 일부 해결 — 중복일 수 있음. |
| 1d | Hyperparam sweep | ✓ | ✓ 가능 (MCMC strategy knob에 한정) |
| 2a | DN-Splatter (depth+normal) | ✓ plugin | △ **loss-level addition** 이라 renderer-agnostic. gsplat MCMC + 3DGUT mode 위에 손실만 추가하면 원리적으로 가능. Nerfstudio plugin이 3DGUT 옵션을 그대로 전달하는지 확인 필요. |
| 2b | SplatfactoW | ✓ method | △ Nerfstudio 종속 — splatfacto가 with_ut 노출해야 가능 |
| 2c | SpotLessSplats | ✓ plugin | △ feature/mask 기반 renderer-agnostic. 단 학습 strategy를 MCMC 만으로 한정해야. |
| 2d | Splatfacto-big | ✓ method | ✗ DefaultStrategy 의존 → 3DGUT mode에서 사용 불가 |
| 3a | Trim 3DGS | ○ (포팅) | ✗ DefaultStrategy 기반 trim logic — 3DGUT는 MCMC만 |
| 3b | Mini-Splatting | ○ (포팅) | ✗ default densification 의존 |
| 3c | Taming-3DGS | ○ (포팅) | ✗ score-based default densification 의존 |
| 3d | Pixel-GS | ○ (포팅) | ✗ gradient weighting이 default ADC와 묶임 |
| 3e | DropGaussian | ○ (1~2시간) | △ mask multiplication 패턴은 renderer-agnostic. MCMC strategy 위에 dropout layer 추가하는 식이면 가능. |
| 4a | SparseGS bimodality pruning | ○ (포팅) | △ mode/alpha-depth 계산이 forward 의존 — 3DGUT의 alpha-blended depth 출력이 동일하면 작동 |

**범례**: ✓ 바로 사용, ○ 포팅 필요, △ 손실/마스크 layer로 결합 가능 (검증 필요), ✗ 비호환.

### "광각/fisheye/rolling shutter" 시나리오 = 3DGUT + MCMC 거의 강제

- gsplat 안에 3DGUT mode 가 있다 → **별도 코드베이스 마이그레이션 불필요**.
- 단 **DefaultStrategy 계열 trick (AbsGS, Mip-Splatting filter, Mini-Splatting,
  Taming, Pixel-GS, Trim 3DGS) 은 모두 사용 불가**.
- MCMC 의 birth/death 가 이미 floater에 강하고 init 품질에 둔감하므로 큰 손실은 아님
  ([[Gaussian-Splatting-Floater-Removal]] §2.2 참조). 다만 detail / 메모리 trade-off
  를 다른 trick으로 조정하던 사람은 sweep을 다시 짜야 함.
- Loss-level addition (DN-Splatter, SpotLessSplats) 은 renderer-agnostic이라 함께
  사용 가능 — 검증된 통합 사례는 적지만 패치 부담 작음.

### Nerfstudio splatfacto 측 상태 (2026-05 시점)

gsplat에는 통합되었으나 **Nerfstudio의 `splatfacto` / `splatfacto-mcmc` 는 아직
`with_ut` / `with_eval3d` 를 노출하지 않음** (코드 검색 결과 매칭 0건, 2026-05-27).

현재 두 가지 진입 경로:

1. **gsplat 자체 예제 사용**: `python gsplat/examples/simple_trainer.py mcmc --with_ut
   --with_eval3d ...`. Nerfstudio CLI 안 쓰고 데이터셋만 호환 포맷으로 준비.
2. **splatfacto에 패치**: `splatfacto.py` 의 `rasterization()` 호출에 `with_ut=True,
   with_eval3d=True` 인자를 추가하는 수 줄 수정. Nerfstudio가 backend gsplat을 그대로
   쓰므로 실제로 동작은 함.

향후 Nerfstudio가 정식 노출할 가능성 큼 — PR/issue 추적 가치.

---

## 위키 참조

- [[Gaussian Splatting Rasterizers]] — gsplat vs vanilla 본체 비교
- [[3DGUT]] — NVIDIA Unscented Transform 기반 rasterizer, 광각/fisheye/rolling shutter
- [[Gaussian-Splatting-Floater-Removal]] §2 — densification 개선 카테고리 전반
- [[Gaussian-Splatting-Point-Augmentation]] §3 — training-time densification control
  / §0.5 (counter-thesis: 양보다 분포 정합성) / §4 (densification replacement)
- [Role and Relationship of Init and Densification](../../01_Sources/Notes/2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md)
  — MCMC가 init에 둔감하다는 정량 근거 (Finding #3)

---

## Verification

미수행 (status: draft). 1차 점검 대상:

- Nerfstudio method 이름 (`splatfacto-mcmc`, `splatfacto-w`, `splatfacto-big`, `dn-splatter`)
  은 Nerfstudio 버전 (v1.1+ 기준 메모리) 의존. 실제 환경에서 `ns-train -h` 로 cross-check 권장.
- gsplat Strategy API 이름 (`DefaultStrategy`, `MCMCStrategy`, `absgrad`, `cap_max`)
  은 gsplat 0.1.x 기준. 최신 버전에서 이름 변경 가능성 있음.
- SpotLessSplats / Trim 3DGS / Pixel-GS / Mini-Splatting 의 nerfstudio integration 상태는
  메모리 기반 — 공식 README 직접 확인 필요. 일부는 아직 fork 단계일 수 있음.
- DropGaussian 공식 코드 공개 여부 확인 필요.
