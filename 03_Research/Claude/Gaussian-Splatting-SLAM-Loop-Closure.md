---
title: Loop Closing in 3D Gaussian Splatting SLAM
type: research
status: reviewed
author: Claude
verifier: Claude (Codex fallback)
date: 2026-05-14
tags: [3DGS, SLAM, loop-closure, pose-graph-optimization, mapping]
---

# Loop Closing in 3D Gaussian Splatting SLAM

> **Coverage**: 3DGS 기반 dense SLAM에서 **루프 폐쇄(loop closure)** 와 글로벌
> 일관성 유지를 다루는 연구 정리. 단일 에이전트 + 멀티 에이전트(collaborative)
> 모두 포함. 2024-08 (LoopSplat) ~ 2026-Q1 사이가 대부분.
>
> 일반 SLAM 배경은 [[SLAM]], 3DGS 표현 전반은 [[3D Gaussian Splatting]] 참고.

---

## Why loop closure is hard with 3DGS

전통 SLAM은 sparse keypoint 또는 voxel/surfel 맵을 다루므로, 루프 발견 후
**pose graph optimization (PGO)** 또는 **global BA**로 keyframe pose를 보정한 뒤
맵 요소를 단순 rigid transform 하면 끝난다. 3DGS는 다음 두 가지 이유로 복잡:

1. **수백만 개의 anisotropic 가우시안**이 학습된 covariance와 SH 계수를 가짐.
   PGO 후 단순 rigid 이동만으로는 인접 submap 경계에서 photometric mismatch가
   드러난다.
2. **Gaussian은 keyframe과 명시적 association이 없는 경우가 많음**. 어떤
   keyframe의 pose 보정이 어떤 가우시안에 영향을 주는지 정의해줘야 한다.
3. **재학습이 비싸다**. 전체 맵을 다시 fit 하면 SLAM 실시간성을 깬다.

→ 모든 3DGS-SLAM 루프 처리 방법은 결국 *"PGO 결과를 어떻게 가우시안에 전파할
것인가"* 라는 질문에 답을 제시.

---

## 핵심 분류 (4갈래)

### 1. Submap + Rigid Transform 후 PGO

장면을 **submap** 단위로 나누고(보통 keyframe 누적/시간/거리 임계로 마감),
submap간 상대 변환을 edge로 두는 pose graph를 PGO. 보정된 submap pose에 맞춰
**각 submap 내부 가우시안은 rigid 이동**만 한다. 가우시안 업데이트가 한 번의
행렬곱이라 빠르지만, end-to-end 실시간성은 submap 크기·개수와 PGO 비용에 의존.

- **[[LoopSplat]]** (Zhu et al., **3DV 2025 Oral**, arXiv:2408.10154)
  - **루프 탐지**: keyframe별 NetVLAD 글로벌 디스크립터 비교 + 자기 유사도 임계.
    후보가 나오면 **3DGS 기하 overlap ratio r > 0.2** 로 한 번 더 필터.
  - **3DGS 직접 정합** (핵심 기여): point cloud registration 대신
    *"keyframe localization 문제"*로 재정의. submap Q의 가우시안 파라미터를 고정한
    채 submap P 키프레임을 Q 좌표계에서 다시 localize, 그 결과 pose로 상대 변환
    $T_i^q T_i^{-1}$ 계산. Loss는 $\mathcal{L}_{col} + \mathcal{L}_{depth}$ (L1).
  - 다 keyframe estimate를 **weighted rotation averaging** 으로 합성.
  - **PGO 후 가우시안 처리**: submap별 보정 $\{T_c^i\}$를 받아
    - 카메라 pose: $T_j \leftarrow T_c^i T_j$
    - 가우시안 중심: $\mu_i \leftarrow R_c^i \mu_i + t_c^i$
    - 공분산: $\Sigma_i \leftarrow R_c^i \Sigma_i (R_c^i)^T$
    - **Rigid only — PGO 단계에서 deformation/re-optimization 없음** (submap
      내부 mapping 최적화는 별개로 수행).
  - 평가: Replica, TUM-RGBD, ScanNet, ScanNet++.

