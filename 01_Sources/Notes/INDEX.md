# Paper Notes Index

Per-paper 원리 + 결과 notes.
Total: 65 notes

## 2026

- [2D-SuGaR: Surface-Aware Gaussian Splatting for Geometrically Accurate Mesh Reconstruction](2026_2D-SuGaR_Surface-Aware_Gaussian_Splatting_for_Geometrically_Accurate_Mesh_Reconstruction.md)
  - 2DGS + Metric3Dv2 depth/normal prior + DBSCAN cluster pruning + SuGaR식 "Relaxed 3D" surfel (s_z=10⁻³) joint refinement. DTU Chamfer 0.67 SOTA. Eurographics 2026 Short Paper. 본 노트에 심층 분석 (4 컴포넌트 ablation 기여 분해, "Relaxed 3D" insight 일반성, DBSCAN 가정 한계, MILo/RaDe-GS 비교, 실용 도입 가이드) 포함.
- [The Role and Relationship of Initialization and Densification in 3D Gaussian Splatting](2026_The_Role_and_Relationship_of_Initialization_and_Densification_in_3D_Gaussian_Splatting.md)
  - 3DGS의 initialization (SfM/laser/stereo matching EDGS/monocular depth)과 densification (ADC/AbsGS/MCMC/IDHFR)의 상호작용을 동일 모델 크기 budget G_max 아래서 system적으로 벤치마크한 분석 페이퍼.

## 2025

- [A Survey on Collaborative SLAM with 3D Gaussian Splatting](2025_A_Survey_on_Collaborative_SLAM_with_3D_Gaussian_Splatting.md)
  - 3DGS 를 explicit map representation 으로 사용하는 multi-robot CoSLAM (CoGS-SLAM) 의 architecture, multi-agent consistency, communication, fusion, optimization 을 체계적으로 분류한 첫 survey.
- [An Evaluation of DUSt3R/MASt3R/VGGT 3D Reconstruction on Photogrammetric Aerial Blocks](2025_An_Evaluation_of_DUSt3RMASt3RVGGT_3D_Reconstruction_on_Photogrammetric_Aerial_Blocks.md)
  - UseGeo aerial dataset에서 DUSt3R/MASt3R/VGGT vs COLMAP을 image 개수·overlap 별로 비교 — 학습기반은 sparse/low-overlap에서만 우위, 표준 photogrammetry에서는 COLMAP이 여전히 우월.
- [BARD-GS: Blur-Aware Reconstruction of Dynamic Scenes via Gaussian Splatting](2025_BARD_GS_Blur_Aware_Reconstruction_of_Dynamic_Scenes_via_Gaussian_Splatting.md)
  - Dynamic scene의 motion blur를 **camera-induced + object-induced** 두 종류로 명시적으로 분리해 순차적으로 처리하는 2-stage 3DGS 프레임워크.
- [BSGS: Bi-stage 3D Gaussian Splatting for Camera Motion Deblurring](2025_BSGS_Bi-stage_3D_Gaussian_Splatting_for_Camera_Motion_Deblurring.md)
  - Camera pose refinement과 **Global Rigid Transformation** (Gaussian 점 자체의 SE(3) 변환)을 두 단계로 분리해, BAD-GS류의 pose-only 최적화의 sensitivity를 완화한 motion-blur deblur 프레임워크.
- [DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing](2025_DN_Splatter_Depth_and_Normal_Priors_for_Gaussian_Splatting_and_Meshing.md)
  - Sensor/monocular depth + monocular normal prior를 3DGS optimization에 정규화로 통합해 실내 texture-less 영역의 NVS와 Poisson mesh 추출 품질을 동시에 개선.
- [DOF-GS: Adjustable Depth-of-Field 3D Gaussian Splatting (CVPR 2025)](2025_DOF_GS_Adjustable_Depth_of_Field_3D_Gaussian_Splatting_for_Post_Capture_Refocusing_Defocus.md)
  - [2024_DOF-GS preprint](2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.md)의 CVPR 2025 게재 버전 — finite-aperture thin-lens 카메라 모델과 CoC-guided detail enhancement로 post-capture refocusing/aperture 제어 + AiF rendering 지원.
