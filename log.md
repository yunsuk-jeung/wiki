# Log

Append-only chronological record of wiki operations.

## Entry Format

```text
## [YYYY-MM-DD] type | title

- Action:
- Sources:
- Pages changed:
- Verification:
- Notes:
```

---

## [2026-05-28] research | gsplat simple_trainer + 3DGUT 실용 레시피

- Action: 새 페이지 `03_Research/Claude/Gsplat-Simple-Trainer-3DGUT-Recipes.md`
  작성. 사용자가 gsplat repo의 `examples/simple_trainer.py mcmc --with_ut
  --with_eval3d` 로 학습 중인 시나리오 한정으로 즉시 시도 가능한 개선들을
  Tier 별로 정리. Tier 1 (CLI 0 코드): MCMC hyperparam sweep (`cap_max`,
  `opacity_reg`, `scale_reg`, `noise_lr`, `refine_every`), depth loss 빌트인
  활성화 (`--depth_loss True --depth_lambda 0.2` — simple_trainer.py가 이미
  cfg.depth_loss와 render_mode="RGB+ED" 노출), init type 변경 (sfm/random/lidar).
  Tier 2 (코드 패치 ~수십 줄): line ~344의 `if init_type == "sfm"` 블록에
  init_ply_path arg 추가해 외부 dense ply 주입 (MASt3R-SfM / MP-SfM / 2D-SuGaR
  패턴), normal supervision loss 추가 (line ~742), post-hoc NN-distance/DBSCAN
  cleanup 별도 스크립트, sparse SfM depth loss, DropGaussian-style stochastic
  mask. Tier 3: custom Parser subclass (DepthAugmentedParser), custom Strategy
  subclass (MCMCPlusCleanupStrategy로 추가 cleanup hook). 광각/3DGUT 특화 주의
  (init 좌표계 distortion-free, rolling shutter keyframe 기준). Cheat sheet
  명령어 3종. 권장 도입 순서 6단계.
- Sources: gsplat repo `examples/simple_trainer.py` 직접 WebFetch (Runner.__init__
  line 420-445, create_splats_with_optimizers line 344-347, train_step line
  584-774, strategy step_post_backward line 868-884). Config dataclass의 init
  args (init_type, init_num_pts, init_extent, init_opa, init_scale) cross-check.
- Pages changed:
  - new: `03_Research/Claude/Gsplat-Simple-Trainer-3DGUT-Recipes.md` (status:
    draft)
  - updated: `INDEX.md` (Research 등록)
- Verification: 미수행. 가장 중요한 unverified는 (1) simple_trainer.py 라인 번호
  버전 의존성 (gsplat main 기준 메모리), (2) cfg.depth_loss 데이터셋 키 포맷
  (datasets/colmap.py 직접 확인 필요), (3) jsonargparse/tyro 인자 nested 표기
  (--strategy.cap_max vs --cap_max — 버전 의존).
- Notes: 사용자 질문 "지금 gsplat의 simple_trainer를 쓰고 있는데 그 상황에서 뭘 할
  수 있을지 추천해서 작성" + "프로젝트 폴더 안에 넣으면 될거같아". 기존 위키의
  [[Gaussian-Splatting-Densification-in-Nerfstudio]] 는 Nerfstudio 환경 한정이라
  simple_trainer 사용자에게는 적용 안 됨 — 별도 자매 페이지로 분리. 핵심 발견:
  simple_trainer.py 가 cfg.depth_loss 옵션을 이미 빌트인으로 가짐 — depth loss
  추가가 코드 변경 없이 CLI 하나로 가능. 사용자가 모를 가능성이 큰 사실.

---

## [2026-05-28] paper-note | MASt3R-SfM (Naver Labs)

- Action: arXiv:2409.19152 PDF 다운로드 (8.8MB, 18 pages). 핵심 기술 + 사용법
  paper note 작성. 4단계 pipeline: (1) Scene graph 구성 (ASMK retrieval, FPS
  keyframe + k-NN, O(N²)→O(N)), (2) Local reconstruction (pairwise pointmap +
  confidence-weighted aggregation, Weiszfeld focal 추정), (3) Coarse alignment
  (3D matching distance loss, λ=1.5, 300 iter Adam lr=0.07), (4) Refinement
  (anchor-based pseudo-track으로 W·H → (W/δ)² 변수 절감, 2D reprojection loss
  λ=0.5, pinhole 제약 명시, K·P·Z·σ 동시 최적화). 정량: T&T Full ATE 0.0106
  Reg 100%, CO3Dv2 10-view RRA@15 88.0%, ETH3D 13-scene RRA@5 81.2%.
  사용법 섹션 별도: 설치 (ASMK 컴파일 + conda + pytorch CUDA 12.1), Python API
  (sparse_global_alignment + make_pairs + Retriever 코드 블록 ~20줄), scene_graph
  옵션표 (complete/swin/logwin/oneref/retrieval), 결과 추출 (get_focals,
  get_im_poses, get_dense_pts3d). 한계: pure rotation에서 RRA@5 62.2% (InLoc),
  License CC BY-NC-SA 4.0 (non-commercial), kapture/glomap 스크립트는 "toys"라
  README가 명시. MP-SfM과 직접 비교: ETH3D 0% overlap에서 MP-SfM SP+LG+ours
  23.5 vs MASt3R-SfM 3.9 (AUC@1°) — MP-SfM이 low-overlap 정확도 압도, MASt3R-SfM은
  속도/scalability 우위.
- Sources: PDF arXiv:2409.19152 (Duisterhof, Zust, Weinzaepfel, Leroy, Cabon,
  Revaud — Naver Labs). HTML 본문 + github naver/mast3r README + sparse_ga.py
  + image_pairs.py + demo.py 직접 fetch 확인.
- Pages changed:
  - new: `01_Sources/PDFs/2024_MASt3R-SfM_..._Structure-from-Motion.pdf`
  - new: `01_Sources/Notes/2024_MASt3R-SfM_..._Structure-from-Motion.md`
  - updated: `01_Sources/Notes/INDEX.md` (59 → 60, 2024 섹션에 entry 추가)
- Verification: PDF 1차 + 공식 repo 코드 cross-check. 수치는 paper Table 1/2/3
  직접 인용. API signature는 sparse_ga.py / image_pairs.py / demo.py 직접 읽어
  확인 (sparse_global_alignment 함수 signature, make_pairs scene_graph 옵션).
- Notes: 사용자 요청 "MASt3R-SfM 조사. 핵심 기술 정리 및 사용법". 본 위키
  여러 페이지 (MP-SfM-vs-VGGT, Depth-Augmented-SfM, Gaussian-Splatting-vs-MP-SfM-
  Pipelines, Gaussian-Splatting-Point-Augmentation) 에서 MASt3R-SfM이 빈번히 인용되
  었으나 자체 paper note는 부재 — 보강. 사용법은 별도 페이지가 아니라 paper note
  안에 직접 포함 (Python API + scene_graph 옵션표 + 권장 튜닝 priority).

---

## [2026-05-27] research | Depth-Augmented SfM 카테고리별 정리

- Action: 새 페이지 `03_Research/Claude/Depth-Augmented-SfM.md` 작성. MP-SfM 처럼
  depth prior로 COLMAP-style SfM 정확도/density 끌어올린 연구를 5 카테고리로 분류:
  (1) Tight integration — depth prior가 BA cost에 들어감: MP-SfM, StudioSfM,
  COMO, Cao et al. normal integration. (2) Foundation model 기반 (pointmap =
  implicit depth): DUSt3R/MASt3R, MASt3R-SfM, VGGT, MONSt3R, CUT3R, MASt3R-SLAM,
  MV-DUSt3R+. (3) 학습기반 matcher/feature (depth prior 아니지만 density 향상):
  Pixel-Perfect SfM, Detector-Free SfM, VGGSfM, GLOMAP (이제 COLMAP에 통합).
  (4) NeRF/GS post-hoc pose refinement: BARF, NeRF--, NoPe-NeRF, GARF, DBARF.
  (5) Sensor depth + COLMAP 실용 영역. 시나리오별 비교표 + 5개 Key Insights +
  Open Questions.
  주요 confirmed reference: COMO (Dexheimer & Davison, ECCV 2024 Oral,
  arXiv:2404.03531, Imperial College — MP-SfM 본문에서 "GPU-limited, few images"
  로 cited). StudioSfM은 MP-SfM bibliography [37] 미직접확인 — Verification에 명시.
- Sources: MP-SfM PDF 본문 직접 읽기 (page 2-3 related work), COMO github
  (edexheim/como) WebFetch 확인, 위키 기존 paper notes (MP-SfM, VGGT, MP-SfM-vs-VGGT).
- Pages changed:
  - new: `03_Research/Claude/Depth-Augmented-SfM.md` (status: draft)
  - updated: `INDEX.md` (Research 섹션 등록)
- Verification: 미수행. 1차 점검 대상은 StudioSfM arxiv ID (MP-SfM references 직접
  확인 필요), MASt3R-SfM 정확 reference [16], MASt3R-SLAM arxiv ID, NoPe-NeRF의
  mono-depth 사용 detail.
- Notes: 사용자 요청 "MP-SfM 처럼 COLMAP을 depth prior 사용해서 성능 높인 연구
  조사". 핵심 발견: tight depth-prior + BA 카테고리는 학계에 드물다 (MP-SfM /
  COMO / StudioSfM 3편 수준). 대부분 (a) DUSt3R 류로 COLMAP을 대체하거나, (b)
  NeRF/GS 안에서 post-hoc로 다루거나, (c) 실용 sensor-depth 결합. "Mono-depth를
  classical SfM BA에 통합" 하는 학술 라인은 형성 중인 axis.

---

## [2026-05-27] paper-note | 3DGS-MCMC (Kheradmand et al., NeurIPS 2024)

