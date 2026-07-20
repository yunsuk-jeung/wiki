---
type: paper-note
pdf: ../PDFs/2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion.pdf
arxiv: 2409.19152
venue: preprint (Sep 2024)
year: 2024
tags: [SfM, MASt3R, DUSt3R, foundation-model, global-alignment, retrieval, naver]
authors: [Bardienus Duisterhof, Lojze Zust, Philippe Weinzaepfel, Vincent Leroy, Yohann Cabon, Jerome Revaud]
affiliation: [Naver Labs Europe]
project: https://github.com/naver/mast3r
license: CC BY-NC-SA 4.0 (non-commercial)
---

# MASt3R-SfM: A Fully-Integrated Solution for Unconstrained Structure-from-Motion

## 한 줄 요약
MASt3R foundation model을 (a) image retrieval, (b) pairwise local reconstruction, (c) sparse global alignment, (d) bundle-refinement 의 4단계 SfM 파이프라인에 묶어 **complexity O(N²) → O(N)** 로 줄이고 unordered image collection에 작동하는 fully-integrated SfM. **Tanks & Temples Full에서 ATE 0.0106, Reg 100%, CO3Dv2 10-view RRA@15 88.0% / RTA@15 86.8%**.

## 원리 (Principle)

### Pipeline (4단계)

#### Stage 1 — Scene Graph 구성 (image retrieval)
- **ASMK** (Aggregated Selective Match Kernels) 를 MASt3R encoder feature에 적용해 similarity matrix 생성. Frozen encoder 그대로 사용.
- **Keyframe 선택**: Farthest Point Sampling으로 N_a 개 (default 20) 선정. Keyframe 간 dense connection.
- **나머지 이미지**: 가장 가까운 keyframe + k-NN (default k=10) 만 연결.
- **결과**: O(N²) 쌍 후보 → O(N) 그래프 edge. 대규모 unordered collection 가능.

#### Stage 2 — Local Reconstruction (per-edge)
- 각 그래프 edge (image pair) 에 MASt3R decoder forward → 두 이미지의 **pointmap** + **sparse matches** 획득.
- 이미지 n의 여러 edge로부터 얻은 pointmap을 **confidence-weighted 평균** 으로 canonical pointmap 통합:

  X̃ⁿ_{i,j} = Σ_{e∈E_n} C'ⁿ_{i,j,e} · X'ⁿ_{i,j,e} / Σ_{e∈E_n} C'ⁿ_{i,j,e}   (eq.1)

- Canonical pointmap에서 **Weiszfeld algorithm** 으로 focal length 추정 (centered principal point + square pixel 가정) — intrinsic K̃ⁿ.

#### Stage 3 — Coarse Alignment (Gradient Descent)
- Canonical pointmap들을 **rigid transform** 으로 global 좌표계에 정렬.
- 손실 (eq.3):

  σ*, P* = argmin Σ q_c · ‖χⁿ_c − χᵐ_c‖^{λ₁}   (λ₁ = 1.5)

  - q_c: matched 3D 점쌍 c 의 confidence.
  - 최소 scale 제약 min_n σ_n = 1 (degenerate solution 방지).
- 300 iter, Adam optimizer, lr = 0.07.

#### Stage 4 — Refinement (Bundle Adjustment)
- **2D reprojection error** 최소화 (eq.4):

  L₂ = Σ q_c [ρ(yⁿ_c − π_n(χᵐ_c)) + ρ(yᵐ_c − π_m(χⁿ_c))]   (ρ = ‖·‖^{λ₂}, λ₂ = 0.5)

- **Pseudo-track 형성**: pixel 마다 anchor (regular grid, δ=8) 의 depth로 indexing —
  o_{i,j} = Z̃_{i,j} / Z̃_{u,v} (constant offset). 최적화 변수 W·H → (W/δ)·(H/δ).
- 동시 최적화: depthmap Z, intrinsic K, pose P, per-image scale σ.
- 명시적 pinhole 카메라 제약:

  χⁿ_{i,j} = (1/σ_n) · P_n⁻¹ · K_n⁻¹ · Z_n_{i,j} · [i, j, 1]ᵀ

- 300 iter, Adam, lr = 0.014.

### 핵심 혁신 (vs DUSt3R / MASt3R 본체)

1. **Memory-efficient global alignment** — pointmap 직접 최적화 대신 **anchor 기반 pseudo-track** 으로 변수 64배 절감 (δ=8).
2. **Foundation model을 retrieval에도 재사용** — 별도 retrieval network 불필요. Complexity O(N²) → O(N).
3. **Pinhole 카메라 제약을 explicit** — DUSt3R/MASt3R는 pointmap 자유롭게 회귀, 본 paper는 K·P·Z·σ로 decompose해 학습된 prior와 classical SfM 형식 결합.
4. **2-stage optimization** (coarse 3D matching loss + fine reprojection loss) — coarse 단계로 rigid alignment → fine 단계로 pinhole-consistent BA.