- **[[GLC-SLAM]]** (arXiv:2409.10982) — Gaussian splatting SLAM with **efficient**
  Loop Closure.
  - **계층적 루프 탐지**: 새 submap 생성 시 global detection + 매핑 중 local
    detection. Frame overlap ratio로 false positive 필터.
  - **Keyframe-centric adjustment**: implicit map 재학습 없이 키프레임 pose 기반
    가우시안 means rigid 변환 → 빠른 보정.
  - **Uncertainty-minimized keyframe selection**: 더 가치 있는 가우시안을 관측한
    키프레임 선택해 submap 품질 향상.
  - 저자는 효율성 개선을 baseline 대비 보고 (LoopSplat과 직접 비교 표는 본 페이지에
    인용하지 않음).

- **[[GRAND-SLAM]]** (arXiv:2506.18885) — **멀티 에이전트** 대규모 GS-SLAM.
  - 루프 탐지: submap별 NetVLAD. intra-agent는 자기 DB, inter-agent는 타 에이전트
    DB 쿼리.
  - **Coarse-to-fine 정합**: 짧은 거리 intra는 트랙된 pose; 누적 drift 큰 경우
    "dense RGB-D registration with hybrid depth-color loss" 초기화 → point-to-plane
    **ICP on dense colored point clouds** 정밀화.
  - PGO는 GTSAM (Levenberg-Marquardt). Pose graph는 (agent pose 노드) ∪
    (intra-agent edge + inter-agent edge + tracking edge).
  - PGO 후 가우시안: $\mu^{(g)} = R\mu^{(l)} + t$, $\Sigma^{(g)} = R\Sigma^{(l)}R^T$,
    **SH는 재계산 없이 고정**.

### 2. Deformable Global Map (Online Deformation)

Submap을 만들지 않고 **전역 가우시안 맵을 그대로 두되, keyframe pose/depth 보정에
따라 가우시안을 비강체(non-rigid)로 변형**한다.

- **[[Splat-SLAM]]** (Sandström et al., **CVPRW 2025**, arXiv:2405.16544)
  - 3DGS SLAM에 루프 폐쇄 + global BA + online map deformation을 RGB-only로 결합한
    초기 사례.
  - **프론트엔드**: recurrent optical flow + **DSPO** (Disparity, Scale, Pose
    Optimization) — DROID-SLAM 변형. dense BA + monocular depth scale/shift 학습.
  - **백엔드**: 점진적으로 자라는 3DGS 맵. 루프 폐쇄/글로벌 BA 후 키프레임 pose
    $\omega'$ 와 depth $D'$이 갱신되면 각 가우시안에 대해:
    - 가우시안 mean을 원본 frame에 투영 → pixel $(u,v)$
    - 광축 방향으로 mean을 $D'(u,v) - D(u,v)$ 만큼 이동
    - 회전·스케일 동시 업데이트: $R'_i = R'R^{-1}R_i$,
      $s'_i = (1 + \Delta z / z) s_i$
  - **Proxy depth**: 신뢰 가능한 multi-view depth + 부족한 영역엔 monocular depth
    학습된 scale/shift 적용 — 가우시안 초기화와 geometry-aware loss 모두 개선.
  - RGB-only 임에도 RGB-D 수준에 근접한 global consistency.

### 3. Anchor-Frame / Timestamp 기반 per-Gaussian Update

Submap을 만들지 않고, **각 가우시안에 anchor keyframe(생성 시점) 정보를 부여**한다.
PGO 후 해당 anchor frame의 보정 변환을 가우시안에 직접 적용.

> 개념적으로 카테고리 1과 연속선상에 있음 — "submap의 단위가 단일 anchor frame인
> rigid-only"라고 볼 수 있다. 전체 스펙트럼은
> *submap-rigid → anchor-rigid → deformable → joint re-opt*.

- **Robust Gaussian Splatting SLAM by Leveraging Loop Closure** (arXiv:2409.20111)
  - 회전식 멀티 RGB-D 카메라 셋업 타겟. 가우시안을 timestamp 기준으로:
    - **Novel** (recent, $\tau_t$ 이내) — current tracking에 사용
    - **Historical** — loop detection에 사용
  - 루프 탐지: novel/historical 두 셋의 co-visibility ratio + rendering similarity.
  - PGO 후: $\mu^* = T_{opt} T_{origin}^{-1} \mu$. **공분산은 그대로**(연산 절약).
  - 이후 photometric + geometric BA로 추가 미세조정.

### 4. Multi-Agent / Collaborative

여러 에이전트가 각자 submap을 만들고 합치는 경우 — 동일 좌표계로 align 후
global consistency를 유지해야 함. 위 갈래들의 멀티 에이전트 확장이라 보면 됨.

