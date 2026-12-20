---
title: "AutStr 4.1 — Word Presentations on the Tree Engine, Linear Orders, and a Counting Quantifier"
summary: AutStr 4.1 lets any word-automatic structure be queried on the tree engine, adds the automatic linear orders (ℚ, ω*, ζ) and a modulo-counting quantifier, and speeds up `check`. The accompanying 4.0.1 fixes a soundness bug in the word engine — please upgrade.
date: 2026-12-20

authors:
  - admin

tags:
  - Academic
  - Project
  - Release
  - Automatic Structures
  - Model Theory

image:
  caption: 'Image credit: ChatGPT'
  focal_point: ""
  preview_only: false

# Releases this post announces (read by .github/scripts/release_posts.py)
releases:
  - fariedabuzaid/AutStr@v4.0.1
  - fariedabuzaid/AutStr@v4.1.0
---

**AutStr** is a Python library that represents infinite structures — the
integers, the rationals, whole families of finite graphs and groups — as finite
automata, and answers first-order and monadic second-order questions about them
exactly. This post covers 4.1 and the patch release 4.0.1 that preceded it.
Existing code keeps working unchanged.

`pip install -U autstr` · GitHub: [fariedabuzaid/AutStr](https://github.com/fariedabuzaid/AutStr)
· [Documentation](https://fariedabuzaid.github.io/AutStr/)

## 4.0.1 — a soundness fix

I start with the part that matters most if you use AutStr: **4.0.1 fixes wrong
answers on the word engine, and every release since at least 2.0 is affected.**
A universal quantifier nested inside the scope of another variable (typically the
∃…∀ pattern) could hold although it is false, whenever every counterexample had a
longer encoding than the other variables. Statements such as "there is a greatest
element" came out *true* in (ℕ, <), (ℤ, <) and the word-automatic ordinals, as
did "there is a least integer" and "there is a greatest finite set" in MSO0.

This affects the string API (`check`, `evaluate`) and the symbolic API on
word-automatic structures. Sentences of the form ∀x∃y… and outermost universal
quantifiers were not affected, and neither was the tree engine or presentations with advice. The bug was found
by the implementation agent while it was adding the linear orders below.

4.0.1 also fixes a crash: `evaluate`, and every symbolic query, containing a
negated universal quantifier raised `RecursionError`, on both engines. New tests
in `tests/test_quantifier_soundness.py` check the quantifiers against references
that do not share their code path; 17 of its 20 tests fail on 4.0.0, and the
three that pass are the tree-engine cases.

## 4.1 — new ground

### Word presentations on the tree engine

`autstr.transfer.to_tree_presentation` turns any word presentation into an
isomorphic tree presentation. Arithmetics, MSO0, groups and the rest can then be
queried on the tree engine and combined with structures that only exist there.
A word becomes the left-spine chain below a fresh marker root, so the empty word
is the single marker node and the transfer is total (after Blumensath and
Grädel, 2000).

```python
from autstr.arithmetic import BuechiArithmeticZ
from autstr.transfer import to_tree_presentation

T = to_tree_presentation(BuechiArithmeticZ())
T.check('exists x.(all y.(not Lt(y,x)))')   # a least integer? False
```

Relations that the source presentation has not built yet stay deferred: they are
converted when a query first mentions them, not at transfer time.

### Automatic linear orders

`autstr.orders` presents (ℚ, <) as `RationalOrder`, as well as ω* (`OmegaStar`)
and ζ (`Zeta`). First-order sentences decide totality, density and endpoints
(after Khoussainov and Minnes, arXiv:0809.3430).

### A modulo-counting quantifier

`Formula.exmod(v, r, m)` holds of the tuples for which the witnesses of `v` form
a *finite* set whose size is congruent to `r` modulo `m`; infinite witness sets
never satisfy it, and `exmod(v, 0, 1)` means "finitely many". It is available on
the word engine for single structures; the tree engine and uniformly automatic
classes raise `NotImplementedError`.

```python
a, b = BuechiArithmeticZ().symbolic().vars('a b')
even = (a.gt(0) & a.lt(b)).exmod(a, 0, 2)   # b has an even number of positive predecessors
3 in even, 4 in even                        # (True, False)
```

### Faster `check`, and two bug fixes

On both engines, `check` on a sentence that starts with a block of ∃ quantifiers
(or of ∀, via the negated matrix) now needs one emptiness test of the matrix's
automaton instead of one determinization per quantifier. Answers are unchanged.
A benchmark, `benchmarks/leading_block_check.py`, is included; I have no numbers
to quote here.

Two bugs are fixed as well: formulas over still-deferred relations used in
updates (`check_updated`, `evaluate(updates=...)`) raised `KeyError`, and a
single-tape element whose letters are themselves tuples — `interpret(...,
dimension=k)`, `IntegerGrid(k)` — was read as several tapes.

## Factory mode

AutStr now runs in a semi-automatic mode: agents scout the literature, propose
changes and implement them, and I approve and merge every one of them; the agents
cannot merge. The [README](https://github.com/fariedabuzaid/AutStr#readme)
describes the process. It is not a guarantee of correctness — 4.0.1 is the reason
that independent-reference tests are now a hard acceptance criterion: a test that
only compares the code with its own output would not have caught that bug.

## Upgrade

```bash
pip install -U autstr
```

- [Release notes 4.1.0](https://github.com/fariedabuzaid/AutStr/releases/tag/v4.1.0)
  and [4.0.1](https://github.com/fariedabuzaid/AutStr/releases/tag/v4.0.1)
- [Changelog](https://github.com/fariedabuzaid/AutStr/blob/main/CHANGELOG.md)
- [Documentation](https://fariedabuzaid.github.io/AutStr/) and the
  [project page](/project/autstr/)

If you rely on 4.0.0 or older for universally quantified statements on word
presentations, upgrade and re-run them.