- [DiET-GS: Diffusion Prior and Event Stream-Assisted Motion Deblurring 3D Gaussian Splatting](2025_DiET-GS_Diffusion_Prior_and_Event_Stream-Assisted_Motion_Deblurring_3D_Gaussian_Splatting.md)
  - Event stream (EDI) + pretrained diffusion prior를 모두 활용하는 2-stage motion-deblur 3DGS — 정확한 색과 fine-grained edge detail을 동시에 회복.
- [DoF-Gaussian: Controllable Depth-of-Field for 3D Gaussian Splatting](2025_DoF-Gaussian_Controllable_Depth-of-Field_for_3D_Gaussian_Splatting.md)
  - Shallow DoF (bokeh) 입력에서 sharp 3DGS를 복원하면서 aperture/focus/CoC shape까지 post-capture 제어 가능한 lens-based 3DGS 프레임워크.
- [EAP-GS: Efficient Augmentation of Pointcloud for 3D Gaussian Splatting in Few-shot Scene Reconstruction](2025_EAP_GS_Efficient_Augmentation_of_Pointcloud_for_3D_Gaussian_Splatting_in.md)
  - SfM 단계에서 **2-view track**까지 허용하는 Attentional Pointcloud Augmentation (APA)로 sparse SfM의 약점 영역(저질감/주변부)을 보강해 3DGS few-shot 품질을 개선.
- [GRAND-SLAM: Local Optimization for Globally Consistent Large-Scale Multi-Agent Gaussian SLAM](2025_GRAND-SLAM_Local_Optimization_for_Globally_Consistent_Large-Scale_Multi-Agent_Gaussian_SLA.md)
  - Submap-local 좌표계 + ICP 기반 inter/intra-agent loop closure로 대규모 outdoor까지 확장한 multi-agent 3DGS SLAM.
- [Gaussian Splatting is an Effective Data Generator for 3D Object Detection](2025_Gaussian_Splatting_is_an_Effective_Data_Generator_for_3D_Object_Detection.md)
  - OmniRe 기반 instance-aware 3DGS로 driving scene을 재구성하고, 3D asset library의 객체를 explicit geometric transform으로 삽입해 nuScenes의 카메라 3D detector(FCOS3D, SparseBEV) 학습 데이터를 증강.
- [GeMS: Efficient Gaussian Splatting for Extreme Motion Blur](2025_GeMS_Efficient_Gaussian_Splatting_for_Extreme_Motion_Blur.md)
  - COLMAP/sharp-image 의존성을 제거하고 **VGGSfM** (deep SfM) + **3DGS-MCMC** + **joint Bézier trajectory–geometry 최적화**를 결합해 극심한 motion blur에서 직접 sharp 3DGS를 복원; event 보조 변형 **GeMS-E** 포함.
- [Initialize to Generalize: A Stronger Initialization Pipeline for Sparse-View 3DGS](2025_Initialize_to_Generalize_A_Stronger_Initialization_Pipeline_for_Sparse-View_3DGS.md)
  - "Initialization이 성능 상한을 결정, regularization은 그 안에서만 개선"이라는 통제 실험 → low-frequency-aware SfM + 3DGS Self-Initialization + Point-Cloud Regularization 3단 init 파이프라인을 제안.
- [LL-Gaussian: Low-Light Scene Reconstruction and Enhancement via Gaussian Splatting for Novel View Synthesis](2025_LL-Gaussian_Low-Light_Scene_Reconstruction_and_Enhancement.md)
  - 저조도 sRGB 입력에 대해 DUSt3R 기반 dense init + dual-branch (Intrinsic/Transient) Gaussian 분리 + diffusion prior 의 unsupervised 최적화로 normal-light NVS 를 달성.
- [MP-SfM: Monocular Surface Priors for Robust Structure-from-Motion](2025_MP-SfM_Monocular_Surface_Priors_for_Robust_Structure-from-Motion.md)
  - COLMAP incremental SfM에 monocular depth/normal prior를 tight하게 통합해 low-overlap·low-parallax·high-symmetry 시나리오에서도 robust한 reconstruction을 수행.
- [MS-GS: Multi-Appearance Sparse-View 3D Gaussian Splatting in the Wild](2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.md)
  - Semantic mask로 anchor된 mono-depth alignment로 dense init point cloud를 만들고, 3D-warping 기반 multi-view pixel/feature loss로 sparse + multi-appearance in-the-wild 3DGS를 정규화.
