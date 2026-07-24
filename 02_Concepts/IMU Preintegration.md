---
title: IMU Preintegration
type: concept
status: draft
confidence: medium
date: 2026-07-24
tags: [SLAM, VIO, IMU, preintegration, bundle-adjustment, basalt]
aliases: [IMU Preintegration, Preintegration, IMU 사전적분]
---

# Basalt: IMU가 BA(Bundle Adjustment)에 들어가는 방법

> 이 문서는 basalt VIO에서 IMU 데이터가 어떻게 사전적분(preintegration)되어 최적화(BA) 잔차로
> 들어가는지, 그리고 **일반적인 preintegration(Forster / VINS-Mono / ORB-SLAM3 방식)과 무엇이
> 다른지**를 정리한 것이다. 고등학생도 이해할 수 있게 최대한 쉽게 쓰되, 실제 코드 라인을 붙였다.
>
> ⚠️ 코어 클래스 `IntegratedImuMeasurement`는 이 repo가 아니라 vcpkg가 당겨오는 외부 라이브러리
> **basalt-headers** (커밋 `aa441ba3e51050c47ba1902537792a2e4db7e43d`, `vcpkg/ports/basalt-headers/portfile.cmake`)에
> 있다. 아래 인용은 그 정확한 커밋의 `include/basalt/imu/preintegration.h`, `imu_types.h` 실제 내용이다.

---

## 0. 큰 그림 — IMU와 BA는 왜 같이 쓰나

- **BA(Bundle Adjustment)**: 원래 카메라 문제. 여러 사진에서 같은 특징점이 어디 찍혔나를 보고,
  카메라 위치들과 3D 점들을 **동시에** 조금씩 움직여 "사진과 가장 잘 맞는" 답을 찾는 최소제곱 최적화.
- **IMU(가속도계 + 자이로)**: 아주 빠르게(200~1000Hz) "지금 얼마나 회전 중인가/힘을 받나"를 알려줌.
  카메라(예: 20Hz)보다 훨씬 촘촘함.
- **문제**: 프레임 두 장 사이(예: 0.05초)에 IMU 샘플이 수십 개. 이걸 다 변수로 넣으면 문제가 폭발.
- **해법 = preintegration(사전적분)**: "프레임 A~B 사이 IMU 수십 개"를 **하나의 뭉친 측정값**으로
  미리 압축. BA에는 "A와 B는 이만큼 떨어져 있어야 해"라는 **하나의 제약(factor)** 으로 들어감.

> 비유: 매 초 걸음 수를 다 기록하는 대신 "출발점→도착점 총 이동 = 이 방향으로 이만큼"으로 요약.
> 나중에 "출발점이 바뀌면 도착점도 이만큼 바뀌어야지"로 쓴다.

---

## 1. IMU를 뭉치는 과정 (integrate 루프)

새 카메라 프레임이 오면, 직전 bias 추정치로 새 뭉치를 만들고 두 프레임 사이 IMU를 하나씩 넣는다.
`src/vi_estimator/sqrt_keypoint_vio.cpp:227-243`:

```cpp
meas.reset(new IntegratedImuMeasurement<Scalar>(
    prev_frame->t_ns, last_state.getState().bias_gyro,
    last_state.getState().bias_accel));      // 현재 bias 추정치로 시작
...
while (data->t_ns <= curr_frame->t_ns) {
  meas->integrate(*data, accel_cov, gyro_cov);   // IMU 샘플 하나씩 누적
  data = popFromImuDataQueue();
```

노이즈 세기(공분산)는 캘리브레이션에서 온다. `sqrt_keypoint_vio.cpp:160-162`.

### `integrate()` 내부 (`preintegration.h:163-186`)

```cpp
void integrate(const ImuData<Scalar>& data, const Vec3& accel_cov,
               const Vec3& gyro_cov) {
  ImuData<Scalar> data_corrected = data;
  data_corrected.t_ns  -= start_t_ns_;
  data_corrected.accel -= bias_accel_lin_;   // (1) bias 빼기 (뭉칠 때 고정한 bias)
  data_corrected.gyro  -= bias_gyro_lin_;

  PoseVelState<Scalar> new_state;
  MatNN F; MatN3 A; MatN3 G;
  propagateState(delta_state_, data_corrected, new_state, &F, &A, &G);  // (2) 한 스텝 전진

  delta_state_ = new_state;                                             // (3) 델타 상태 갱신
  cov_ = F * cov_ * F.transpose()                                       // (4) 불확실성 전파
       + A * accel_cov.asDiagonal() * A.transpose()
       + G * gyro_cov.asDiagonal() * G.transpose();

  d_state_d_ba_ = -A + F * d_state_d_ba_;                               // (5) bias 민감도 전파
  d_state_d_bg_ = -G + F * d_state_d_bg_;
}
```

