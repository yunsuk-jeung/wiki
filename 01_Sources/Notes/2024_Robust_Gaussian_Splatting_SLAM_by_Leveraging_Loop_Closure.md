---
type: paper-note
pdf: ../PDFs/2024_Robust_Gaussian_Splatting_SLAM_by_Leveraging_Loop_Closure.pdf
arxiv: 2409.20111
venue: preprint (Sep 2024)
year: 2024
tags: [3DGS, SLAM, loop-closure, RGB-D]
---

# Robust Gaussian Splatting SLAM by Leveraging Loop Closure

## 한 줄 요약
회전하는 다중 RGB-D 카메라(상/중/하) 환경에서 timestamp 기반 history/novel Gaussian 분류로 loop closure를 수행하는 GS-SLAM.

## 원리 (Principle)
- 입력: 회전하는 robotic rig의 3개 RGB-D 카메라 동시 입력 → 세 시점에서 미분 가능 rasterization 결과로 photo/geo loss 합 (L_track = L_up + L_mid + L_down).
- Gaussian timestamp 부여: 각 Gaussian g^j에 anchor frame F_i timestamp t_i 기록. 현재 시각 t_c와의 차이 |t_i − t_c|를 threshold τ_t와 비교 → history 집합 S^c_h / novel 집합 S^c_n로 이분류.
- Loop detection: 동일 viewpoint에서 history vs novel Gaussian을 따로 렌더링 → 두 결과 모두 SSIM 임계치 만족 시 후보. 재투영 점 수 비율 γ = N_n/N_h > τ_r 조건으로 자기-루프 확인.
- PGO: SE(3) vertex, odometry + loop edge로 lightweight pose graph 구성, translation/rotation 분리 metric으로 최적화. Loop 끝점 상대 pose는 history Gaussian rendering으로 추정.
- Map update: μ* = T_opt T_origin⁻¹ μ로 Gaussian mean 갱신, 공분산은 미갱신(계산량 절감). 이후 photometric/geometric BA로 keyframe + rand-list 프레임 재정렬.

## 결과 (Results)
- 데이터셋: ICL-NUIM 기반 합성 회전 시퀀스 (room/office, 2°/3°/4° 회전 + 노이즈/jitter 버전) + 자체 실세계 회전 데이터셋 (office, hotel, labor).
- Virtual w/o noise 평균 PSNR 37.555, Depth L1 0.437 cm — SplaTAM 34.473 / Gaussian-SLAM 33.578 / MonoGS 28.467 대비 우위.
- Virtual w/ noise 평균 PSNR 38.678, Depth L1 0.586 cm.
- Real-world 평균 PSNR 34.63, Depth L1 0.294 cm — MonoGS는 거의 실패(16.93), SplaTAM 32.64.

## 한계 / Notes
- Spherical harmonics 미사용 (s_x=s_y=s_z 가정), color = pixel 값 직접 사용.
- 핵심 가정: 회전 rig 같은 다중 카메라 setup. 일반 핸드헬드에는 직접 적용 어려움.
- Timestamp 기반 history/novel 분리가 photo-realistic loop detection의 핵심 트릭.