- [OracleGS: Grounding Generative Priors for Sparse-View Gaussian Splatting](2025_OracleGS_Grounding_Generative_Priors_for_Sparse-View_Gaussian_Splatting.md)
  - "Propose-and-validate" — 3D-aware diffusion(SEVA)이 합성 novel view를 propose하고, MVS 모델(VGGT)의 global-attention map을 3D-aware uncertainty oracle로 사용해 uncertainty-weighted loss로 3DGS를 최적화.
- [Pow3R: Empowering Unconstrained 3D Reconstruction with Camera and Scene Priors](2025_Pow3R_Empowering_Unconstrained_3D_Reconstruction_with_Camera_and_Scene_Priors.md)
  - DUSt3R가 못 쓰던 test-time prior(intrinsic/pose/sparse·dense depth)를 임의 부분집합으로 주입하는 conditioning. 단일 모델이 모든 prior 조합에서 작동(prior 없으면 ≈DUSt3R). X^{2,2} head로 single-forward relative pose(~10× 빠름), native/고해상도 sliding-window, sparse→dense depth completion. 틀린 prior는 맹신하지 않음(controllability). CVPR 2025, UCL+Naver Labs. [[DUSt3R-MASt3R-Pow3R-Comparison]] 참고.
- [SPC-GS: Gaussian Splatting with Semantic-Prompt Consistency for Indoor Open-World Free-view Synthesis from Sparse Inputs](2025_SPC-GS_Gaussian_Splatting_with_Semantic-Prompt_Consistency_for_Indoor_Open-World_Free-view.md)
  - Video generation (MotionCtrl) 기반 dense init + SAM2 region mask semantic-prompt consistency로 indoor sparse-view에서 RGB + open-vocabulary semantic segmentation을 동시에 제공.
- [SRSplat: Feed-Forward Super-Resolution Gaussian Splatting from Sparse Multi-View Images](2025_SRSplat_Feed-Forward_Super-Resolution_Gaussian_Splatting_from_Sparse_Multi-View_Images.md)
  - Sparse · LR 이미지만으로 단일 forward pass 에 HR 3DGS 를 만드는 feed-forward 프레임워크. MLLM+diffusion 으로 만든 HR reference twin 과 texture-aware density control 로 부족한 high-frequency 정보를 보완.
- [Self-Calibrating Gaussian Splatting for Large Field-of-View Reconstruction](2025_Self-Calibrating_Gaussian_Splatting_for_Large_Field_of_View_Reconstruction.md)
  - Invertible ResNet + sparse grid 의 hybrid distortion field 와 cubemap resampling 으로 fisheye/광각 카메라까지 self-calibration 하며 3DGS 를 학습.
- [Sparse2DGS: Geometry-Prioritized Gaussian Splatting for Surface Reconstruction from Sparse Views](2025_Sparse2DGS_Geometry-Prioritized_Gaussian_Splatting_for_Surface_Reconstruction_from_Sparse_Views_Wu.md)
  - Sparse-view 환경에서 MVS(CLMVSNet) point cloud로 2DGS를 초기화하고, color/feature를 고정한 geometry-prioritized 학습과 reparameterization-based disk regularization, selective Gaussian update를 결합해 3-view DTU mesh reconstruction의 SOTA를 달성.
- [SplatSuRe: Selective Super-Resolution for Multi-view Consistent 3D Gaussian Splatting](2025_SplatSuRe_Selective_Super-Resolution_for_Multi-view_Consistent_3D_Gaussian_Splatting.md)
  - LR view 중 close-up view 가 이미 갖고 있는 high-frequency 단서를 활용해, undersampled 영역에만 SR pseudo-label 을 선택적으로 주입함으로써 multi-view 일관성을 보존.
- [Splat-SLAM: Globally Optimized RGB-only SLAM with 3D Gaussians (CVPRW)](2025_Splat_SLAM_Globally_Optimized_RGB_only_SLAM_with_3D_Gaussians_CVPRW.md)
  - arXiv v1과 동일한 RGB-only deformable 3DGS SLAM의 CVPRW 정식 버전 — DSPO + proxy depth + online Gaussian deformation 조합.
- [TeTRA-VPR: A Ternary Transformer Approach for Compact Visual Place Recognition](2025_TeTRA-VPR_A_Ternary_Transformer_Approach_for_Compact_Visual_Place_Recognition.md)
  - VPR용 DINOv2 ViT를 ternary(2-bit) weight + binary(±1) embedding으로 압축해 엣지 배포. progressive quantization 스케줄 + full-precision BoQ teacher distillation이 핵심. 모델 −69%·지연 −35%, but 야간(SVOX-Night 64.9 vs full ~97) 급락. 본 노트에 방법 상세 + 비판적 평가(ablation 부실·효율지표 모호·single-stage·venue/코드 미확정) 포함. [[Visual Place Recognition]]/[[Image Retrieval]] 연결.
