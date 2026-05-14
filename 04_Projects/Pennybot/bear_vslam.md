---
title: bear_vslam
type: project
status: draft
date: 2026-05-14
tags: [Pennybot, VSLAM, bear_slam, perception, ROS]
---

# bear_vslam

## Summary

Bear Robotics의 [[Pennybot]] 로봇용 Visual SLAM 모듈. ROS 패키지로 통합되며
저장소 경로는 `pennybot/ROS/external/bear_slam/bear_vslam/`.

> **Stub**: 본 페이지는 자리 확보용 stub. 모듈 내부 구조, 의존성, 입출력 토픽,
> 핵심 알고리즘은 코드를 직접 참조해 채울 예정. 코드 위치는 빌드된 워크스페이스
> `/opt/pennybot/src/ROS/external/bear_slam/bear_vslam/src/`와 개발 트리
> `~/repositories/pennybot/ROS/external/bear_slam/bear_vslam/src/`에 있음.

## Context

- **호스트 로봇**: Pennybot — Bear Robotics의 서빙/배달 로봇
- **빌드**: Bazel monorepo 일부, ROS 외부 패키지로 통합
- **상위 카테고리**: [[SLAM]] / [[VSLAM]]

## Related Research (이 vault)

- [[Gaussian-Splatting-Robust-Input]] — D455급 카메라 + 로봇 trajectory에서의
  3DGS SLAM 옵션 정리. bear_vslam에 통합 검토할 만한 후보:
  - LEGS의 *DROID-SLAM + global BA every N keyframes* 패턴
  - GS-ICP SLAM / SplaTAM의 RGB-D 입력 흐름
  - DN-Splatter의 depth+normal prior 정규화
- [[Gaussian-Splatting-Deblurring]] — motion blur 대응 (로봇 빠른 회전 시)

## Open Questions

- 현재 bear_vslam이 사용하는 frontend / backend 알고리즘은? (확인 필요)
- 3DGS 기반 dense map을 obstacle avoidance에 활용할 수 있는가?
- D455 active stereo depth의 정밀도 한계 (~6m) 이상 환경 (창고, 야외)에서의 fallback?

## Related Pages

- [[Pennybot]]
- [[SLAM]]
- [[3D Gaussian Splatting]]
- [[Gaussian-Splatting-Robust-Input]]
