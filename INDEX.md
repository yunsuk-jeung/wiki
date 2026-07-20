# Wiki Index

## System Documents

- [[CLAUDE]] — Operating manual for this vault
- [[docs/llm-wiki-idea]] — Original LLM Wiki concept
- [[log]] — Chronological activity log

## Concepts (`02_Concepts/`)

- [[3D Gaussian Splatting]] — 실시간 rasterization 기반 novel-view-synthesis
- [[2D Gaussian Splatting]] — disambiguation: surface-aligned 2DGS (Huang 2024) vs image-domain 2D GS
- [[Gaussian Splatting Rasterizers]] — vanilla (Inria) vs gsplat (Nerfstudio) 구현체 비교 + 라이선스/기능/성능
- [[3DGUT]] — NVIDIA의 Unscented Transform 기반 rasterizer (광각/fisheye/360/rolling shutter/distorted lens)
- [[SLAM]] — Simultaneous Localization and Mapping 개요
- [[Kullback-Leibler Divergence]] — 두 분포의 다름(정보 손실)을 재는 비대칭 척도 (정의·성질·가우시안 폐형·forward/reverse·용도)
- [[Image Retrieval]] — "이미지 던지면 비슷한 거" 일반 원리 (bi/cross-encoder × global/local, ANN 검색: HNSW/IVF-PQ/LSH, FAISS)
- [[Visual Place Recognition]] — VPR global-descriptor 계열 진화·SOTA (NetVLAD→MixVPR→SALAD/BoQ→SelaVPR++/TeTRA/D²-VPR) + 벤치마크·툴링·fisheye 주의

## Research (`03_Research/Claude/`)

- [[Gaussian-Splatting-Deblurring]] — motion/defocus blur 입력에서 sharp 3DGS 복원
- [[Gaussian-Splatting-Robust-Input]] — moderate FoV (D455급) + 저조도 / 노이즈 / 저해상도 입력 대응
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — 3DGS-SLAM에서 loop closure와 글로벌 일관성
- [[Gaussian-Splatting-Resolution-and-Intrinsics]] — 해상도/intrinsic/SR/SfM 간 결합
- [[Gaussian-Splatting-Point-Augmentation]] — 초기 point cloud 및 가우시안 증강 / 대체
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] — MP-SfM + 3DGS vs VGGT/MASt3R/feed-forward 등 대안 비교
- [[Gaussian-Splatting-Mesh-NVS-Dense-Init]] — Mesh + NVS 동시 개선용 dense init / mesh-aware GS variant 결정 매트릭스
- [[Gaussian-Splatting-Floater-Removal]] — 3DGS의 floater 원인과 카테고리별 제거 방법 (densification 개선 / depth prior / SDS / surface-aligned / post-hoc)
- [[Gaussian-Splatting-Densification-in-Nerfstudio]] — gsplat + Nerfstudio 환경에서 오늘 바로 시도 가능한 densification 개선 기법들 (Tier 1~4 + 도입 순서 + 함정)
- [[Gsplat-Simple-Trainer-3DGUT-Recipes]] — gsplat의 simple_trainer.py + 3DGUT + MCMC 사용자가 즉시 시도할 수 있는 개선 레시피 (CLI / patch / dense init / depth loss)
- [[MP-SfM-vs-VGGT]] — MP-SfM vs VGGT 계열 직접 비교 (paradigm, 정량, scaling, 3DGS 다운스트림)
- [[DUSt3R-MASt3R-Pow3R-Comparison]] — DUSt3R/MASt3R/Pow3R 3부작 직접 비교 (공통 DNA, 마스터 테이블, feature 심층, 벤치마크 교차, 진화 서사, 결정 가이드)
- [[Depth-Augmented-SfM]] — MP-SfM 처럼 depth prior로 COLMAP 정확도/density 끌어올린 연구 카테고리별 (tight integration / foundation model / dense matcher / NeRF post-hoc)
- [[Omnidirectional-Fisheye-SfM-Dense-GS]] — Insta360 류 360/fisheye 입력의 SfM→dense→Gaussian Splatting 논문 지도 (ERP-native: OmniGS/ODGS/SC-OmniGS, fisheye-native: Fisheye-GS/3DGUT, feed-forward: Splatter-360, SfM front-end: SphereSfM + 시나리오별 추천)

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
- [[Omnidirectional-Fisheye-SfM-Dense-GS-verification]] — Claude self-verification (Codex fallback, 2026-06-25)

## Meta (`05_Meta/`)

- (비어있음 — workflow, template, lint rule 추가 예정)