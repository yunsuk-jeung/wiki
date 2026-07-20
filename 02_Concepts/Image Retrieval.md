---
title: Image Retrieval
type: concept
status: reviewed
author: Claude
date: 2026-07-10
tags: [image-retrieval, embedding, nearest-neighbor, ANN, bi-encoder, vector-search, CBIR, VPR]
aliases: [Image Retrieval, content-based image retrieval, CBIR, image similarity search, nearest neighbor search]
---

# Image Retrieval

## Summary

**"이미지를 던지면 비슷한 이미지를 돌려주는"** 시스템의 일반 원리. 거의 모든 확장 가능한
구현은 두 단계로 나뉜다:

1. **인코딩** — 각 이미지를 벡터(descriptor/embedding)로 변환
2. **최근접 검색** — query 벡터에 가장 가까운 DB 벡터를 (근사) 검색

[[Visual Place Recognition]](같은 장소 찾기)은 이 틀의 특수 사례이며, CLIP 검색·상품
검색·얼굴인식·복제탐지도 모두 같은 구조를 공유한다. 이 페이지는 그 공통 패러다임과
**ANN(Approximate Nearest Neighbor) 검색**을 정리한다.

---

## Core Concepts — 두 개의 설계 축

### 축 1. 비교 방식: Bi-encoder vs Cross-encoder

| | 방식 | 확장성 | 정확도 | 용도 |
|---|---|---|---|---|
| **Bi-encoder (embedding)** | 이미지 각각을 **독립적으로** 벡터화 → 오프라인 인덱스 → query도 벡터화 후 ANN | ✅ 수백만~수십억 | 좋음 | **"던지면 비슷한 거"의 표준** |
| **Cross-encoder (pairwise)** | 두 이미지를 **함께** 넣어 유사도 점수 직접 출력 | ❌ 인덱스 불가, query마다 N번 | 최고 | top-k **재랭킹**만 |

핵심: 검색이 성립하려면 DB를 **미리 벡터로 인덱싱**해야 한다 → bi-encoder가 사실상
표준. Cross-encoder는 pre-compute가 안 돼 shortlist 재정렬에만. (텍스트 RAG의
embedding + vector DB와 동일 패턴.)

### 축 2. 표현 granularity: Global vs Local

- **Global descriptor (이미지당 1벡터)** — 빠르고 인덱싱 쉬움. VPR(SALAD/BoQ), 대부분 CBIR.
- **Local features (이미지당 여러 개)** — SIFT/SuperPoint/DELG 등 국소 descriptor + mutual-NN
  매칭 + **RANSAC 기하 검증**. 정확하지만 무거움 → 보통 재랭킹.

→ 고정밀 시스템 = **global(빠른 shortlist) → local matching(정밀 검증)** 2-stage.
([[Visual Place Recognition]] 의 one-stage vs two-stage와 동일 개념.)

---

## "비슷하다"는 태스크가 정의한다

구조(embedding + ANN)는 같고, **contrastive/triplet 학습에서 positive를 무엇으로 두느냐**
가 모델을 가른다.

| "비슷함"의 의미 | 대표 embedding 모델 | positive 정의 |
|---|---|---|
| 같은 **장소** (시점/조명/계절 무관) | [[Visual Place Recognition]]: NetVLAD→SALAD/BoQ | 같은 GPS 장소 |
| 같은 **물체/랜드마크 instance** | DELG, GeM, Google Landmarks 계열 | 같은 landmark |
| 의미가 **유사** (텍스트-이미지 포함) | **CLIP / SigLIP** | 이미지↔캡션 쌍 |
| 범용 시각 유사 (무학습) | **DINOv2** CLS 임베딩 (AnyLoc이 그대로 VPR에 사용) | self-supervised |
| **복제/near-duplicate** | SSCD, copy-detection | 같은 원본의 변형 |
| 같은 **사람 얼굴** | ArcFace | 같은 identity |

---

## 최근접 검색 — Exact vs ANN

거리 계산 자체는 자명(cosine/L2/Hamming). 문제는 **N개 중 최소를 빨리 찾기**.

### Exact (brute-force)
- query를 DB 전체와 비교, 최소값. **O(N·D)**.
- N이 수천~수만이면 최선 (GPU 행렬곱이면 수백만도 감당). **한 건물/세션 규모 VPR엔
  이걸로 충분** (FAISS `IndexFlatIP`).