- [TrackGS: Optimizing COLMAP-Free 3D Gaussian Splatting with Global Track Constraints](2025_TrackGS_Optimizing_COLMAP-Free_3D_Gaussian_Splatting_with_Global_Track_Constraints.md)
  - Feature track 으로 만든 global 3D anchor (track Gaussian) 와 2D/3D track loss 로 카메라 intrinsics/extrinsics 와 3DGS 를 단일 end-to-end 로 jointly 최적화하는 COLMAP-free 파이프라인.
- [VGGT: Visual Geometry Grounded Transformer](2025_VGGT_Visual_Geometry_Grounded_Transformer.md)
  - 1~수백 장 입력을 한 번의 feed-forward로 처리해 camera, depth, point map, point track을 동시에 출력하는 large transformer — DUSt3R/MASt3R/VGGSfM의 iterative optimization을 대체.

## 2024

- [DUSt3R: Geometric 3D Vision Made Easy](2024_DUSt3R_Geometric_3D_Vision_Made_Easy.md)
  - calibration·pose 없이 이미지 쌍에서 pointmap(per-pixel 3D, 둘 다 첫 이미지 좌표계)을 직접 회귀하는 transformer. pointmap 하나로 depth/intrinsic/matching/pose/dense reconstruction 파생 → 고전 SfM/MVS 사슬을 feed-forward로 대체. CroCo 기반. CVPR 2024, Naver Labs+Aalto. 모든 MASt3R/Pow3R/VGGT 계보의 출발점. [[DUSt3R-MASt3R-Pow3R-Comparison]] 참고.
- [Grounding Image Matching in 3D with MASt3R](2024_MASt3R_Grounding_Image_Matching_in_3D.md)
  - DUSt3R + dense local feature head(d=24, InfoNCE) + metric scale로 "매칭을 3D 문제로". fast reciprocal matching(O(kWH), ~64×) + coarse-to-fine. Map-free localization VCRE AUC 2등 대비 +30%p, median trans err 36cm. DTU overall Chamfer 0.374 (DUSt3R 1.741의 ~1/4.7). ECCV 2024. [[DUSt3R-MASt3R-Pow3R-Comparison]] 참고.
- [3D Gaussian Splatting as Markov Chain Monte Carlo](2024_3D_Gaussian_Splatting_as_Markov_Chain_Monte_Carlo.md)
  - 3DGS optimization을 SGLD = MCMC sampling으로 재정식화. split/clone/prune을 probability-preserving relocation으로 대체하고 opacity + covariance eigenvalue L1 regularizer로 가우시안 수 자동 절감. Init에 둔감 (Random ≈ SfM init, 1× camera extent에서도 -0.08 PSNR), floater 자연 도태, [[3DGUT]] mode와 유일 호환 densifier. NeurIPS 2024.
- [MASt3R-SfM: a Fully-Integrated Solution for Unconstrained Structure-from-Motion](2024_MASt3R-SfM_a_Fully-Integrated_Solution_for_Unconstrained_Structure-from-Motion.md)
  - MASt3R foundation model을 retrieval + pairwise reconstruction + sparse global alignment + BA refinement 4단계로 묶어 O(N²) → O(N) 복잡도. Anchor 기반 pseudo-track으로 메모리 절감. T&T Full ATE 0.0106 Reg 100%, CO3Dv2 10-view RRA@15 88.0%. Pure rotation/symmetry 약점. Naver Labs, CC BY-NC-SA 4.0 (non-commercial). 본 노트에 핵심 기술 + Python API 사용법 + scene_graph 옵션 표 + MP-SfM 비교 포함.
- [3D Gaussian Splatting in Robotics: A Survey](2024_3D_Gaussian_Splatting_in_Robotics_A_Survey.md)
  - 로보틱스에서의 3DGS 연구를 "Application of 3DGS"와 "Advance of 3DGS" 두 축으로 체계화한 서베이. 응용(scene understanding/interaction)과 표현 개선(adaptability/efficiency)을 분류 + 데이터셋·메트릭 정리.