## 결과 (Results)

### Tanks & Temples (Table 1, 다양한 view 수)
| Views | ATE ↓ | Reg ↑ |
|---|---|---|
| 25 | 0.0336 | 100.0% |
| 50 | 0.0261 | 100.0% |
| 100 | 0.0168 | 100.0% |
| 200 | 0.0130 | 100.0% |
| Full | **0.0106** | **100.0%** |

→ View 수가 늘어날수록 ATE 단조 감소. 100% registration 유지.

### CO3Dv2 / RealEstate10K (Table 2, 10 views)
| Dataset | RRA@15 ↑ | RTA@15 ↑ | mAA(30) ↑ |
|---|---|---|---|
| CO3Dv2 | **88.0** | 86.8 | 96.0 |
| RealEstate10K | **93.1** | 86.8 | 93.1 |

### ETH3D (Table 3, 13 scenes 평균)
- RRA@5 = 81.2%
- RTA@5 = 79.7%

### FlowMap splits ATE (Table 1 right)
- MipNeRF360: 0.00079
- LLFF: 0.00098
- Tanks & Temples: 0.00215
- CO3Dv2: 0.00538

### vs [[MP-SfM]] (paper에 직접 비교 없음 — wiki cross-ref)
MP-SfM 논문이 MASt3R-SfM을 low-overlap baseline으로 사용. **MP-SfM이 ETH3D 0% overlap에서 MASt3R-SfM (3.9/10.4/18.4) 대비 SP+LG+ours 23.5/55.9/71.8 (AUC@1°/5°/20°) 로 크게 우위**. 단 MASt3R-SfM은 속도/scalability에서 우월.

## 사용법 (Usage)

### 설치 (공식 README 기준)

```bash
git clone --recursive https://github.com/naver/mast3r
cd mast3r
conda create -n mast3r python=3.11 cmake=3.14.0
conda install pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia
pip install -r requirements.txt
pip install -r dust3r/requirements.txt

# ASMK (retrieval) 컴파일
cd ../  # mast3r 밖 디렉토리에서
git clone https://github.com/jenicek/asmk
cd asmk/cython
cythonize *.pyx
cd ..
pip install .

# (옵션) RoPE CUDA kernel
cd mast3r/dust3r/croco/models/curope/
python setup.py build_ext --inplace
```

### 가중치 다운로드
- `MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric` — 본체 (matching + pointmap, metric scale).
- Retrieval model 별도 (ASMK용) — README의 download 링크 참고.

### Python API — Sparse Global Alignment 직접 호출

핵심 함수: `mast3r.cloud_opt.sparse_ga.sparse_global_alignment`.

```python
from mast3r.model import AsymmetricMASt3R
from mast3r.retrieval.processor import Retriever
from mast3r.image_pairs import make_pairs
from mast3r.cloud_opt.sparse_ga import sparse_global_alignment
from dust3r.utils.image import load_images
import torch, tempfile

device = 'cuda'
filelist = sorted(glob.glob('/path/to/images/*.jpg'))

# 1. 모델 로드
model = AsymmetricMASt3R.from_pretrained(
    'naver/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric'
).to(device)

# 2. 이미지 로드 (image_size = 512)
imgs = load_images(filelist, size=512, verbose=False)

# 3. Retrieval로 scene graph 만들기 (옵션 — 작은 데이터셋이면 complete도 OK)
retriever = Retriever('/path/to/retrieval/model.pth', backbone=model, device=device)
with torch.no_grad():
    sim_matrix = retriever(filelist)
del retriever; torch.cuda.empty_cache()

# scene_graph 옵션:
#   'complete' — N² (작은 데이터셋용)
#   'swin-3'   — sliding window winsize=3 (video)
#   'logwin-3' — 로그 간격
#   'oneref-0' — 첫 이미지를 reference로
#   'retrieval-20-10' — N_a=20 keyframes, k=10 NN
pairs = make_pairs(imgs, scene_graph='retrieval-20-10',
                   prefilter=None, symmetrize=True, sim_mat=sim_matrix)

# 4. SfM 본체 실행
cache_dir = tempfile.mkdtemp()
scene = sparse_global_alignment(
    filelist, pairs, cache_dir, model,
    lr1=0.07, niter1=300,      # coarse alignment
    lr2=0.014, niter2=300,     # refinement
    device=device,
    opt_depth=True,            # depth도 같이 최적화
    shared_intrinsics=False,   # True면 모든 이미지가 동일 K 공유 (single-cam video)
    matching_conf_thr=5.0,     # match confidence threshold
)

# 5. 결과 추출
focals = scene.get_focals()              # [N] tensor
poses = scene.get_im_poses()             # [N, 4, 4]
pts3d_dense = scene.get_dense_pts3d()    # list of [H, W, 3]
# scene.intrinsics: [N, 3, 3]
# scene.depthmaps: list of [H, W]
# scene.cam2w: [N, 4, 4]
```

