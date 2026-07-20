---
title: Kullback-Leibler Divergence
type: concept
status: reviewed
author: Claude
date: 2026-07-20
tags: [probability, information-theory, optimization, statistics, divergence]
aliases: [KLD, KL Divergence, KL divergence, relative entropy, Kullback-Leibler]
---

# Kullback–Leibler Divergence (KLD)

## Summary

**두 확률분포가 얼마나 다른지**를 재는 값. "실제 분포는 $p$ 인데 $q$ 라고 잘못 믿을 때 생기는
평균적 정보 손실(놀람)". 항상 $\ge 0$, 같으면 $0$. **비대칭**이라 거리(distance)가 아니라
발산(divergence). 분포 근사·모델 학습·변분추론의 핵심 목적함수.

## 정의

$$D_{\mathrm{KL}}(p\,\|\,q)=\sum_x p(x)\log\frac{p(x)}{q(x)}
\quad\Big(\text{연속}:\int p(x)\log\frac{p(x)}{q(x)}\,dx\Big)
=\mathbb E_{x\sim p}\!\big[\log p(x)-\log q(x)\big]$$

로그 밑에 따라 단위: $\log_2$ → bits, $\ln$ → nats.

## 직관

- $p$ 에서 샘플을 뽑아 봤을 때, $q$ 가 부여하는 로그확률이 $p$ 보다 얼마나 낮은지의 평균.
- **정보이론 해석**: 진짜 분포 $p$ 를 위한 최적 코드 대신 $q$ 용 코드로 인코딩할 때 낭비되는
  **추가 비트 수** = $D_{\mathrm{KL}}(p\|q)$ = (cross-entropy) − (entropy).
  $$D_{\mathrm{KL}}(p\|q)=\underbrace{-\sum_x p\log q}_{H(p,q)\ \text{cross-entropy}}-\underbrace{\big(-\sum_x p\log p\big)}_{H(p)\ \text{entropy}}$$

## 성질

- **$D_{\mathrm{KL}}(p\|q)\ge 0$** (Gibbs 부등식), 등호는 $p=q$ 일 때만.
- **비대칭**: $D_{\mathrm{KL}}(p\|q)\ne D_{\mathrm{KL}}(q\|p)$. 삼각부등식도 성립 안 함 → metric 아님.
  (대칭화하려면 Jensen–Shannon divergence.)
- $q(x)=0$ 인데 $p(x)>0$ 이면 발산($\infty$) → $q$ 는 $p$ 의 support를 덮어야 함.

## Forward vs Reverse (방향이 성격을 바꾼다)

- **Forward** $D_{\mathrm{KL}}(p\|q)$ — **mass-covering(mean-seeking)**: $p$ 가 확률 두는 곳을
  $q$ 가 다 덮으려 함(멀티모달 $p$ 를 넓게 평균). MLE/지도학습이 이 형태.
- **Reverse** $D_{\mathrm{KL}}(q\|p)$ — **mode-seeking**: $q$ 가 $p$ 의 한 봉우리에 몰림.
  변분추론(VI)·많은 생성모델이 이 형태.

## 가우시안 폐형 (자주 씀)

$p=\mathcal N(\boldsymbol\mu_1,\Sigma_1)$, $q=\mathcal N(\boldsymbol\mu_2,\Sigma_2)$, 차원 $d$:
$$D_{\mathrm{KL}}(p\|q)=\tfrac12\Big[\mathrm{tr}(\Sigma_2^{-1}\Sigma_1)+(\boldsymbol\mu_2-\boldsymbol\mu_1)^\top\Sigma_2^{-1}(\boldsymbol\mu_2-\boldsymbol\mu_1)-d+\ln\tfrac{\det\Sigma_2}{\det\Sigma_1}\Big]$$
- **평균 매칭 항** $(\boldsymbol\mu_2-\boldsymbol\mu_1)^\top\Sigma_2^{-1}(\cdot)$ + **공분산 매칭 항**
  $\mathrm{tr}(\Sigma_2^{-1}\Sigma_1)$ + **로그det 항**으로 분해됨.
- 정보행렬 $\mathbf H=\Sigma^{-1}$ 로 쓰면 [[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery|Basalt NFR]]의 Eq 18 형태가 됨.

## 대표 용도

- **분포 근사**: 복잡한 분포를 단순한 분포로 근사 시 목적함수. 예:
  [[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery|Non-Linear Factor Recovery]]
  — 조밀한 marginalization prior $p$ 를 희소 factor 근사 $p_a$ 로 바꿀 때 $D_{\mathrm{KL}}(p\|p_a)$
  최소화 → 가우시안 폐형 덕에 정보행렬 폐형해(Eq 21)로 귀결.
- **최대우도(MLE)** = 경험분포와 모델의 forward-KL 최소화와 동치.
- **변분추론(ELBO)**: $\log p(x)=\text{ELBO}+D_{\mathrm{KL}}(q\|p(\cdot|x))$ → ELBO 최대화 = reverse-KL 최소화.
- **분류 손실**: cross-entropy loss = (상수 + KLD). 지식 증류(distillation)의 teacher-student 정렬도 KLD.

## Related Pages

- [[SLAM]] — marginalization prior 근사에서 KLD 사용
- [[2019_Visual-Inertial_Mapping_with_Non-Linear_Factor_Recovery]] — NFR이 가우시안 KLD를 최소화

## Sources

- Kullback & Leibler, *On Information and Sufficiency*, Ann. Math. Statist. 1951.
- Cover & Thomas, *Elements of Information Theory* (relative entropy).
- Bishop, *PRML* §1.6, §10 (KLD, 변분추론).