- **[[MAC-Ego3D]]** (arXiv:2412.09723) — 저자 주장: real-time full-cycle multi-agent
  dense GS-SLAM 최초 사례.
  - Intra-Agent Gaussian Consensus + Inter-Agent Gaussian Consensus.
  - 모든 에이전트 pose + 단일 global gaussian map을 **shared photometric loss** 로
    joint optimize.

- **[[MAGiC-SLAM]]** (arXiv:2411.16785) — 중앙집중식. 각 에이전트의 카메라 frustum에
  보이는 splat만 전송 → 중앙에서 pose correction.
  - **Rigid merge 후 non-rigid refinement**.

- **HAMMER** — RGB-D를 중앙 서버에 스트리밍, 서버가 3DGS 학습 + 로봇간 alignment.
  semantic feature(CLIP/DINOv2)를 가우시안에 내장. (별도 1차 출처 인용은 survey 경유.)

- **[[GRAND-SLAM]]** (arXiv:2506.18885) — 카테고리 1에서도 다룸. submap rigid 적용 +
  multi-agent NetVLAD + ICP refinement.

- **MAGS-SLAM** (arXiv:2605.10760, **2026 preprint**) — monocular multi-agent GS SLAM,
  geometric + photometric consistency 동시 보장.

### 5. Hybrid 및 Dynamic 시나리오

- **Loop Closure with 3D Gaussian Splatting for Dynamic SLAM** (MDPI Sensors 2026)
  — dynamic scene에서의 루프 폐쇄 확장. **UNVERIFIED**: abstract 직접 확인 불가
  (HTTP 403). 제목 매칭만으로 기재.
- **Gaussian Splatting SLAM Based on Loop Closure Pose Optimization and
  Comprehensive Loss Function** (IEEE Xplore 10907594) — 루프 폐쇄 + 종합 손실로
  pose 최적화. **UNVERIFIED**: 저자/venue/year 직접 확인 안 함.

---

## 비교 표

PGO 후 가우시안 처리 방식 기준:

| Method | 입력 | Submap? | Loop 탐지 | Registration | PGO 후 가우시안 | 비고 |
|---|---|---|---|---|---|---|
| **LoopSplat** | RGB-D | ✓ | NetVLAD + 기하 overlap 0.2 | 3DGS direct (Q 고정, P localize) | **Rigid only** (μ, Σ 회전) | 3DV'25 Oral |
| **Splat-SLAM** | RGB | ✗ (global map) | DROID-SLAM 계열 | dense BA + proxy depth | **Non-rigid deformation** (depth 변화 ↦ 광축 이동) | CVPRW'25 |
| **GLC-SLAM** | RGB-D | ✓ | 계층적 (global + local) | 키프레임 pose 기반 | Rigid, keyframe-centric | "efficient" 강조 |
| **GRAND-SLAM** | RGB-D, 멀티 | ✓ | NetVLAD + ICP refinement | dense RGB-D + point-to-plane ICP | Rigid, SH 고정 | multi-agent |
| **Robust GS-SLAM** | 회전 RGB-D 멀티 | ✗ (anchor frame) | covisibility + rendering | timestamp 기반 anchor | Rigid (Σ 고정), 후속 BA로 미세조정 | 2409.20111 |
| **MAC-Ego3D** | 멀티 | per-agent | inter-agent visual | shared photometric | **Joint optimize** (global map + 모든 pose) | 멀티 에이전트 |
| **MAGiC-SLAM** | 멀티 | per-agent | descriptor | frustum splat 전송 | **Rigid merge + non-rigid refine** | 중앙집중 |

---

## Key Insights

1. **"PGO 결과를 가우시안에 전파"라는 공통 문제** — 답은 크게 세 가지:
   (a) **rigid only** (LoopSplat, GLC-SLAM, GRAND-SLAM, Robust GS-SLAM) — 가장 빠르고
   submap 경계에서 약간의 photometric seam을 감수,
   (b) **non-rigid deformation** (Splat-SLAM) — 더 자연스럽지만 depth/pose 보정
   기록 필요,
   (c) **재학습/공동 최적화** (MAC-Ego3D, MAGiC-SLAM의 refinement 단계) — 품질 최고,
   계산 비용 최대.