- **(1)** 센서 원값에서 bias(센서가 항상 조금씩 거짓말하는 양)를 뺀다. 이 bias(`bias_*_lin_`)는
  **뭉치를 만들 때 고정한 값**이다 (§5에서 중요).
- **(2)** `propagateState`로 상태를 한 스텝 전진 + 야코비 3개(F, A, G) 획득.
- **(3)** 결과를 `delta_state_`에 저장. **basalt의 특징**: 뭉친 결과를 ΔR/Δv/Δp 세 덩어리로 들지 않고
  **완전한 상태 객체 `PoseVelState`(SE3 자세 + 속도) 하나**로 든다. 처음엔 "원점·정지", IMU를 넣을수록
  "출발점 기준 상대 이동/회전/가속"이 쌓인다.
- **(4)** 공분산(불확실성) 전파. 스텝을 거칠수록 커진다.
- **(5)** bias 민감도(bias가 바뀌면 뭉친 값이 얼마나 바뀌나)도 **같은 F로** 전파 (§5).

### `propagateState` — 한 스텝 물리 (`preintegration.h:76-134`)

```cpp
SO3 R_w_i_new_2 = curr_state.T_w_i.so3() * SO3::exp(0.5 * dt * data.gyro); // ★중간점 회전
Vec3 accel_world = R_w_i_new_2 * data.accel;                              // 중간점에서 가속 회전

next_state.T_w_i.so3()         = curr.so3() * SO3::exp(dt * data.gyro);   // 회전: 전체 스텝
next_state.vel_w_i             = curr.vel + accel_world * dt;             // 속도 += a·dt
next_state.T_w_i.translation() = curr.pos + curr.vel*dt + 0.5*accel_world*dt*dt; // 위치
```

여기 **차이점 ②(중간점 적분)** 가 있다 (§4).

---

## 2. BA에 실제로 들어가는 것 — residual(잔차)

뭉친 값은 "A 상태와 B 상태 사이 관계"에 대한 예언이다. 실제 최적화 변수 A, B를 넣었을 때 예언과
얼마나 어긋나는지가 **residual**이고, BA는 이 residual을 최소화한다.

`residual()` (`preintegration.h:223-295`) — 9차원 = [위치오차(3), 회전오차(3), 속도오차(3)]:

```cpp
Mat3 R0_inv = state0.T_w_i.so3().inverse().matrix();
Vec3 tmp = R0_inv * (state1.pos - state0.pos - state0.vel*dt - 0.5*g*dt*dt);
res.segment<3>(0) = tmp - (delta.pos + bg_diff + ba_diff);           // 위치 잔차
res.segment<3>(3) = (SO3::exp(bg_diff_rot) * delta.so3()
                     * state1.so3().inverse() * state0.so3()).log(); // 회전 잔차
Vec3 tmp2 = R0_inv * (state1.vel - state0.vel - g*dt);
res.segment<3>(6) = tmp2 - (delta.vel + bg_diff_vel + ba_diff_vel);  // 속도 잔차
```

이 잔차가 optimizer 블록으로 들어가는 곳: `include/basalt/linearization/imu_block.hpp:44-71`

```cpp
VecN res = imu_meas->residual(start.getStateLin(), g, end.getStateLin(),
                              bg, ba, &d_res_d_start, &d_res_d_end,
                              &d_res_d_bg, &d_res_d_ba);
...
r.segment<9>(0) = imu_meas->get_sqrt_cov_inv() * res;                        // ★whitening
Jp.block<9,9>(0, start_idx)    = imu_meas->get_sqrt_cov_inv() * d_res_d_start;
Jp.block<9,9>(0, end_idx)      = imu_meas->get_sqrt_cov_inv() * d_res_d_end;
Jp.block<9,3>(0, start_idx+9)  = imu_meas->get_sqrt_cov_inv() * d_res_d_bg;  // bias 열
Jp.block<9,3>(0, start_idx+12) = imu_meas->get_sqrt_cov_inv() * d_res_d_ba;
```