### scene_graph 옵션 정리

| 옵션 | 의미 | 권장 시나리오 |
|---|---|---|
| `'complete'` | 모든 N(N-1)/2 쌍 | 데이터셋이 작거나 (< 30장) overlap이 골고루 |
| `'swin-{W}'` | sliding window, 크기 W | video / sequential capture |
| `'swin-{W}-cyclic'` | cyclic sliding window | 360° loop video |
| `'logwin-{W}'` | logarithmic offset (1,2,4,...) | video, long-range도 보고 싶을 때 |
| `'oneref-{i}'` | 이미지 i 를 reference로 모든 쌍 | single-reference scenario |
| `'retrieval-{Na}-{k}'` | retrieval 기반 sparse graph | unordered large collection |

### COLMAP 호환 출력 (참고)

`kapture_mast3r_mapping.py`, `demo_glomap.py` 두 스크립트가 repo에 있지만 **공식 MASt3R-SfM의 일부가 아님**. README 명시: *"toys... not extensively tested, may fail on edge cases."* 실제 COLMAP/GLOMAP 호환이 필요하면 이 스크립트는 위험.

→ 안전한 경로: 위 Python API로 cam2w, intrinsic을 추출한 뒤 직접 COLMAP `.bin` 또는 Nerfstudio JSON 포맷으로 변환.

### Gradio 데모 (인터랙티브)

```bash
python3 demo.py \
    --model_name MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric \
    --retrieval_model /path/to/retrieval/model.pth
```

브라우저에서 이미지 업로드 + scene_graph 선택 + 실행. 가시화 + 다운로드.

## 한계 / Notes

### 저자 명시
- **Pure rotation 시나리오**: InLoc 20 scene 평균 **RRA@5 62.2%** — translation = 0일 때 matching ambiguity 가 critical. Symmetry로 인한 false match를 geometric verification이 못 거름.
- **Canonical depthmap의 local 정확도 가정**: pseudo-track formation이 이 가정 위에 서있어 그게 깨지면 fail.
- **Hard outliers (Figure 6)**: InLoc/DUC1/007 같은 사례에서 semantically similar but 다른 영역이 false match.

### 본 노트의 비판
- **MP-SfM이 직접 비교 표에서 큰 폭으로 능가** (ETH3D 0% overlap에서 AUC@1° 3.9 → MP-SfM SP+LG+ours 23.5). Foundation model fluency가 low-overlap accuracy를 자동 보장하지 않는다는 신호. MP-SfM의 mono-depth + classical BA 통합이 더 강한 trade-off.
- **License 제약** (CC BY-NC-SA 4.0): 상용 deploy 불가. Naver Labs 공통 정책.
- **Hardware 요구**: multi-GPU train, single-GPU inference. ASMK 컴파일이 까다로움 (`cython` 의존).
- **Retrieval 가중치가 본체와 분리** — README에 weight URL 별도 명시되어 있지만 본체와 한 묶음 다운로드 안 됨.
- **COLMAP 호환은 best-effort 수준** — 실용적으로 nerfstudio dataparser와 직접 통합하려면 별도 변환 스크립트 작성 필요.
- **`make_pairs`의 retrieval 옵션이 sim_mat 사전 계산 필요** — pipeline이 fully integrated라 주장하지만 사용자가 직접 retriever 호출해야 sim_matrix 얻음. 진정한 one-shot이 아님.

## 심층 분석 (Deep Analysis)

### Foundation model이 왜 SfM에 유리한가
- DUSt3R/MASt3R는 거대 학습 데이터로 **geometric prior**가 풍부 — texture-less, symmetry, occlusion 등 classical SfM의 약점에 robust.
- Pointmap이 이미 metric scale (catmlpdpt_metric weights) — scale ambiguity 일부 자동 해결.
- 그러나 hallucination 위험 — confidence-weighted aggregation으로 mitigate.

### Anchor 기반 pseudo-track의 의미
- W·H pointmap을 통째로 optimization 변수로 두면 메모리 폭발 (1024×768 이미지 100장 = 78M 변수).
- δ=8 anchor로 64배 절감 + offset이 학습 중 고정 → 효율적 optimization.
- 단점: anchor 사이 depth가 **constant ratio로 인터폴레이션** 됨 → 표면 곡률 표현력 일부 손실. 후속 refinement도 이 그리드 안에서만.