- Action: arXiv:2404.09591 PDF 다운로드 (`01_Sources/PDFs/2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo.pdf`, 16MB, 16 pages). 전문 읽고 paper note 작성 — 한 줄 요약 + 원리 (SGLD framing, noise scheduling, relocation closed-form, L1 regularizer) + 결과 (Table 1 init 무관성, Table 2/3 ablation, timing) + 한계 (저자 명시 + 본 노트 비판: hyperparam 잔존, P 보존이 근사식, vanilla와 패키지 deal 성격 등) + 심층 분석 (진짜 novel한 contribution 4개, init 둔감 메커니즘, floater 도태, gsplat/3DGUT 호환 의미) + 관련 연구 비교 + wiki 컨텍스트 매핑 + 실용 권장. 핵심 정량: Random init MipNeRF360에서 3DGS 27.89 → Ours 29.72 (+1.83 PSNR); 1× camera extent에서 3DGS 22.72 → Ours 29.64 (init robust). 독립 구현 (gsplat 통합) 에서 training time 20% 감소 + memory 65% 감소.
- Sources: arXiv:2404.09591v3 (12 Feb 2025), Project https://ubc-vision.github.io/3dgs-mcmc, NeurIPS 2024.
- Pages changed:
  - new: `01_Sources/PDFs/2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo.pdf`
  - new: `01_Sources/Notes/2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo.md`
  - updated: `01_Sources/Notes/INDEX.md` (Total 58 → 59, 2024 섹션에 entry 추가)
- Verification: PDF 1차 출처 직접 인용. 모든 정량 수치 (PSNR, hyperparam λ_noise=5e-4, k=100, t=0.005, learning rate 1.6e-4 등) PDF 본문 cross-check.
- Notes: 사용자 요청 "mcmc 논문 다운받아서 요약본". 본 paper는 본 위키의 여러 페이지에서 이미 빈번히 인용되었으나 (Floater-Removal §2.2, Densification-in-Nerfstudio Tier 1a, Point-Augmentation §0.5, 3DGUT, Rasterizers) 정작 paper note는 부재 상태였음 — 누락 보강. 심층 분석 layer에서 "vanilla와 패키지 deal 성격이라 AbsGS 등과 분리 도입 불가" 라는 점을 명시 — 본 위키의 Densification 페이지 호환성 매트릭스 결과 (MCMC만 3DGUT 호환) 의 root cause를 paper-level에서 확인.

---

## [2026-05-27] correction | 3DGUT-in-gsplat 통합 사실 정정

- Action: 사용자가 "gsplat이 3dgut를 사용할 수 있게 된 거 같은데 왜 불가능?" 으로
  지적. WebFetch / gh search로 gsplat repo README + docs/3dgut.md 직접 확인. 결과:
  **2025-04부터 NVIDIA 협업으로 gsplat에 3DGUT 정식 통합됨**. 내 메모리는 outdated
  였음 (cutoff 이전 사건이었음에도 잘못 알고 있었음). 핵심 사실:
  (1) `gsplat.rasterization(..., with_ut=True, with_eval3d=True)` 플래그로 활성화.
  (2) 카메라 모델: pinhole+radial/tangential/thin_prism, fisheye, ftheta, rolling
      shutter (radial_coeffs, tangential_coeffs, thin_prism_coeffs, ftheta_coeffs,
      rolling_shutter, viewmats_rs).
  (3) **MCMC densification 만 호환** — DefaultStrategy / absgrad 미지원.
  (4) 학습 entry: `gsplat/examples/simple_trainer.py mcmc --with_ut --with_eval3d`.
  (5) Nerfstudio splatfacto는 아직 with_ut 미노출 (`gh search code` 0건 매칭) —
      gsplat 자체 예제 또는 splatfacto 수 줄 패치가 현실적 진입로.
- Sources: gsplat README + docs/3dgut.md (직접 fetch), NVIDIA Tech Blog
  ("Revolutionizing Neural Reconstruction and Rendering in gsplat with 3DGUT"),
  nerfstudio repo 검색 (matching 없음).
- Pages changed:
  - updated: `02_Concepts/3DGUT.md` — Nerfstudio/gsplat 호환성 섹션 완전 재작성
    (gsplat 통합 사실 + MCMC-only 제약 + nerfstudio 미노출 + 캘리브레이션 주의),
    Vanilla/gsplat/3DGUT 비교표를 "별도 백엔드" → "gsplat 안 모드 vs default mode"
    로 정정. Open Questions 도 새 사실에 맞춰 재구성.
  - updated: `03_Research/Claude/Gaussian-Splatting-Densification-in-Nerfstudio.md`
    "3DGUT 호환성 매트릭스" 전면 재작성: 정정 명시 + MCMC-only 제약 강조 + Tier
    별 호환성 (gsplat default vs gsplat + 3DGUT mode) 두 컬럼 분리. AbsGS,
    Mip-Splatting filter, Mini-Splatting, Taming, Pixel-GS, Trim 3DGS 가 3DGUT
    mode에서 **모두 비호환** (✗) 임을 명시 (DefaultStrategy 의존). DN-Splatter,
    SpotLessSplats, DropGaussian 은 loss/mask layer라 △ 결합 가능. Nerfstudio
    splatfacto가 with_ut 미노출 + 2가지 진입 경로 (gsplat 자체 예제 vs splatfacto
    패치) 명시.
  - updated: `02_Concepts/Gaussian Splatting Rasterizers.md` — Summary 와 §8a 를
    "third major option" → "gsplat 안 mode" 로 재정의. "별개 라이브러리 도입 불필요"
    강조.
- Verification: gsplat 통합 사실은 공식 README/docs 직접 확인. Nerfstudio 노출
  부재는 코드 검색 0건. 단 splatfacto 코드 직접 읽지는 않음 — PR 패치가 main이
  아닌 branch에 있을 가능성은 배제 못함. Open: with_ut가 정식 stable인지 experimental
  flag인지, performance overhead 정량 수치는 미확인.
- Notes: 이전 두 entry (3DGUT 컨셉 생성 + Densification 페이지 호환성 매트릭스) 의
  내용 일부가 사실 오류였음. CLAUDE.md "Never rewrite previous logs" 정책 준수 —
  이전 entry는 그대로 두고 본 entry로 정정 기록.

---

## [2026-05-27] concept + update | 3DGUT 컨셉 + Densification 페이지에 3DGUT 호환성 추가

- Action: 사용자가 이전 메시지에서 "gut" 가 **3DGUT** (NVIDIA Unscented Transform
  기반 rasterizer) 임을 명시. 잘못된 "git" 해석 정정.
  (1) 새 컨셉 페이지 `02_Concepts/3DGUT.md` 작성: EWA 한계 (광각/fisheye/rolling
  shutter/distorted lens) → UT의 sigma point 기반 비선형 projection 정확화 원리,
  Vanilla/gsplat/2DGS 와의 비교표, 3DGRT (ray tracing) 와의 관계, 사용 시나리오
  권장, Nerfstudio/gsplat 호환성 (정식 plugin 없음, 자체 학습 스크립트), Open
  Questions.
  (2) `Gaussian-Splatting-Densification-in-Nerfstudio.md` 에 "3DGUT 호환성 매트릭스"
  섹션 추가 — Tier 1~4 각 기법별 gsplat ✓/3DGUT △ 표기. 사상은 직교지만 코드 포팅
  필요한 항목 (MCMC, AbsGS, Trim, Mini-Splatting 등) 명시. DropGaussian이 가장 쉬운
  포팅.
  (3) `Gaussian Splatting Rasterizers.md` 의 Summary와 §8 (기타 rasterizer) 갱신 —
  3DGUT을 third major option으로 인식, vanilla/gsplat과 다른 EWA 대체 트랙임을 명시.
- Sources: Wu et al. **3DGUT** (CVPR 2025, NVIDIA), repo nv-tlabs/3dgrut. Julier &
  Uhlmann 1997 (UT 원조).
- Pages changed:
  - new: `02_Concepts/3DGUT.md` (status: draft)
  - updated: `03_Research/Claude/Gaussian-Splatting-Densification-in-Nerfstudio.md`
    (scope 재정의 + 호환성 매트릭스 신규)
  - updated: `02_Concepts/Gaussian Splatting Rasterizers.md` (Summary + §8 3DGUT
    추가)
  - updated: `INDEX.md` (Concepts 등록)
- Verification: 미수행. 3DGUT venue (CVPR 2025) 와 호환성 매트릭스의 각 행 (어떤
  기법이 어느 수준으로 3DGUT 통합되었는가) 은 메모리 기반 — nv-tlabs/3dgrut README
  실제 확인 필요. SpotLessSplats / DN-Splatter / DropGaussian 등의 renderer 무관성
  주장도 실제 코드 구조 cross-check 필요.
- Notes: 페이지 작성 시 "gut" 를 git으로 잘못 해석한 첫 시도를 보존한 채 3DGUT
  호환성을 추가 layer로 얹는 방식 — 둘 다 의미가 있고 정보가 손실되지 않게.

---

## [2026-05-27] research | Densification Improvements in gsplat + Nerfstudio

- Action: 새 페이지 `03_Research/Claude/Gaussian-Splatting-Densification-in-Nerfstudio.md`
  작성. gsplat 백엔드 Nerfstudio 사용자가 **오늘 바로 시도 가능한** densification
  개선 기법을 통합 난이도별 4 tier로 정리: Tier 1 (CLI 플래그 — splatfacto-mcmc,
  absgrad=True, antialiased=True, hyperparam sweep), Tier 2 (Nerfstudio 플러그인
  — DN-Splatter, SplatfactoW, SpotLessSplats, Splatfacto-big), Tier 3 (공개 코드
  + light gsplat strategy 통합 — Trim 3DGS, Mini-Splatting, Taming-3DGS, Pixel-GS,
  DropGaussian), Tier 4 (sparse-view 특화 — SparseGS). 각 항목에 github URL +
  통합 비용 추정. 권장 도입 순서 7단계, 흔히 빠지는 함정 5개 (MCMC + opacity reset
  중복, AbsGS + 낮은 threshold = 메모리 폭발 등) 포함.
