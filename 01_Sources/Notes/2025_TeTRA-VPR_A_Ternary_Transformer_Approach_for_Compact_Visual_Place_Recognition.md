---
type: paper-note
pdf: ../PDFs/2025_TeTRA-VPR_A_Ternary_Transformer_Approach_for_Compact_Visual_Place_Recognition.pdf
arxiv: 2503.02511
venue: preprint (v1, 2025-03) — IEEE Xplore 항목(doc 11067943) 존재하나 저널명/권호 미확정
year: 2025
tags: [VPR, place-recognition, quantization, ternary, binary-embedding, edge, distillation, DINOv2]
---

# TeTRA-VPR: A Ternary Transformer Approach for Compact Visual Place Recognition

> 저자: Oliver Grainge, Michael Milford, Indu Bodala, Sarvapali D. Ramchurn, Shoaib Ehsan
> (Southampton / QUT / Essex). 관련 wiki: [[Visual Place Recognition]], [[Image Retrieval]].

## 한 줄 요약
Full-precision DINOv2 VPR의 정확도를 최대한 유지하면서 backbone을 **ternary(2-bit, {−1,0,+1})**,
final embedding을 **binary(±1, 1-bit)** 로 눌러 **엣지(드론·모바일 로봇)** 배포를 노린 압축 연구.
핵심 트릭은 **progressive quantization 스케줄 + full-precision teacher distillation**. (*TeTRA = Ternary TRAnsformer*)

## 원리 (Principle)
- **Ternary weight quantization**: backbone 가중치를 {−1,0,+1} = 2-bit. **Abs-Mean** — 텐서별 평균
  절댓값 γ로 정규화 후 [−1,1] 클램프. 곱셈 → sparse 덧셈/뺄셈. 가중치 메모리 ~16×↓.
- **Binary embedding**: 마지막 embedding layer를 ±1(1-bit)로 이진화 → 검색을 **Hamming(XOR+popcount)**.
  모델뿐 아니라 **검색 단계까지** 경량화 (대부분 압축 연구가 모델만 다루는 것과 차별).
- **8-bit activation** (per-token symmetric) — 가중치 극단 압축 하에서도 활성 표현력 유지.
- **Progressive quantization (핵심)**: QAT는 STE의 gradient 추정 오차로 수렴 불량 → **sigmoid 스케줄
  λ(t)** 로 full-precision→양자화를 점진 전환: W̃(t) = (1−λ(t))·W + λ(t)·Q_w(W).
- **Distillation (full-precision BoQ teacher)**: 3-loss로 student 정렬 — (1) CLS token L2,
  (2) patch token 정렬, (3) 마지막 5개 레이어 평균 attention의 **KL divergence**.
- **아키텍처**: ViT-Base(12/12/768) + 저비트 안정화용 **추가 LayerNorm**. aggregation head는
  **BoQ / SALAD / MixVPR** 세 변형 모두 실험(frozen backbone + contrastive).

## 결과 (Results)
- **데이터**: MSLS, Pitts30k, Tokyo247, SVOX(Night/Rain/Snow/Sun) — 7개. (Nordland/AmsterTime/SPED 없음.)
- **학습**: pretrain = SF + GSV-Cities(18ep), finetune = GSV-Cities(40ep), 4×H100. augmentation은 student에만.
- **효율**: 모델 크기 **−69%**(vs EigenPlaces), 추론 지연 **−35%**(vs conv baseline), 가중치 메모리 ~16×↓.

Recall@1 (TeTRA-BoQ 기준):

| 데이터셋 | TeTRA-BoQ | full DINOv2-BoQ/SALAD | EigenPlaces |
|---|---|---|---|
| MSLS | 86.6 | 89.9 | 85.6 |
| Pitts30k | 91.7 | 93.7 | 92.7 |
| Tokyo247 | 88.6 | 96.5 | 86.7 |
| SVOX-Night | **64.9** | 97.2 / 98.7 | 59.0 |
| SVOX-Rain | 96.7 | 98.8 | 88.2 |

**Positioning 비교**
- **vs FloppyNet(fully binary)**: MSLS 22.2 → 86.6. **binary는 붕괴, ternary는 산다** = 중심 논거.
- **vs INT8 PTQ**: DINOv2-BoQ INT8 62.6 → 86.6. **PTQ보다 QAT+progressive가 우월**.
- **vs 구조적 pruning(NetVLAD-SP)**: Pitts30k 89.1 → 91.7.

