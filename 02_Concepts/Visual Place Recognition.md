---
title: Visual Place Recognition
type: concept
status: reviewed
author: Claude
date: 2026-07-10
tags: [VPR, place-recognition, global-descriptor, image-retrieval, loop-closure, SfM, DINOv2, NetVLAD]
aliases: [VPR, Visual Place Recognition, place recognition, global descriptor]
---

# Visual Place Recognition (VPR)

## Summary

**Visual Place Recognition (VPR)** 은 query 이미지가 찍힌 **장소를 geo-tagged 참조
DB에서 검색**하는 문제. 각 이미지를 하나의 **global descriptor(벡터)** 로 인코딩하고
nearest-neighbor 검색으로 같은 장소를 찾는다. SfM/SLAM에서는:

- **이미지 페어링** — COLMAP vocab-tree 대신 retrieval로 매칭 후보 선정 (대규모·저오버랩)
- **loop closure** — SLAM 프론트엔드에서 재방문 인식 → [[Gaussian-Splatting-SLAM-Loop-Closure]]
- **re-localization** — 기존 맵에 새 프레임 정렬

이 페이지는 **one-stage global-descriptor 계열**(MixVPR 라인)의 진화와 현재 SOTA를 정리.

---

## Core Concepts

VPR 시스템은 세 축으로 정의된다 (2024~2026 리뷰 공통 프레이밍):

1. **Backbone** — local feature 추출. CNN(ResNet) → **Vision Transformer, 특히 DINOv2**
   (self-supervised, 142M 이미지 사전학습, 조명·계절·시점 강건)로 이동.
2. **Aggregation head** — local feature → 하나의 global 벡터. VPR 발전의 핵심 무대.
   - **NetVLAD** (residual clustering) · **GeM** pooling — 고전 baseline
   - **MixVPR** (MLP-Mixer feature mixing) · **SALAD** (optimal transport) ·
     **BoQ** (learnable queries) · **VLAD 변형**(SuperVLAD)
3. **Training objective** — contrastive/triplet (GSV-Cities) vs classification
   (CosPlace/EigenPlaces) vs adapter fine-tuning(foundation model).

**One-stage vs two-stage**:
- **one-stage(global only)**: descriptor 검색만. 빠름. (MixVPR/SALAD/BoQ)
- **two-stage(retrieve + re-rank)**: global로 후보 뽑고 local matching으로 재정렬.
  정확하지만 느림. 최근엔 벤치마크 포화로 **re-ranking이 오히려 해가 될 수 있다**는
  지적(CVPR 2025 workshop "To Match or Not to Match") — matching을 재랭킹이 아닌
  **신뢰도 검증**에 쓰자는 흐름.

---

## 진화 (lineage)

```
NetVLAD (CVPR'16) ─ GeM pooling
   │
   ├─ CosPlace (CVPR'22, 분류학습) ─ EigenPlaces (ICCV'23, 시점강건)
   │
   └─ MixVPR (WACV'23, feature mixing)          ← 이 페이지의 기준점
        │
        │   [DINOv2 시대 — 현 SOTA]
        ├─ SALAD (CVPR'24, optimal transport)  ─ +CliqueMining → SALAD-CM
        ├─ BoQ (CVPR'24, learnable queries)     ← MixVPR 저자 직계 후속
        ├─ CricaVPR (CVPR'24, cross-image corr) ─ SciceVPR('25)
        │
        │   [효율화·적응 — 2024~2026]
        ├─ SuperVLAD (NeurIPS'24, compact VLAD)
        ├─ EffoVPR (ICLR'25, 128D, self-attn re-ranker)
        ├─ SelaVPR → SelaVPR++ (TPAMI'25, adapter + binary 2-stage)
        ├─ TeTRA-VPR (IEEE'25, ternary/2-bit 양자화)
        ├─ EDTformer ('24, decoder transformer + LoRA)
        └─ D²-VPR (AAAI'26, distillation + deformable aggregation)
```

**패러다임 이동**: 2024년 BoQ/SALAD가 DINOv2 backbone + 학습형 aggregation으로 정확도
천장을 세운 뒤, 2025~2026은 새 aggregation보다 **효율화(양자화·adapter·distillation)**
와 **멀티모달/implicit aggregation**(language, LVLM)으로 무게가 이동. 벤치마크(Pitts,
MSLS) 포화가 배경.

---

## SOTA 표