### 2-stage optimization의 분리 의미
- Coarse stage (3D matching distance, λ=1.5): pointmap이 metric scale을 거의 맞췄으므로 rigid alignment + scale을 빠르게 잡음. Pinhole 제약 X — 자유로운 SE(3).
- Refinement stage (2D reprojection, λ=0.5): pinhole 제약 명시. Depth, K, P, σ 모두 자유 — 그러나 anchor pseudo-track 그리드 안에서. λ=0.5는 robust L⁰·⁵ loss로 outlier 흡수.

### vs MP-SfM 비교
| 축 | MP-SfM | MASt3R-SfM |
|---|---|---|
| 패러다임 | Classical incremental + mono prior | Foundation model 4단계 pipeline |
| Output | COLMAP-style sparse + refined depth (internal) | Cam2w + dense depthmap + sparse 3D |
| Low-overlap 정확도 | **압도적** (AUC@1° 23.5 vs 3.9 in ETH3D 0%) | 약함 |
| Scalability | O(N²) matching → 큰 collection 느림 | **O(N) retrieval + linear edges** |
| 학습 비용 | 없음 (pre-trained 사용) | 거대 (MASt3R 학습은 별개) |
| License | (TBD, 본문 미확인) | CC BY-NC-SA 4.0 (non-commercial) |

→ **Accuracy critical, smaller dataset** → MP-SfM. **Large unordered collection, speed/completeness 우선** → MASt3R-SfM.

### Downstream 3DGS 응용
- **InstantSplat v2+**: MASt3R-SfM 출력을 직접 3DGS init으로 사용 + Gaussian BA로 pose도 함께 refine. SfM-free 3DGS 파이프라인.
- **Splatt3R**: MASt3R 위에 Gaussian attribute head 추가 — stereo로 GS 직접 생성.
- 본 위키 [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] §2.1, §2.2 참고.

## 관련 연구와의 위치

| 비교 대상 | 차이 |
|---|---|
| **DUSt3R** | 2-view pointmap만. MASt3R-SfM은 multi-view 확장 + retrieval + BA. |
| **MASt3R** | matching + 2-view pointmap. SfM 파이프라인은 본 paper에서 추가. |
| **VGGT** | end-to-end 1.2B transformer로 한 번에. MASt3R-SfM은 multi-stage classical-flavored. VGGT가 더 빠름 (0.2s vs 분 단위), 정확도는 비슷한 수준. |
| **MP-SfM** | classical + mono prior. low-overlap에서 압도. 본 paper와 직접 경쟁. |
| **VGGSfM** | learned camera + differentiable BA. foundation model 안 씀. |
| **DF-SfM (Detector-Free SfM)** | LoFTR dense matching + COLMAP. foundation model 없는 dense matching 라인. |

## Wiki 컨텍스트 위치
- [[MP-SfM-vs-VGGT]] — 직접 paradigm 비교 (classical+prior vs foundation feed-forward)
- [[Depth-Augmented-SfM]] §2.2 — foundation-model-based SfM 카테고리 대표
- [[Gaussian-Splatting-vs-MP-SfM-Pipelines]] §1.2 / §2.1 — downstream 3DGS 응용 (InstantSplat v2+)
- [[Gaussian-Splatting-Point-Augmentation]] §2.2 — MASt3R가 init augmentation에 자주 등장
- [[3D Gaussian Splatting]] / [[Gaussian Splatting Rasterizers]] — downstream renderer

## 실용 권장

**MASt3R-SfM 도입 시나리오**:
- **Unordered photo collection** (관광 사진, in-the-wild) 으로 빠른 3D 추정.
- **Large-scale capture** (수백~수천 장) — retrieval로 quadratic 회피.
- **Downstream에서 3DGS 학습** 이 목적인 dense init.
- License가 non-commercial 환경 (학술/내부 R&D).
- ASMK 컴파일 + CUDA 12.1 환경 구축 가능한 setup.

**도입 보류**:
- Low-overlap + 정확도 critical → [[MP-SfM]] 우선.
- 상용 deploy (license 제약).
- Pure rotation 시나리오 (pano stitching) — 본 paper 명시 약점.
- COLMAP database를 그대로 받아야 하는 기존 pipeline — best-effort 변환만 가능.

**튜닝 priority**:
1. `scene_graph` 선택 — 데이터 크기/유형에 결정적.
2. `niter1=300, niter2=300` — quality/시간 trade-off. 빠른 prototype은 100/100.
3. `shared_intrinsics=True` — 동일 카메라로 찍은 video 시 안정.
4. `matching_conf_thr` — outlier 많으면 높여서 reject.
5. `opt_depth=True` — depthmap 정확도 critical일 때만 (느림).
