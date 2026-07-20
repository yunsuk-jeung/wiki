---
type: paper-note
pdf: ../PDFs/2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.pdf
venue: IEEE RA-L 2019 (DOI 10.1109/LRA.2019.2961227)
year: 2019
tags: [SLAM, VIO, visual-inertial, marginalization, non-linear-factor-recovery, preintegration, Basalt]
---

# Visual-Inertial Mapping with Non-Linear Factor Recovery

> Usenko, Demmel, Schubert, Stückler, Cremers. IEEE RA-L 2019. 오픈소스 **Basalt**의 근간.
> 상위 개념: [[SLAM]] (VIO / VI-SLAM). 코드: <https://vision.in.tum.de/research/vslam/basalt>

## 한 줄 요약
전역 일관 VI 매핑을 **2-layer**로 분리: (1) 고프레임 **VIO(fixed-lag smoothing)** 가
정보를 축적하고 marginalization prior로 응축, (2) 그 dense prior를 **Non-Linear Factor
Recovery(NFR)** 로 희소한 비선형 factor(상대자세·roll-pitch)로 무손실 변환해 저프레임
**키프레임 BA + loop closure** 에 전달. roll-pitch factor가 중력 정렬을 관측 가능하게 만들어
gravity-aligned 전역 지도를 얻는다. 핵심 기여 = **prior→희소 factor 변환의 폐형해(Eq 21)**.

## 동기
- 순진한 "전 프레임 BA+IMU"는 파라미터 폭발. 키프레임만 쓰면 **키프레임 간 시간 간격이 커
  preintegrated IMU가 노이즈 누적으로 무의미**(수 초 후 정보 소멸). → 두 층으로 분리해
  고프레임에서 정보 모으고 저프레임에 압축 전달.

## 원리 (Principle) — 수식 유도

### Preliminaries
- 회전 좌증분 $\mathbf R\oplus\boldsymbol\xi=\mathrm{Exp}(\boldsymbol\xi)\mathbf R$,
  차 $\mathbf R_1\ominus\mathbf R_2=\mathrm{Log}(\mathbf R_1\mathbf R_2^\top)$. 다양체 Jacobian
  $\mathbf J_{\mathbf r}=\lim_{\boldsymbol\xi\to0}[\mathbf r(\mathbf s\oplus\boldsymbol\xi)\ominus\mathbf r(\mathbf s)]/\boldsymbol\xi$ (Eq 1).
- **Gauss-Newton (Eq 2–4)**: $E=\tfrac12\mathbf r^\top\mathbf W\mathbf r$, 선형화
  $\mathbf r(\mathbf s\oplus\boldsymbol\xi)\approx\mathbf r+\mathbf J\boldsymbol\xi$ 대입 →
  $E=E(\mathbf s)+\boldsymbol\xi^\top\mathbf J^\top\mathbf W\mathbf r+\tfrac12\boldsymbol\xi^\top\mathbf J^\top\mathbf W\mathbf J\boldsymbol\xi$,
  $\partial_\xi E=0\Rightarrow \boldsymbol\xi^\*=-(\mathbf J^\top\mathbf W\mathbf J)^{-1}\mathbf J^\top\mathbf W\mathbf r$.

### VIO 층
- **KLT/LSSD (Eq 5)**: $r_i=\dfrac{I_{t+1}(\mathbf T\mathbf x_i)}{\bar I_{t+1}}-\dfrac{I_t(\mathbf x_i)}{\bar I_t}$,
  패치 평균 정규화로 곱셈적 노출변화 상쇄, warp $\mathbf T\in SE(2)$.
- **Bearing의 stereographic 매개화 (Eq 7)** — 남극 $\mathbf S=(0,0,-1)$ 에서 사영. ray
  $\mathbf P(t)=(tu,tv,t-1)$, $\|\mathbf P\|^2=1$ →
  $t^2(u^2+v^2+1)-2t=0$ → $t=\eta=\tfrac{2}{1+u^2+v^2}$.
  $$\ (x,y,z)=(\eta u,\ \eta v,\ \eta-1),\quad \eta=\tfrac{2}{1+u^2+v^2}$$
  단위벡터 확인: $\eta^2(u^2+v^2+1)-2\eta+1=2\eta-2\eta+1=1$. 삼각함수 없이 저렴, 표현불가
  방향은 사영극 하나뿐.
