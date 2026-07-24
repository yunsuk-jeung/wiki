---
title: HashBow vs DBoW2
type: research
status: draft
confidence: medium
date: 2026-07-24
tags: [SLAM, loop-closure, bag-of-words, place-recognition, basalt, DBoW2, LSH]
aliases: [HashBow, DBoW2, BoW Loop Detection]
---

# Loop Detection용 BoW: basalt HashBow vs DBoW2 — 원리 완전 정리

> basalt의 루프 디텍션은 자체 구현 **`HashBow`**(`include/basalt/hash_bow/hash_bow.h`)를 쓴다.
> ORB-SLAM 등에서 널리 쓰는 **DBoW2**와 "역할"은 같지만 "원리"는 크게 다르다.
> 이 문서는 두 기술을 각각 밑바닥 원리부터 수식·코드와 함께 자세히 설명하고, 왜 다른지,
> 어떤 trade-off가 있는지 정리한다.
>
> 관련 코드:
> - `include/basalt/hash_bow/hash_bow.h` — HashBow 전체 구현
> - `include/basalt/utils/common_types.h:90-108` — `FeatureHash`, `HashBowVector` 타입
> - `src/vi_estimator/nfr_mapper.cpp:455-669` — 검출 → BoW 등록 → 질의 → 매칭/검증
> - `src/utils/keypoints.cpp:283-312` — 256비트 descriptor 계산

---

## 0. 공통 배경 — "Bag of Words"가 풀려는 문제

루프 클로저(loop closure)의 첫 단계는 **place recognition**: "지금 보는 장면을 과거에 본 적 있는가?"
이걸 모든 과거 프레임과 이미지를 직접 비교(수천 장 × 수백 descriptor)하면 $O(N^2)$ 로 폭발한다.

**Bag of Words(BoW)** 는 이미지를 **"visual word들의 히스토그램"** 이라는 고정 형태의 희소 벡터로 압축해서,
이 비교를 벡터 유사도 계산 + 역색인 조회로 바꾼다. 텍스트 검색의 "문서 = 단어 히스토그램" 아이디어를
영상 feature descriptor에 그대로 옮긴 것이다.

```
이미지 → [수백 개 local descriptor] → [word 히스토그램(BoW 벡터)] → inverted index 검색
                                    ↑                            ↑
                           "quantization(양자화)"        "빠른 후보 검색"
```

두 방법의 본질적 차이는 딱 하나, **"descriptor를 어떻게 word로 양자화하느냐"** 이다.
- **DBoW2**: 오프라인에서 **학습한 vocabulary tree**의 최근접 leaf로 양자화.
- **HashBow**: 학습 없이 **descriptor 비트 일부를 그대로 잘라(hash)** word로 삼음 (LSH).

나머지(히스토그램화, 정규화, 역색인, 유사도 점수)는 원리적으로 거의 같다.

> **예제 (BoW의 직관)**: word가 {나무, 창문, 바퀴, 간판} 4개뿐이라고 하자.
> - 이미지 A: 나무 3, 창문 1 → 히스토그램 `[3,1,0,0]`
> - 이미지 B: 나무 2, 창문 2 → `[2,2,0,0]`
> - 이미지 C: 바퀴 4 → `[0,0,4,0]`
>
> A와 C는 겹치는 word가 없어 "다른 장소", A와 B는 나무·창문을 공유해 "비슷한 장소"로 판정된다.
> 실제로는 이 "word"가 사람이 정한 개념이 아니라 **descriptor 클러스터(DBoW2)** 또는
> **descriptor 비트 슬라이스(HashBow)** 라는 점만 다르다.

---

## 1. DBoW2 — 학습된 Vocabulary Tree + TF-IDF

> Gálvez-López & Tardós, *"Bags of Binary Words for Fast Place Recognition in Image Sequences"*,
> IEEE T-RO 2012. ORB-SLAM2/3의 loop closing / relocalization 백엔드.

### 1-1. Vocabulary tree 학습 (오프라인, 1회)

대량의 학습 이미지에서 뽑은 descriptor(예: ORB 256비트)를 모아 **계층적 k-means(k-medoids)** 로 클러스터링한다.