즉 IMU factor는 카메라 factor와 **똑같은 (잔차 r, 야코비 Jp) 형태**로 변환되어 하나의 큰 최소제곱
시스템에 합류한다. 이후 `add_dense_H_b()`가 `H = JᵀJ`, `b = Jᵀr`를 누적한다
(`imu_block.hpp:128-161`).

---

## 3. 상태와 bias 표현

기본 상태 `PoseVelBiasState` = **15차원**: 위치(3)+회전(3)+속도(3)+자이로bias(3)+가속bias(3)
(`imu_types.h:46-49, 221-224`).

```cpp
void applyInc(const VecN& inc) {              // imu_types.h:221
  PoseVelState<Scalar>::applyInc(inc.head<9>());
  bias_gyro  += inc.segment<3>(9);
  bias_accel += inc.segment<3>(12);
}
```

즉 **bias도 최적화 변수**다. 카메라·IMU 운동만이 아니라 "센서가 얼마나 거짓말하는지"까지 동시 추정.

---

## 4. 차이점 총정리

### ① 뭉친 결과를 "완전한 상태 객체"로 (Forster식과 다름)

일반 on-manifold preintegration은 뭉친 값을 세 양으로 따로 들고 각각 closed-form 공식으로 갱신:
`ΔR_ij, Δv_ij, Δp_ij`.

Basalt는 **`PoseVelState` 한 덩어리(SE3+속도)** 로 두고, **실제 상태를 전진시키는 것과 똑같은 함수
`propagateState`를 재사용**해 적분한다 (`preintegration.h:176`). 코드 중복이 없고, 델타를 예측/잔차에
쓰는 방식이 실제 상태 전파와 완전히 동일해진다.

- 예측: `predictState`가 `state1 = state0 ⊕ delta_state` 계산 (`preintegration.h:193-204`).
  **중력 g는 이때 주입**(`+g·dt`, `+0.5·g·dt²`) — 뭉칠 때는 중력을 안 넣는다. (이 "중력 나중에"는
  Forster도 동일. 중력 방향/크기가 최적화 중 바뀔 수 있으므로.)

### ② 중간점(midpoint) 적분

가속도를 세계좌표로 돌릴 때 스텝 **시작 자세**가 아니라 **스텝 중간 자세**를 쓴다
(`preintegration.h:89-93`):

```cpp
SO3 R_w_i_new_2 = curr.so3() * SO3::exp(0.5 * dt * data.gyro);  // 절반만 회전
Vec3 accel_world = R_w_i_new_2 * data.accel;                    // 중간 자세로 가속 회전
```

- Euler(시작자세)보다 정확 (2차 정확도의 중간점법). 회전이 빠를 때 오차가 확 준다.
- 이 때문에 gyro 야코비에 `rightJacobianSO3(dt·gyro)`와 `rightJacobianSO3(0.5·dt·gyro)` **두 개**가
  등장 (`preintegration.h:121-132`). 단순 1차 구현엔 없는 항.

> 비유: 커브 도는 차 위치를 "커브 시작 방향"이 아니라 "커브 절반쯤 방향"으로 계산하면 더 정확.

### ③ bias 1차 보정을 "같은 F로 전파"

bias는 최적화 중 값이 바뀌는데, 뭉치는 건 **고정 bias**로 이미 끝냈다. bias가 조금 바뀌었다고 IMU
수십 개를 다시 뭉치면 비싸다. 그래서 "bias가 δ만큼 바뀌면 뭉친 값이 얼마나 바뀌나"의 **1차 미분
(민감도)** 를 저장해 두고 선형 보정만 한다. (아이디어는 Forster도 동일. **차이는 계산 방식**.)

Basalt는 이 민감도를 **공분산과 똑같은 상태전이행렬 F로 재귀 전파** (`preintegration.h:184-185`):

```cpp
d_state_d_ba_ = -A + F * d_state_d_ba_;   // A = ∂state/∂accel
d_state_d_bg_ = -G + F * d_state_d_bg_;   // G = ∂state/∂gyro,  F = ∂next/∂curr
```

"직전까지 쌓인 민감도를 이번 스텝 물리(F)로 밀고, 이번 스텝 새 민감도(-A, -G)를 더한다."
Forster는 ΔR/Δv/Δp별 손유도 공식을 쓰지만, basalt는 공분산 전파용 F/A/G를 그대로 재활용해 통일.

잔차 때 그 민감도로 보정 (`preintegration.h:233-234`):