- [BAD-Gaussians: Bundle Adjusted Deblur Gaussian Splatting](2024_BAD-Gaussians_Bundle_Adjusted_Deblur_Gaussian_Splatting.md)
  - Motion-blurred 이미지의 물리적 형성 과정을 3D-GS 학습에 통합하여, exposure 시간 내 카메라 trajectory와 Gaussian 파라미터를 jointly bundle-adjust 하는 최초의 3D-GS 기반 deblur 프레임워크.
- [DOF-GS: Adjustable Depth-of-Field 3D Gaussian Splatting](2024_DOF-GSAdjustable_Depth-of-Field_3D_Gaussian_Splatting_for_Post-Capture_Refocusing_Defocus.md)
  - 3DGS의 pinhole 카메라 가정을 finite-aperture **thin-lens** 모델로 확장하여 post-capture refocusing, aperture/focal-distance 조절, all-in-focus 렌더링을 모두 지원.
- [Deblur4DGS: 4D Gaussian Splatting from Blurry Monocular Videos](2024_Deblur4DGS_4D_Gaussian_Splatting_from_Blurry_Monocular_Video.md)
  - Blurry monocular video에서 카메라 + object motion 양쪽 블러를 처리하는 4D-GS — 연속 dynamic representation 추정을 "exposure time parameter 추정" 문제로 재정의.
- [DeblurGS: Gaussian Splatting for Camera Motion Blur](2024_DeblurGS_Gaussian_Splatting_for_Camera_Motion_Blur.md)
  - COLMAP의 부정확한 pose 초기화 상황에서도 동작하는 최초 3D-GS deblur 프레임워크 — 6-DoF camera motion을 Bézier curve로 추정하고 **Gaussian Densification Annealing**으로 안정 학습.
- [Deblurring 3D Gaussian Splatting](2024_Deblurring_3D_Gaussian_Splatting.md)
  - 3D-GS에 작은 MLP를 붙여 각 Gaussian의 covariance/position을 변형해 blur를 시뮬레이션 — 학습 시에만 MLP 사용, 추론 시 원본 3D-GS와 동일하여 **>800 FPS** real-time deblur rendering.
- [Dense Point Clouds Matter: Dust-GS for Scene Reconstruction from Sparse Viewpoints](2024_Dense_Point_Clouds_Matter_Dust-GS_for_Scene_Reconstruction_from_Sparse_Viewpoints.md)
  - DUSt3R 기반 dense pointmap 초기화 + dynamic depth mask + Gradient Profile Prior로 sparse-view 3DGS의 초기화 의존성을 해결.
- [GLC-SLAM: Gaussian Splatting SLAM with Efficient Loop Closure](2024_GLC-SLAM_Gaussian_Splatting_SLAM_with_Efficient_Loop_Closure.md)
  - 3DGS submap에 hierarchical(global+local) loop closure와 uncertainty-minimized keyframe selection을 결합한 RGB-D SLAM.
- [HDRSplat: Gaussian Splatting for High Dynamic Range 3D Scene Reconstruction from Raw Images](2024_HDRSplat_Gaussian_Splatting_for_High_Dynamic_Range_3D_Scene_Reconstruction_from_Raw_Images.md)
  - 14-bit linear RAW 도메인에서 직접 3DGS 를 학습해 RawNeRF 대비 ~30x 빠르고 ≥120 FPS 로 HDR 장면을 복원.
- [InstantSplat: Sparse-view SfM-free Gaussian Splatting in Seconds](2024_InstantSplat_Sparse-view_Gaussian_Splatting_in_Seconds.md)
  - COLMAP/SfM과 ADC 제거 — MASt3R 기반 dense stereo prior + Gaussian Bundle Adjustment로 pose-free sparse-view 3DGS를 수 초 내 학습.
- [LEGS: Language-Embedded Gaussian Splats — Incrementally Building Room-Scale Representations with a Mobile Robot](2024_LEGS_Language-Embedded_Gaussian_Splats.md)
  - 이동 로봇이 large-scale indoor 환경을 traverse 하면서 multi-camera RGB-D stream으로 3DGS 기하·외관 + CLIP 언어 feature field를 online incremental하게 학습해 open-vocabulary object query를 지원하는 mapping system.