- 분기 계수 $k$, 깊이 $L$ 로 트리를 만든다. 각 노드에서 자식 $k$개로 분할하고, 이를 $L$단계 반복.
- **leaf 노드 = visual word.** 총 word 수 $W = k^{L}$ (예: $k=10, L=6 \Rightarrow 10^6 = $ 백만 word).
- 이진 descriptor라 거리(clustering 기준)는 **Hamming distance**, 중심은 비트별 다수결(medoid).

```
                 [root]
         ┌─────────┼─────────┐          각 노드에 "cluster center descriptor" 저장
      [n1]       [n2]  ...  [nk]         (k개 자식)
     ┌─┼─┐      ┌─┼─┐
   ...        ... leaves = words ...      leaf 개수 = k^L
```

> 학습에는 대표성 있는 코퍼스가 필요하고, 결과물은 수 MB~수십 MB짜리 `.voc`(또는 `.bin`) 파일이다.
> 이 파일을 런타임에 로드해서 쓴다.

> **예제 ($k=2, L=2$ 미니 vocabulary, 4비트 descriptor)**: 학습 descriptor 8개를 모아
> Hamming 기반 계층 k-means를 돌린 결과:
> ```
>                     [root]
>            0xxx ┌──────┴──────┐ 1xxx            ← level 1: 상위 비트로 2분할
>          [n0: 중심 0010]   [n1: 중심 1100]
>          ┌────┴────┐        ┌────┴────┐
>       [w0]     [w1]      [w2]     [w3]          ← level 2 leaf = word (k^L = 2^2 = 4개)
>       중심0000  중심0011   중심1010   중심1110
> ```
> 각 노드에는 그 클러스터의 **중심 descriptor**가 저장된다. leaf 4개가 최종 visual word.

### 1-2. descriptor → word 양자화 (런타임)

새 descriptor $d$ 가 들어오면 **루트에서 leaf까지 트리를 내려가며** 각 단계에서 Hamming 거리가 가장 가까운
자식 노드를 고른다. 도달한 leaf가 그 descriptor의 word $w$.

- 비용: $O(k \cdot L)$ 의 Hamming 비교 (백만 word라도 $10 \times 6 = 60$번 비교면 됨). 매우 빠름.
- 이게 "vocabulary tree"의 핵심 이점: word가 백만 개여도 로그 시간에 양자화.

> **예제 (위 트리에 descriptor `1011` 양자화)**:
> - **level 1**: `1011` vs 중심 `0010`(n0)의 Hamming = 3, vs `1100`(n1)의 Hamming = 2 → 가까운 **n1** 선택.
> - **level 2**: n1의 자식 `1010`(w2) Hamming = 1, `1110`(w3) Hamming = 2 → **w2** 선택.
> - 결과: descriptor `1011` → **word w2**. 백만 word짜리 트리라도 이렇게 단계별 최근접만 따라가면 끝.

### 1-3. TF-IDF 가중치

각 word에 두 가지 가중치를 곱한다.

- **TF (term frequency)** — 이 이미지에서 word $w$ 가 나온 빈도.
  $$ \text{tf}(w, I) = \frac{n_{w,I}}{n_I} \quad (\text{이미지 } I \text{의 word 총수 } n_I) $$
- **IDF (inverse document frequency)** — 학습 코퍼스에서 word $w$ 가 **얼마나 희귀한가**. 흔한 word는 변별력이 없다.
  $$ \text{idf}(w) = \log\frac{N}{n_w} \quad (\text{학습 이미지 총 } N \text{장 중 } w \text{를 가진 } n_w \text{장}) $$
  IDF는 **학습 시점에 미리 계산**되어 vocabulary에 저장된다.

이미지의 BoW 벡터 성분:
$$ v_I(w) = \text{tf}(w, I)\cdot \text{idf}(w), \qquad v_I \leftarrow v_I / \lVert v_I \rVert \; (\text{L1 또는 L2 정규화}) $$

> **IDF가 DBoW2의 변별력 핵심이다.** 하늘·아스팔트처럼 어디에나 나오는 패턴(흔한 word)은 IDF가 작아
> 점수 기여가 줄고, 특정 장소에만 나오는 희귀 word가 매칭을 지배하게 만든다.