```cpp
bg_diff = d_state_d_bg_ * (curr_bg - bias_gyro_lin_);   // (현재 bias − 뭉칠때 bias)
ba_diff = d_state_d_ba_ * (curr_ba - bias_accel_lin_);
```

잔차 야코비는 `d_res_d_bg = -d_state_d_bg_` (`preintegration.h:280-291`). 회전 부분만
`leftJacobianInvSO3` 보정 추가(회전은 곱셈군이라서).

작은 디테일: `ba_diff`의 회전 성분은 0이어야 한다고 assert (`preintegration.h:236`) —
**가속도계 bias는 회전에 영향을 안 주기** 때문. 물리적 사실을 코드로 못박음.

### ④ 제곱근 정보행렬(square-root) whitening — basalt의 정체성

이름부터 "**sqrt**_keypoint_vio". 일반 factor-graph는 보통 `H = Jᵀ Σ⁻¹ J`를 쌓아 Gauss-Newton을
푼다. Basalt는 대신 **잔차·야코비를 미리 표백(whitening)** 한다.

`get_sqrt_cov_inv()`가 공분산 역행렬의 **제곱근** `Σ^{-1/2}` 를 LDLT로 계산
(`preintegration.h:339-355`), 그걸 잔차·야코비에 곱한다 (`imu_block.hpp:61-71`):

```cpp
r  = Σ^{-1/2} · res
Jp = Σ^{-1/2} · d_res_d_state
```

표백하면 "불확실성 큰 방향은 자동으로 덜 중요"하게 스케일이 맞춰져, 그냥 평범한 최소제곱 ‖r‖² 를
풀면 된다. Basalt는 이걸 **QR 분해**로 수치 안정하게 푼다 (`src/linearization/linearization_abs_qr.cpp`).
정보행렬을 직접 곱해 쌓는 것보다 조건수(conditioning)가 훨씬 좋다. 결과는 캐싱되며 integrate 때 무효화
(`preintegration.h:182, 304-321`).

> 비유: 소리 큰 사람(불확실↑) 목소리는 미리 줄이고 작은 사람(확실↑)은 키운 뒤, 이후엔 산술평균만
> 내면 공정해진다.

### ⑤ FEJ (First-Estimate Jacobians) — 일관성

로컬 wrapper `PoseVelBiasStateWithLin` (`include/basalt/utils/imu_types.h:118-138`):

```cpp
void applyInc(const VecN& inc) {
  if (!linearized) { state_linearized.applyInc(inc); }
  else { delta += inc; state_current = state_linearized; state_current.applyInc(delta); }
}
const PoseVelBiasState& getStateLin() const { return state_linearized; }  // 고정 선형화점
const PoseVelBiasState& getState()    const { return state_current;    }  // 최신 값
```

`imu_block.hpp:44-53`:

```cpp
res = residual(start.getStateLin(), ..., end.getStateLin(), ...);      // 야코비는 선형화점에서
if (start.isLinearized() || end.isLinearized())
  res = residual(start.getState(), ..., end.getState(), ...);          // 잔차값은 최신점에서
```

**단, 이건 `linearized==true`인 상태에만 적용된다.** 활성 윈도우 상태(`linearized==false`)는
`applyInc`가 `state_linearized`를 직접 갱신하므로 `getStateLin()`이 매 iteration 움직인다 =
basalt도 **일반 최적화처럼 매번 재선형화**한다. FEJ로 동결되는 건 marginalization prior에 묶인
상태들뿐이다(→ §7에서 자세히). 그 동결 상태에 대해서만 **야코비는 고정 선형화점, 잔차값은 최신
상태**에서 평가하여, 관측 불가능 방향(전역 yaw·위치)의 일관성을 유지하고 정보 누수·자기과신을 막는다.
순수 preintegration엔 없고 VIO **백엔드**가 얹는 층.

### ⑥ bias random-walk를 별도 factor로

`residual()`의 9차원은 운동만. **bias 자체의 시간 변화**는 imu_block에서 별도 3+3차원 잔차로 추가
(`imu_block.hpp:74-101`):

```cpp
Scalar dt = get_dt_ns() * 1e-9;
Vec3 gyro_bias_weight_dt = gyro_bias_weight_sqrt / sqrt(dt);
Vec3 res_bg = start.bias_gyro - end.bias_gyro;          // 두 프레임의 bias 차이
r.segment<3>(9)  += gyro_bias_weight_dt.asDiagonal() * res_bg;
Jp.block<3,3>(9, start_idx+9) =  gyro_bias_weight_dt.asDiagonal();
Jp.block<3,3>(9, end_idx+9)   = -gyro_bias_weight_dt.asDiagonal();
```