| 방법 | venue | backbone | aggregation | dim | 저장소 |
|---|---|---|---|---|---|
| **BoQ** | CVPR 2024 | DINOv2-B | learnable queries + cross-attn | 12288 | `amaralibey/Bag-of-Queries` |
| **SALAD** | CVPR 2024 | DINOv2-B | optimal transport(Sinkhorn)+dustbin | 8448 | `serizba/salad` |
| **CricaVPR** | CVPR 2024 | DINOv2 | cross-image correlation | — | `Lu-Feng/CricaVPR` |
| **SuperVLAD** | NeurIPS 2024 | DINOv2 | compact VLAD (초저차원) | 작음 | `Lu-Feng/SuperVLAD` |
| **EffoVPR** | ICLR 2025 | DINOv2 | internal ViT pooling + re-rank | **128** | — |
| **SelaVPR++** | **IEEE TPAMI 2025** | frozen DINOv2 | MultiConv adapter, **binary→float 2-stage** | — | `Lu-Feng/SelaVPRplusplus` |
| **TeTRA-VPR** | **IEEE 2025** | ternary ViT(2-bit)+8-bit act | binary embedding(±1, Hamming 검색) | — | (arXiv:2503.02511) [[2025_TeTRA-VPR_A_Ternary_Transformer_Approach_for_Compact_Visual_Place_Recognition\|심층분석]] |
| **EDTformer** | 2024 (IEEE 계열) | DINOv2-B | decoder transformer + LoRA (최속 ~9.16ms) | — | (arXiv:2412.00784) |
| **D²-VPR** | **AAAI 2026** | VFM(distilled) | deformable aggregation, param/FLOPs −60% | — | (arXiv:2511.12528) |
| **MegaLoc** | CVPR 2025 WS | DINOv2 | SALAD (多데이터·기법 강학습) | ~8448 | `gmberton/MegaLoc` (HF 공개) |
| **Pair-VPR** | IEEE RA-L 2025 | ViT | place-aware pretrain + pair classification(2-stage) | — | `csiro-robotics/Pair-VPR` |
| **SAGE** | ICLR 2026 | — | spatial-visual graph exploration | 4096 | — |
| MixVPR | WACV 2023 | ResNet | MLP-Mixer mixing | 4096 | `amaralibey/MixVPR` |
| AnyLoc | RAL 2023 | DINOv2 | VLAD, **training-free** zero-shot | — | (universal, 도메인 무관) |

> **MegaLoc = SfM/localization 실무 최적 default.** VPR뿐 아니라 Landmark Retrieval·Visual
> Localization(LaMAR 신SOTA)까지 겸하는 **범용 단일 retrieval 모델** → **SfM 이미지 페어링·
> loop closure에 정조준**. OOD 강건성이 좋아 fisheye/360에도 상대적으로 안전. (arXiv:2502.17237)

### 벤치마크 who-wins-where (2024~25 비교 논문 종합)

- **BoQ**: Pittsburgh, SF Landmark, St.Lucia 최고 (단 dim 12288 → 저장/검색 비용↑)
- **SALAD(+CliqueMining)**: Pitts250k, MSLS 강세, accuracy/cost 균형 우수
- **SelaVPR**: Nordland, Tokyo247
- 대체로 **BoQ ≥ SALAD** 이나 descriptor 차원 차이(12288 vs 8448) 고려 필요.

> **효율화 모델의 정확도 포지셔닝 주의**: TeTRA 등 양자화 모델의 "recall 무손실"은
> **효율 baseline(EigenPlaces/CosPlace) 대비**이지 full-precision(DINOv2-BoQ) 대비가
> 아니다. TeTRA-BoQ는 모델 −69%·지연 −35%로 CNN baseline을 넘지만, teacher 대비
> **야간·강한 appearance 변화에서 격차 큼**(예: SVOX-Night 64.9 vs 97.2, −32%p).

> **⚠️ 양자화 모델은 GPU 서버 추론엔 이득 없음 (레포 코드 검증)**: TeTRA의 ternary는
> **저장 형식이지 연산 형식이 아니다.** 공식 구현이 int8 양자화 후 다시 `.float()`로 캐스팅해
> **dense float matmul**을 돌리므로 GPU 추출 FLOPs는 float ViT-B와 동일(+캐스팅 오버헤드).
> 실이득은 (1) 모델 저장 400→49MB, (2) binary descriptor의 Hamming 매칭(popcount) 뿐.
> 추출 가속은 T-MAC/BitBLAS/NPU 커널로 변환해야 실현되며 레포에 미구현.
> → **엣지·전용HW 타깃이 아니면 양자화 계열은 무의미.** 자세히
> [[2025_TeTRA-VPR_A_Ternary_Transformer_Approach_for_Compact_Visual_Place_Recognition|TeTRA 노트 §코드검증]].

### 배포 타깃별 선택
- **GPU 서버 (정확도 우선)** → **MegaLoc**(SfM/localization) 또는 **BoQ / SALAD-CM**(순수 VPR).
  서버에선 dim(8448~12288)·양자화 무시 가능. 최대 정밀도는 **global → LightGlue 기하검증
  2-stage**(SfM이면 어차피 수행).
- **엣지·온보드 (예산 제약)** → SelaVPR++(binary 2-stage) / TeTRA(ternary, 전용 런타임 전제) / SuperVLAD.

---

## 오픈소스 & 툴링

- **`gmberton/VPR-methods-evaluation`** (★197) — 10+ VPR 모델을 파라미터 하나로 스왑해
  벤치마크. **자기 데이터 평가의 1순위 도구.**