> **예제 (TF-IDF 계산, 학습 이미지 $N = 1000$)**:
> | word | 학습 코퍼스 등장 $n_w$ | IDF $=\log(N/n_w)$ | 이 이미지 TF | tf·idf |
> |---|---|---|---|---|
> | $w_{\text{흔함}}$ (예: 벽면 텍스처) | 900 | $\log(1000/900)=0.105$ | 0.20 | **0.021** |
> | $w_{\text{희귀}}$ (예: 특정 간판) | 10 | $\log(1000/10)=4.605$ | 0.05 | **0.230** |
>
> TF는 흔한 word가 4배 높지만, IDF 덕분에 최종 가중치는 희귀 word가 **약 11배** 크다.
> → 매칭 점수를 "그 장소에만 있는 특징"이 지배하게 된다. **HashBow에는 이 IDF 보정이 없다.**

### 1-4. Inverted index & Direct index

- **Inverted index**: `word → [(imageId, weight), ...]`. 질의 이미지의 word들만 훑으면 그 word를 공유하는
  후보 이미지들이 바로 나온다. → 후보 검색 $O(N^2)$ 회피.
- **Direct index**: `imageId → (트리 상위 레벨 노드 → 그 노드에 속한 feature들)`. 나중에 **기하 검증** 단계에서
  두 이미지의 feature를 매칭할 때, 같은 상위 노드에 속한 feature끼리만 비교하게 해 매칭을 가속.

### 1-5. 유사도 점수

두 정규화 BoW 벡터 $v_1, v_2$ 의 **L1 score** (DBoW2 기본):
$$ s(v_1, v_2) = 1 - \tfrac{1}{2}\sum_w |v_1(w) - v_2(w)| $$

- 비음수 L1-정규화 벡터에서는 이 값이 **히스토그램 교집합(histogram intersection)** $\sum_w \min(v_1(w), v_2(w))$ 과 동일하다. 범위 $[0, 1]$, 1이면 완전히 같은 분포.
- DBoW2는 여기에 추가로 **normalized similarity** $\eta$ 를 쓴다: 직전 프레임과의 점수 $s(v_t, v_{t-1})$ 로 나눠
  스케일을 정규화($\eta = s(v_t, v_q)/s(v_t, v_{t-1})$). 장면의 전반적 self-similarity 차이를 보정.

> **예제 (L1 score = 히스토그램 교집합)**: word 4개, 정규화 BoW 벡터
> $v_1 = [0.5, 0.3, 0.2, 0.0]$, $v_2 = [0.4, 0.4, 0.0, 0.2]$.
> - $\sum_w |v_1-v_2| = 0.1 + 0.1 + 0.2 + 0.2 = 0.6$ → $s = 1 - 0.5\times0.6 = \mathbf{0.7}$
> - 교집합 $\sum_w \min = 0.4 + 0.3 + 0 + 0 = \mathbf{0.7}$ → **두 값이 정확히 일치** (§2-5에서 HashBow도 같은 값).

### 1-6. 시간 일관성 + 기하 검증 (DBoW2 파이프라인의 마무리)

- **Island / grouping**: 연속한 여러 후보 프레임을 묶어(island) 그룹 단위로 점수를 합산, 튀는 단발 매칭 억제.
- **Temporal consistency**: 같은 영역 매칭이 $k$ 프레임 연속 나와야 인정.
- **Geometric verification**: 최종 후보에 대해 direct index로 feature 매칭 후 **RANSAC(fundamental matrix)** 로 검증.

---

## 2. HashBow — 학습 없는 LSH 방식 (basalt)

basalt는 vocabulary도, 학습도, `.voc` 파일도 없다. **descriptor의 비트 일부를 고정 순열로 잘라낸 값 자체를
word로 삼는다.** 이는 이진 descriptor에 대한 **Locality-Sensitive Hashing(LSH)** 의 가장 단순한 형태다.

### 2-1. 타입 정의 (`common_types.h:90-108`)