"bias는 천천히만 변해야 한다"는 제약(random walk). `1/√dt` 가중 = 시간이 길수록 bias가 더 변할 수
있으니 덜 세게 묶어라. → IMU factor 총 잔차 차원 = **9(운동) + 6(bias 변화) = 15**.
이 분리 덕에 preintegration 코어는 bias random walk를 몰라도 되고, 백엔드가 정책으로 얹는다.

---

## 5. IMU 노이즈 파라미터와 Kalibr 대응

### basalt가 들고 있는 4개 값 (`calibration.hpp:136-145`)

전부 **연속시간(continuous time) 노이즈 밀도**다. 두 종류:

| basalt 이름 | 종류 | 물리 의미 | 쓰이는 곳 |
|---|---|---|---|
| `gyro_noise_std`, `accel_noise_std` | **백색잡음 밀도** | 매 순간의 빠른 랜덤 흔들림 | preintegration 공분산 (§1 `integrate`의 `accel_cov`/`gyro_cov`) |
| `gyro_bias_std`, `accel_bias_std` | **bias 랜덤워크 밀도** | bias가 시간에 따라 천천히 표류 | bias random-walk factor (§4-⑥) |

### Kalibr 값과의 대응 — 이름만 다르고 같은 값

```yaml
# Kalibr imu.yaml                        # basalt 필드
accelerometer_noise_density: 0.016       # accel_noise_std
accelerometer_random_walk:   0.001       # accel_bias_std
gyroscope_noise_density:     0.000282    # gyro_noise_std
gyroscope_random_walk:       0.0001      # gyro_bias_std
```

| Kalibr | basalt | 단위 |
|---|---|---|
| `gyroscope_noise_density` | `gyro_noise_std` | rad/s/√Hz |
| `accelerometer_noise_density` | `accel_noise_std` | m/s²/√Hz |
| `gyroscope_random_walk` | `gyro_bias_std` | rad/s²/√Hz |
| `accelerometer_random_walk` | `accel_bias_std` | m/s³/√Hz |

둘 다 연속시간 규약이라 **값을 그대로 복사**하면 된다. (basalt 기본값 `gyro=0.000282, accel=0.016`은 EuRoC/ADIS16448 예시값 — `calibration.hpp:63-66`.)

### ★ "Kalibr 하면 이 값이 안 나온다"가 맞는 이유

**Kalibr의 camera-IMU 캘리브레이션은 이 노이즈 값을 추정하지 않는다. 입력으로 받는다.**

- Kalibr가 **추정(출력)** 하는 것: `T_cam_imu`(외부 파라미터), time offset, (옵션) static bias.
- `noise_density`/`random_walk`는 여러분이 미리 만들어 넣는 **입력 파일(`imu.yaml`)** 의 내용. Kalibr는 가중치로만 쓰고 되돌려 계산하지 않는다.

그럼 어디서 얻나 → **Allan 분산(Allan variance) 분석**:
- 툴: `allan_variance_ros`, `imu_utils`
- 또는 IMU **데이터시트** 스펙값
- IMU를 몇 시간 정지시켜 로그를 찍고 분석 → `noise_density`(백색잡음), `random_walk`(bias 표류)를 뽑는다.

> 실무 팁: Allan/데이터시트 값은 대개 너무 낙관적(작음)이라, VIO 튜닝에서는 보통 **2~10배 부풀려서** 쓴다. basalt `calibrate_imu`도 이 값을 커맨드라인 인자(`--gyro-noise-std` 등)로 받는다(`src/calibrate_imu.cpp:51-74`) → "추정" 대상이 아니라 "설정" 대상.

### 코드에서 쓰이는 경로

**(A) 백색잡음 → 이산화 → preintegration 공분산** (`calibration.hpp:151-161`)

```cpp
inline Vec3 dicrete_time_gyro_noise_std() const {
  return gyro_noise_std * std::sqrt(imu_update_rate);   // σ_d = σ_c · √r  ( = σ_c / √Δt )
}
```

Kalibr 표준 이산화 공식 `σ_d = σ_c / √Δt` 와 완전히 동일(r = 1/Δt). 이 `*_cov`가 §1 `integrate()`의 공분산 전파 노이즈 항으로 들어간다 (`sqrt_keypoint_vio.cpp:160-162`).

