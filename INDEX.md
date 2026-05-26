# Wiki Index

## System Documents

- [[CLAUDE]] — Operating manual for this vault
- [[docs/llm-wiki-idea]] — Original LLM Wiki concept
- [[log]] — Chronological activity log

## Concepts (`02_Concepts/`)

- [[3D Gaussian Splatting]] — 실시간 rasterization 기반 novel-view-synthesis
- [[2D Gaussian Splatting]] — disambiguation: surface-aligned 2DGS (Huang 2024) vs image-domain 2D GS
- [[Gaussian Splatting Rasterizers]] — vanilla (Inria) vs gsplat (Nerfstudio) 구현체 비교 + 라이선스/기능/성능
- [[SLAM]] — Simultaneous Localization and Mapping 개요

## Research (`03_Research/Claude/`)

- [[Gaussian-Splatting-Deblurring]] — motion/defocus blur 입력에서 sharp 3DGS 복원
- [[Gaussian-Splatting-Robust-Input]] — moderate FoV (D455급) + 저조도 / 노이즈 / 저해상도 입력 대응
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — 3DGS-SLAM에서 loop closure와 글로벌 일관성
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — 해상도/intrinsic/SR/SfM 간 결합
- [[Gaussian-Splatting-Point-Augmentation]] — 초기 point cloud 및 가우시안 증강 / 대체
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — MP-SfM + 3DGS vs VGGT/MASt3R/feed-forward 등 대안 비교
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — Mesh + NVS 동시 개선용 dense init / mesh-aware GS variant 결정 매트릭스
- [[Gaussian-Splatting-Floater-Removal]] — 3DGS의 floater 원인과 카테고리별 제거 방법 (densification 개선 / depth prior / SDS / surface-aligned / post-hoc)
- [[MP-SfM-vs-VGGT]] — MP-SfM vs VGGT 계열 직접 비교 (paradigm, 정량, scaling, 3DGS 다운스트림)

## Projects (`04_Projects/`)

- (비어있음 — 일반 지식 vault. 회사/제품 특화 페이지는 두지 않음.)

## Paper Notes (`01_Sources/Notes/`)

- [[01_Sources/Notes/INDEX|Paper Notes Index]] — 52편 paper별 원리+결과 노트 (대응 PDF는 `01_Sources/PDFs/`)

## Verification (`90_Verification/`)

- [[Gaussian-Splatting-Deblurring-verification]] — Codex 검증 (2026-05-13)
- [[Gaussian-Splatting-Robust-Input-verification]] — Claude self-verification (Codex fallback, 2026-05-14)
- [[Gaussian-Splatting-SLAM-Loop-Closure-verification]] — Claude self-verification (Codex fallback, 2026-05-14)
- [[Gaussian-Splatting-Resolution-and-Intrinsics-verification]] — Codex 검증 (2026-05-14)
- [[Gaussian-Splatting-Point-Augmentation-verification]] — Codex 검증 (2026-05-18)
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines-verification]] — Codex 검증 (2026-05-18)
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init-verification]] — Codex 검증 (2026-05-18)
- [[MP-SfM-vs-VGGT-verification]] — Codex 검증 (2026-05-18)

## Meta (`05_Meta/`)

- (비어있음 — workflow, template, lint rule 추가 예정)