```cpp
constexpr static const size_t FEATURE_HASH_MAX_SIZE = 32;
using FeatureHash   = std::bitset<FEATURE_HASH_MAX_SIZE>;              // word = 최대 32비트
using HashBowVector = std::vector<std::pair<FeatureHash, double>>;     // (word, weight) 희소 벡터
```

- descriptor는 256비트 (`std::bitset<256>`), 그래서 `HashBow<256>`.

### 2-2. descriptor → word: `compute_hash()` (양자화 = 비트 슬라이싱)

```cpp
inline FeatureHash compute_hash(const std::bitset<N>& descriptor) const {
  FeatureHash res;
  for (size_t i = 0; i < num_bits; ++i)
    res[i] = descriptor[word_bit_permutation[i]];   // 고정 순열의 앞 num_bits개 비트만 추출
  return res;
}
```

- `word_bit_permutation` 은 하드코딩된 **랜덤 비트 순열**(`random_bit_permutation[512]`)에서 $N(=256)$ 미만
  인덱스만 골라 만든 `compute_permutation()`의 결과 — 컴파일 타임 상수. 즉 **모든 프레임이 같은 비트 위치**를 본다.
- `num_bits = config.mapper_bow_num_bits`(기본 **16**). 256비트 중 미리 정해진 16개 비트만 뽑아 만든 16비트 값이 word.
- word 공간 크기 $2^{\text{num\_bits}} = 2^{16} = 65536$.

> **왜 이게 "말이 되는" word인가 (LSH 원리)**: 두 descriptor가 원래 비슷하면(Hamming 거리 작음),
> 임의로 고른 같은 비트 부분집합도 같을 확률이 높다. 반대로 다르면 어긋날 확률이 높다.
> 따라서 "같은 비트 슬라이스 값 = 같은 word" 로 묶으면, **학습 없이도** 비슷한 descriptor가 같은 word로
> 모이는 효과가 생긴다. 이것이 LSH(비트 샘플링 계열)의 핵심.
>
> **trade-off**: num_bits가 크면 word가 세분화(정밀↑, 충돌↓)되지만 같은 word로 안 묶여 recall↓.
> 작으면 recall↑지만 흔한 충돌로 변별력↓. basalt는 16으로 타협.

> **예제 ($N=8$비트 descriptor, `num_bits=3`, 순열이 비트 {5,1,6}을 고른다고 가정)**:
> descriptor를 비트 인덱스 `[7 6 5 4 3 2 1 0]` 로 표기.
> - $d_A$ = `1 0 1 1 0 0 1 0` → 비트5=1, 비트1=1, 비트6=0 → word = `(1,1,0)` = **`011`b = 3**
> - $d_B$ = `1 0 1 0 1 0 1 1` → 비트5=1, 비트1=1, 비트6=0 → word = `(1,1,0)` = **3** (원본은 3비트 다르지만 선택한 3비트가 같아 **같은 word**)
> - $d_C$ = `0 1 0 0 0 0 0 0` → 비트5=0, 비트1=0, 비트6=1 → word = `(0,0,1)` = **`100`b = 4**
>
> $d_A, d_B$ 는 비슷해서 같은 word 3으로 묶였고(LSH가 노린 효과), $d_C$ 는 달라서 다른 word 4가 됐다.
> **학습 없이 비트를 자르기만 했는데** 유사 descriptor가 모였다는 게 핵심.
> (실제 basalt는 256비트에서 16비트를 뽑아 word ∈ [0, 65535].)

### 2-3. 프레임 → BoW 벡터: `compute_bow()` (TF + L1 정규화, **IDF 없음**)

```cpp
std::unordered_map<FeatureHash, double> bow_map;
for (size_t i = 0; i < descriptors_size; i++) {
  hashes[i] = compute_hash(descriptors[i]);
  bow_map[hashes[i]] += 1.0;              // 같은 word 개수 카운트 (TF)
}
double l1_sum = 0;
for (auto& kv : bow_map) { bow_vector.push_back(kv); l1_sum += |kv.second|; }
for (auto& kv : bow_vector) kv.second /= l1_sum;   // L1 정규화
```