- **역거리 재투영 (Eq 8–9)**: $\mathbf r_{it}=\mathbf z_{it}-\pi_{c(t)}(\mathbf T_t^{-1}\mathbf T_{h(i)}\mathbf q_i)$,
  $\mathbf q_i=(x,y,z,d)^\top$ (앞 3=단위 bearing, $d$=역거리). 동차 $(\mathbf b;d)\sim(\mathbf b/d;1)=(\mathbf X;1)$.
  투영이 **스케일 불변**이라 정규화 불필요 → $d\approx0$(무한원점)도 폭발 없이 안정.
- **IMU preintegration 잔차 (Eq 10–12)** (Forster [8]):
  $\mathbf r_{\Delta R}=\mathrm{Log}(\Delta\tilde{\mathbf R}\mathbf R_j^\top\mathbf R_i)$,
  $\mathbf r_{\Delta v}=\mathbf R_i^\top(\mathbf v_j-\mathbf v_i-\mathbf g\Delta t)-\Delta\tilde{\mathbf v}$,
  $\mathbf r_{\Delta p}=\mathbf R_i^\top(\mathbf p_j-\mathbf p_i-\mathbf v_i\Delta t-\tfrac12\mathbf g\Delta t^2)-\Delta\tilde{\mathbf p}$.
  공분산 $\Sigma_{ij}$ 재귀 전파. *(인쇄본 Eq 12는 $-\mathbf v_i\Delta t$ 누락으로 보임 — 표준 형태로 보정 기재.)*
- **Marginalization = Schur 보수 (Eq 14–16)**: $\boldsymbol\xi=[\boldsymbol\xi_\alpha;\boldsymbol\xi_\beta]$,
  $\partial_{\xi_\beta}E=0\Rightarrow\boldsymbol\xi_\beta=-\mathbf H_{\beta\beta}^{-1}(\mathbf H_{\beta\alpha}\boldsymbol\xi_\alpha+\mathbf b_\beta)$
  대입 →
  $$\mathbf H_{\alpha\alpha}^{m}=\mathbf H_{\alpha\alpha}-\mathbf H_{\alpha\beta}\mathbf H_{\beta\beta}^{-1}\mathbf H_{\beta\alpha},\quad
  \mathbf b_\alpha^{m}=\mathbf b_\alpha-\mathbf H_{\alpha\beta}\mathbf H_{\beta\beta}^{-1}\mathbf b_\beta$$
  **First-Estimate Jacobians(FEJ)**: prior 편입 변수의 선형화점 고정 → 관측 불가 영공간(전역 yaw/위치) 보존.

### Mapping 층 — NFR (핵심)
- **두 가우시안 [[Kullback-Leibler Divergence|KLD]] (Eq 18)** 유도: $p=\mathcal N(\boldsymbol\mu_o,\Sigma_o)$,
  $p_a=\mathcal N(\boldsymbol\mu_a,\mathbf H_a^{-1})$. 표준 KLD에서 $\Sigma_a^{-1}=\mathbf H_a$,
  $\ln\det\Sigma_a=-\ln\det\mathbf H_a$, 상수 흡수 →
  $$D_{KL}=\tfrac12\big(\langle\mathbf H_a,\Sigma_o\rangle-\log\det(\mathbf H_a\Sigma_o)+\|\mathbf H_a^{1/2}(\boldsymbol\mu_a-\boldsymbol\mu_o)\|^2-d\big)$$
- pseudo-measurement $\mathbf z_i$ 를 $\mathbf r_i(\boldsymbol\mu_o,\mathbf z_i)=0$ 로 잡아
  $\boldsymbol\mu_a=\boldsymbol\mu_o$ → **평균항 소멸**.