- [LM-Gaussian: Boost Sparse-view 3D Gaussian Splatting with Large Model Priors](2024_LM-Gaussian_Boost_Sparse-view_3D_Gaussian_Splatting_with_Large_Model_Priors.md)
  - DUSt3R(stereo prior) + Marigold(depth) + ControlNet(diffusion repair) + video diffusion을 통합해 360도 sparse-view 3DGS를 실패 초기화·overfit·detail loss 세 문제에 대해 동시에 보강.
- [LE3D: Lighting Every Darkness with 3DGS — Fast Training and Real-Time Rendering for HDR View Synthesis](2024_Lighting_Every_Darkness_with_3DGS_Fast_Training_and_Real-Time_Rendering_for_HDR_View_Synth.md)
  - 야간 RAW 이미지 기반 HDR view synthesis 를 3DGS 로 가능케 하기 위해 Cone Scatter Init, Color MLP, depth-distortion / near-far regularization 을 도입.
- [LoopSplat: Loop Closure by Registering 3D Gaussian Splats](2024_LoopSplat_Loop_Closure_by_Registering_3D_Gaussian_Splats.md)
  - 3DGS submap을 직접 정합(register)하여 loop edge constraint를 만드는 coupled RGB-D SLAM 시스템.
- [MAC-Ego3D: Multi-Agent Gaussian Consensus for Real-Time Collaborative Ego-Motion and Photorealistic 3D Reconstruction](2024_MAC-Ego3D_Multi-Agent_Gaussian_Consensus_for_Real-Time_Collaborative_Ego-Motion_and_Photor.md)
  - Intra/Inter-Agent Gaussian Consensus라는 통일된 4단계(Selection→Association→Alignment→Optimization) 프레임으로 다중 RGB-D 에이전트가 3DGS map을 비동기 정렬하는 SLAM.
- [MAGiC-SLAM: Multi-Agent Gaussian Globally Consistent SLAM](2024_MAGiC-SLAM_Multi-Agent_Gaussian_Globally_Consistent_SLAM.md)
  - 임의 다중 에이전트를 지원하는 중앙 서버형 multi-agent 3DGS SLAM — DinoV2 기반 loop detection + FPFH/RANSAC/ICP loop registration + coarse-to-fine submap merging.
- [MGSO: Monocular Real-time Photometric SLAM with Efficient 3D Gaussian Splatting](2024_MGSO_Monocular_Real-time_Photometric_SLAM_with_Efficient_3D_Gaussian_Splatting.md)
  - DSO photometric SLAM의 dense pixel point cloud로 3DGS map을 초기화하여 RGB-only로 실시간·메모리 효율 dense 매핑을 수행하는 decoupled SLAM.
- [PF3plat: Pose-Free Feed-Forward 3D Gaussian Splatting for Novel View Synthesis](2024_PF3plat_Pose-Free_Feed-Forward_3D_Gaussian_Splatting.md)
  - Unposed sparse 이미지에서 monocular depth + visual correspondence로 coarse alignment 후 lightweight refinement로 pixel-aligned 3DGS를 한 번의 feed-forward로 생성.
- [RP-SLAM: Real-time Photorealistic SLAM with Efficient 3D Gaussian Splatting](2024_RP-SLAM_Real-time_Photorealistic_SLAM_with_Efficient_3D_Gaussian_Splatting.md)
  - Quadtree 적응 sampling + KNN Gaussian filtering + dynamic keyframe window + monocular keyframe initialization을 결합한 decoupled 3DGS SLAM.
- [RT-GuIDE: Real-Time Gaussian Splatting for Information-Driven Exploration](2024_RT-GuIDE_Real-Time_Gaussian_Splatting_for_Information-Driven_Exploration.md)
  - SplaTAM 기반 3DGS map의 Gaussian uncertainty로 information gain을 정의하고, GPU 가속 motion primitive tree 탐색으로 실시간 active mapping/exploration을 수행.
- [Robust Gaussian Splatting](2024_Robust_Gaussian_Splatting.md)
  - Hand-held phone capture의 실패 원인 3가지(motion blur, defocus blur, color inconsistency)를 3DGS 확률적 표현 내에서 closed-form covariance/opacity 보정 + RGB decoder로 통합 처리.
- [Robust Gaussian Splatting SLAM by Leveraging Loop Closure](2024_Robust_Gaussian_Splatting_SLAM_by_Leveraging_Loop_Closure.md)
  - 회전하는 다중 RGB-D 카메라(상/중/하) 환경에서 timestamp 기반 history/novel Gaussian 분류로 loop closure를 수행하는 GS-SLAM.