- word별 등장 횟수를 세고(term frequency), **L1 정규화**만 한다.
- **IDF가 없다** — 코퍼스 통계가 없으니 "흔한 word 깎아내리기"를 못 한다. DBoW2와의 가장 큰 변별력 차이.

> **예제 (프레임 하나의 descriptor 5개 → BoW 벡터)**: `compute_hash`로 얻은 word가
> `[3, 3, 4, 3, 7]` 이라 하자.
> - 카운트(TF): word 3 → 3회, word 4 → 1회, word 7 → 1회, 합 5.
> - L1 정규화: `bow_vector = { (3, 0.6), (4, 0.2), (7, 0.2) }`.
>
> DBoW2였다면 여기 각 word에 idf를 더 곱했겠지만, HashBow는 여기서 끝(TF만).

### 2-4. DB 등록: `add_to_database()` (inverted index)

```cpp
inline void add_to_database(const TimeCamId& tcid, const HashBowVector& bow_vector) {
  for (const auto& kv : bow_vector)
    inverted_index[kv.first].emplace_back(tcid, kv.second);   // word → [(frame, weight)]
}
```

- DBoW2와 동일한 **역색인**. 자료구조는 TBB `concurrent_unordered_map` (병렬 등록).
- **direct index는 없다.** 그래서 이후 feature 매칭은 가속 없이 brute-force로 한다(§3).

### 2-5. 후보 질의: `querry_database()` (히스토그램 교집합 점수)

```cpp
for (const auto& kv : bow_vector) {                       // 질의 프레임의 각 word
  auto it = inverted_index.find(kv.first);
  if (it != inverted_index.end())
    for (const auto& v : it->second)                      // 그 word를 가진 DB 프레임들
      if (!max_t_ns || v.first.frame_id < *max_t_ns)      // "과거" 프레임만
        scores[v.first] += |kv.second - v.second| - |kv.second| - |v.second|;
}
for (auto& kv : scores) results.emplace_back(kv.first, -kv.second / 2.0);
// 상위 num_results개만 partial_sort
```

**점수식의 정체 — 히스토그램 교집합**: 공유 word $w$ 에서 질의 가중치 $q_w\ge0$, DB 가중치 $v_w\ge0$ 일 때
$$ |q_w - v_w| - q_w - v_w = -2\min(q_w, v_w) $$
누적 후 $-\tfrac12$ 를 곱하므로 최종 점수는
$$ \text{score} = \sum_{w \in \text{공유}} \min(q_w, v_w) \; \in [0, 1] $$
즉 **두 L1-정규화 BoW 벡터의 히스토그램 교집합**이다.

> 흥미롭게도 이는 DBoW2의 L1 score(§1-5)와 **수학적으로 동일한 형태**다.
> 결국 두 방법의 점수 계산은 같고, **차이는 (a) word를 만드는 방식(학습 vocabulary vs LSH),
> (b) 가중치에 IDF가 있느냐 없느냐** 뿐이다.

- `max_t_ns` 로 **자기보다 과거 프레임만** 후보로 제한 → 미래 매칭 방지, 자기 자신 제외.
- 상위 `mapper_num_frames_to_match`(기본 30)개만 반환.

> **예제 (질의 점수 누적, 코드 그대로 따라가기)**:
> 질의 프레임 $Q$ 의 `bow_vector = {(3,0.6),(4,0.2),(7,0.2)}`. 역색인에 DB 프레임 $F$ 가
> word 3에 0.5, word 4에 0.1, word 9에 0.4 로 들어 있다 (word 7·9는 한쪽에만 존재).
>
> $Q$ 의 word를 하나씩 훑으며 `scores[F] += |q−v| − |q| − |v|`:
> - word 3: $F$ 에 있음 → `|0.6−0.5| − 0.6 − 0.5 = 0.1 − 1.1 = −1.0`
> - word 4: $F$ 에 있음 → `|0.2−0.1| − 0.2 − 0.1 = 0.1 − 0.3 = −0.2`
> - word 7: $F$ 에 **없음** → 건너뜀(역색인에 $F$ 항목 없음)
> - 누적 `scores[F] = −1.2` → 반환값 `−scores/2 = 0.6`
>
> **검산 (히스토그램 교집합)**: 공유 word는 3,4 뿐. $\min(0.6,0.5) + \min(0.2,0.1) = 0.5 + 0.1 = \mathbf{0.6}$. 일치.
> 이 0.6 은 threshold 0.04 보다 훨씬 크므로 $F$ 는 루프 후보로 채택된다.