**(B) bias 랜덤워크 → bias factor 가중치** (`sqrt_keypoint_vio.cpp:115-116`, `imu_block.hpp:76-77`)

```cpp
gyro_bias_sqrt_weight = calib.gyro_bias_std.array().inverse();   // 1/std
...
Vec3 gyro_bias_weight_dt = gyro_bias_weight_sqrt / std::sqrt(dt); // 1/(std·√dt)
```

두 프레임 bias 차이 `(b0−b1)`에 `1/(bias_std·√dt)` 가중 → "구간 dt 동안 bias 표류 std = `bias_std·√dt`"라는 랜덤워크 모델(분산이 시간에 비례) 반영.

---

## 6. 정리 — 이론은 동일, 차이는 어디에?

**IMU factor(preintegration) 자체는 교과서적 on-manifold preintegration과 이론이 같다.** 차이를 정직하게 분류하면:

| 분류 | 내용 | 성격 |
|---|---|---|
| 순수 트릭 (이론 동치) | 델타를 `PoseVelState`로 저장 / bias 야코비를 F로 재귀 전파 | 표현·구현 선택. 결과 동일 |
| 수치 정확도 선택 | 중간점(midpoint) 적분 | 새 이론 아님. 적분 정확도 옵션 |
| **백엔드 아키텍처** (preintegration 밖) | **square-root 정보행렬 + QR**, **FEJ** | basalt의 진짜 개성. IMU factor가 아니라 **BA를 푸는 방식** |
| VIO 공통 | bias random-walk 별도 factor | basalt 고유 아님 |

→ "preintegration은 거의 동일 + 약간의 트릭"이 맞고, basalt의 개성은 **preintegration이 아니라 최적화 백엔드(square-root+QR, FEJ)** 에 있다.

---

## 7. FEJ 심화 — 동결되는 것은 무엇인가 (basalt vs VINS-Mono)

### 오해 정정: "앵커 하나"가 아니라 "prior 프론티어 집합 전체"

FEJ로 선형화점을 동결(`linearized=true`)하는 대상은 **marginalization prior에 묶인 변수 전체**다.
결정적 증거는 `computeDelta` (`src/vi_estimator/ba_base.cpp`)로, prior가 건드리는 모든 변수에
대해 `isLinearized()`를 **assert**한다:

```cpp
for (const auto& kv : marg_order.abs_order_map) {          // prior가 건드리는 전체 변수
  if (kv.second.second == POSE_SIZE) {
    BASALT_ASSERT(frame_poses.at(kv.first).isLinearized());     // 킵된 KF 포즈 → 전부 동결
    delta = frame_poses.at(kv.first).getDelta();
  } else if (kv.second.second == POSE_VEL_BIAS_SIZE) {
    BASALT_ASSERT(frame_states.at(kv.first).isLinearized());    // 경계 상태 → 동결
    delta = frame_states.at(kv.first).getDelta();
  }
}
```

### 두 컨테이너와 동결 여부

| 컨테이너 | 타입 | 크기 | 동결 여부 |
|---|---|---|---|
| `frame_poses` | `PoseStateWithLin` | 6-dof (포즈만) | **전부 `linearized=true`** (킵된 키프레임) |
| `frame_states` | `PoseVelBiasStateWithLin` | 15-dof (포즈+속도+bias) | 경계 상태 1개만 동결, 나머지 활성 상태는 `false` |

```
[frame_poses: KF포즈들 — 전부 동결]  +  [frame_states: 경계상태1개 동결 | 활성상태들 자유]
      6dof, 여러 개                            15dof, 1개         15dof, 여러 개
 └──────────────── marginalization prior 프론티어 = 전부 동결 ──────────────┘
```

`optimize()`도 매번 "모든 `frame_poses`가 marg prior order에 있어야 함"을 assert한다
(`sqrt_keypoint_vio.cpp:1033-1038`).

### 동결은 "누적"된다 (setLinTrue는 증분, 해제는 없음)

- `setLinTrue()`는 marginalization마다 **새 프론티어 멤버 하나**(`last_state_to_marg`,
  `sqrt_keypoint_vio.cpp:907`)에만 호출된다.
- **`setLinFalse()`는 VIO 경로에서 사실상 호출되지 않는다** (정의만 있고 호출부 없음) → **한번 동결되면
  지워질 때까지 계속 동결.**