- Sources: 메모리 기반 + 기존 위키 paper note. arXiv ID (3DGS-MCMC 2404.09591,
  AbsGS 2404.10484, Mip-Splatting 2311.16493, Trim 2406.07499, Mini-Splatting
  2403.14166, Pixel-GS 2403.15530, DropGaussian 2504.00773, SparseGS 2312.00206)
  와 github 경로 cross-check 필요 (Verification 섹션에 명시).
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Densification-in-Nerfstudio.md`
    (status: draft)
  - updated: `INDEX.md` (Research 섹션 등록)
- Verification: 미수행. Nerfstudio method 이름과 gsplat API 이름 (DefaultStrategy,
  MCMCStrategy, absgrad, cap_max 등) 은 버전 의존이라 환경별 cross-check 필요.
  SpotLessSplats / Trim 3DGS / Pixel-GS / Mini-Splatting 의 nerfstudio integration
  상태는 메모리 기반 — 실제 README 검증 필요. DropGaussian 공식 코드 공개 여부
  미확인.
- Notes: 사용자 요청 "nerfstudio 에서 densification 잘해주는 기술 조사" → "gsplat +
  git(공개 코드) 으로 되면 더 좋음". 위키 내에 [[Gaussian-Splatting-Floater-Removal]] §2
  와 [[Gaussian-Splatting-Point-Augmentation]] §3 에 densification 기법들이 산재해
  있었으나 "실제 도입 관점 (gsplat backend 호환 + 공개 코드 + nerfstudio plugin
  유무)" 으로 재정리한 entry가 없어 신규 페이지로 분리.

---

## [2026-05-26] update | Point-Augmentation §1.2 비교표 추가

- Action: `Gaussian-Splatting-Point-Augmentation.md` §1.2 (Monocular depth 기반
  augmentation) 에 "SfM + deep depth init 패턴 시나리오별 선택" 비교표 추가.
  4단계 공통 골격 (SfM → deep depth → alignment → back-project) 명시.
  표 컬럼: 시나리오 / 첫 시도 / Alignment 단위 / 모델 / 정제 전략. MS-GS,
  2D-SuGaR, Sparse2DGS, LM-Gaussian, InstantSplat/Dust-GS, DN-Splatter 행 포함.
  §0.5 counter-thesis와 cross-link. 추가로 §1.2 본문에 2D-SuGaR 항목을 신규
  진입시킴 (기존 MS-GS / Enhanced 3DGS 뒤).
- Sources: 기존 위키 paper note (MS-GS, 2D-SuGaR, Sparse2DGS, LM-Gaussian,
  Dust-GS, DN-Splatter, InstantSplat) 재인용.
- Pages changed:
  - updated: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
    (§1.2 비교표 추가 + 2D-SuGaR 진입)
- Notes: 사용자 질문 "wiki 내에서 SfM 후 deep depth로 point init 하는 기법
  검색" → "비교표 추가" 요청. 본 추가는 위키 내 정보를 신규 axis (시나리오별
  선택 기준) 로 재정리한 것이며 새 외부 source 없음.

---

## [2026-05-26] concept | Gaussian Splatting Rasterizers (vanilla vs gsplat)

- Action: 새 concept 페이지 `02_Concepts/Gaussian Splatting Rasterizers.md` 작성.
  CUDA rasterizer 구현체 비교: Inria `diff-gaussian-rasterization` (vanilla,
  SIGGRAPH 2023, non-commercial) vs Nerfstudio `gsplat` (BSD-3, JMLR 2025
  arXiv:2409.06765). 8개 섹션: 기본 정보, 수학 동등성, 성능 (gsplat 1.2~1.5×
  학습 가속), API/사용성, 호환성 함정 (vanilla baseline 재현 시 ±0.1 PSNR 차이
  가능), 선택 기준, 위키 trick 매핑 (gsplat의 `antialiased=True`/`absgrad=True`
  가 본 위키의 Mip-Splatting/AbsGS 항목을 옵션화한 부분), 기타 rasterizer
  (Brush, SuperSplat, gsplat.js, Taichi-GS 등).
- Sources: Kerbl et al. 2023 (arXiv:2308.04079), Ye et al. gsplat JMLR 2025
  (arXiv:2409.06765), 기존 위키 컨텍스트의 Mip-Splatting/AbsGS/2DGS 인용.
- Pages changed:
  - new: `02_Concepts/Gaussian Splatting Rasterizers.md` (status: draft)
  - updated: `INDEX.md` (Concepts 섹션)
  - updated: `02_Concepts/3D Gaussian Splatting.md` (Related Pages cross-link)
- Verification: 미수행. arXiv:2409.06765 (gsplat 논문) 의 venue (JMLR 2025) 와
  성능 수치 (1.2~1.5×) 는 메모리 기반 일반 경향, 정확한 벤치마크 수치는
  논문 직접 확인 필요. 라이선스 정보는 표준화된 사실.
- Notes: 사용자 질문 "glut [gsplat] 방식으로 렌더링 하는거랑 그냥 vanila 로
  렌더링 하는거랑 뭐가 달라" 에서 시작. 두 라이브러리가 같은 수학이지만
  라이선스/기능 옵션 차이가 큰 점이 산업/연구 선택에 직접 영향을 미치는
  durable 정보라 별도 entry 가치 있음. gsplat이 사실상 표준이 되어가고 있어
  trick 매핑 표가 추가 가치.

---

## [2026-05-26] update | 2D GS 페이지에 COLMAP/SfM 오해 항목 추가

- Action: `02_Concepts/2D Gaussian Splatting.md` "자주 생기는 오해" 섹션에 5번째
  항목 추가 — "2DGS는 COLMAP 안 돌려도 된다" 오해 명시 정정. 2DGS는 3DGS와
  동일 pipeline (multi-view → COLMAP pose + SfM sparse init → ADC) 을 그대로
  사용하며, "2D" 는 primitive 차원 변경 (3D ellipsoid → 2D disk) 일 뿐 pipeline
  변경이 아님을 강조. 2D-SuGaR 논문이 직접 "2DGS is dependent on SfM" 인용.
  SfM-free 트랙 (InstantSplat/MASt3R/MonoGS-SLAM) 은 primitive 차원과 직교임을
  추가.
- Sources: arXiv:2403.17888 (Huang 2DGS), arXiv:2605.00569 (2D-SuGaR 본문 인용).
- Pages changed:
  - updated: `02_Concepts/2D Gaussian Splatting.md` (오해 #5 추가)
- Notes: 사용자 질문 "2d gs 는 그럼 colmap 같은거 안돌리는거야?" 에서 시작.
  이름의 "2D" 가 입력 차원으로 오해되기 쉬워 disambiguation 페이지 본연 목적에
  부합하는 항목.

---

## [2026-05-26] concept | 2D Gaussian Splatting disambiguation 페이지

- Action: 새 concept 페이지 `02_Concepts/2D Gaussian Splatting.md` 작성.
  "2D Gaussian Splatting" 이라는 이름이 두 별개 트랙을 동시에 가리키는 혼동을
  해소하는 disambiguation 페이지: (1) **Surface-aligned 2DGS** (Huang et al.,
  SIGGRAPH 2024, arXiv:2403.17888) — 3D scene을 2D oriented disk로 재구성, 3DGS
  후속, [[2D-SuGaR]] base. (2) **Image-domain 2D Gaussian Splatting** —
  GaussianImage / GaussianSR-2D 등, 3D 무관 이미지 평면 splatting.
  Primitive 비교표 (scale 차원, rendering 방식 등), regularization (normal
  consistency, depth distortion), 변종 (2D-SuGaR, Sparse2DGS, GOF, PGSR,
  RaDe-GS, MILo), "Relaxed 3D" trick의 일반성, 자주 생기는 오해 4개,
  disambiguation 표기 권장 포함.
- Sources: arXiv:2403.17888 (Huang 2DGS), arXiv:2403.08551 (GaussianImage),
  arXiv:2407.18046 (GaussianSR-2D). 모두 기존 위키 컨텍스트에서 확인됨.
- Pages changed:
  - new: `02_Concepts/2D Gaussian Splatting.md` (status: draft)
  - updated: `INDEX.md` (Concepts 섹션)
  - updated: `02_Concepts/3D Gaussian Splatting.md` (Related Pages cross-link
    추가 — 2D GS disambiguation, Floater-Removal)
- Verification: 미수행 (status: draft). Track 1 (Huang 2DGS) 의 paper detail
  과 Track 2 (GaussianImage, GaussianSR-2D) 의 인용은 기존 paper note 와
  Robust-Input.md §B.3 에서 검증된 표기 재사용.
- Notes: 사용자 질문 "2d GS 는 일반적인 2d gaussian splatting 이랑 뭐가 달라"
  에서 시작. 위키 내에서 두 트랙이 같은 단어로 불리는 충돌이 [[Gaussian-Splatting-Robust-Input]]
  §B.3 (GaussianSR-2D vs -3D 분리) 와 [[2D-SuGaR]] 노트에서 이미 나타남 →
  단일 disambiguation 페이지로 정리.

---

## [2026-05-22] update | 2D-SuGaR paper note 심층 분석으로 확장

- Action: `2026_2D-SuGaR_...md` paper note를 PDF 전문 (4페이지 Eurographics 2026
  Short Paper) 재독 후 심층 분석으로 확장. 기존 4-section (원리/결과/한계) 위에
  추가: (a) Pipeline 다이어그램 텍스트, (b) Loss formula 모든 컴포넌트 명시,
  (c) Ablation Table 2/3 의 Δ 분해 — Normal Prior Loss (−0.035) 와 Mesh Refinement
  (−0.041) 가 단일 기여 1·2위, Depth Init은 DTU에서 −0.005로 거의 무의미,
  (d) "Relaxed 3D" surfel (s_z=10⁻³) 의 일반성 — Strict 2D refinement는 baseline
  보다 오히려 악화 (0.787 vs 0.759), (e) DBSCAN 가정 한계 (단일 connected component
  → multi-object/unbounded scene 불가), (f) concurrent MILo / RaDe-GS / GOF 비교,
  (g) 실용 도입 가이드 (mesh quality critical 한정, NVS만이면 RaDe-GS로 충분,
  normal prior loss만 부분 차용 가능).
- Sources: PDF arXiv:2605.00569v1 (1 May 2026).
- Pages changed:
  - updated: `01_Sources/Notes/2026_2D-SuGaR_...md` (대폭 확장, 한 줄 요약 + 원리
    + 결과 표 + 한계 (저자 명시 + 본 노트 비판) + 심층 분석 + 관련 연구 비교 +
    wiki 컨텍스트 + 실용 권장)
  - updated: `01_Sources/Notes/INDEX.md` (요약 한 줄에 심층 분석 포함 명시)
  - updated: `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` (§6에서
    `arXiv:2606.x` placeholder를 실제 `arXiv:2605.00569` + Eurographics 2026
    Short Paper venue + 정량 결과로 정정)
- Verification: PDF 1차 출처 직접 인용으로 cross-check 완료. arXiv 번호, venue,
  저자, 모든 정량 수치 (Chamfer, time, ablation Δ, hyperparam λ_c/λ_n/λ_d, γ/δ,
  k=4, P_90, s_z=10⁻³, 1000 px/image, 75K cap) PDF 본문과 일치.
- Notes: 사용자 요청 "2d-sugar 다운받고 자세히 분석". PDF는 이미 로컬에 있어
  download skip. 기존 note도 이미 정확했지만 심층 분석/비판/실용 가이드 layer가
  부족해 추가.

---

## [2026-05-22] update | Point Augmentation §0.5 counter-thesis

- Action: `Gaussian-Splatting-Point-Augmentation.md` 에 §0.5 "Counter-thesis: 점이
  너무 많으면 오히려 나쁠 수 있다" 보조 섹션 추가. §0이 "점 부족" 한계를 다루는데
  반대 방향 (점 과다로 인한 성능 저하/낭비) 도 동시 성립함을 명시적으로 기록.
  근거: arXiv:2603.20714 의 Finding #1/#2/#3/#5/#6 (laser scan dense init이
  on-trajectory에서 IDHFR/MCMC 성능 저하; sparse vs dense 이득 작음; MCMC는 init
  quality에 둔감 등). 부가 메커니즘 (노이즈 영구 정착, 계산 비용, densification
  진단 능력 잠식) 정리. 본 페이지 각 방법이 이 위험에 어떻게 대응하는지
  (EAP-GS 의 region selection, Dust-GS 의 dynamic depth mask 등) cross-reference.
  Floater-Removal 페이지와 연결.
- Sources: 2603.20714 (이미 위키 paper note 존재).
- Pages changed:
  - updated: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
    (§0.5 신규)
- Verification: 미수행. §0.5 내용은 기존 paper note (2603.20714) finding 의
  재인용 위주라 새 사실 주장은 적지만, 추후 verification 시 동일 finding 번호
  정확성 cross-check 필요.
- Notes: 사용자 질문 "gs 돌리기 전에 point 가 너무 많으면 오히려 안좋다는 얘기가
  있나?" 에서 시작. §0과의 균형을 위해 별도 sub-section으로 분리.

---

## [2026-05-22] research | Gaussian Splatting Floater Removal

- Action: 새 페이지 `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` 작성.
  3DGS에서 floater(허공에 떠있는 잘못된 가우시안)의 원인을 단계별로 분해하고
  (init / densification / loss / 표현 / post-hoc), 각 단계 개입 방법을 9개 카테고리로
  정리: vanilla 메커니즘 / densification 개선 (Pixel-GS, AbsGS, Mini-Splatting,
  Taming-3DGS, 3DGS-MCMC, Trim 3DGS) / depth-geometry prior (DNGaussian,
  Depth-Reg GS, DN-Splatter, FSGS) / visibility 일관성 / SDS-generative prior
  (SparseGS, DropGaussian) / surface-aligned 표현 (2DGS, GOF, SuGaR, PGSR) /
  robust + distractor (SpotLessSplats, Robust GS, Asymmetric Dual) / background
  modeling / post-hoc cleanup.
- Sources: 메모리 기반 정리. SparseGS는 기존 paper note 인용. arXiv ID와 venue는
  draft 상태이며 verification에서 cross-check 예정.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Floater-Removal.md` (status: draft)
  - updated: `INDEX.md` (Research section에 신규 페이지 등록)
  - updated: `03_Research/Claude/Gaussian-Splatting-Robust-Input.md` (Related Wiki
    Pages에 cross-link 추가)
