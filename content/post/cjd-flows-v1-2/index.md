---
title: "CJD-Flows 1.2 — Outlier Testing with FDR Control, a Non-Saturating HDR Score and Transformer Flows"
summary: CJD-Flows 1.2 adds conformal outlier testing with false-discovery-rate control, an anomaly score that does not saturate in high dimension, minimal-volume one-class training and latent recalibration, as well as a TarFlow-like TransformerFlow with parallel sampling, circulant-diagonal channel mixing and a conditioner with a certified Lipschitz bound.
date: 2026-12-29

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
  - USFlows/cjd-flows@v1.2.0
---

**CJD-Flows 1.2** is out. CJD-Flows is our PyTorch library for normalizing flows
with a **constant Jacobian determinant** (*uniformly scaling flows*, or US
flows), combined with learnable radial base distributions whose density level
sets are norm balls in the latent space. Because the determinant does not depend
on the input, density level sets in the data space are exactly the pre-images of
these balls, and the latent norm can serve as an anomaly score. I introduced the
library in the [1.0 announcement](/post/cjd-flows-v1/) and described the
conformal module in the [1.1 announcement](/post/cjd-flows-v1-1/).

`pip install -U cjd-flows` · GitHub: [USFlows/cjd-flows](https://github.com/USFlows/cjd-flows) · Docs: [usflows.github.io/cjd-flows](https://usflows.github.io/cjd-flows/)

Version 1.2 extends the statistical tools built on this geometry and adds new
modelling components. Existing code keeps working unchanged.

## Statistical tools on the latent space

**An anomaly score that does not saturate.** In high dimension the `hdr` score
(`F_R(r)`) becomes exactly `1.0` for large latent norms. For a Gaussian base with
`d = 784` this happens from a latent norm of about 36 on, while typical norms are
about 28. Anomalies then tie and the AUROC collapses. The new `hdr_tail` score,
`−log P(R ≥ ‖z‖)`, is computed directly as an upper tail in float64, so it stays
finite and ranks like `latent_norm` far into the tail. It is available via
`anomaly_scores(..., kinds=("hdr_tail",))`, every norm law gets a matching
`log_sf`, and `hdr` itself keeps its meaning. With the default `kinds=None`,
`anomaly_scores` now returns `hdr_tail` wherever `hdr` is available.

**Outlier testing with FDR control.** `conformal_outlier_test` tests a whole batch
of points and controls the false discovery rate (Benjamini–Hochberg on conformal
p-values, following Bates et al., 2023). Since the score is the latent norm, the
rejection set is the complement of a single latent ball, and the function returns
its radius:

```python
from cjd_flows.conformal import conformal_outlier_test

res = conformal_outlier_test(flow, x_cal, x_test, alpha=0.1)
res.reject, res.radius  # reject == (res.scores > res.radius)
```

The module also contains `bh_reject`, calibration-conditional p-values
(`conformal_pvalue_ccv`) and a new metric `cjd_flows.scores.fdr_power` for the
false discovery proportion and power. One behavioural change: NaN scores now raise
a `ValueError` in the conformal p-value functions, including the existing
`conformal_pvalue`.

**One-class training and recalibration.**

- `cjd_flows.oneclass` implements minimal-volume one-class training in the spirit
  of OneFlow (Maziarka et al.): `fit_minimal_volume` trains the flow to shrink the
  volume of the region that contains most of the training data, and `refit_base`
  refits the radial base afterwards. The region is calibrated with
  `ConformalRegion`. To support this, `fit` accepts a custom `loss_fn`, and flows
  record their `objective`. If the likelihood of a flow was not fitted, `log_prob`
  warns, and likelihood-based evaluation raises unless you opt in.
- `cjd_flows.radial.recalibration` adds the latent calibration error (L-ECE) and a
  radial latent recalibration: `fit_latent_recalibration` fits a new base to the
  calibration norms, `recalibrate_flow` applies it without changing the bijection,
  and `recalibration_report` compares before and after.
- `cjd_flows.conformal_cond` provides context-dependent super-level-set regions
  (`fit_super_level_set`, `SuperLevelSetRegion`) with exact volume. They support
  vector data only and no unions of regions yet.
- `RadialFlowEvaluator` gains `rayleigh_test`, `bingham_test` and
  `test_spherical_symmetry`, which check directional uniformity of the latents and
  combine it with a radial KS test.

## New modelling components

**`TransformerFlow`.** The new builder assembles a TarFlow-like flow (Zhai et al.,
2024) from `Patchify`, `TransformerAutoregressive` blocks with alternating
direction, `Shift`, `GlobalScale` and a radial base; the log-determinant remains a
single constant. Sampling can now run in parallel with GS-Jacobi iterations (Liu
and Qin, 2025), selected for a whole flow with a context manager:

```python
from cjd_flows.bijections import transformer_inverse

with transformer_inverse("gauss_seidel"):
    x = flow.sample((16,))
```

`"sequential"` stays the default. If the iteration does not converge, the layer
falls back to sequential decoding and warns; under tracing, ONNX export and
`torch.export` it always decodes sequentially. A benchmark script is included in
the repository (`benchmarks/tarflow_sampling.py`); I do not quote numbers here.

**Circulant-diagonal channel mixing.** `CirculantDiagonalLinear` (CDFlow, Feng and
Liao, 2025) uses `O(mn)` parameters and `O(mn log n)` forward and inverse passes
via FFT. By default its log-moduli are bounded so that the condition number is
certifiably at most `1e4`. It works with `merge_linear` and ONNX export.

**A conditioner with a certified Lipschitz bound.** `LipschitzMLP` (sandwich
layers, Wang and Manchester, 2023) is `γ`-Lipschitz for all parameter values and
starts as the identity coupling. Additive couplings with this conditioner are
`(1 + γ)`-bi-Lipschitz, `lipschitz_upper_bound` returns the certified bound, and
`to_onnx` exports a solve-free copy.

## Fixes

- The `hdr` saturation described above is documented, with a pointer to `hdr_tail`.
- A graph traced with batch size 1 for `to_onnx` now also accepts larger batches
  with a context, and `to_onnx` no longer prints a large graph dump for models with
  `nn.RMSNorm`.
- `LULinear(max_log_scale=...)`, `GINCoupling(clamp=...)` and
  `TransformerAutoregressive(clamp=...)` now validate their bound instead of
  silently producing NaN layers or a wrong log-determinant.
- `ConformalRegion` no longer mis-slices a shared 1-D context vector, and the norm
  diagnostics of `RadialFlowEvaluator` no longer under- or overflow for extreme
  latents.
- The `legacy` extra requires `pyro-ppl>=1.9.3` and no longer caps torch below
  2.16. The citation metadata now spells the surname "Abu Zaid" and the licence
  file uses the standard BSD 3-Clause text; the licence terms are unchanged.

The changelog also lists changes to the development process (release pipeline,
agent sandboxing, CI); they do not affect the installed package.

## Install and upgrade

```bash
pip install -U cjd-flows
```

- Release notes: [v1.2.0](https://github.com/USFlows/cjd-flows/releases/tag/v1.2.0)
- Full changelog: [v1.1.0...v1.2.0](https://github.com/USFlows/cjd-flows/compare/v1.1.0...v1.2.0)
- Repository: [USFlows/cjd-flows](https://github.com/USFlows/cjd-flows)
- Documentation: [usflows.github.io/cjd-flows](https://usflows.github.io/cjd-flows/)
- [Project page](/project/usflows/)