2. **Submap 구조가 loop closure를 단순화한다.** Sub-map 단위로 자르면 PGO 노드 수가
   적고 한 번에 옮길 단위가 명확. LoopSplat / GLC-SLAM / GRAND-SLAM이 모두 submap
   기반인 이유. Splat-SLAM은 submap을 안 쓰는 대신 가우시안마다 anchor keyframe을
   추적하는 부담을 떠안음.

3. **3DGS 직접 정합은 점군 ICP와 다르다.** LoopSplat의 통찰: 가우시안은 단순 점이
   아니라 differentiable render 가능한 표현이므로, "한쪽을 고정하고 다른 쪽의
   keyframe pose를 다시 localize"하는 **rendering-loss 기반 정합**이 자연스럽다.
   GRAND-SLAM은 반대로 dense colored point cloud로 변환해 전통 ICP에 의존.

4. **루프 후 covariance 처리**:
   - 회전만 적용 (LoopSplat, GRAND-SLAM) — 표준
   - 고정 (Robust GS-SLAM) — 연산 절약, 약간의 일관성 손실
   - 회전 + scale 보정 (Splat-SLAM) — depth 변화 반영

5. **RGB-only는 까다롭다.** Splat-SLAM은 RGB-only 3DGS-SLAM에 글로벌 일관성을
   통합한 대표 사례. proxy depth + DSPO + 가우시안 deformation 세 박자가 함께 필요.
   (다른 RGB-only 시도들도 존재하지만 loop-closure까지 포함한 end-to-end pipeline은
   소수.)

6. **멀티 에이전트는 새 문제 한 층 더**: inter-agent loop closure는 절대 좌표계가
   다른 가우시안 셋을 정렬해야 함. NetVLAD 디스크립터 + global PGO + (필요 시)
   non-rigid refinement 조합이 대세.

---

## Trade-offs

> 본 표는 각 논문의 메소드 섹션을 정성적으로 종합한 **Claude의 합성**이며,
> 단일 벤치마크/논문에서 동시 측정한 결과가 아님.

| 축 | Rigid-only | Non-rigid deform | Joint re-optimize |
|---|---|---|---|
| **속도** | 가장 빠름 (행렬곱 한 번) | 중간 (depth 변화 계산 + 가우시안 별 업데이트) | 느림 |
| **Photometric seam** | submap 경계에서 가시 | 거의 없음 | 없음 |
| **메모리** | 낮음 | 중간 (anchor depth 캐시) | 높음 (재학습 그래디언트) |
| **구현 난이도** | 낮음 | 중간 | 높음 |
| **대표** | LoopSplat | Splat-SLAM | MAC-Ego3D |

---

## Open Questions

- **Submap vs global map** 의 break-even point는 어디인가? scene 크기 / 가우시안 수에
  따라 어느 쪽이 유리한지 정량 비교는 LoopSplat / Splat-SLAM 페이퍼에서 직접
  비교하지 않음.
- **Loop closure 빈도와 품질의 trade-off**: 자주 닫을수록 drift↓ 이지만 매번 PGO +
  가우시안 변환이 비용. 적응적 frequency를 다룬 연구는?
- **Outdoor / 큰 장면**에서의 동작: 위 방법 대부분 indoor (Replica, ScanNet)
  벤치마크. 야외 long trajectory에서 가우시안 수가 폭증할 때의 PGO 계산 비용은?
- **Dynamic scene loop closure**: 움직이는 객체가 있으면 historical 가우시안과
  novel 가우시안이 단순 비교 안 되는데(Robust GS-SLAM이 일부 다룸), 일반화된
  해법은?
- **3DGS direct registration vs ICP**: LoopSplat의 rendering-loss 정합 vs
  GRAND-SLAM의 ICP — 어느 쪽이 textureless 영역에서 robust한가?

---

## Related Wiki Pages

- [[SLAM]] — 일반 SLAM 배경
- [[3D Gaussian Splatting]] — 3DGS 표현
- [[Gaussian-Splatting-Robust-Input]] — RGB-D 카메라 + 로봇 trajectory 환경 (loop
  closure가 자주 등장하는 시나리오 컨텍스트)
- [[Bundle Adjustment]] · [[Pose Graph Optimization]] · [[NetVLAD]] (stub 예정)

---

## Sources

### 핵심 단일 에이전트

