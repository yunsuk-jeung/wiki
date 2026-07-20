---
title: gsplat simple_trainer + 3DGUT + MCMC — 실용 개선 레시피
type: research
status: draft
author: Claude
date: 2026-05-28
tags: [3DGS, gsplat, simple_trainer, 3DGUT, MCMC, densification, init, depth-loss, recipe]
---

# gsplat `simple_trainer.py` + 3DGUT + MCMC — 실용 개선 레시피

> **Scope**: Nerfstudio splatfacto가 아닌 **gsplat repo의 `examples/simple_trainer.py`**
> 를 직접 사용하면서 `--with_ut --with_eval3d` (3DGUT mode) + MCMC strategy로 학습 중인
> 사용자가 **현재 stack에서 시도할 수 있는 모든 개선** 을 Tier 별로 정리. 핵심 진입점
> + 실제 diff/CLI 명령어 포함.
>
> 관련 wiki: [[Gaussian-Splatting-Densification-in-Nerfstudio]] (Nerfstudio 환경),
> [[3DGUT]] (UT 본체), [[2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo|MCMC paper]] (densifier).

---

## 0. 현재 setup 가정

명령어 예:
```bash
python gsplat/examples/simple_trainer.py mcmc \
    --with_ut --with_eval3d \
    --data_dir /path/to/scene \
    --result_dir /path/to/output \
    --cap_max 1000000
```

확정 사실:
- **3DGUT mode (UT projection)** + **MCMCStrategy** — 공식 호환 유일 조합.
- **DefaultStrategy 계열 trick (AbsGS, antialiased, Mini-Splatting, Trim 등) 모두 사용  불가** — strategy 강제로 MCMC.

→ 개선 여지는 (a) MCMC 튜닝, (b) loss-level 추가, (c) init 교체, (d) post-hoc cleanup,
(e) custom Strategy subclass 정도.

---

## Tier 1 — CLI 플래그만 (코드 변경 0)

### 1a. MCMC hyperparam (가장 ROI 큰 sweep)

`simple_trainer.py` Config dataclass에 노출된 핵심 knob:

```bash
# 메모리 / 품질 trade-off의 1번
--strategy.cap_max 1000000   # 500K, 1M, 2M, 3M 비교

# MCMC 정규화 강도
--strategy.opacity_reg 0.01  # 작은 scene이면 0.001
--strategy.scale_reg 0.01

# Noise scheduling (eq.7 λ_noise)
--strategy.noise_lr 5e5      # paper default 5×10⁻⁴ * scale ratio

# Relocation 주기
--strategy.refine_every 100
--strategy.refine_start_iter 500
--strategy.refine_stop_iter 25000
--strategy.min_opacity 0.005
```

**Sweep 우선순위**: `cap_max` → `scale_reg`/`opacity_reg` → `noise_lr` → `refine_every`.

### 1b. Depth supervision — 이미 빌트인 (놀랍게도)

`simple_trainer.py` 의 train_step (line 722–774) 에 **`cfg.depth_loss` 옵션이 이미 존재**.
`render_mode="RGB+ED"` 로 자동 전환되어 expected depth를 함께 렌더.

```bash
--depth_loss True \
--depth_lambda 0.2
```

→ **데이터셋의 depth map이 있으면 즉시 활성화**. COLMAP sparse depth, sensor RGB-D,
mono-depth 모두 사용 가능. 단 **dataset이 `depth` 키를 batch에 넣어줘야** 함:
- COLMAP sparse depth → `colmap.Parser` 가 자동으로 `points3D` 를 depth로 변환해 batch에
  실어줌 (default).
- Sensor RGB-D / mono-depth → `data_dir/depths/` 폴더에 `.png` 또는 `.npy` 로 넣고
  Parser가 읽도록 — 데이터 포맷 확인 필요.

### 1c. Init type 변경

```bash
--init_type sfm         # default — COLMAP points3D 사용
--init_type random      # 50K random points (3DGS-MCMC는 random에 강함)
--init_type lidar       # parser.points 가 LiDAR면

# Random init tuning
--init_num_pts 100000
--init_extent 3.0       # camera bounding box의 배수
--init_opa 0.1
--init_scale 1.0
```