- **정보행렬 폐형해 (Eq 19–21)**: $\mathbf H_a=\mathbf J_r^\top\mathbf H_r\mathbf J_r$,
  $\mathbf H_r=\mathrm{blkdiag}(\mathbf H_i)$. $\mathbf A\equiv\mathbf J_r\Sigma_o\mathbf J_r^\top$ 로
  $\langle\mathbf J_r^\top\mathbf H_r\mathbf J_r,\Sigma_o\rangle=\mathrm{tr}(\mathbf H_r\mathbf A)$,
  $\log\det(\mathbf J_r^\top\mathbf H_r\mathbf J_r)=\log\det\mathbf H_r+\text{const}$ ($\mathbf J_r$ 정방·가역).
  블록대각 $\mathbf H_r\Rightarrow\mathbf H_r^{-1}$ 도 블록대각. 각 블록 미분
  $\mathbf A_{ii}-\mathbf H_i^{-1}=0$ →
  $$\mathbf H_i=\big(\{\mathbf J_r\Sigma_o\mathbf J_r^\top\}_i\big)^{-1}$$
  **반복 없이 한 번에** 각 factor 정보행렬 획득. 성립조건 = $\mathbf J_r$ full-rank invertible
  → 잔차를 6-DoF span하도록 설계.
- **복원 factor 잔차 (Eq 22–25)**: 상대자세 $\mathbf r_{rel}=\mathrm{Log}(\mathbf z_{rel}\mathbf T_j^{-1}\mathbf T_i)$,
  roll-pitch $\mathbf r_{rp}=\lfloor\mathbf z_{rp}\mathbf R_i^{-1}(0,0,-1)^\top\rfloor_{xy}$,
  위치 $\mathbf r_{pos}=\mathbf z_{pos}-\mathbf p_i$, yaw $\mathbf r_{yaw}=\lfloor\mathbf R_i\mathbf z_{yaw}\rfloor_y$.
- **roll-pitch의 yaw-불변성** (왜 이 형태인가): $\mathbf R_i^{-1}(0,0,-1)$ = body frame에서 본
  중력 방향. 월드 yaw 곱하면 $(\mathbf R_{yaw}\mathbf R_i)^{-1}(0,0,-1)=\mathbf R_i^{-1}\mathbf R_{yaw}^{-1}(0,0,-1)=\mathbf R_i^{-1}(0,0,-1)$
  (z회전이 $(0,0,-1)$ 불변) → $\mathbf r_{rp}$ 는 **yaw 완전 불변, roll/pitch만 구속**.
- **전역 지도 (Eq 26)**: VIO의 **yaw·절대위치는 관측 불가 4-DoF** → 드롭. 상대자세+roll-pitch만:
  $E_{nfr}^G=\sum_{(i,j)\in\mathcal R}\mathbf r_{ij}^\top\mathbf H_{ij}\mathbf r_{ij}+\sum_{i\in\mathcal P}\mathbf r_i^\top\mathbf H_i\mathbf r_i$.
  전역 목적 (Eq 17) = ORB 재투영 + $E_{nfr}$.

## 구현 (Basalt code) — 수식 ↔ 코드

핵심: **KLD를 반복 최소화하는 코드는 없다.** 가우시안이라 KLD 최소해가 폐형(Eq 21)으로
나오므로, 코드는 `H_i = (J·Σ_o·Jᵀ 의 블록)⁻¹` 만 계산. 파일: `src/vi_estimator/nfr_mapper.cpp`
(`extractNonlinearFactors`), 잔차는 `include/basalt/utils/nfr.h`.

**파이프라인 3단계**
1. `processMargData()` — `MargHelper::marginalizeHelperSqToSq(abs_H, abs_b, keep, marg,...)` =
   Schur 보수(Eq 14–15)로 velocity·bias·landmark 제거 → 키프레임 자세만의 dense prior
   `abs_H` = $\mathbf H_o$.
2. `extractNonlinearFactors()` — Eq 21 폐형 실행:
   ```cpp
   FullPivHouseholderQR qr(abs_H);
   if (qr.rank()!=abs_H.cols()) return false;      // J_r invertible 조건(full-rank prior)
   cov_old = qr.solve(Identity);                    // Σ_o = H_o⁻¹
   // roll-pitch: pos(3)+yaw(1)+rp(2)=6-DoF 를 쌓아 6×6 invertible J_r 구성
   cov_new = J * cov_old * J.transpose();           // = J_r Σ_o J_rᵀ
   rpf.cov_inv = cov_new.block<2,2>(4,4).inverse(); // = ({J_r Σ_o J_rᵀ}_i)⁻¹ = H_i (Eq 21)
   // rel-pose: J = [d_res_d_T_i | d_res_d_T_j], cov_new = J Σ_o Jᵀ
   cov_new.ldlt().solveInPlace(rpf.cov_inv);        // = cov_new⁻¹ = H_ij
   ```