- [SRGS: Super-Resolution 3D Gaussian Splatting](2024_SRGS_Super-Resolution_3D_Gaussian_Splatting.md)
  - 2D SR prior injection 과 geometry-induced cross-view consistency regularization 으로 LR 멀티뷰만으로 HR 3DGS 를 학습하는 unified framework.
- [Splat-Nav: Safe Real-Time Robot Navigation in Gaussian Splatting Maps](2024_Splat-Nav_Safe_Real-Time_Robot_Navigation_in_Gaussian_Splatting_Maps.md)
  - 3DGS의 ellipsoid 표현을 그대로 사용해 ellipsoid-ellipsoid collision test 기반 polytope safe corridor + Bézier spline planning(Splat-Plan)과 PnP 기반 monocular localization(Splat-Loc)을 결합한 안전 navigation pipeline.
- [Splat-SLAM: Globally Optimized RGB-only SLAM with 3D Gaussians (arXiv v1)](2024_Splat-SLAM_Globally_Optimized_RGB-only_SLAM_with_3D_Gaussians.md)
  - DROID-SLAM 기반 frame-to-frame tracking + monocular depth prior로 보강된 proxy depth를 사용하는 RGB-only deformable 3DGS SLAM.
- [Splatt3R: Zero-shot Gaussian Splatting from Uncalibrated Image Pairs](2024_Splatt3R_Zero-shot_Gaussian_Splatting_from_Uncalibrated_Image_Pairs.md)
  - MASt3R 위에 Gaussian head를 얹어, uncalibrated 2장의 이미지로부터 단일 forward pass에 3D Gaussian Splat을 회귀하는 pose-free, intrinsic-free feed-forward 모델.
- [SpotLessSplats: Ignoring Distractors in 3D Gaussian Splatting](2024_SpotlessSplats_Ignoring_Distractors_in_3D_Gaussian_Splatting.md)
  - Stable Diffusion feature space 의 unsupervised clustering / MLP 로 transient distractor mask 를 학습해 3DGS 를 casual capture 에 robust 하게 만듦.
- [SuperGS: Super-Resolution 3D Gaussian Splatting Enhanced by Variational Residual Features and Uncertainty-Augmented Learning](2024_SuperGS_Super-Resolution_3D_Gaussian_Splatting_Enhanced_by_Variational_Residual_Features_a.md)
  - Coarse 단계의 latent feature field 와 fine 단계의 variational residual feature + uncertainty-guided densification/loss 로 HRNVS 를 안정화.

## 2023

- [FSGS: Real-Time Few-shot View Synthesis using Gaussian Splatting](2023_FSGS_Real-Time_Few-shot_View_Synthesis_using_Gaussian_Splatting.md)
  - Sparse SfM points 위에서 Proximity-guided Gaussian Unpooling과 monocular depth 기반 pseudo-view 정규화로 few-shot 3DGS를 real-time(203 FPS)으로 동작시키는 프레임워크.
- [Mip-Splatting: Alias-free 3D Gaussian Splatting](2023_Mip-Splatting_Alias-free_3D_Gaussian_Splatting.md)
  - 3D Gaussian 의 최대 주파수를 학습 view 의 Nyquist 한계로 제한하고, 2D dilation 을 2D Mip(box) filter 로 대체해 zoom-in/out 시 발생하는 dilation/erosion alias 를 제거.
- [SparseGS: Sparse View Synthesis using 3D Gaussian Splatting](2023_SparseGS_Real-Time_360_Sparse_View_Synthesis_using_Gaussian_Splatting.md)
  - 360도 unbounded sparse-view 3DGS에서 floater와 background collapse를 해결하기 위해 새 depth rendering, diffusion SDS, depth warping, floater pruning을 결합.

## 2019

- [Visual-Inertial Mapping with Non-Linear Factor Recovery](2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery.md)
  - Basalt 근간(IEEE RA-L 2019). 2-layer VI 매핑: 고프레임 VIO(fixed-lag smoothing)의 marginalization prior를 Non-Linear Factor Recovery로 희소 비선형 factor(상대자세·roll-pitch)로 무손실 변환해 저프레임 키프레임 BA+loop closure에 전달. 본 노트에 수식 유도(stereographic bearing Eq7, Schur 보수 Eq14-15, 가우시안 KLD Eq18, 정보행렬 폐형해 Eq21, roll-pitch yaw-불변성) 상세 포함. [[SLAM]] 연결.
