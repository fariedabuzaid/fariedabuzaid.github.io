---
date: 2025-07-01
links:
  - type: code
    url: https://github.com/USFlows/cjd-flows
  - type: site
    url: https://usflows.github.io/cjd-flows/
title: "CJD-Flows (formerly USFlows): Flow models with density preserving latent space alignment"
authors:
  - Faried Abu Zaid
  - appliedAI Institute for Europe 
  - Contributors
featured: true
image:
  caption: 'Image credit: ChatGPT'
  focal_point: ""
  preview_only: false
tags:
  - Normalizing Flows
  - Anomaly Detection
  - Neuro-Symbolic Verification
---

CJD-Flows (formerly USFlows) provides a rigorous implementation of flow models with a constant Jacobian determinant, ensuring uniformly scaling transformations. The framework offers robust theoretical guarantees for latent space alignment: density level sets in the data space are mapped exactly to corresponding level sets in the latent space. This property enables precise level set definitions, which are essential for advanced applications such as anomaly detection and neuro-symbolic verification.
In addition, CJD-Flows includes a comprehensive suite of base distributions, notably radial distributions with learnable norm parameters for various norms, including variants whose density is guaranteed to decrease with the radius. This flexibility allows for highly accurate and adaptable level set alignment across diverse modeling scenarios.

Version 1.2 is available on PyPI (`pip install cjd-flows`); see the [release announcement](/post/cjd-flows-v1-2/), the [1.1 announcement](/post/cjd-flows-v1-1/), the [1.0 announcement](/post/cjd-flows-v1/) and the [documentation](https://usflows.github.io/cjd-flows/).

## References
  - Abu Zaid, F., Neider, D., Yalciner, M. VeriFlow: Modeling Distributions for Neural Network Verification, 2024. [DOI](https://arxiv.org/abs/2406.14265)