---

## 3. basalt에서의 전체 루프 디텍션 파이프라인 (`nfr_mapper.cpp`)

HashBow는 "후보 검색"까지만 담당하고, DBoW2의 island/temporal/geometric 검증 중 **기하 검증만** 뒤에 붙는다.

```
detect_keypoints() [455-511]
  각 이미지: goodFeaturesToTrack → angle → 256bit descriptor
           → compute_bow()  → add_to_database()          # DB 구축

match_all() [555-669]
  각 프레임:
    querry_database(bow, 30, results, &frame_id)          # ── 탐지: 과거 유사 프레임 후보
    for 후보: if score > mapper_frames_to_match_threshold(0.04)
                 → ids_to_match 에 (i,j) 추가
  ── 병렬 기하 검증 ──
    matchDescriptors(hamming ≤ 70, ratio 1.2)             # brute-force (direct index 없음)
    if matches > mapper_min_matches(20):
        findInliersRansac(threshold 5e-5)                 # ── 확정: RANSAC 기하 검증
    inlier 있으면 feature_matches 에 등록
  → build_tracks() → setup_opt() → optimize() 로 전역 최적화에 반영
```

- **탐지 = BoW 점수 threshold**, **확정 = descriptor 매칭 + RANSAC**.
- DBoW2에 있는 **temporal consistency(연속 프레임 island)** 단계는 basalt엔 **없다**. BoW 후보를 바로 기하 검증한다.
- direct index가 없어 descriptor 매칭이 brute-force라, 후보 수(30)와 min_matches(20)로 비용을 억제한다.

> **예제 (한 프레임의 루프 확정 여부, end-to-end)**: 로봇이 복도를 한 바퀴 돌아 출발점 근처로 왔다.
> 현재 프레임 $F_{500}$ (t=500), 과거에 같은 곳을 본 $F_{20}$ (t=20)이 DB에 있다.
> 1. `querry_database(F₅₀₀.bow, 30, results, &500)` → `max_t_ns=500` 이라 $F_{20}$ 등 과거 프레임만 후보.
>    $F_{20}$ 점수 0.12 로 상위에 올라옴.
> 2. `0.12 > 0.04(threshold)` → `(500, 20)` 를 `ids_to_match` 에 추가. **← 루프 "탐지" 성공**
> 3. `matchDescriptors(F₅₀₀, F₂₀, hamming≤70, ratio 1.2)` → 공통 특징 45쌍 매칭.
> 4. `45 > 20(min_matches)` → `findInliersRansac(threshold 5e-5)` → inlier 38쌍 생존. **← 기하 검증 통과 = 확정**
> 5. `feature_matches[(F₅₀₀,F₂₀)]` 등록 → `build_tracks()` 에서 두 시점을 잇는 track 생성 →
>    `optimize()` 의 reprojection 잔차로 들어가 **누적 드리프트를 당겨 닫는다(loop closure)**.
>
> 만약 3~4에서 매칭·inlier가 부족했다면(BoW는 비슷했지만 실제로는 다른 장소, 즉 perceptual aliasing),
> 후보는 여기서 버려진다 — HashBow의 약한 변별력을 RANSAC이 걸러주는 지점.

### 관련 config (`src/utils/vio_config.cpp:94-102`)

| 파라미터 | 기본 | 의미 |
|---|---|---|
| `mapper_bow_num_bits` | 16 | descriptor 256비트 중 word로 쓸 비트 수 (→ 2¹⁶ word) |
| `mapper_num_frames_to_match` | 30 | 프레임당 BoW 상위 후보 수 |
| `mapper_frames_to_match_threshold` | 0.04 | 후보 채택 히스토그램 교집합 점수 임계값 |
| `mapper_detection_num_points` | 800 | 프레임당 검출 코너 수 |
| `mapper_max_hamming_distance` | 70 | descriptor 매칭 허용 해밍거리 |
| `mapper_second_best_test_ratio` | 1.2 | 1st/2nd best ratio 테스트 |
| `mapper_min_matches` | 20 | 기하 검증 시도 최소 매칭 수 |
| `mapper_ransac_threshold` | 5e-5 | RANSAC inlier 임계값 |