- 이전 라운드에 동결된 15-dof 경계 상태는 다음 라운드에 키프레임이면 6-dof `PoseStateWithLin`으로
  **동결 플래그를 물려받아**(`imu_types.h:209-216`의 `linearized(other.linearized)`) `frame_poses`로
  이동(`sqrt_keypoint_vio.cpp:916-923`), 아니면 완전 삭제.

상태 하나의 수명주기:

```
생성(linearized=false, 활성)
  → marg 프론티어가 될 때 setLinTrue (동결)          ← 딱 한 번
  → 키프레임이면 frame_poses에서 동결된 채 여러 윈도우 생존
  → prior에서 밀려나면 erase (해제 없이 소멸)
```

따라서 어느 순간이든 **이전 윈도우들에서 동결된 상태들이 `frame_poses`에 쌓여 공존**한다.

### prior의 Jacobian은 어디서 계산되나 (basalt)

`marginalize()`에서 `lqr->linearizeProblem()`(`sqrt_keypoint_vio.cpp:733`) → `performQR()`(734) →
`get_dense_Q2Jp_Q2r()`(737)로 stacked square-root Jacobian을 뽑고, `marginalizeHelper`가 옛 변수를
소거해 새 `marg_data.H`(= 새 prior의 sqrt Jacobian)를 만든다. 실제 factor별 Jacobian은
`LinearizationAbsQR::linearizeProblem()`(`linearization_abs_qr.cpp:185`)에서 채워지며, **전부 동결점에서
평가**된다:

| factor | 위치 | 평가점 |
|---|---|---|
| 비전 상대포즈 | `linearization_abs_qr.cpp:208-210` `computeRelPose(getPoseLin(), … getPoseLin(), &d_rel_d_h,d_rel_d_t)` | `getPoseLin()` |
| 랜드마크 재투영 | `landmark_block_abs_dynamic.hpp:114-185` `linearizeLandmark()` | 위 동결점 체인 |
| IMU | `linearization_abs_qr.cpp:257` `linearizeImu()` → `imu_block.hpp:44-71` | `getStateLin()` |
| 기존 prior 접합 | `linearization_abs_qr.cpp:605/637` `*_marg_prior` | 이전 prior 고정 J |

### VINS-Mono와의 실제 차이 — x0(선형화점) 정책이 정반대

두 시스템 모두 prior를 **`잔차 = r + J·(x ⊟ x_ref)`, J 고정** 형태로 쓴다. 하지만 **기준점 `x_ref`를
언제 갱신하느냐**가 다르다.

- **한 윈도우 안 (marginalize 사이)**: 둘 다 `x_ref`와 `J`를 고정 → **대수적 형태 동일**. (내가 처음에
  "같다"고 한 건 여기까지만 본 것.)
- **재marginalize를 건너가면**: 정반대다.
  - **VINS-Mono**: `preMarginalize`가 `memcpy(data, parameter_blocks[i], size)`로 **현재 추정치를
    복사**해 `keep_block_data`(=x0)로 저장하고, marg마다 **새 `MarginalizationInfo`를 새로 생성** →
    `x0`·`linearized_jacobians`가 **매번 현재값에서 재계산**. `MarginalizationFactor::Evaluate`는
    `residuals = linearized_residuals + linearized_jacobians·(x − x0)`. → **기준점이 marg마다 전진 =
    non-FEJ.**
  - **basalt**: `state_linearized`(=x0)는 `setLinTrue`로 **처음 동결된 순간의 값**이며, 이후 `applyInc`는
    `else` 분기만 타서 이 값을 **다시 쓰지 않는다**. `setLinFalse`는 VIO 경로에서 호출되지 않아 `delta`도
    리셋되지 않고 **최초 동결점부터 계속 누적**된다. 재marg 시 `marg_data.b -= marg_data.H·delta`
    (`sqrt_keypoint_vio.cpp:982-984`)는 잔차를 여전히 **원래 x0 기준의 delta-독립 형태**로 저장하는
    처리일 뿐, x0를 옮기지 않는다. → **기준점이 변수 수명 내내 최초 first-estimate에 고정 = FEJ.**

| | 한 윈도우 안 | 재marginalize를 건너가면 |
|---|---|---|
| 대수적 형태 | 둘 다 `r + J·(x ⊟ x_ref)`, J 고정 | 형태는 동일 |
| `x_ref` (선형화점) | 둘 다 고정 | **VINS: 현재값으로 재설정 / basalt: 최초 동결점 영구 유지** |
| `J` | 둘 다 고정 | **VINS: 현재값에서 재계산 / basalt: 최초 동결점 값 유지** |