- Verification: 미수행. 페이지 헤더에 `status: draft`. 다음 세션에서 Codex 또는
  Claude self-verification 후 `reviewed`로 승급 예정. 1차 체크 대상은 다수 arXiv ID
  (AbsGS, Pixel-GS, 3DGS-MCMC 등 메모리 기반) 와 venue 표기.
- Notes: 사용자 요청 ("gs 에서 floater 들 제거하는 방법들" → 별도 페이지) 으로 시작.
  Robust-Input.md에 짧은 섹션이 아니라 독립 페이지로 분리한 이유는 (a) floater 문제가
  sparse-view / 저화질 / 일반 scene 모두에 걸쳐 있어 한 페이지에 묶기 어렵고,
  (b) 원인 단계별 분해 (init → densification → loss → 표현 → post-hoc) 가 별도
  taxonomy를 요구하기 때문.

---

## [2026-05-13] research | Gaussian Splatting Deblurring

- Action: Created initial research synthesis on 3DGS deblurring (motion + defocus blur).
  Web research via WebSearch/WebFetch (Gemini CLI unavailable). 6-category taxonomy:
  per-Gaussian MLP, physical trajectory + BA, thin-lens defocus, event/diffusion prior,
  dynamic, recent late-2025.
- Sources: 15+ papers cross-checked — Deblurring 3DGS (ECCV'24), BAD-Gaussians, DeblurGS,
  DOF-GS (CVPR'25), DiET-GS (CVPR'25), BARD-GS (CVPR'25), Deblur4DGS, GeMS, BSGS,
  GS-MSDR, Unified 3DGS, Light 'em Up, DTGS.
- Pages changed:
  - new: `02_Research/Claude/Gaussian-Splatting-Deblurring.md`
  - new: `90_Verification/Gaussian-Splatting-Deblurring-verification.md`
  - updated: `.scripts/ask-codex.sh` (added `--sandbox workspace-write`)
  - updated: `.claude/settings.local.json` (allow WebSearch / WebFetch)
- Verification: Codex (codex-cli 0.130.0, gpt-5.5) — flagged overstated "first/real-time"
  claims, weak citations (Deblur-GS, DiET-GS, DoF-Gaussian), unresolved wikilinks.
  Fixes applied v2.
- Notes: Codex CLI upgraded from 0.118.0 → 0.130.0 mid-task to support gpt-5.5.

## [2026-05-14] research | Gaussian Splatting Robust Input

- Action: Created second research synthesis covering (A) moderate-FoV / RealSense-class
  robot trajectory scenarios and (B) low-quality input (low-light/RAW/HDR, noise,
  super-resolution, distractor). Excludes blur (handled separately).
- Sources: ~30 papers — MonoGS, SplaTAM, GS-ICP, Photo-SLAM, RTG-SLAM, Splat-SLAM,
  CaRtGS, MGSO, LEGS, RT-GuIDE, FSGS, Depth-Regularized GS, InstantSplat, SPC-GS,
  LM-Gaussian, DN-Splatter, ProSplat, Splat-Nav, LE3D (NeurIPS'24), HDRSplat (BMVC'24),
  GaussHDR, LL-Gaussian (ACM MM'25), Robust GS, SpotLessSplats, DenoiseSplat, DualSplat,
  SRGS, SuperGS, GaussianSR-2D (AAAI'25), GaussianSR-3D, SplatSuRe.
- Pages changed:
  - new: `02_Research/Claude/Gaussian-Splatting-Robust-Input.md`
  - new: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md`
- Verification: **Claude self-verification (Codex fallback)** — Codex hit usage limit
  mid-task. Fallback policy added to `CLAUDE.md` (System Roles > Codex; Verification
  Rules > Fallback). Self-verification cross-checked arXiv IDs / venues / authors via
  WebSearch. Fixes applied v2 (venues, author names, baseline vs FoV correction,
  GaussianSR-2D/3D disambiguation, Pennybot questions split).

## [2026-05-14] policy | Codex fallback to Claude self-verify

- Action: Added explicit fallback policy so missing/limited Codex never causes silent
  skipping of verification. Claude runs the same checklist and writes to the same
  `90_Verification/` path with `verifier: Claude (Codex fallback)`.
- Pages changed:
  - updated: `CLAUDE.md` (System Roles > Codex, Verification Rules > Fallback)
  - new: `~/.claude/projects/.../memory/feedback_codex_fallback.md` + `MEMORY.md`
- Notes: Status of self-verified pages is `reviewed`, not `verified` (verified reserved
  for actual Codex / trusted external verification).

## [2026-05-14] stubs | Concepts and Project stubs

- Action: Created stub pages for high-traffic wikilinks referenced from the two
  research syntheses.
- Pages changed:
  - new: `02_Concepts/3D Gaussian Splatting.md`
  - new: `02_Concepts/SLAM.md`
  - new: `04_Projects/Pennybot/bear_vslam.md`
  - updated: `INDEX.md` (added Concepts / Research / Projects / Verification sections
    + Known Inconsistencies note)
- Notes: `02_Concepts/` and `04_Projects/` follow current CLAUDE.md structure.
  Existing `02_Research/` and `10_Wiki/` are leftover from older structure; needs
  reconciliation (see INDEX.md > Known Inconsistencies).

## [2026-05-18] research | MP-SfM vs VGGT direct comparison

- Action: Focused 2-method comparison page contrasting paradigm
  (incremental BA + mono prior vs end-to-end feed-forward transformer),
  outputs, quantitative results where direct overlap exists (Re10K,
  ETH3D), scaling/runtime, training cost, 3DGS downstream integration,
  and per-scenario recommendations.
- Pages changed:
  - new: `03_Research/Claude/MP-SfM-vs-VGGT.md`
  - new: `90_Verification/MP-SfM-vs-VGGT-verification.md`
  - updated: `INDEX.md`
- Verification: Codex (gpt-5.5) caught and fixed:
  - MP-SfM ETH3D SP+LG row: 23.5/55.9/71.8 → 27.3/55.9/71.8 (Table value)
  - DTU vs ETH3D metric mix-up: MASt3R 0.826 was ETH3D not DTU
  - VGGT intrinsics: predicts FoV with centered principal point (not
    free focal/principal)
  - MP-SfM output nuance: poses + sparse 3D; refined depth maps are
    internal to BA, not exposed as VGGT-style init
  - Runtime numbers now have hardware/protocol qualifiers
  - Scenario table explicitly framed as decision heuristic (no
    head-to-head benchmark exists)

## [2026-05-18] research | Mesh + NVS joint improvement — dense init & MP-SfM scenarios

- Question: pointcloud를 dense하게 만들면 GS+mesh 둘 다 좋아지나? MP-SfM 후
  augment 시나리오 분석.
- Key findings:
  - arXiv:2603.20714 — naive dense init은 NVS에서 underutilized.
  - Sparse2DGS (Wu CVPR'25) — MVS dense init이 DTU mesh CD를 2DGS 2.81 → 1.13
    으로 2.5× 개선 (mesh에서는 dense+clean이 명확히 효과).
  - Mesh+NVS 둘 다 원하면 mesh-aware GS variant (DN-Splatter, 2DGS, SuGaR,
    2D-SuGaR, Sparse2DGS) 필수.
- 권장 시나리오 (Claude 합성, untested hypothesis):
  - A: MP-SfM → MS-GS식 mono-depth augment → DN-Splatter
  - B: MP-SfM → MVS dense → Sparse2DGS (mesh 극대화)
  - C: MP-SfM → DUSt3R/VGGT → 2DGS / 2D-SuGaR (속도)
  - D: MP-SfM → EAP-GS selective → DN-Splatter (메모리 절약)
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Mesh-NVS-Dense-Init.md`
  - new: `90_Verification/Gaussian-Splatting-Mesh-NVS-Dense-Init-verification.md`
  - new: 2 paper notes (Sparse2DGS Wu CVPR'25, 2D-SuGaR preprint)
  - new: 2 PDFs in 01_Sources/PDFs/ (gitignored)
  - updated: INDEX.md, log.md
- Verification: Codex (gpt-5.5) caught (a) DN-Splatter metric mix-up:
  Chamfer-L1 was actually 0.0216, 0.0194 is Completion (corrected);
  (b) Sparse2DGS project link was wrong (gsisaoki page is a different ICIP'25
  paper, not Wu's CVPR'25); fixed with Wu github + CVF link. Scenario
  hypotheses now explicitly labelled untested.

## [2026-05-18] tooling | arXiv manifest cache for fetch-pdfs.py

- Action: Added `.arxiv-manifest.json` cache in `01_Sources/PDFs/` mapping
  arXiv id → filename. On subsequent runs the script honors the cache so
  arXiv API rate-limiting no longer recreates placeholder filenames for
  already-resolved papers.
- Pages changed:
  - updated: `.scripts/fetch-pdfs.py` (manifest load/save + cache hit path)
  - new: `01_Sources/PDFs/.arxiv-manifest.json` (53 entries, backfilled
    from existing annotations + manually renamed PDFs)
  - re-annotated all 7 research docs with stable PDF + 요약 links

## [2026-05-18] research | MP-SfM + 3DGS vs alternative pipelines

- Action: New research synthesis comparing MP-SfM (CVPR'25) + 3DGS to
  alternative pipelines — VGGT/VGGT-X, MASt3R-SfM, GLOMAP, InstantSplat,
  PF3plat (ICML'25), MV-DUSt3R+, Splatt3R, MVSplat, EDGS,
  DN-Splatter/MS-GS/LM-Gaussian. Decision matrix per scenario.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-vs-MP-SfM-Pipelines.md`
  - new: `90_Verification/Gaussian-Splatting-vs-MP-SfM-Pipelines-verification.md`
  - new: 4 paper notes in `01_Sources/Notes/` for MP-SfM, VGGT, PF3plat,
    and the DUSt3R/MASt3R/VGGT evaluation paper
  - new: 4 PDFs in `01_Sources/PDFs/` (gitignored)
  - updated: `INDEX.md`, both `01_Sources/{PDFs,Notes}/INDEX.md`
- Verification: Codex (gpt-5.5). Flagged: typo "raphael", InstantSplat is
  now MASt3R-based not DUSt3R, "no GS mention" wording, MP-SfM-vs-VGGT
  ranking claims overreach without head-to-head, "MP-SfM 진정한 약점"
  over-attributes downstream 3DGS densification weakness to MP-SfM. Fixes
  applied v2 with synthesis labels.

## [2026-05-18] tooling | Add 요약 (note) links to research-doc PDF section

- Action: Extended `.scripts/fetch-pdfs.py` `annotate_doc` to also link to
  the matching paper note in `01_Sources/Notes/<same-stem>.md` when it
  exists. Each entry in the `## Local PDFs` section now ends with
  `· [요약](note-path)` if a note exists.
- Re-annotated all 6 research docs.
- Pages changed:
  - updated: `.scripts/fetch-pdfs.py`
  - updated: all `03_Research/Claude/Gaussian-Splatting-*.md` (Local PDFs
    section re-generated with 요약 links)

## [2026-05-18] notes | Per-paper key-point notes for 52 PDFs

- Action: Created one paper-note per local PDF in `01_Sources/Notes/`,
  focused on **원리 (principle) + 결과 (results)**. Dispatched 4 parallel
  Agents to read PDFs and write notes.
- Pages changed:
  - new: 52 files in `01_Sources/Notes/<stem>.md` (one per PDF in
    `01_Sources/PDFs/`)
  - new: `01_Sources/Notes/INDEX.md` (auto-generated, year-grouped, with
    한 줄 요약 per entry)
  - updated: `INDEX.md` (vault root) — added "Paper Notes" section
- Notes:
  - Each note has frontmatter (`type: paper-note`, pdf path, arXiv id,
    venue, year, tags) + `한 줄 요약` + `원리 (Principle)` + `결과 (Results)`
    + `한계 / Notes`.
  - 6 duplicate `arXivNNNNNNNNN.pdf` files were removed before
    summarization (placeholders from earlier API rate-limit fallback).
  - Quantitative numbers are cited verbatim from each paper's tables /
    text. Where a number was not explicitly stated, notes write
    "논문 명시 X".
  - Survey papers (3DGS in Robotics, Collaborative SLAM) summarize the
    taxonomy rather than method.

## [2026-05-18] tooling | Local PDF mirror via official open-access sources

- Action: Added `.scripts/fetch-pdfs.py` (+ thin `.sh` wrapper) to download
  PDFs cited in each research doc from official open-access sources only —
  arXiv, CVF Open Access. (MDPI / AAAI parsers can be extended later.)
  Filenames follow `YYYY_<sanitized title>.pdf`. Auto-generates
  `01_Sources/PDFs/INDEX.md` and appends a `## Local PDFs` section to the
  research doc with relative links.
- Pages changed:
  - new: `.scripts/fetch-pdfs.py`, `.scripts/fetch-pdfs.sh`
  - new: `.scripts/rename-arxiv-placeholders.py` (one-off helper)
  - new: `.gitignore` (excludes `01_Sources/PDFs/*.pdf`; INDEX kept)
  - new: `01_Sources/PDFs/INDEX.md` (auto-generated)
  - updated: each of the 5 research docs gets a `## Local PDFs` footer
- Notes:
  - Sci-Hub was explicitly NOT used. All ~58 PDFs come from arXiv pdf
    endpoints and CVF Open Access — papers behind hard paywalls (e.g.
    IEEE Xplore 10907594, Wiley CAVW) are left for manual addition and
    logged in `01_Sources/PDFs/_unavailable.md`.
  - PDFs themselves are gitignored — re-fetchable from official sources via
    the script.
  - arXiv API rate-limited some titles to placeholder names on first pass;
    placeholders were renamed via `.scripts/rename-arxiv-placeholders.py`
    (and a few manually).

## [2026-05-18] research | 3DGS Point / Point-Cloud Augmentation

- Action: Research synthesis answering "are there cases where points are
  augmented when applying 3DGS?". Reorganized into four primary categories
  after Codex verification: (1) initialization augmentation (SfM-track,
  monocular-depth, simple geometric), (2) feed-forward Gaussian-center
  prediction (MVS, DUSt3R, VGGT), (3) training-time densification control,
  (4) densification replacement via dense init.
- Sources: ~20 papers — EAP-GS (CVPR'25), Initialize-to-Generalize, Point
  Cloud Densification for 3DGS, Dense 3DGS Init (Eurographics), MS-GS,
  Enhanced 3DGS (MDPI), LE3D, Deblurring 3DGS, MVSplat (ECCV'24 Oral),
  InstantSplat, Dust-GS, Splatt3R, MV-DUSt3R+, AnySplat (SIGGRAPH Asia'25),
  Taming 3DGS, GradiSeg (LA-KNN source), EDGS (CVPR'26), "Role and
  Relationship" (arXiv:2603.20714), OracleGS, SparseGS, LM-Gaussian, Gaussian
  Splatting as Data Generator.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Point-Augmentation.md`
  - new: `90_Verification/Gaussian-Splatting-Point-Augmentation-verification.md`
  - updated: `INDEX.md`
- Verification: **Codex (gpt-5.5)** caught major errors in v1: EAP-GS was
  incorrectly attributed to ZoeDepth+attention (actually DetectorFreeSfM +
  density-aware DBSCAN region selection); Dust-GS "Gaussian Process prior"
  was wrong expansion (correct: Gradient Profile Prior); AnySplat is
  VGGT-based not DUSt3R lineage; taxonomy mixed init augmentation with
  feed-forward NVS methods. Fixes applied v2 with restructured 7-section
  taxonomy.

## [2026-05-14] research | 3DGS Resolution / Intrinsics / SR / SfM

- Action: New research synthesis answering three follow-up questions on the SR
  section of `Gaussian-Splatting-Robust-Input.md`: (1) intrinsic-aware SR/3DGS,
  (2) geometry-aware SR, (3) does SR improve SfM?
- Sources: Mip-Splatting (CVPR'24), Self-Calibrating GS (ICCV'25), TrackGS
  (AAAI'26), SplatSuRe (CVPR'26), SRGS, SuperGS, SRSplat (AAAI'26), G3Splat,
  DN-Splatter, Zhang/Nobuhara/Haris (JACIII'24), Task-Aware Preprocessing
  (MDPI'26), MSM scaling-based matching, COLMAP / LightGlue / SuperPoint
  background.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-Resolution-and-Intrinsics.md`
  - new: `90_Verification/Gaussian-Splatting-Resolution-and-Intrinsics-verification.md`
  - updated: `INDEX.md` (Research + Verification sections)
- Verification: **Codex (gpt-5.5)** — limit had reset. Flagged stale citations:
  arXiv 2502.19800 retitled to TrackGS (AAAI'26), SuperGS retitled, SRSplat is
  AAAI 2026 not 2025, Zhang et al. has a JACIII 2024 journal version, MDPI
  task-aware is 2026. Resolved cross-page SRGS sub-pixel contradiction with
  Robust-Input. Fixes applied v2.

## [2026-05-14] research | 3DGS SLAM Loop Closure

- Action: Research synthesis on how loop closing is handled in 3D Gaussian
  Splatting SLAM systems. 4-갈래 taxonomy: (1) submap + rigid PGO, (2) deformable
  global map, (3) anchor-frame per-Gaussian, (4) multi-agent / collaborative.
- Sources: ~12 papers — LoopSplat (3DV'25 Oral), Splat-SLAM (CVPRW'25), GLC-SLAM,
  Robust GS-SLAM by Loop Closure (2409.20111), GRAND-SLAM, MAC-Ego3D, MAGiC-SLAM,
  HAMMER, MAGS-SLAM, Collaborative SLAM Survey (2510.23988), MDPI Dynamic SLAM,
  IEEE 10907594.
- Pages changed:
  - new: `03_Research/Claude/Gaussian-Splatting-SLAM-Loop-Closure.md`
  - new: `90_Verification/Gaussian-Splatting-SLAM-Loop-Closure-verification.md`
  - updated: `INDEX.md` (Research + Verification sections)
- Verification: **Claude self-verification (Codex fallback)** — Codex still over
  limit. Cross-checked 9 arXiv IDs + venues (LoopSplat 3DV'25 Oral, Splat-SLAM
  CVPRW'25 VOCVALC, etc.) via WebSearch. Flagged MDPI 2026 Dynamic SLAM and
  IEEE 10907594 as UNVERIFIED; HAMMER cited via survey only. Fixes applied v2
  (overstatement softening, category 3 spectrum note, UNVERIFIED labels,
  GRAND-SLAM cross-listed in multi-agent section).

## [2026-05-14] cleanup | Remove company/product-specific scope from vault

- Action: User clarified that this wiki is general-knowledge only — Pennybot /
  bear_vslam / Bear Robotics-specific references were not requested and should
  not be in the vault. Removed all such content.
- Pages changed:
  - removed: `04_Projects/Pennybot/bear_vslam.md` and `04_Projects/Pennybot/` dir
  - updated: `02_Concepts/3D Gaussian Splatting.md` (dropped bear_vslam Related link)
  - updated: `02_Concepts/SLAM.md` (dropped bear_vslam Related link)
  - updated: `03_Research/Claude/Gaussian-Splatting-Robust-Input.md` (removed
    Pennybot-split note in Open Questions, removed bear_vslam from Related,
    added v3 verification note about scope cleanup)
  - updated: `INDEX.md` (Projects section → empty, with scope note)
- Notes: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md` was
  left untouched — its Codex-suggested "move to `04_Projects/Pennybot/`"
  recommendation is now obsolete but historically accurate at verification
  time. Memory updated with the general-knowledge-only preference.

## [2026-05-14] migration | Align disk with CLAUDE.md directory structure

- Action: Brought on-disk layout in line with CLAUDE.md (`02_Concepts/`,
  `03_Research/`, `04_Projects/`, `05_Meta/`). Resolves the "Known Inconsistencies"
  flagged in the prior stub entry.
- Pages changed:
  - moved: `02_Research/` → `03_Research/` (contains `Claude/` and `Gemini/` subdirs;
    files inside unchanged in content)
  - removed: empty `10_Wiki/{Concepts,Papers,People,Projects,Topics}/` and `10_Wiki/`
  - new: `05_Meta/` (placeholder, empty)
  - updated: `INDEX.md` (Research path → `03_Research/Claude/`, removed Known
    Inconsistencies, added Meta section)
  - updated: `.scripts/ask-gemini.sh` (output path `02_Research/` → `03_Research/`)
  - updated: `.claude/gemini-researcher.md` (write target updated; `10_Wiki/` mention
    replaced with current Claude-curated dirs)
  - updated: `90_Verification/Gaussian-Splatting-Deblurring-verification.md`
    (`target` / `Scope` paths)
  - updated: `90_Verification/Gaussian-Splatting-Robust-Input-verification.md`
    (`target` / `Scope` paths)
- Notes: Historical log entries from 5/13 and earlier 5/14 still reference
  `02_Research/...` — those are accurate at the time of the action per
  CLAUDE.md "Never rewrite previous logs" rule; do not retroactively rewrite.
  Future references should use the new paths.

## [2026-06-05] ingest+research | DUSt3R / MASt3R / Pow3R 비교 분석

- Action: 3부작(DUSt3R, MASt3R, Pow3R) PDF 다운로드 + 본문 정독 → per-paper source note 3편 + 직접 비교 research 페이지 1편 작성.
- Sources (PDF 다운로드, arXiv 원문 정독):
  - DUSt3R arXiv:2312.14132 (CVPR 2024) → `01_Sources/PDFs/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.pdf`
  - MASt3R arXiv:2406.09756 (ECCV 2024) → `01_Sources/PDFs/2024_MASt3R_Grounding_Image_Matching_in_3D.pdf`
  - Pow3R arXiv:2503.17316 (CVPR 2025) → `01_Sources/PDFs/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.pdf`
  - (arXiv API rate-limit 429로 placeholder 파일명 다운로드 → 제목으로 수동 rename + manifest/INDEX 재생성)
- Pages changed:
  - new: `01_Sources/Notes/2024_DUSt3R_Geometric_3D_Vision_Made_Easy.md`
  - new: `01_Sources/Notes/2024_MASt3R_Grounding_Image_Matching_in_3D.md`
  - new: `01_Sources/Notes/2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.md`
  - new: `03_Research/Claude/DUSt3R-MASt3R-Pow3R-Comparison.md` (centerpiece — 마스터 테이블 + feature 심층 + 벤치마크 교차 + 진화 서사 + 결정 가이드)
  - updated: `INDEX.md`, `01_Sources/Notes/INDEX.md` (60→63 notes), `01_Sources/PDFs/INDEX.md`, `.arxiv-manifest.json`
- Verification: Codex 완료 → `90_Verification/DUSt3R-MASt3R-Pow3R-Comparison-verification.md`. 벤치마크 수치는 모두 "verified". 7개 지적 반영: ① Pow3R 라이선스 = NAVER 자체 non-commercial(CC 아님), ② Pow3R 코드 = github.com/naver/pow3r inference+checkpoint 공개·학습코드 미공개, ③ global alignment를 MASt3R-base 공통 DNA에서 제외(DUSt3R/Pow3R/MASt3R-SfM만), ④ MASt3R DTU Chamfer "약 1/2"→"~4.7× 낮음(0.374 vs 1.741)", ⑤ Pow3R metric-scale 주입 주장 제거(출력 unscaled), ⑥ 벤치마크 표에 출처 Table 번호 추가, ⑦ "직교 확장" thesis·결정 가이드를 wiki 종합으로 명시. UseGeo 노트 arxiv 2507.14798 보강.
- Notes: 세 모델은 모두 Naver Labs pointmap 계보. 핵심 thesis = "직교 확장" (DUSt3R 패러다임 → MASt3R 매칭·metric ⟂ Pow3R prior conditioning ⟂ VGGT N-view). CC BY-NC-SA 4.0 비상용 공통 제약. 기존 [[MASt3R-SfM]]/[[VGGT]]/[[UseGeo eval]] 노트와 cross-link.

## [2026-06-25] research | Omnidirectional / Fisheye SfM → Dense → Gaussian Splatting

- Action: Insta360 류 360/fisheye 입력으로 SfM→dense reconstruction을 GS로 하려는 사용자 질문 대응. 웹 리서치(WebSearch 6 + WebFetch 3)로 논문 발굴 → research 종합 페이지 1편 + self-verification 1편 작성.
- Sources (arXiv/venue 교차확인): ODGS(2410.20686, NeurIPS 2024), OmniGS(2404.03202, WACV 2025), SC-OmniGS(2502.04734, ICLR 2025), Seam360GS(2508.20080, ICCV 2025), 360-GS(2402.00763), Splatter-360(2412.06250), Fisheye-GS(2409.04751), SphereSfM(github json87), IM360(2502.12545), SPaGS(CGF 2025), 3DGUT(CVPR 2025, 기존 vault 페이지). 미검증 최신: Spherical-GOF/CylinderSplat/DirectFisheye-GS/Pose-Free Omnidir GS.
- Pages changed:
  - new: `03_Research/Claude/Omnidirectional-Fisheye-SfM-Dense-GS.md` (입력표현 분기 §0 / SfM front-end §A / GS 계열 §B[ERP-native·fisheye-native·feed-forward] / 시나리오별 추천 §C)
  - new: `90_Verification/Omnidirectional-Fisheye-SfM-Dense-GS-verification.md`
  - updated: `INDEX.md` (research + verification 항목)
- Verification: Claude self-verification (Codex fallback). load-bearing 사실(arXiv ID/venue/저자/메소드) 모두 confirmed, 2026-03~04 최신 4편은 미확인으로 flagged. status=reviewed.
- Notes: 핵심 통찰 = 입력 표현 선택(stitched ERP vs raw dual-fisheye vs cubemap)이 전체 파이프라인을 좌우. GS 연결고리는 기존 [[3DGUT]](fisheye/360 직접) + ERP-native rasterizer 줄기. stitching seam이 화질 상한.

## [2026-06-29] research | fisheye depth prior → MP-SfM 통합

- Action: "MP-SfM에 fisheye 넣게 fisheye depth estimation 모델 찾기" 질문 대응. MP-SfM 소비 prior 확인 + fisheye/wide-FoV metric depth 모델 발굴 + 통합 전략 분석 → 기존 페이지에 §A.6 추가.
- Sources (교차확인): MP-SfM `cvg/mpsfm`(핀홀 전용 [fx,fy,cx,cy], 기본 Metric3D-v2 Giant2 depth+normal, base.py서 DSINE/DepthPro/DepthAnythingV2 교체 가능). UniK3D(arXiv:2503.16591, CVPR 2025, lpiccinelli-eth/unik3d — camera 예측·spherical metric pointmap→depth+normal). DAC(arXiv:2501.02464, CVPR 2025, yuliangguo/depth_any_camera — fisheye+ERP zero-shot metric depth, normal 없음, intrinsic 필요). 최신/검증필요: UniDAC(2603.27105), Fisheye3R(2603.28896), WideDepth(2605.24074), DepthFisheye(CVM 2025).
- Pages changed:
  - updated: `03_Research/Claude/Omnidirectional-Fisheye-SfM-Dense-GS.md` (§A.6 신설: 모델 비교표 + 통합 전략 3종 + uncertainty 함정; Sources 보강)
  - updated: `03_Research/Claude/Depth-Augmented-SfM.md` (scope 박스에 fisheye 확장 cross-link)
- Verification: WebFetch로 DAC/UniK3D/MP-SfM repo 직접 확인 (capability·camera model·normal 유무). 2026-03~05 최신 4편은 미확인 flagged.
- Notes: 핵심 통찰 = (1) MP-SfM 핀홀 전용이라 fisheye는 못 받음, (2) depth+normal 둘 다 필요한데 normal이 병목 — DAC는 normal 없음, DSINE 핀홀, UniK3D pointmap→normal이 깔끔, (3) 1순위 추천 = fisheye→perspective tile reproject 후 stock MP-SfM(코드 0). native 통합은 fisheye unprojection 코드 작업 필요.

## [2026-07-06] maintenance | 2DGS 오픈소스 구현 현황 (최신순) 추가

- Action: "오픈소스 2DGS 최신순 정렬" 질문 대응. WebSearch/WebFetch 과부하(529/429)로 `gh` API로 저장소 open-source 여부·생성/push 일자·라이선스 직접 검증 후 [[2D Gaussian Splatting]] 페이지에 표 추가.
- Sources (gh api 검증, 2026-07-06): hbb1/2d-gaussian-splatting(NOASSERTION=Inria 비상용, ★3222), nerfstudio-project/gsplat(Apache-2.0, ★5325), Anttwo/MILo(SIGGRAPH Asia 2025 TOG, ★478), Wuuu3511/Sparse2DGS(CVPR2025, 미표기, ★67), BaowenZ/RaDe-GS(★686), zju3dv/PGSR(★1056), autonomousvision/gaussian-opacity-fields(★1011), maturk/dn-splatter(Apache-2.0, ★820). 2D-SuGaR(arXiv:2605.00569) 공개 저장소 미확인.
- Pages changed: updated `02_Concepts/2D Gaussian Splatting.md` (Track 1 뒤 "Open-Source 구현 현황(최신순)" 섹션 신설 — 진짜 2DGS vs 인접 surface-GS 분리, 라이선스 경고).
- Verification: gh api 직접 조회로 자체 검증 (open-source/license/date는 authoritative). 웹 검색 불가로 arXiv 교차확인은 기존 vault 기록 재사용.
- Notes: NOASSERTION 대부분 = Inria GS 비상용 라이선스 → 상용은 gsplat/DN-Splatter(Apache-2.0)만 안전. 실무 1순위 = gsplat 2DGS 모드.

## [2026-07-10] concept | Visual Place Recognition (VPR) 개념 페이지 생성

- Action: MixVPR 계열 global-descriptor VPR SOTA 조사 요청(2024→2026, CVPR/IEEE 포함) → 신규 concept 페이지 작성. WebSearch + `gh` API로 저장소·venue 교차확인.
- Sources (검증): MixVPR(WACV'23, amaralibey/MixVPR ★325), BoQ(CVPR'24, amaralibey/Bag-of-Queries ★189 — MixVPR 저자 직계), SALAD(CVPR'24, serizba/salad ★360)+CliqueMining(serizba/cliquemining ★42), CricaVPR(CVPR'24), SuperVLAD(NeurIPS'24), EffoVPR(ICLR'25, 128D), SelaVPR++(IEEE TPAMI'25, DOI 10.1109/TPAMI.2025.3629287, Lu-Feng/SelaVPRplusplus ★31), TeTRA-VPR(IEEE'25, arXiv:2503.02511), EDTformer(arXiv:2412.00784), D²-VPR(AAAI'26, arXiv:2511.12528), AnyLoc(RA-L'23). 툴: gmberton/VPR-methods-evaluation, amaralibey/OpenVPRLab·gsv-cities.
- Pages changed: new `02_Concepts/Visual Place Recognition.md`; updated `INDEX.md` (Concepts).
- Verification: 저장소 존재·star·venue는 gh/web으로 직접 확인. CVPR 2026 메인 global-descriptor 대표작은 확인 범위 내 부재 — 2026 신작은 arXiv preprint/AAAI 2026 중심임을 페이지에 명시.
- Notes: 패러다임 = 2024 BoQ/SALAD가 DINOv2+학습 aggregation으로 정확도 천장, 2025~26은 효율화(binary/ternary·adapter·distillation)·멀티모달로 이동(벤치마크 포화). fisheye/360은 perspective tile reproject 후 사용 권장 — [[Omnidirectional-Fisheye-SfM-Dense-GS]] 및 [[Gaussian-Splatting-SLAM-Loop-Closure]]와 연결.

## [2026-07-10] concept | Image Retrieval 상위 개념 페이지 생성

- Action: "이미지 던져서 비슷한 이미지 받는 모델이 다 global descriptor+ANN 방식인가" + "최근접 검색은 어떻게" 질문 대응 → VPR의 상위 개념으로 Image Retrieval 페이지 신설.
- Pages changed: new `02_Concepts/Image Retrieval.md`; updated `INDEX.md` (Concepts, VPR 위에 배치).
- 내용: (1) 두 설계축 — bi-encoder vs cross-encoder, global vs local; (2) "similar"는 태스크가 정의(VPR/CLIP/DINOv2/ArcFace/copy-detection); (3) 최근접 검색 exact(brute-force) vs ANN 4계열(HNSW graph / PQ·IVF-PQ quantization / IVF / LSH binary-Hamming) + metric↔index + 튜닝 트레이드오프; (4) 파이프라인/라이브러리(FAISS·ScaNN·HNSW·DiskANN, 벡터 DB); (5) 상황별 선택 + COLMAP vocab-tree(BoW) 연결.
- Verification: 개념·라이브러리·논문 서지는 Claude 지식 기반 자체 검증(웹 재확인 없이). HNSW(TPAMI'20)/PQ(TPAMI'11)/FAISS/ScaNN/CLIP/DINOv2/AnyLoc/ArcFace 등 표준 참고문헌 표기.
- Notes: [[Visual Place Recognition]]을 이 페이지의 특수 사례로 링크. TeTRA binary embedding→Hamming 검색 연결로 앞선 설명과 일관성 유지. [[NetVLAD]] stub 여전히 미생성.

## [2026-07-14] ingest+note | TeTRA-VPR 논문 심층 분석 → paper note 저장

- Action: TeTRA-VPR(arXiv:2503.02511) 원문 2회 정독(방법·ablation·효율측정·한계) → PDF 아카이브 + paper note 작성 + INDEX/manifest 갱신 + VPR 페이지 상호링크.
- Sources: arXiv:2503.02511 (v1, 2025-03-04, CC BY 4.0). IEEE Xplore doc 11067943 존재하나 정확한 저널명/권호 미확정(노트에 flag). PDF → 01_Sources/PDFs/2025_TeTRA-VPR_...pdf (1.9MB, 검증).
- Pages changed:
  - new: 01_Sources/Notes/2025_TeTRA-VPR_A_Ternary_Transformer_Approach_for_Compact_Visual_Place_Recognition.md (한 줄 요약/원리/결과/비판적 평가/한계)
  - updated: 01_Sources/Notes/INDEX.md (63→64), 01_Sources/PDFs/.arxiv-manifest.json (+2503.02511), 02_Concepts/Visual Place Recognition.md (TeTRA 행에 심층분석 링크)
- Verification: 원문 정독 기반 Claude 자체 검증. ablation 부실·효율지표(%/MB, latency 구간) 모호·single-stage·venue/코드 미확정은 secondary read라 노트에 "재확인 권장" 명시. 수치(FloppyNet 22.2, INT8 62.6, SVOX-Night 64.9 vs full ~97–98.7, −69%/−35%)는 arXiv HTML에서 추출.
- Notes: 핵심 통찰 = ternary가 binary(붕괴)와 full-precision(과대) 사이 스윗스팟. progressive schedule + BoQ teacher distillation이 수렴 관건. 정확도 천장은 여전히 full BoQ/SALAD; TeTRA는 엣지 예산 내 최선. 야간 급락이 주요 한계. [[Visual Place Recognition]]/[[Image Retrieval]]와 연결.

## [2026-07-14] research+correction | VPR 서버용 재선정(MegaLoc) + TeTRA 코드 검증 반영

- Action: 사용자가 TeTRA 공식 레포 코드 분석으로 "ternary가 GPU 추출 가속 없음(int8→.float() dense matmul), 저장+Hamming매칭만 이득"을 발견. 타깃이 GPU 서버로 확정됨에 따라 정확도 우선 재조사 + vault 정정.
- Sources (검증): MegaLoc(CVPR'25 WS, arXiv:2502.17237, gmberton/MegaLoc ★259, HF 공개 — VPR+Landmark+Localization 범용, LaMAR 신SOTA, SfM 페어링 정조준), Pair-VPR(IEEE RA-L'25, csiro-robotics/Pair-VPR ★63), SAGE(ICLR'26, arXiv:2509.25723, 8벤치 SOTA), SciceVPR(Tokyo/AmsterTime SOTA), EffoVPR(ICLR'25, Pitts30k R@1 93.9, 128D). TeTRA 코드: models/backbones/ternary_linear.py eval_forward/deploy_forward_real = float matmul.
- Pages changed:
  - updated: 01_Sources/Notes/2025_TeTRA-VPR_...md (§코드 검증 추가 — GPU 추출 가속 없음, 실이득=저장+매칭, BitNet 커널 미구현)
  - updated: 02_Concepts/Visual Place Recognition.md (SOTA표에 MegaLoc/Pair-VPR/SAGE 추가; "⚠️ 양자화는 GPU서버 이득 없음" 박스 + 배포 타깃별 선택; 실무 가이드/Sources 갱신)
- Verification: TeTRA 코드 검증은 사용자 레포 분석 기반(1차). MegaLoc/Pair-VPR/SAGE는 web+gh로 venue·repo 교차확인.
- Notes: 핵심 = "GPU 서버 = 정확도 우선, 양자화 무의미". SfM 페어링/loop closure 실무 default = MegaLoc, 최대 정밀도는 global→LightGlue 기하검증 2-stage. knowledge-evolution: TeTRA 노트에 논문 주장 vs 레포 실측 구분해 명시(source fidelity).

## [2026-07-20] ingest+note | Usenko 2019 "VI Mapping with Non-Linear Factor Recovery" 심층 분석 (SLAM)

- Action: 사용자 요청(요약 아닌 수식 유도 중심 상세 분석). PDF(TUM) 전문 8쪽 정독 → paper note 작성, [[SLAM]] 아래 배치. GS/SfM과는 연결하지 않음(사용자 명시).
- Sources: Usenko, Demmel, Schubert, Stückler, Cremers. Visual-Inertial Mapping with Non-Linear Factor Recovery. IEEE RA-L 2019 (DOI 10.1109/LRA.2019.2961227). Basalt 근간. PDF → 01_Sources/PDFs/2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.pdf (2.0MB).
- Pages changed:
  - new: 01_Sources/Notes/2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.md (수식 유도: GN Eq2-4, stereographic bearing Eq7, 역거리 재투영 Eq8-9, IMU preint Eq10-12, Schur 보수 Eq14-16+FEJ, 가우시안 KLD Eq18, 정보행렬 폐형해 Eq21, 복원 factor Eq22-25, roll-pitch yaw-불변성, Eq26)
  - updated: 02_Concepts/SLAM.md (Backend에 marginalization+FEJ+NFR 항목 및 Sources에 paper note 링크)
  - updated: 01_Sources/Notes/INDEX.md (64→65, 2019 섹션 신설)
- Verification: 원문 정독 기반 Claude 자체 검증. 주요 유도(stereographic 단위벡터 확인, Schur 보수, 두 가우시안 KLD, Eq21 블록대각 stationarity, roll-pitch yaw-불변성)는 직접 재유도해 확인. 인쇄본 Eq12 v_iΔt 누락·Eq10 전치 관례는 노트에 flag(표준 preintegration으로 보정 기재).
- Notes: manifest는 arXiv ID 없어 미등록(RA-L/DOI only). GS/SfM 링크 배제, SLAM만 연결.

## [2026-07-20] concept | Kullback-Leibler Divergence 개념 페이지 생성

- Action: 사용자가 KLD 개념 질문 → 재사용 가능한 concept 페이지 신설.
- Pages changed: new `02_Concepts/Kullback-Leibler Divergence.md`; updated `INDEX.md`(Concepts); Basalt 노트 Eq18 라인에 [[Kullback-Leibler Divergence]] 링크.
- 내용: 정의(기댓값/적분), 정보이론 해석(cross-entropy−entropy), 성질(≥0·비대칭·support), forward(mass-covering) vs reverse(mode-seeking), 가우시안 폐형(평균/공분산/logdet 분해 → NFR Eq18 연결), 용도(분포근사/MLE/변분추론 ELBO/cross-entropy·distillation).
- Verification: 표준 정보이론 지식 기반 자체 검증(Cover&Thomas, Bishop PRML). 가우시안 KLD 공식·ELBO 관계 확인.
- Notes: [[SLAM]]·[[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery]]와 상호링크. GS/SfM과 무관한 일반 수학 개념.

## [2026-07-20] deepen | Basalt NFR 코드 구현 분석 → 노트에 §구현 추가

- Action: "KL을 Basalt 코드에서 어떻게 구현했나" 질문 → 레포 clone 후 실제 코드 정독, 수식↔코드 매핑을 paper note에 §구현(Basalt code) 섹션으로 추가.
- Sources: gitlab.com/VladyslavUsenko/basalt (shallow clone). src/vi_estimator/nfr_mapper.cpp (processMargData, extractNonlinearFactors, optimize/computeRelPose/computeRollPitch), include/basalt/utils/nfr.h (relPoseError/rollPitchError/absPositionError/yawError).
- Pages changed: updated 01_Sources/Notes/2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.md (§구현 신설 — 코드↔수식 대응표, 3단계 파이프라인, 두 구현 디테일).
- 핵심 확인: (1) KLD 반복 루프 없음 — 가우시안 폐형(Eq21)만 코드로: cov_old=abs_H⁻¹=Σ_o, cov_new=J·cov_old·Jᵀ=J_rΣ_oJ_rᵀ, .block(4,4).inverse()/cov_new.inverse()=H_i. (2) qr.rank 체크 = full-rank invertible 조건. (3) measurement=현재추정 → KLD 평균항 소멸. (4) mapper_no_factor_weights=Table I ablation(b). (5) full-projection→block→invert (부분Jacobian 사영 아님). (6) pos/yaw factor는 J full-rank용일 뿐 저장 안 됨 → Eq26 drop 실현.
- Verification: 실제 소스 정독 기반(1차). Eq21↔`J*cov_old*Jᵀ` + block inverse 대응 직접 확인.
- Notes: [[Kullback-Leibler Divergence]] 평균항 소멸 링크 연결.

## [2026-07-20] deepen | Basalt FEJ 구현 분석 → 노트에 §FEJ 구현 추가

- Action: "Basalt에서 FEJ를 어떻게 쓰고 구현했나" 질문 → 레포 코드 정독, paper note에 §FEJ 구현(Basalt) 추가.
- Sources: include/basalt/utils/imu_types.h (PoseStateWithLin/PoseVelBiasStateWithLin: state_linearized/state_current/delta/linearized, applyInc/setLinTrue/getState/getStateLin/getDelta), src/vi_estimator/ba_base.cpp (linearizeMargPrior, computeDelta), src/vi_estimator/sqrt_keypoint_vio.cpp:907 (setLinTrue in marginalize), :541 (checkNullspace).
- 핵심 확인: FEJ = dual-state. (1) 선형화점 state_linearized 고정 + delta 누적, applyInc가 linearized 여부로 분기. (2) marginalize() 직후 setLinTrue()로 선형화점 동결. (3) linearizeMargPrior: prior Jacobian=mld.H 고정, b=H_marg·delta+b_marg (재계산 없음). (4) prior는 getStateLin(고정), 새 factor는 getState(현재) → nullspace(전역 yaw+위치 4-DoF) 보존, checkNullspace로 검증. (5) NFR의 abs_H가 FEJ-linearized prior.
- Pages changed: updated 01_Sources/Notes/2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.md (§FEJ 구현 신설, 코드 스니펫+file:line).
- Verification: 실제 소스 정독 기반(1차). applyInc 분기·linearizeMargPrior 주석 유도 직접 확인.

## [2026-07-24] organize | Basalt SLAM/VIO 신규 3개 파일 분류·정리

- Action: 루트에 방치된 미분류 노트 3개를 vault 구조에 맞게 분류. frontmatter 추가, Title Case 리네임, Related Pages 상호링크, 기존 페이지 백링크 연결.
- Sources: 기존 내용 유지(basalt 공개 라이브러리 코드 분석). 신규 소스 없음.
- Pages changed:
  - `imu_preintegration_in_ba.md` → `02_Concepts/IMU Preintegration.md` (concept)
  - `nfr_mapper.md` → `02_Concepts/NFR Mapper.md` (concept, 원논문 노트 링크)
  - `hashbow_vs_dbow2.md` → `03_Research/Claude/HashBow-vs-DBoW2.md` (comparison)
  - 백링크: `02_Concepts/SLAM.md`, `02_Concepts/Visual Place Recognition.md` Related Pages에 신규 3페이지 연결.
- Verification: 미수행 (재구성/링크 작업, 신규 사실 주장 없음). status=draft 유지.
- Notes: 3개 모두 basalt 기반 general SLAM 지식 → wiki 범위 부합. IMU Preintegration ↔ NFR Mapper ↔ HashBow 상호 연결로 SLAM 서브그래프 강화.