- **`amaralibey/OpenVPRLab`** (★172) / **`amaralibey/gsv-cities`** (★135) — 학습 프레임워크·데이터셋.
- 대부분 저장소는 연구용 공개(라이선스는 repo별 확인 권장).

---

## Fisheye / 360 주의 (이 vault 파이프라인 연결)

위 모델들은 전부 **perspective 이미지 학습** → fisheye/ERP를 직접 넣으면 도메인 갭으로
recall 저하. [[Omnidirectional-Fisheye-SfM-Dense-GS]] §0의 원칙과 동일하게 **perspective
tile/cubemap으로 reproject 후** descriptor를 추출하는 것을 권장. Insta360 SfM에서
retrieval 기반 이미지 페어링·loop closure에 쓸 때 특히 중요.

---

## 실무 선택 가이드

- **SfM 페어링·loop closure (GPU 서버)** → **MegaLoc** (localization까지 겸하는 범용, OOD 강건).
- **정확도 최우선(순수 VPR)** → **BoQ** 또는 **SALAD + CliqueMining**.
- **최대 정밀도** → global(MegaLoc/SALAD) → **LightGlue 기하검증 2-stage** (SfM이면 어차피 수행).
- **엣지 / 저장 효율** → **SelaVPR++**(binary 2-stage) / **SuperVLAD**(초저차원) / **TeTRA**
  (ternary — 단 GPU 추출 가속 없음, 전용 런타임 전제. 위 ⚠️ 참고).
- **초compact descriptor** → **EffoVPR** (128D).
- **학습 없이 바로** → **AnyLoc** (DINOv2 zero-shot, 도메인 무관).

---

## Sources

- Arandjelović et al. **NetVLAD**, CVPR 2016.
- Berton et al. **CosPlace** (CVPR 2022) · **EigenPlaces** (ICCV 2023).
  `gmberton/CosPlace`, `gmberton/EigenPlaces`.
- Ali-bey et al. **MixVPR: Feature Mixing for VPR**, WACV 2023. `amaralibey/MixVPR`.
- Izquierdo & Civera. **SALAD: Optimal Transport Aggregation for VPR**, CVPR 2024.
  `serizba/salad`. + **CliqueMining ("Close, But Not There")** `serizba/cliquemining`.
- Ali-bey et al. **BoQ: A Place is Worth a Bag of Learnable Queries**, CVPR 2024.
  `amaralibey/Bag-of-Queries`.
- Berton & Masone. **MegaLoc: One Retrieval to Place Them All**, CVPR 2025 Workshop (IMW),
  arXiv:2502.17237. `gmberton/MegaLoc` (HF `gberton/MegaLoc`). VPR+Landmark+Localization 범용.
- **Pair-VPR: Place-Aware Pre-training and Contrastive Pair Classification**, IEEE RA-L 2025.
  `csiro-robotics/Pair-VPR`.
- **SAGE: Spatial-visual Adaptive Graph Exploration**, ICLR 2026, arXiv:2509.25723.
  **SciceVPR** (cross-image correlation, Tokyo24/7·AmsterTime SOTA).
- Lu et al. **CricaVPR**, CVPR 2024 · **SuperVLAD**, NeurIPS 2024 ·
  **SciceVPR**, arXiv:2502.20676.
- **EffoVPR**, ICLR 2025, arXiv:2405.18065.
- Lu et al. **SelaVPR** (ICLR 2024) · **SelaVPR++**, **IEEE TPAMI 2025**
  (DOI 10.1109/TPAMI.2025.3629287), `Lu-Feng/SelaVPRplusplus`.
- Grainge et al. **TeTRA-VPR: A Ternary Transformer Approach**, IEEE 2025,
  arXiv:2503.02511.
- **EDTformer: Efficient Decoder Transformer for VPR**, arXiv:2412.00784.
- **D²-VPR**, AAAI 2026, arXiv:2511.12528.
- **AnyLoc: Towards Universal VPR**, IEEE RA-L 2023.
- Sferrazza et al. **To Match or Not to Match**, CVPR 2025 Workshop (IMW),
  arXiv:2504.06116.
- 2026 preprint: **Towards Implicit Aggregation** (arXiv:2511.06024),
  **WeiAD/WeiToP "Faster or Stronger"** (arXiv:2605.20551), **LaVPR** (arXiv:2602.03253).
- Tooling: `gmberton/VPR-methods-evaluation`, `amaralibey/OpenVPRLab`, `amaralibey/gsv-cities`.

## Related Pages

- [[SLAM]] · [[Gaussian-Splatting-SLAM-Loop-Closure]] — loop closure 프론트엔드로서의 VPR
- [[HashBow-vs-DBoW2]] — BoW 기반 place recognition (학습 vocabulary vs LSH)
- [[Depth-Augmented-SfM]] — SfM 이미지 페어링/retrieval 맥락
- [[Omnidirectional-Fisheye-SfM-Dense-GS]] — fisheye/360 입력 시 reproject 주의
- [[NetVLAD]] — 고전 aggregation (stub)