### ANN (Approximate Nearest Neighbor)
- N이 크면(도시 규모, 백만~십억) index로 후보를 좁힌 뒤 그 안에서만 거리 계산.
  recall 소폭 희생 → 속도 수십~수천 배.

| 계열 | 아이디어 | 대표 | 특징 |
|---|---|---|---|
| **Graph** | navigable graph를 greedy 탐색 | **HNSW**, NSG, DiskANN(Vamana) | in-memory 최강 recall/속도, 메모리 큼 |
| **Quantization** | 코드북 압축 + lookup 근사거리 | **PQ**, **IVF-PQ**, OPQ, ScaNN | 메모리 극소, 십억 규모. FAISS 주력 |
| **Inverted File (IVF)** | k-means 셀 분할, 가까운 nprobe개만 | IVF(+PQ) | coarse filtering |
| **Hashing (LSH)** | 가까운 벡터가 같은 버킷 충돌 | LSH, **binary+Hamming** | **이진 descriptor 최적** |

실무 표준 = **HNSW**(고recall·인메모리) 또는 **IVF-PQ**(대규모·저메모리).

### 거리 metric ↔ 인덱스
- **cosine** → L2-normalize 후 **inner product** (VPR/CLIP 대부분)
- **L2** → 그대로
- **Hamming** → **이진 descriptor**(예: [[Visual Place Recognition|TeTRA]]의 binary
  embedding ±1) → XOR + popcount로 초고속. TeTRA가 이진화한 이유가 이 단계.

### 튜닝 삼각 트레이드오프 (recall ↔ latency ↔ memory)
- IVF `nprobe`↑ → recall↑ 속도↓
- HNSW `M`/`efSearch`↑ → recall↑ 속도↓ 메모리↑
- PQ 코드 길이↑ → 정확↑ 메모리↑

---

## 전형적 파이프라인 (대규모)

1. DB descriptor normalize → **index 빌드** (오프라인 1회)
2. query 탐색 → **후보 top-k** 추림
3. 후보에 **정확 거리 재계산**(re-rank), 필요시 **local matching 기하검증** (2-stage)
4. 최종 nearest 반환

---

## 라이브러리 / 벡터 DB

- **FAISS**(Meta, 사실상 표준), **ScaNN**(Google), **hnswlib**, **Annoy**(Spotify),
  **DiskANN**(SSD 십억 규모)
- 운영형 벡터 DB: **Milvus, Qdrant, Weaviate, pgvector**

---

## 상황별 선택

- **한 건물/세션(수천~수만)** → brute-force flat(`IndexFlatIP`) + GPU
- **도시/대규모** → **HNSW**(메모리 여유) 또는 **IVF-PQ**(메모리 절약)
- **이진 descriptor(TeTRA류)** → binary index + Hamming
- **SfM 이미지 페어링 고전** → COLMAP `vocab_tree_matcher` = 계층 k-means
  **vocabulary tree(BoW)** 기반 ANN. VPR global descriptor + ANN으로 대체/보강 가능
  → [[Depth-Augmented-SfM]] 맥락.

---

## Related Pages

- [[Visual Place Recognition]] — 같은 장소 검색(이 페이지의 대표 특수 사례)
- [[Depth-Augmented-SfM]] — SfM 이미지 페어링에서의 retrieval
- [[Gaussian-Splatting-SLAM-Loop-Closure]] — loop closure 프론트엔드
- [[Omnidirectional-Fisheye-SfM-Dense-GS]] — fisheye/360 입력 시 perspective reproject 주의
- [[NetVLAD]] — 고전 global aggregation (stub)

## Sources

- Bi/cross-encoder·global/local 구분, 2-stage retrieval — VPR/CBIR 리뷰 공통 프레이밍.
- ANN: Malkov & Yashunin, **HNSW** (TPAMI 2020). Jégou et al., **Product Quantization**
  (TPAMI 2011). Johnson et al., **FAISS: Billion-scale similarity search** (2017).
  Guo et al., **ScaNN: Anisotropic Vector Quantization** (ICML 2020).
- 임베딩 모델: **CLIP**(ICML 2021), **DINOv2**(2023), **AnyLoc**(RA-L 2023),
  **ArcFace**(CVPR 2019), **SSCD**(CVPR 2022).
- SfM 페어링: COLMAP vocab-tree (Schönberger & Frahm, CVPR 2016).