---

## 4. 한눈에 보는 비교

| 항목 | **DBoW2** | **basalt HashBow** |
|---|---|---|
| word 정의 | 학습된 vocabulary tree의 leaf 클러스터 | descriptor 비트 부분집합 값 (LSH) |
| 학습 필요 | **O** (계층적 k-means, 코퍼스 필요) | **X** (training-free) |
| 사전 파일 | `.voc`/`.bin` (수 MB~수십 MB) 로드 | 없음 |
| word 수 | $k^L$ (예 ~10⁶) | $2^{\text{num\_bits}}$ (기본 2¹⁶) |
| 양자화 비용 | 트리 순회 $O(kL)$ | 비트 슬라이싱 $O(\text{num\_bits})$ |
| 가중치 | **TF-IDF** (코퍼스 IDF) | **TF만** (IDF 없음) |
| 정규화 | L1 / L2 | L1 |
| 유사도 점수 | L1 score = 히스토그램 교집합 | 히스토그램 교집합 (수식 동일) |
| inverted index | O | O |
| direct index (매칭 가속) | O | **X** (brute-force 매칭) |
| temporal consistency | O (island + k-연속) | **X** |
| 기하 검증 | O (RANSAC, direct index 활용) | O (RANSAC, brute-force 매칭) |
| 스케일 불변성 | descriptor가 피라미드 기반이면 O | **X** (basalt descriptor는 단일 스케일) |

---

## 5. Trade-off — 왜 basalt는 HashBow를 택했나

**HashBow의 장점**
1. **학습·사전 불필요** — 도메인(실내/실외/로봇 환경)에 맞는 vocabulary를 미리 학습·배포할 필요가 없다.
   basalt는 다양한 데이터셋(EuRoC/TUM-VI/KITTI)에 그대로 돌아가야 하므로 이 이식성이 크다.
2. **단순·경량** — 헤더 하나(`hash_bow.h`). vocabulary 로딩/메모리/의존성이 없다.
3. **양자화가 극도로 저렴** — 비트 슬라이싱뿐.

**HashBow의 단점 (DBoW2 대비)**
1. **변별력 약함** — IDF가 없어 흔한 패턴을 못 깎는다. word가 2¹⁶로 DBoW2(~10⁶)보다 훨씬 거칠어 충돌이 많다.
2. **temporal consistency 없음** — 단발성 오탐(false positive)을 시퀀스 차원에서 억제하는 장치가 없다.
3. **direct index 없음** — 후보 확정 시 feature 매칭이 brute-force.
4. **스케일 불변성 없음** — descriptor 자체가 단일 스케일(피라미드 미사용).

**그래서 basalt의 설계 철학**: BoW(HashBow)는 **recall 위주의 값싼 후보 생성기**로만 쓰고,
정밀도(precision)는 뒤의 **descriptor 매칭 + RANSAC 기하 검증**에 몰아준다. 게다가 이 전체가
**오프라인 매퍼**에서만 도는 후처리라, 실시간 제약이 없어 "가벼운 후보 + 무거운 검증" 조합이 무리 없이 성립한다.

> 요약: **HashBow는 DBoW2의 "파이프라인상 자리(place recognition 후보 검색기)"를 그대로 채우되,
> 학습 vocabulary·IDF·temporal·direct index를 덜어낸 LSH 기반 경량 버전**이다.
> 점수 계산(히스토그램 교집합)은 사실상 같고, 잃은 변별력은 RANSAC 기하 검증으로 보완한다.

---

## Related Pages

- [[Visual Place Recognition]] — BoW가 속하는 상위 문제
- [[Image Retrieval]] — inverted index / 유사도 검색의 일반화
- [[NFR Mapper]] — HashBow를 실제로 구동하는 basalt 오프라인 매퍼
- [[SLAM]] — loop closure의 맥락