**MCMC는 random init에 둔감** ([[2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo|paper Table 2]]):
1× camera extent에서 random init 29.64 PSNR vs SfM init 29.89 (Δ=0.08).
→ SfM이 빈약하면 `--init_type random --init_num_pts 200000` 으로도 충분히 출발 가능.

### 1d. 학습 길이 / 평가 주기

```bash
--max_steps 30000
--eval_steps "[7000, 30000]"
--save_steps "[7000, 30000]"
--sh_degree_interval 1000   # SH 활성화 속도
```

---

## Tier 2 — `simple_trainer.py` 패치 (수십 줄)

`simple_trainer.py` 는 단일 파일이라 hack이 쉬움. 주요 hook 위치 (라인 번호는 gsplat
main 브랜치 기준, 버전 차이 가능):

| 패치 대상 | 위치 |
|---|---|
| Init 점 변경 | `create_splats_with_optimizers()` 의 `if init_type == "sfm"` 블록 (line ~344) |
| Custom loss 추가 | `Runner.train()` 의 loss 계산 부분 (line ~742-774) |
| Strategy hook 추가 | `step_post_backward` 호출 위 (line ~868) |
| Eval 시 cleanup | `Runner.eval()` 메서드 |

### 2a. Dense init 주입 (mono-depth back-projection 또는 외부 ply)

**가장 깔끔한 경로 — external ply를 sfm points 대신 사용**:

`simple_trainer.py` line ~344 부근 수정:

```python
# 원본
if init_type == "sfm" or init_type == "lidar":
    points = torch.from_numpy(parser.points).float()
    rgbs = torch.from_numpy(parser.points_rgb / 255.0).float()
```

```python
# 패치
if init_type == "sfm" or init_type == "lidar":
    if getattr(cfg, "init_ply_path", None):  # 새 CLI arg
        import open3d as o3d
        pcd = o3d.io.read_point_cloud(cfg.init_ply_path)
        points = torch.from_numpy(np.asarray(pcd.points)).float()
        rgbs = torch.from_numpy(np.asarray(pcd.colors)).float()
    else:
        points = torch.from_numpy(parser.points).float()
        rgbs = torch.from_numpy(parser.points_rgb / 255.0).float()
elif init_type == "monodepth":  # 신규 옵션
    points, rgbs = make_monodepth_init(parser, ...)
```

→ 외부에서 `dense_init.ply` 만 만들어두면 `--init_ply_path /path/to/dense_init.ply` 로
주입. **별도 dataparser 작성 불필요**.

**ply 만드는 방법**:
1. **[[MASt3R-SfM]] 출력 dump**: `scene.get_dense_pts3d()` → 합쳐서 ply 저장.
2. **[[MP-SfM]] 출력**: refined depth maps을 back-project (multi-view 일관성 보장).
3. **[[2D-SuGaR]] 패턴 차용**: Metric3Dv2 mono-depth + per-image SfM scale alignment +
   back-project 1000 px/image. 별도 스크립트로 ply 저장.
4. **[[Dust-GS]] 패턴**: DUSt3R pointmap + dynamic depth mask.

### 2b. Normal supervision (Metric3Dv2 normal prior)

Train loop의 loss 계산부 (line ~742) 직후 추가:

```python
# render_mode를 normal까지 출력하도록 수정 필요 — 또는 별도 호출
# gsplat은 N-D rendering 지원: 추가 채널로 normal 합성 가능

if cfg.normal_loss and "normal_gt" in data:
    normal_gt = data["normal_gt"].to(device)  # [B, H, W, 3]
    # rendered normal은 depth → normal 변환 또는 추가 채널 학습
    rendered_normal = compute_rendered_normal(info)  # 별도 함수
    normal_loss = 1.0 - (rendered_normal * normal_gt).sum(-1).mean()
    loss = loss + cfg.normal_lambda * normal_loss
```

[[2D-SuGaR]] 의 L_n = 1 − N·Ñ 패턴. Metric3Dv2 / DSINE을 사전 호출해 `data_dir/normals/`
에 저장 후 Parser에서 읽도록.

### 2c. Renderer-agnostic post-hoc cleanup

학습 종료 후 별도 script로:

```python
# scripts/cleanup_floaters.py
import numpy as np
from sklearn.neighbors import NearestNeighbors

ply = load_ply("output.ply")
points = ply.positions

# NN-distance filter
nn = NearestNeighbors(n_neighbors=10).fit(points)
distances, _ = nn.kneighbors(points)
mean_nn_dist = distances[:, 1:].mean(axis=1)
threshold = np.percentile(mean_nn_dist, 95)  # 상위 5% 제거
mask = mean_nn_dist < threshold
save_ply("output_cleaned.ply", points[mask], colors[mask], ...)
```

또는 **DBSCAN cluster pruning** ([[2D-SuGaR]] 방식 — single connected component 가정이
강하니 multi-object scene이면 NN-distance가 안전).

### 2d. Sparse depth loss from SfM points

COLMAP points의 위치 정보를 sparse depth supervision으로 직접:

```python
# train_step 안
if cfg.sparse_depth_loss:
    sfm_pts_2d = project_sfm_to_view(parser.points, camtoworlds, Ks)
    sfm_depths = compute_sfm_depths(parser.points, camtoworlds)
    # rendered depth와 sparse SfM depth 비교 (visible 픽셀만)
    rendered_d_at_sfm = sample_depth(info["depth"], sfm_pts_2d)
    sparse_d_loss = F.l1_loss(rendered_d_at_sfm, sfm_depths)
    loss = loss + cfg.sparse_depth_lambda * sparse_d_loss
```

[[SplatFacto-W]] / SplatFacto의 sparse depth loss 패턴.

### 2e. DropGaussian-style stochastic mask

`step_post_backward` 직전에 random subset만 update되도록:

```python
# Runner.train() 안, optimizer.step() 직전
if cfg.dropout_rate > 0 and step % cfg.dropout_every == 0:
    n = self.splats["means"].shape[0]
    drop_mask = torch.rand(n, device=device) > cfg.dropout_rate
    # 한 step 만 gradient 막기 — opacity * mask
    self.splats["opacities"].data *= drop_mask.float()  # 보수적 hack
```

→ 정식 DropGaussian과 다르지만 비슷한 정규화 효과.

---

## Tier 3 — 더 정교한 작업

### 3a. Custom Parser (mono-depth 자동화)

`datasets/colmap.py` 의 `Parser` class를 subclass:

```python
# datasets/depth_aug_colmap.py
class DepthAugmentedParser(Parser):
    def __init__(self, *args, mono_depth_dir=None, augment_init=True, **kwargs):
        super().__init__(*args, **kwargs)
        if augment_init and mono_depth_dir:
            extra_points, extra_rgbs = self._monodepth_back_project(mono_depth_dir)
            self.points = np.concatenate([self.points, extra_points], axis=0)
            self.points_rgb = np.concatenate([self.points_rgb, extra_rgbs], axis=0)
    
    def _monodepth_back_project(self, mono_depth_dir):
        # 1) 이미지마다 depth load + SfM points로 scale/shift align
        # 2) 1000 픽셀 sampling → back-project (3DGUT distortion-aware)
        # 3) 합쳐서 return
        ...
```

`simple_trainer.py` 의 Parser import만 바꿔치기:
```python
from datasets.depth_aug_colmap import DepthAugmentedParser as Parser
```

### 3b. Custom Strategy subclass (MCMC + 추가 hook)

MCMCStrategy를 상속해 추가 cleanup pass:

```python
from gsplat.strategy import MCMCStrategy

class MCMCPlusCleanupStrategy(MCMCStrategy):
    def step_post_backward(self, params, optimizers, state, step, info, **kw):
        super().step_post_backward(params, optimizers, state, step, info, **kw)
        # 추가 cleanup: 매 5000 step마다 NN-distance pruning
        if step > 0 and step % 5000 == 0:
            self._nn_distance_prune(params, optimizers, threshold_percentile=98)
    
    def _nn_distance_prune(self, params, optimizers, threshold_percentile):
        # implementation
        ...
```

3DGUT 호환성 유지: MCMCStrategy 본체는 그대로 사용, 추가 step만 얹음 → gsplat 공식
"only MCMC" 제약 통과.

---

## 광각 / 3DGUT 특화 주의점