> 핵심: basalt는 변수마다 **단 하나의 영구 first-estimate 점**을 두고 prior·활성 factor 전부 그 점에서
> 선형화(→ 위 표의 `getStateLin`/`getPoseLin`) = 진짜 FEJ. VINS-Mono는 marg마다 기준점을 현재로 옮기고
> 활성 factor도 현재값에서 재선형화 = non-FEJ → 관측 불가능 방향(전역 위치·yaw)에 가짜 정보 누수. basalt는
> `nullspace_marg_data` + `checkNullspace`로 이 nullspace 유지를 감시한다
> (`sqrt_keypoint_vio.cpp:82-84, 528-548`).

---

## 8. 한 장 요약표

| 항목 | 일반(Forster/VINS/ORB3) | Basalt |
|---|---|---|
| 뭉친 값 저장 | ΔR, Δv, Δp 세 덩어리 + 각각 closed-form 공식 | **`PoseVelState` 한 덩어리**, 상태전파 함수 `propagateState` 재사용 |
| 회전 중 가속 적분 | 보통 시작자세(Euler) | **중간점 자세** `exp(0.5·dt·ω)` (2차 정확도) |
| bias 1차 보정 | ΔR/Δv/Δp별 손유도 공식 | **공분산과 같은 F로** `d_state_d_b = -A + F·d_state_d_b` 재귀 전파 |
| 최적화 형태 | 정보행렬 `H = JᵀΣ⁻¹J` (Gauss-Newton) | **제곱근 정보 `Σ^{-1/2}` whitening + QR** (수치 안정) |
| 잔차 차원 | 운동 9 (+bias는 별도) | 운동 9 **+ bias random-walk 6 = 15** (백엔드 결합) |
| 일관성 (vs VINS) | VINS: marg마다 x0를 현재값으로 재설정 = **non-FEJ** | **FEJ**: x0=최초 동결점을 변수 수명 내내 유지, prior·활성 factor 전부 그 점에서 선형화 (§7) |
| 중력 | 예측/잔차 때 주입 | 동일 (`predictState`/`residual`에서 `+g·dt`) |
| accel bias→회전 | 영향 없음 | 코드로 assert 강제 (`preintegration.h:236`) |

---

## 9. 데이터 흐름 한 줄 정리

```
IMU 원값 ──integrate()[bias빼고·propagateState·cov전파·bias민감도전파]──▶ delta_state_(+cov, +d_state_d_b)
        └─▶ residual()[state0,state1,g로 9D 잔차 + bias 1차보정]
              └─▶ imu_block[Σ^{-1/2} whitening + bias random-walk 6D 추가 → r, Jp]
                    └─▶ linearization_abs_qr/sc [H=JᵀJ, b=Jᵀr 누적, QR로 풀기]
                          └─▶ backSubstitute[상태·bias 업데이트]  ↺ 반복
```

---

## 10. 관련 파일 위치

| 목적 | 경로 |
|---|---|
| 코어 preintegration (`IntegratedImuMeasurement`) | **외부** basalt-headers `include/basalt/imu/preintegration.h` (ref `aa441ba`) |
| 기본 상태 타입 (`ImuData`, `PoseVelBiasState` 등) | **외부** basalt-headers `include/basalt/imu/imu_types.h` |
| 외부 소스 ref | `vcpkg/ports/basalt-headers/portfile.cmake` |
| 로컬 상태 wrapper, `ImuLinData` | `include/basalt/utils/imu_types.h` |
| IMU 잔차/factor 블록 | `include/basalt/linearization/imu_block.hpp` |
| preintegration 생성 + integrate 루프 | `src/vi_estimator/sqrt_keypoint_vio.cpp` (127-330) |
| residual 기반 비용(`computeImuError`) | `src/vi_estimator/sc_ba_base.cpp` (737-794) |
| ImuBlock 구동 백엔드 | `src/linearization/linearization_abs_qr.cpp`, `linearization_abs_sc.cpp` |

---

## Related Pages

- [[SLAM]] — 상위 개념 (VIO는 SLAM의 한 갈래)
- [[NFR Mapper]] — 여기서 만든 IMU factor가 marginalization prior로 압축되어 맵 최적화로 넘어감
- [[HashBow vs DBoW2]] — 같은 basalt 파이프라인의 loop-closure 후보 검색
