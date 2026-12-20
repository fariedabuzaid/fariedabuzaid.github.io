---
title: "CJD-Flows 1.1 — Conformal Prediction Regions from the Latent Norm"
summary: CJD-Flows 1.1 adds a conformal module that turns the latent norm of a uniformly scaling flow into prediction regions with a distribution-free coverage guarantee, exact volume and uniform sampling. Version 1.0.1 fixes an import error in the legacy extra.
date: 2026-12-20

authors:
  - admin

tags:
  - Academic
  - Project
  - Release
  - Normalizing Flows
  - Anomaly Detection
  - Neuro-Symbolic Verification

image:
  caption: 'Image credit: ChatGPT'
  focal_point: ""
  preview_only: false

# Releases this post announces (read by .github/scripts/release_posts.py)
releases:
  - USFlows/cjd-flows@v1.0.1
  - USFlows/cjd-flows@v1.1.0
---

**CJD-Flows 1.1** is out. CJD-Flows is our PyTorch library for normalizing flows
with a **constant Jacobian determinant** (*uniformly scaling flows*, or US
flows). Because the determinant does not depend on the input, density level sets
in the data space are exactly the pre-images of level sets in the latent space.
With a radial base whose density decreases with the radius, the latent norm
therefore ranks inputs by density. I introduced the library in the
[1.0 announcement](/post/cjd-flows-v1/).

`pip install -U cjd-flows` · GitHub: [USFlows/cjd-flows](https://github.com/USFlows/cjd-flows) · Docs: [usflows.github.io/cjd-flows](https://usflows.github.io/cjd-flows/)

## What's new: conformal prediction regions

The new module `cjd_flows.conformal` builds **split-conformal prediction
regions** from the latent norm score, following CONTRA (Fang, Tan, Huang,
[arXiv:2605.08561](https://arxiv.org/abs/2605.08561)). A region has the form
`f⁻¹(B_p(c, q̂))`: the pre-image of a latent norm ball whose radius `q̂` is
calibrated on held-out data. Since a US flow maps density level sets to norm
balls, this is a natural fit for the library.

The module provides:

- **Score and radius.** `latent_norm_score` and `conformal_radius` compute the
  score and the calibrated radius.
- **`ConformalRegion`.** It offers `fit`, `contains`, `pvalue`, an exact
  `log_volume` and uniform `sample`. A residual variant is available via
  `predictor`.
- **PAC calibration.** Optionally, the calibration is training-conditional
  (PAC), controlled by the parameter `delta`.
- **Conformal p-values** with a guaranteed false-alarm rate, which connect to the
  anomaly-detection tooling of the library.
- **`empirical_coverage`** to check the coverage of a region on test data.

The new tutorial [Conformal prediction
regions](https://usflows.github.io/cjd-flows/tutorials/conformal.html) in the
documentation walks through the module; please start there for usage.

## Patch release 1.0.1

Version 1.0.1 fixes a problem in the `legacy` extra. torch 2.16 removed
`torch.jit.script`, which pyro-ppl 1.9.2 calls on import, so
`import cjd_flows.flows` failed with an `AttributeError`. The extra now caps
`torch<2.16`. The core is unaffected; only users of the pyro-based 0.9 API are
concerned.

## Install and upgrade

```bash
pip install -U cjd-flows
```

The extras are unchanged (`pip install "cjd-flows[eval,onnx]"`,
`pip install "cjd-flows[legacy]"`).

- Release notes: [v1.1.0](https://github.com/USFlows/cjd-flows/releases/tag/v1.1.0) and [v1.0.1](https://github.com/USFlows/cjd-flows/releases/tag/v1.0.1)
- Full changelog: [v1.0.1...v1.1.0](https://github.com/USFlows/cjd-flows/compare/v1.0.1...v1.1.0)
- Repository: [USFlows/cjd-flows](https://github.com/USFlows/cjd-flows)
- Documentation: [usflows.github.io/cjd-flows](https://usflows.github.io/cjd-flows/)
- [Project page](/project/usflows/)