3. `optimize()`→`computeRelPose/RollPitch`: `err += res.T * cov_inv * res` = Eq 26.

**코드 ↔ 수식 대응**

| 코드 | 수식/개념 |
|---|---|
| `cov_old = abs_H⁻¹` | $\Sigma_o=\mathbf H_o^{-1}$ |
| `qr.rank()!=cols → return false` | Eq 21 성립조건 $\mathbf J_r$ full-rank invertible |
| `J`(pos+yaw+rp=6-DoF stack) | $\mathbf J_r$ 를 정방·가역으로 구성 |
| `cov_new = J*cov_old*Jᵀ` | $\mathbf J_r\Sigma_o\mathbf J_r^\top$ |
| `.block<2,2>(4,4).inverse()` / `cov_new.inverse()` | $(\{\cdot\}_i)^{-1}=\mathbf H_i$ (Eq 21) |
| `R_w_i_meas`/`T_i_j = 현재 추정` | pseudo-meas $\mathbf z_i$ → $\mathbf r(\boldsymbol\mu_o,\mathbf z_i)=0$ → [[Kullback-Leibler Divergence\|KLD]] 평균항 소멸 |
| `config.mapper_no_factor_weights → cov_inv=I` | Table I ablation (b) identity-weight pose-graph |

**미묘하지만 중요한 두 디테일**
1. **"full projection → block → invert"** (project-then-subblock 아님). roll-pitch가 2-DoF지만
   pos+yaw까지 넣어 6×6 `cov_new`를 만든 뒤 `block(4,4)` 역행렬 → Eq 21의 $\{\mathbf J_r\Sigma_o\mathbf J_r^\top\}_i$
   (전체 사영 후 대각 블록)를 정확히 따름. 부분-Jacobian으로 바로 사영하면 correlation 무시로 틀림.
2. **pos·yaw factor는 저장 안 됨** — `RollPitchFactor`/`RelPoseFactor`만 `emplace_back`. absPos/yaw는
   $\mathbf J_r$ full-rank용 계산일 뿐 → 전역 지도에서 yaw·절대위치(관측 불가 4-DoF) 드롭(Eq 26)이 코드로 실현.

잔차(`nfr.h`): `relPoseError`=Eq22(se3_logd+해석 Jacobian), `rollPitchError`=Eq23("g=−Z" 가정),
`absPositionError`=Eq24, `yawError`=Eq25.

## FEJ 구현 (Basalt) — dual-state (선형화점 고정 + delta 누적)

FEJ 핵심 = **"marginalization prior의 Jacobian을 marg 시점 선형화점에 고정, 이후 상태가
얼마나 벗어났는지는 `delta`로만 추적"**. Basalt는 이를 **선형화점을 품은 이중 상태**로 구현.

**① 상태 저장 — `PoseStateWithLin` / `PoseVelBiasStateWithLin`** (`include/basalt/utils/imu_types.h`)
- `state_linearized`: **선형화점(FEJ point)** — 고정됨. `state_current`: 현재 추정.
  `delta` = current ⊖ linearized. `linearized`(bool): prior에 편입돼 고정됐는지.
```cpp
void applyInc(const VecN& inc) {
  if (!linearized) state_linearized.applyInc(inc);   // 아직 자유 → 선형화점 자체가 이동(일반 GN)
  else { delta += inc;                                // FEJ: 선형화점 고정, delta만 누적
         state_current = state_linearized; state_current.applyInc(delta); }
}
const PoseVelBiasState& getState()    { return linearized ? state_current : state_linearized; } // 새 factor용
const PoseVelBiasState& getStateLin() { return state_linearized; }                              // prior용(고정)
```

**② 선형화점 고정 시점 — `marginalize()`** (`src/vi_estimator/sqrt_keypoint_vio.cpp:907`)
Schur marginalization(`marginalizeHelperSqToSq` 등)으로 prior 생성 직후:
```cpp
frame_states.at(last_state_to_marg).setLinTrue();   // linearized=true, state_current=state_linearized, delta=0
```
이 순간부터 그 변수의 선형화점이 **동결**.