### Init 점들의 좌표계
- **3DGUT은 `with_ut=True, with_eval3d=True` 일 때 distortion을 forward 단계에서 적용**.
- Init 점들은 **distortion-free 3D 좌표계** 에 있어야 함 (rectified).
- COLMAP의 points3D.bin은 이미 distortion 풀린 3D — 안전.
- MASt3R-SfM 출력은 pinhole 가정 — fisheye면 약간 부정확.
- **Mono-depth back-project 직접 할 때 가장 위험**: COLMAP의 distortion coefficient를
  받아 `cv2.undistortPoints` 로 먼저 풀고 back-project. 안 그러면 init 점이 잘못된 위치.

### Rolling shutter
- 3DGUT은 `rolling_shutter` + `viewmats_rs` 두 시점 view matrix로 RS 보정.
- Init 점들은 **시간 평균이 아니라 keyframe 시점 기준** 이어야 학습이 깔끔.
- 대부분 데이터셋은 RS 무시하고 평균 pose만 가짐 — 3DGUT의 강점을 100% 활용하려면 RS
  계산까지 dataset에 포함시켜야 함.

---

## 권장 도입 순서 (실용 stack)

1. **MCMC hyperparam sweep**: `cap_max` (1M, 2M, 3M), `scale_reg`/`opacity_reg`. Tier 1a.
2. **Depth loss 켜기**: `--depth_loss True --depth_lambda 0.2`. 이미 빌트인. Tier 1b.
3. **Init 교체**: MASt3R-SfM 또는 MP-SfM 출력을 ply로 dump → simple_trainer.py 패치
   (init_ply_path arg 추가)로 주입. Tier 2a.
4. **Post-hoc NN-distance cleanup**: 학습 끝나고 별도 스크립트. Tier 2c.
5. **Normal supervision** (선택): 표면 품질 critical이면. Tier 2b.
6. **Custom Strategy subclass** (옵션): 더 정교한 MCMC + cleanup. Tier 3b.

1~2가 코드 변경 0이라 가장 시급. 3이 ROI 가장 큰 코드 변경.

---

## Cheat sheet — 즉시 시도 명령어

```bash
# 1. Hyperparam sweep으로 baseline 잡기
python gsplat/examples/simple_trainer.py mcmc \
    --with_ut --with_eval3d \
    --data_dir /path/to/scene \
    --result_dir output/run1 \
    --strategy.cap_max 2000000 \
    --strategy.opacity_reg 0.01 \
    --strategy.scale_reg 0.01

# 2. Depth loss 활성화 (sensor depth or sparse depth 있을 때)
python gsplat/examples/simple_trainer.py mcmc \
    --with_ut --with_eval3d \
    --data_dir /path/to/scene \
    --result_dir output/run2 \
    --depth_loss --depth_lambda 0.2 \
    --strategy.cap_max 2000000

# 3. Random init (MCMC가 robust)
python gsplat/examples/simple_trainer.py mcmc \
    --with_ut --with_eval3d \
    --data_dir /path/to/scene \
    --init_type random \
    --init_num_pts 200000 \
    --strategy.cap_max 2000000
```

---

## 위키 참조

- [[3DGUT]] — UT 본체와 호환성
- [[2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo|3DGS-MCMC paper note]] — MCMC 내부
- [[Gaussian-Splatting-Densification-in-Nerfstudio]] — 같은 주제 Nerfstudio 환경 버전
- [[Gaussian-Splatting-Point-Augmentation]] §1.2 — mono-depth back-project init 패턴
- [[Depth-Augmented-SfM]] — MP-SfM / MASt3R-SfM 출력 활용
- [[2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion|MASt3R-SfM paper note]] — `scene.get_dense_pts3d()` 사용법

---

## Verification 미수행 사항

- `simple_trainer.py` line 번호는 gsplat main 기준 메모리 — 버전 따라 변동 가능.
- `cfg.depth_loss` 가 데이터셋의 어떤 키에서 depth를 읽는지 정확한 포맷은 `datasets/colmap.py`
  의 Parser 코드 직접 확인 필요.
- `cfg.strategy.cap_max` 등 nested config 인자가 정확한 jsonargparse/tyro 표기인지
  버전 확인. 일부는 `--strategy.cap_max` 가 아니라 그냥 `--cap_max` 일 수 있음.
- DropGaussian 의 정확한 구현은 gsplat에 정식 미통합 — 본 페이지의 hack 은 본격
  paper 구현과 다름.
