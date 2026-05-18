---
type: paper-note
pdf: ../PDFs/2025_MS-GS_Multi-Appearance_Sparse-View_3D_Gaussian_Splatting_in_the_Wild.pdf
arxiv: 2509.15548
venue: NeurIPS 2025
year: 2025
tags: [3DGS, sparse-view, mono-depth, semantic, init]
---

# MS-GS: Multi-Appearance Sparse-View 3D Gaussian Splatting in the Wild

## 한 줄 요약
Semantic mask로 anchor된 mono-depth alignment로 dense init point cloud를 만들고, 3D-warping 기반 multi-view pixel/feature loss로 sparse + multi-appearance in-the-wild 3DGS를 정규화.

## 원리 (Principle)
- **Semantic Depth Alignment**: SfM points를 SAM (point-prompted segmentation)에 prompt로 던져 semantically consistent region M_i를 추출 → 각 region마다 least-squares로 monocular depth (D^mono)의 scale s* 와 shift t*를 SfM depth d^sfm에 정렬: argmin ‖s·D^mono(u,v) + t − d^sfm‖². Iterative refinement로 partial mask 보강.
- Region-wise 정렬된 depth를 back-projection 하여 **dense init point cloud** 생성. 글로벌 alignment가 아니라 local-semantic 단위라서 inter-object relative depth 오차에 강건.
- **Multi-view Geometry-guided Supervision**: top-k nearest training view 사이를 SLERP+linear로 보간한 virtual view 생성. (1) Pixel warping loss L_pix = ‖M_ocl ⊙ (I_V − I_V*)‖_1 (occlusion mask 포함), (2) Feature warping loss L_feat = dist(F_V, F_V*) (warped pixel coords 사용).
- **Appearance modeling**: per-image embedding E^a ∈ R^32 + per-Gaussian feature E^f ∈ R^16, MLP_θ(E^a, E^f)로 RGB 디코딩.
- Loss: L = λ_I L1 + (1−λ_I) SSIM + λ_pix L_pix + λ_feat L_feat. Geometry-guided sup는 scene 수렴 후 시작.

## 결과 (Results)
- 데이터셋: Sparse Mip-NeRF360 (20 view), Sparse Phototourism, Sparse Unbounded Drone (저자 제안, 4 appearance 20 view).
- Mip-NeRF360 (GT pose): PSNR 22.39 / SSIM 0.702 / LPIPS 0.211 / DSIM 0.072. SparseGS(21.37), FSGS(21.67), SPARS3R(21.48) 대비 우위.
- Drone (GT pose): PSNR 19.87 / SSIM 0.580 / LPIPS 0.322. GS-W(17.33), Wild-GS(14.13), WildGaussians(15.60) 대비 +2.54 dB.
- Phototourism: GT pose에서 PSNR 18.99 / SSIM 0.684. 학습은 GS-W/Wild-GS 대비 3× 빠르고 300+ FPS.

## 한계 / Notes
- Transient object는 sparse view에서 under-constrained — uncertainty mask 부재.
- Non-Lambertian 표면(specular)은 averaged out 됨.
- In-the-wild 평가 protocol을 새로 제안(train/test pose 분리 등록).