**③ prior 평가 — `linearizeMargPrior()`** (`src/vi_estimator/ba_base.cpp`)
prior Jacobian은 저장된 `mld.H`(sqrt형, marg 시점 고정). `computeDelta`가 각 변수의
`getDelta()`(= current ⊖ 선형화점)를 모아, 코드 주석의 유도 그대로:
$$P(x)=\tfrac12\|\mathbf J(\boldsymbol\delta+x)+\mathbf r\|^2\ \Rightarrow\ \mathbf H=\mathbf J^\top\mathbf J=\mathbf H_{marg}\ (\text{고정}),\quad \mathbf b=\mathbf H_{marg}\boldsymbol\delta+\mathbf b_{marg}$$
```cpp
abs_H.topLeftCorner(m,m) += mld.H.transpose()*mld.H;              // J^T J = H_marg (고정!)
abs_b.head(m)           += mld.H.transpose()*(mld.b + mld.H*delta); // = H_marg·delta + b_marg
marg_prior_error = delta^T H^T (0.5 H delta + b);
```
**Jacobian은 절대 재계산 안 됨 — 오직 `delta`만 변한다.** 이게 FEJ.

**④ FEJ의 효과 (왜 이렇게)**: 같은 변수를 prior와 새 factor가 공유할 때,
**prior는 고정 선형화점(`getStateLin`)**, **새 factor(재투영·IMU)는 현재 추정(`getState`)**
에서 각각 선형화. 동일 변수의 Jacobian 평가점을 marginalization 경계에서 **일관**되게 유지 →
관측 불가 4-DoF(전역 yaw+위치) **nullspace 보존**, 가짜 정보 주입/부정합 방지 (Huang et al. [10]).
Basalt는 `checkNullspace`(sqrt_keypoint_vio.cpp:541)로 이 nullspace 보존을 실제로 검증까지 함.

> NFR(mapper)과의 연결: `extractNonlinearFactors`가 쓰는 `cov_old = abs_H⁻¹` 의 `abs_H`가
> 바로 이 **FEJ로 선형화된 prior**. 복원 factor의 measurement(T_i_j, R_w_i_meas)도 현재 추정으로
> 고정 → 같은 FEJ 철학(선형화점 고정).

## 결과 (Results)
- **EuRoC ATE (Table I)**: VIO는 10개 중 8개 시퀀스 최저(VI-DSO 5개). Mapping도 대부분 최저
  (예 V2_02 0.02, MH_05 0.08). ORB-SLAM VI 대비 특히 machine-hall(큰 규모, KF 간격 큼)에서 우세.
- **Ablation(factor weighting)**: (a) factor 없이 BA만, (b) identity weight
  ($\mathbf H=\mathbf I$, 전형적 pose-graph), (c) **Eq 21 복원 weight** — (c)가 최고.
  → NFR 정보행렬 복원 자체가 성능의 핵심.
- **Timing (Table II)**: 매핑 KF당 52.8 ms(추출 7.83 / 검출 3.6 / 매칭·삼각 6.4 / 최적화 19.7).
  전역 상태가 naive IMU 적분 대비 **2.5× 작음**(속도·bias 미포함). MH_05 실시간 4배.

## 한계 / Notes
- **폐형해가 $\mathbf J_r$ 정방·가역 가정에 의존** — 잔차 설계가 과소/과대 매개화면 성립 X.
  그래서 Eq 22–25로 6-DoF를 정확히 span.
- marginalization+FEJ는 선형화점 고정 → 초기 추정이 크게 틀리면 그 오차가 prior에 박제(일반적 한계).
- 인쇄본 Eq 12의 $\mathbf v_i\Delta t$ 누락, Eq 10 전치 관례는 확인 권장(의미는 표준 preintegration과 동일).
- **핵심 통찰**: (i) prior→희소 factor 변환의 폐형해(Eq 21), (ii) 관측성 인식이 설계에 내장
  (roll-pitch yaw-불변 → 관측 가능한 중력 2-DoF만 전역에 주입, 나머지 드롭), (iii) 2-layer로
  키프레임 preintegration 열화를 우회하고 상태 크기 2.5× 축소.