- Zhu et al. **LoopSplat: Loop Closure by Registering 3D Gaussian Splats**,
  **3DV 2025 Oral**.
  [arXiv:2408.10154](https://arxiv.org/abs/2408.10154) ·
  [Project](https://loopsplat.github.io/) ·
  [Code (GradientSpaces/LoopSplat)](https://github.com/GradientSpaces/LoopSplat) ·
  [OpenReview](https://openreview.net/forum?id=0CNSbBa85A)
- Sandström et al. **Splat-SLAM: Globally Optimized RGB-only SLAM with 3D Gaussians**,
  **CVPRW 2025 (VOCVALC)**.
  [arXiv:2405.16544](https://arxiv.org/abs/2405.16544) ·
  [CVF PDF](https://openaccess.thecvf.com/content/CVPR2025W/VOCVALC/papers/Sandstrom_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians_CVPRW_2025_paper.pdf)
- **GLC-SLAM: Gaussian Splatting SLAM with Efficient Loop Closure**,
  arXiv:2409.10982.
  [HTML](https://arxiv.org/html/2409.10982v1)
- **Robust Gaussian Splatting SLAM by Leveraging Loop Closure**,
  arXiv:2409.20111.
  [HTML](https://arxiv.org/html/2409.20111)

### 멀티 에이전트 / Collaborative

- Liu et al. **MAGiC-SLAM: Multi-Agent Gaussian Globally Consistent SLAM**,
  arXiv:2411.16785.
  [HTML](https://arxiv.org/html/2411.16785v1)
- **MAC-Ego3D: Multi-Agent Gaussian Consensus for Real-Time Collaborative
  Ego-Motion and Photorealistic 3D Reconstruction**, arXiv:2412.09723.
  [HTML](https://arxiv.org/html/2412.09723v1)
- **GRAND-SLAM: Local Optimization for Globally Consistent Large-Scale
  Multi-Agent Gaussian SLAM**, arXiv:2506.18885.
  [HTML](https://arxiv.org/html/2506.18885v1)
- **MAGS-SLAM: Monocular Multi-Agent Gaussian Splatting SLAM**,
  arXiv:2605.10760 (2026 preprint).

### Survey

- **A Survey on Collaborative SLAM with 3D Gaussian Splatting**, arXiv:2510.23988.
  [HTML](https://arxiv.org/html/2510.23988v1)
- [Awesome NeRF & 3DGS SLAM (3D-Vision-World)](https://github.com/3D-Vision-World/awesome-NeRF-and-3DGS-SLAM)

### 기타 / Dynamic

- **Loop Closure with 3D Gaussian Splatting for Dynamic SLAM**,
  MDPI Sensors 2026, [DOI link](https://www.mdpi.com/1424-8220/26/9/2669)
  (abstract 직접 확인 불가, abstract-only 인용).
- **Gaussian Splatting SLAM Based on Loop Closure Pose Optimization and
  Comprehensive Loss Function**, IEEE.
  [IEEE Xplore](https://ieeexplore.ieee.org/document/10907594/)

---

## Verification

Claude self-verification 완료 (Codex fallback, 2026-05-14) →
[[Gaussian-Splatting-SLAM-Loop-Closure-verification]]
(`90_Verification/Gaussian-Splatting-SLAM-Loop-Closure-verification.md`)

**Fallback 사유**: Codex 사용량 한도 초과 (오후 14:13 KST 리셋). `CLAUDE.md`의
"Verification Rules > Fallback" 규정에 따라 Claude 직접 검증.

**적용된 수정 (v2)**:
- "Rigid 가장 단순/실시간" 표현을 submap 크기·PGO 비용 의존성 명시로 완화
- MAC-Ego3D "첫" 클레임을 "저자 주장" 표기
- Splat-SLAM "거의 유일하게 RGB-only" → "대표 사례 중 하나"로 완화
- GLC-SLAM "LoopSplat 대비 효율성" → "baseline 대비 보고 (LoopSplat 직접 비교 표
  미인용)"로 정확화
- 카테고리 3(anchor frame) 스펙트럼 노트 추가 (submap-rigid → anchor-rigid →
  deformable → joint re-opt)
- Trade-offs 표에 "Claude 합성" 라벨
- GRAND-SLAM을 multi-agent 섹션에도 cross-listing
- IEEE 10907594, MDPI Sensors 2026 → **UNVERIFIED** 라벨
- HAMMER 인용은 survey 경유임을 명시
- LoopSplat "rigid only" 노트에 "submap 내부 mapping 최적화는 별개" 명확화

**남은 한계**:
- HAMMER, IEEE 10907594, MDPI Sensors 2026의 1차 출처 직접 검증 안 됨
- 정량 비교 (PSNR/ATE/runtime)는 원 논문 표 직접 인용 아닌 abstract/설명 기준
- `[[Pose Graph Optimization]]`, `[[Bundle Adjustment]]`, `[[NetVLAD]]` stub 미생성
- Codex 정식 검증은 한도 리셋 후 별도로 한 번 더 가능

## Local PDFs

<!-- generated by .scripts/fetch-pdfs.py -->

- [2024_GLC-SLAM_Gaussian_Splatting_SLAM_with_Efficient_Loop_Closure.pdf](../../01_Sources/PDFs/2024_GLC-SLAM_Gaussian_Splatting_SLAM_with_Efficient_Loop_Closure.pdf) — arXiv:2409.10982 · [요약](../../01_Sources/Notes/2024_GLC-SLAM_Gaussian_Splatting_SLAM_with_Efficient_Loop_Closure.md)
- [2024_LoopSplat_Loop_Closure_by_Registering_3D_Gaussian_Splats.pdf](../../01_Sources/PDFs/2024_LoopSplat_Loop_Closure_by_Registering_3D_Gaussian_Splats.pdf) — arXiv:2408.10154 · [요약](../../01_Sources/Notes/2024_LoopSplat_Loop_Closure_by_Registering_3D_Gaussian_Splats.md)
- [2024_MAC-Ego3D_Multi-Agent_Gaussian_Consensus_for_Real-Time_Collaborative_Ego-Motion_and_Photor.pdf](../../01_Sources/PDFs/2024_MAC-Ego3D_Multi-Agent_Gaussian_Consensus_for_Real-Time_Collaborative_Ego-Motion_and_Photor.pdf) — arXiv:2412.09723 · [요약](../../01_Sources/Notes/2024_MAC-Ego3D_Multi-Agent_Gaussian_Consensus_for_Real-Time_Collaborative_Ego-Motion_and_Photor.md)
- [2024_MAGiC-SLAM_Multi-Agent_Gaussian_Globally_Consistent_SLAM.pdf](../../01_Sources/PDFs/2024_MAGiC-SLAM_Multi-Agent_Gaussian_Globally_Consistent_SLAM.pdf) — arXiv:2411.16785 · [요약](../../01_Sources/Notes/2024_MAGiC-SLAM_Multi-Agent_Gaussian_Globally_Consistent_SLAM.md)
- [2024_Robust_Gaussian_Splatting_SLAM_by_Leveraging_Loop_Closure.pdf](../../01_Sources/PDFs/2024_Robust_Gaussian_Splatting_SLAM_by_Leveraging_Loop_Closure.pdf) — arXiv:2409.20111 · [요약](../../01_Sources/Notes/2024_Robust_Gaussian_Splatting_SLAM_by_Leveraging_Loop_Closure.md)
- [2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.pdf](../../01_Sources/PDFs/2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.pdf) — arXiv:2405.16544 · [요약](../../01_Sources/Notes/2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.md)
- [2025_A_Survey_on_Collaborative_SLAM_with_3D_Gaussian_Splatting.pdf](../../01_Sources/PDFs/2025_A_Survey_on_Collaborative_SLAM_with_3D_Gaussian_Splatting.pdf) — arXiv:2510.23988 · [요약](../../01_Sources/Notes/2025_A_Survey_on_Collaborative_SLAM_with_3D_Gaussian_Splatting.md)
- [2025_GRAND-SLAM_Local_Optimization_for_Globally_Consistent_Large-Scale_Multi-Agent_Gaussian_SLA.pdf](../../01_Sources/PDFs/2025_GRAND-SLAM_Local_Optimization_for_Globally_Consistent_Large-Scale_Multi-Agent_Gaussian_SLA.pdf) — arXiv:2506.18885 · [요약](../../01_Sources/Notes/2025_GRAND-SLAM_Local_Optimization_for_Globally_Consistent_Large-Scale_Multi-Agent_Gaussian_SLA.md)
- [2025_Splat_SLAM_Globally_Optimized_RGB_only_SLAM_with_3D_Gaussians_CVPRW.pdf](../../01_Sources/PDFs/2025_Splat_SLAM_Globally_Optimized_RGB_only_SLAM_with_3D_Gaussians_CVPRW.pdf) — CVF · [요약](../../01_Sources/Notes/2025_Splat_SLAM_Globally_Optimized_RGB_only_SLAM_with_3D_Gaussians_CVPRW.md)