## 비판적 평가 (Critical)
**강점**
- ternary = **binary와 full-precision 사이 스윗스팟**을 VPR에서 실증. FloppyNet/INT8 대비가 설득력 있음.
- progressive 스케줄 + teacher distillation이 극단 양자화 수렴 문제를 실질적으로 완화.
- 모델 + 검색(Hamming) 동시 경량화.

**약점 (정직하게)**
1. **극단 appearance 급락**: SVOX-Night 64.9 vs full ~97–98.7 (**−32%p 이상**). "robust" 주장과 실측 괴리.
2. **Ablation 얇음**: 3-loss 각 기여 / progressive vs abrupt / 추가 LayerNorm 필요성의 분리 수치 부실
   (정독 기준 — 최종본/부록 재확인 권장).
3. **효율 지표 모호**: Table I "Memory Efficiency (%/MB)" 단위, latency 측정 하드웨어/구간(추론 vs 매칭 vs 전체)
   불명확. −69%/−35%의 기준 baseline·방식 애매.
4. **single-stage만**: binary Hamming 단일 검색. re-ranking(2-stage)은 future work
   (cf. SelaVPR++의 binary→float 2-stage).
5. **커버리지 제한**: Nordland/AmsterTime/SPED 미포함 → 일반화 주장 약화.
6. **venue/코드 미확정**: arXiv v1에 venue·코드 링크 없음. 공식 저장소 확인 안 됨(재현성 제약).

## 코드 검증 (레포 분석, 2026-07-14) — 중요

공식 구현을 직접 읽어보면 **논문의 "efficient"가 표준 GPU 추론엔 해당하지 않음**을 확인.
`models/backbones/ternary_linear.py`의 `eval_forward`(및 `deploy_forward_real`)가:

```python
qx, act_scale = activation_quant_real(x)                 # 활성값 int8 양자화
out = torch.matmul(qx.float(), self.qweight.T.float())   # ← 다시 float로 캐스팅 후 dense matmul
```

- **ternary는 저장 형식이지 연산 형식이 아님.** int8로 양자화한 값을 `.float()`로 되돌려
  일반 float 행렬곱을 수행 → **FLOPs·곱셈 개수는 float ViT-B와 동일**, 양자화/캐스팅
  오버헤드만 추가. (측정 ~13.4ms가 이 결과. MixVPR급 소형 CNN보다 오히려 무거움.)
- 양자화는 **곱셈 비트폭만 줄이지 곱셈 개수(=아키텍처)를 줄이지 않음**. 전용 커널
  (T-MAC lookup, BitBLAS INT2, NPU) 없이는 "2-bit ViT-B" = "ViT-B".
- **실제 이득이 실현되는 곳은 두 군데뿐**: (1) 모델 저장 400MB→49MB(디스크/전송),
  (2) descriptor 매칭 — faiss `IndexBinaryFlat`의 CPU popcount 커널로 Hamming 5~7× 가속(실측).
- **추출까지 빨라지려면** BitNet 계열 커널(T-MAC/BitBLAS) 또는 NPU로 변환하는 배포 경로가
  필요한데 **레포엔 미구현**. `deploy_forward_real`도 이름과 달리 float matmul.

**함의**: 논문의 efficiency 주장 = (매칭 + 저장 + 전용 HW 가정)에 대한 것. **GPU 서버
추론에선 teacher(DINOv2-BoQ) 대비 저장만 작을 뿐 추출 연산은 동급.** → **GPU 서버가
타깃이면 TeTRA를 쓸 이유가 없음.** 정확도 우선 모델([[Visual Place Recognition|MegaLoc]]/
BoQ/SALAD)로 가는 게 맞음. (이 검증은 원논문 서술이 아닌 레포 코드 실측 기반.)

## 한계 / Notes
- **정확도 천장은 여전히 full BoQ/SALAD.** TeTRA는 천장 추격이 아니라 **엣지 예산 내 CNN 효율 baseline
  (EigenPlaces/CosPlace)을 넘어서는 최선**이 정확한 포지셔닝.
- 이웃 효율-VPR: [[Visual Place Recognition|SelaVPR++]](adapter+binary 2-stage, 정확도 우위),
  SuperVLAD(저차원), D²-VPR(distillation+deformable). TeTRA 차별점 = **weight까지 ternary**.
- **활용 관점**: Insta360 SfM 페어링/loop closure를 온보드(엣지)에서 돌릴 때 후보. 단 **주간/맑음 위주**면
  유효, **야간·큰 조명변화 잦으면 리스크**. 서버 배치 처리면 이득 작음 → full BoQ/SALAD.
- **확인 필요**: IEEE Xplore(doc 11067943)의 정확한 저널명·연도, 공식 코드 저장소 유무.
