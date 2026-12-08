> **Translation note**: this is the English edition of [`DSH-TS调用图技术报告-v1.0.md`](DSH-TS调用图技术报告-v1.0.md). It is a section-by-section translation: same headings, same tables, same numbers (137 thousand-separated figures identical, checked mechanically by `scripts/smoke_test.py`). **Where the two editions differ in wording, the Chinese edition governs.**
> Ambiguities are resolved in prose, not by inventing terms: `[measured]` / `[derived]` / `[cited]` keep their meaning; "caliber", "production edge", "product-source edge", "dual evidence", "anonymous aggregate bucket" are fixed renderings defined in [`docs/caliber.en.md`](../docs/caliber.en.md).
# DSH (DeepSeek Harness) · TypeScript Call Graph Technical Report

> **Version**: v1.0 (this repo's release) ｜ **Date**: 2026-12-08 ｜ **Upstream version**: DeepSeek Harness `0.2.2-rc.1`
> **Subject**: DeepSeek Harness `0.2.2-rc.1` (upstream `package.json` version; commit `2474deb`, `git_dirty=true`) — pnpm workspace monorepo, MIT / Cordis plugin system
> **Nature**: compiler-level (tsc) static call graph + runtime instrumentation fusion + registry-rule edge patching
> **Quality benchmark**: the ACD multi-source fused call graph (public repo [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph) v4.1, graph anchor `b357bf8e…`; same criterion shape: graph anchor / source ledger / segment-by-segment closed chains / criteria that can fail / boundary statements / auditable chain)
> **Caliber authority**: the internal caliber table (not distributed; the public equivalent is [`docs/caliber.md`](../docs/caliber.md))
> **Release-edition note**: this file is the **release-scrubbed edition** under `report/`; build-side internal artifact paths, ticket numbers and caliber-table references have been replaced with criterion names or "not distributed" markers, and the internal archive edition (with full paths and the ticket chain) is not published. **Numbers are verbatim identical to the internal archive edition; this edition only adds the release note and the "not distributed" markers and changes no value; the 6 classes of path and ticket fields in the released `edges_ts.json` / `summary.json` are likewise scrubbed, the edge set is byte-for-byte unchanged and the graph anchor updated accordingly (see the closing note in §2.1).**
> **Marking convention**: `[measured]` reads an artifact directly and cites the field path; `[derived]` computes from measured data and gives the formula; `[cited]` uses another package's artifact and cites its md5. **🚫 Subtraction/division across calibers is forbidden** (see [`docs/caliber.md`](../docs/caliber.md) §0).
> **Companion deliverables (same generation, same anchor as this report)**: `DSH-TS调用图-v1.0-edges.csv` (58,343 rows, the full edge set; 11,669,487 B / md5 `DCDD8EA309E48C412321FAFCA9A88C3D`) plus `summary.json` (abstract: 3,255 B / md5 `F4936D92D3F2D17BFF4BD53991011CA2`). Both live inside the **release package**; v1.0 ships two more artifacts **in the repo** — the evidence viewer (`viewer/`, one file, double-click) and the symbol-name table (`data/symbols.json`) — see Appendix D.

---

## 0. Highlights of this edition

> **In one sentence**: this is a call graph that is **compiler-level static in the main, with runtime used for cross-checking and closing** — static accounts for 99.67%, dynamic adds only 0.33% of the edges but stamps runtime evidence onto 3.90% of the static edges. **Its strength is not "a bigger coverage number than anyone" but that every edge can state its resolution method, its location and its evidence level.**

| # | Item | Value | Source |
|:--:|:--|:--|:--|
| 1 | **Graph anchor** | `D81BA643E78D2C27873813ED3E893DA1` (28,159,090 B / mtime 2026-12-06 00:28:00) | §2 |
| 2 | **Total edges** | **58,343** | `summary.edge_count`, recomputed edge by edge |
| 3 | **Production edges (criterion 1)** | **58,343** (including test calls) | docs/caliber.md §2.1 (criterion 1) |
| 4 | **Product-source edges (criterion 1b)** | **32,559** (`test_side=src`, query-time filter, no deletion) | docs/caliber.md §2.1 (criterion 1b) |
| 5 | **Static-only edges** | **55,753** (95.57%) | `sources` set size = 1 |
| 6 | **Multi-source cross-confirmation** | **2,278** (3.90%), all runtime hits on static | `s14.counts.overlap` |
| 7 | **Dynamic additions** | **193** (0.33%) | `summary.sources0.runtime` |
| 8 | **Self-loops (after the two classes)** | **132** (150 → 132, 18 dropped = 10 same-symbol collapse + 8 JSX) | `self_loop.by_class` |
| 9 | **Semantic-track resolution rate** | **97.2842%** (320,922 / 329,881, external excluded) | `data/build_side/calls_recount.json` (shipped snapshot; `metrics.layers.combined` is the original source) |
| 10 | **Edge evidence completeness** | **100.00%** (58,343 / 58,343) | edge-by-edge recomputation + `edge.edge_evidence_rate` |
| 11 | **Dangling IDs** | **0 dangling callers / 0 misplaced edge keys** | edge-by-edge recomputation |
| 12 | **Entry surface** | **all 8 entries were instrumented and measured**: **3 collected records** (tests 4,889 / cli 413 / desktop-host 288), **5 classified into four failure classes** (`TOOLING_GAP` empty); **only tests' 4,889 records are in the graph** ⇒ the other 7 contribute 0 edges here | §6.2 |
| 13 | **Internal closure criteria** | **29 / 29 PASS**; the negative case pointed at the old graph goes **13 items red**; invariants **28 / 28 PASS across 7 generations** | §12.4 / §12.5 |

> ⚠️ **Scope limit (read this first)**: the 29 criteria in this report cover only **in-graph self-consistency and cross-generation traceability**, and **exclude** a **full** semantic-correctness oracle — a 30-edge endpoint-level plus a 60-edge existence-level spot check exist (60/60, 0 false edges; see §12.3 item 1), with full precision unmeasured. Mechanical completeness ≠ semantic correctness.

---

## 1. Summary

### 1.1 Results `[measured]`

| Metric | Value | Data source |
|:--|--:|:--|
| **Total graph edges** | **58,343** | `edges_ts.json` recomputed edge by edge = `summary.edge_count` |
| **Caller-side nodes** (`edges.keys()`) | **14,879** (including one anonymous aggregate bucket, see §3.4) | same |
| **Callee-side nodes** (callee only) | **28,913** | distinct per edge |
| **Graph-theoretic nodes** (caller ∪ callee) | **34,911** | same |
| **Edge endpoint files** (`caller_file ∪ callee_file`) | **5,310** | same |
| **Call sites** (`Σcall_site_count`) | **1,166,249** | summed per edge = `s14.S_c_call_site_sum` |
| **Static edges** (tsc semantics) | **58,031** | `summary.sources0.static` |
| **Runtime-only edges** | **193** | `summary.sources0.runtime` |
| **Registry dependency edges** (graft) | **119** | `summary.sources0.static-reg` |
| **tsc version** | **6.0.3** | `meta.engine_version`="Version 6.0.3" |
| **Dangling IDs** | **0 / 0** ✅ | edge-by-edge recomputation |

### 1.2 The core value of fusion (★) `[measured]`

| Dimension | Conclusion |
|:--|:--|
| **Coverage increment** | fusion **58,343** vs strongest single layer **58,150** (static + graft) → **+193 edges / +0.33%** |
| **Irreplaceability** | exclusive edges across the four source classes total **56,065** (static 55,753 / static-reg 119 / runtime 193) |
| **Confidence** | **3.90%** (2,278 edges confirmed by ≥2 sources, in the form runtime hitting static) |
| **Evidence-level promotion** | 2,278 edges formerly at `evidence_level=tsc` were promoted to **`runtime`** (measured `evidence_method` `runtime\|tsc_checker=2,278`) |
| **Consistency** | after fusion, dangling IDs **0**, all five closed forms (S_a–S_e) `true` |

**⇒ Core conclusion (specific to this graph, and it must be distinguished from ACD)**:

On DSH the single-layer problem is **not "not enough coverage"** but "coverage that must be proven". The static layer already reached 99.67% of the edges; a dynamic layer collecting at comparable scale can only produce duplicates — measured, **3,876 of the 4,889 runtime records (79.3%) land on keys static already had**. The value of fusion therefore lands in three places:

1. **Prove**: 2,278 static edges receive a runtime stamp (3.90% of the whole graph);
2. **Patch**: 193 edges invisible to static analysis (0.33%, all landing in `sources=["runtime"]`);
3. **Sieve**: 820 dirty records (169 anonymous callers / 651 non-product trees) are blocked before ingestion and left no pollution.

🚫 **This chapter must not** be written as "fusion brings a 33% coverage increment" — that is ACD's shape (static 55,539 / fused 114,175), a **different domain** from this graph, with division and analogy both forbidden.

### 1.3 Source ledger structure (3 engines / 3 source tags) `[measured]`

> ⚠️ **The two columns of this table use different calibers; 🚫 summing is forbidden**:
> - **`source` edge count** = edges for which that source is the "main source" (each edge has exactly one main source) → **summable, total = 58,343**
> - **Exclusive contribution** = edges this source can find and the others cannot (**already contained in the source edge count**, not counted again)

| Source | Method | `source` edges | Exclusive | Participating edges (`sources` contains it) | State |
|:--:|:--|--:|--:|--:|:--|
| **static** | tsc checker semantic resolution (`resolve_method=tsc_checker`) | 58,031 | **55,753** | 58,031 | ✅ done |
| **static-reg** | registry rule matching (graft, `resolve_method=s4_rule_match`) | 119 | **119** | 119 | ✅ done |
| **runtime** | V8/loader instrumentation capture + symbol back-solving (`resolve_method=runtime_instrument`) | 193 | **193** | 2,471 | ✅ done |
| | **Total** | **58,343** | 56,065 (overlaps included, must not be totalled) | | |

**Notes**:
- **`Participating edges` and `source` edges are not interchangeable**: runtime's `source` count is only 193 (it is a **secondary source** for 2,278 static edges), while edges whose `sources` contain runtime total 2,471 = 2,278 (overlap) + 193 (exclusive). 🚫 Do not subtract 2,471 and 193 into anything other than "increment".
- **Exclusive contributions total 56,065 = 58,343 − 2,278** (the ≥2-source cross-confirmed edges). 🚫 Never sum the "exclusive" and "`source` edges" columns.

### 1.4 Three rulers (the caliber contract)

> Every number in this report belongs to one of three **non-convertible** rulers. Dividing across them is a violation (docs/caliber.md §0).

| Ruler | Caliber carrier | What the denominator is | Where this report uses it |
|:--|:--|:--|:--|
| **① In-graph ruler** | `edges_ts.json` (58,343 edges) | edges / nodes / paths | chapters 3, 4, 5, 7, 8, 9 |
| **② Semantic-track ruler** | `metrics.json` + `calls.jsonl` (953,663 sites) | call sites | 5.2, 10.1–10.4 |
| **③ Index/impact ruler** | `code_index` + `depgraph` + D-layer denominator (25,921) | function blocks / files / graph-nodes∩src | 10.3, 13 |

- **① vs ②**: 58,343 edges vs 953,663 sites — one edge may cover several sites (`Σcall_site_count=1,166,249`), so **sites↔edges are not divisible**.
- **② vs ③**: sites (line-level call locations) vs function blocks (declarations) — **not divisible**.
- **① vs ③**: the D-layer denominator 25,921 was built on an **older-generation graph** (63,544 edges, see the generation statement in §13); 🚫 do not compute it against this graph's 58,343.

---

## 2. Graph anchor and the generation chain `[measured]`

### 2.1 The current anchor (the only valid one)

| Item | Value |
|:--|:--|
| Path | ``release/dsh-ts-callgraph-d81ba643.zip#edges_ts.json`` |
| **MD5** | **`D81BA643E78D2C27873813ED3E893DA1`** (the C1 expected value in `scripts/verify_graph.py`, PASS; the pre-scrub original anchor is in the closing note of this section) |
| **File size** | **28,159,090 B** (C1b PASS) |
| File mtime | 2026-12-06 00:28:00 |
| **`generated_at`** | **2026-12-06T00:27:56+0800** |
| `meta.built_at` | 2026-12-06T00:27:02+0800 |
| `schema_version` | `sem-v3` |
| engine | `tsc` / `6.0.3` |
| **Provenance commit** | `2474deb60fbb8f21efd6e9034c1cee57cdeb7789` (`meta.git_dirty=true`) |
| `workspace_root` | `deepseek-harness` (the scrubbed value for the public edition; originally an absolute path on the build machine) |
| `ws_id` | `10a387929927` |
| Same-batch artifacts | `metrics.json` `BFA548164B888243C652CA54E3601992` (769,849 B / 00:28:10)<br>`input_fingerprint.json` `0CFE8C88D7C745E7A7F61D85D8F62E5C` (81,214 B / 00:27:44; the `anchor` / `counts` / `content_fp` internal blocks list four md5 values in Appendix C) |

> **Public-release note (repackaging)**: 6 classes of fields in `meta` are scrubbed — `workspace_root` / `s14_self_loop_root` / `self_loop.runtime.root` are unified to `deepseek-harness`; the ticket number and evidence-tree path inside `reg_graft.provenance` became "internal ticket number omitted" and "build-side evidence tree (not distributed)". **The 58,343 edges are unchanged edge by edge** (normalized hashing of the `edges` subtree before and after the scrub gives the same value), and every criterion holds the same value. The graph anchor therefore moved from `97CD5EDEABD44DCAB712D25A950A5B92` (28,159,245 B) to `D81BA643E78D2C27873813ED3E893DA1` (28,159,090 B); `graph.md5` inside `metrics.json` is still the pre-scrub build-side original value (that file is not distributed).

> **The caliber meaning of `meta.git_dirty=true` (must be stated alongside)**: the repository `HEAD` is an empty commit (`git ls-tree -r HEAD` returns 0 entries, `git status --porcelain` shows 62 lines all `??`), so `source_commit` **can only locate the "empty tree commit" layer**, not specific file contents; the input uniqueness of this graph is carried by **`input_fingerprint.json`** (`inputs_md5=613BC4AB1B268B42FF37C08F08BD7161` / `run_id=CBF8265A54E05731` / `content_fp.mismatch=0`). **Citing `file:line` always binds to this graph anchor, never to git.**

### 2.2 The seven-generation chain (reconciled segment by segment, not estimated) `[measured]`

| Gen | File | MD5 | Edges | `generated_at` | Change in this segment |
|:--:|:--|:--|--:|:--|:--|
| g1 | `edges_ts.json.bak_20261205_153243` | `4A127B29` | **63,786** | 12-02T04:28:50 | the 12-02 original graph (v1.1 report anchor) |
| g2 | `edges_ts.json.bak_20261205_163803` | `FDAE6952` | **63,907** | 12-02T04:28:50 | **+121** (graft candidates ingested) |
| g3 | `edges_ts.json.bak_20261205_164026` | `4AB9BB99` | **58,360** | 12-02T04:28:50 | **−5,547** (prod_scope removal before writing) |
| g4 | `edges_ts.json.bak_20261205_191219` | `7F2781EC` | **58,360** | 12-05T17:09:54 | **0** (pipeline rebuild, idempotent) |
| g5 | `edges_ts.json.bak_20261205_195907` | `F3F82089` | **58,343** | 12-05T19:10:44 | **−18 / +1** (two-class self-loops) |
| g6 | `edges_ts.json.bak_20261206_001514` | `38B0B2C7` | **58,343** | 12-05T19:58:37 | **0** |
| g7 | `edges_ts.json` (current) | **`D81BA643`** | **58,343** | 12-06T00:27:56 | **0** (B′ backfilled meta fields, edge set untouched) |

**Segment-by-segment key-set reconciliation** (`(caller_sym, callee_sym)` binary keys, compared one by one) `[measured]`

| Segment | Δ | both | lost | added |
|:--|--:|--:|--:|--:|
| g1 → g2 | +121 | 63,786 | 0 | 121 |
| g2 → g3 | −5,547 | 58,360 | **5,547** | 0 |
| g3 → g4 | 0 | 58,360 | 0 | 0 |
| g4 → g5 | −17 | 58,342 | **18** | **1** |
| g5 → g6 | 0 | 58,343 | 0 | 0 |
| g6 → g7 | 0 | 58,343 | 0 | 0 |

> **The "−18 / +1" in g4 → g5 is one single event**: the two-class self-loop pass dropped 18 false positives, and 1 of them, once dropped, merged its key with another genuine runtime edge at the same site, letting that edge "surface" (`metrics.edge.unmasked_runtime_edges=1`). ⇒ **net −17, not −18**. This corresponds verbatim to docs/caliber.md §2.1 (criterion 1): "58,343 = 58,360 − 18 + 1".
>
> **This chain is cleaner than ACD's (acd-callgraph v4.1)**: ACD's segment ③ (deleting a node along with its 64 out-edges) has no observable count in `meta`, so only the two endpoints can be checked; all 6 segments of this graph **reconcile item by item (0 segments unrecomputable)**.

---

## 3. Global scale `[measured]`

### 3.1 Scale table

| Item | Value | Data source |
|:--|--:|:--|
| Node count (`edges.keys()`, caller side) | **14,879** | `edges_ts.json` |
| Pure callee nodes (callee only) | 20,032 | recomputed per edge (`callee_sym ∉ caller key set`) |
| Graph-theoretic nodes (caller ∪ callee) | **34,911** | same |
| Edge endpoint files (`file_map`) | **5,310** | same (`caller_file ∪ callee_file`) |
| Caller-side files | 4,912 | same |
| Total edges | **58,343** | recomputed per edge = `summary.edge_count` |
| `Σcall_site_count` | **1,166,249** | summed per edge = `s14.S_c_call_site_sum` |

**Two node-total calibers (🔴 read this, to avoid mistaking them for a contradiction)**

| Caliber | Definition | Value | Use |
|:--|:--|--:|:--|
| **① caller side** | `len(edges.keys())` | **14,879** | fan-out / impact-surface caliber |
| **② key ∪ callee** | in-graph nodes + callees | **34,911** | graph-theoretic nodes (widest caliber) |

> **② − ① = 20,032** = nodes that are "only called, never call anyone" (leaf functions, utilities inside `vendor`, constructors targeted by `new`).
> 🚫 **Never treat 34,911 as "the total number of DSH functions"** — it covers only symbols appearing in the graph, excluding isolated functions with neither in-edges nor out-edges; **this surface is not quantified** (the source-side function table is not shipped and cannot be recomputed by readers, so no number is given). Registered as §12.3 item 8.
> 🚫 **Never subtract a "function count" reported by another tool or another index from 34,911** — path scope (whether `lib` is included), declaration granularity (arrow functions may be recorded as properties) and build time all differ; subtracting them yields a conclusion in the opposite direction.

### 3.2 Edge-count closure chain (🔴 read this, recomputable per segment)

| Segment | Computation | Value | Data source / criterion |
|:--|:--|--:|:--|
| ① 12-02 original | — | 63,786 | `g1` md5 `4A127B29` |
| ② graft ingestion | ① + 121 | 63,907 | `g2` md5 `FDAE6952` |
| ③ prod_scope removal | ② − 5,547 | 58,360 | `g3` / `g4` |
| ④ two-class self-loops | ③ − 18 + 1 | **58,343** | `g5` = `g6` = `g7` |
| ⑤ in-graph self-consistency | `static_edges 58,150 + edges_added 193` | **58,343** | `s14.counts` (C4 PASS) |
| ⑥ ledger self-consistency | `static 58,031 + runtime 193 + static-reg 119` | **58,343** | `summary.sources0` (C3 PASS) |

> **The relation between ⑥ and ⑤**: `s14.static_edges=58,150` is the **static side before fusion** (including graft 119: 58,031 + 119), and `edges_added=193` is runtime-exclusive. Both formulas give 58,343 ⇒ fusion neither duplicates nor drops.
> **The per-class composition of the 5,547 in segment ③** is in §9.2 (4,683 scripts + 273 snapshots + 542 tests_fixtures + … − overlap).

### 3.3 Topology shape `[measured]`

| Item | Value | Note |
|:--|--:|:--|
| Maximum fan-out (out-degree) | **16,117** | this is the **anonymous aggregate bucket** `<anonymous:collapsed>`, see §3.4 |
| Maximum fan-out (named nodes) | **173** | second highest, an ordinary aggregator |
| Median fan-out | **2** | half of the nodes have out-degree ≤2 |
| Nodes with out-degree ≥10 | 566 | 3.8% of the 14,878 named callers |
| Nodes with out-degree ≥50 | 5 | long tail |
| Maximum in-degree | **695** | `vendor/cordis/src/context.ts:71` |
| Second/third highest in-degree | 346 / 325 | `vendor/cordis/src/fiber.ts:424` / `packages/core/session/src/types.ts:28` |
| Single-site edges (`call_site_count=1`) | 23,255 (40.2%) | one call, one use |
| Multi-site edges with ≥1,000 sites | 53 | the largest single edge: 15,132 sites |

> The top three in-degrees all fall on `vendor/cordis` (`Context`/`Fiber` of the Cordis plugin framework) and session type definitions — i.e. the shape of **a framework core depended on by the whole repository**, consistent with the `everything-is-a-plugin` architecture.

### 3.4 One structural feature that must be disclosed: the anonymous aggregate bucket `<anonymous:collapsed>`

| Item | Value | Data source |
|:--|--:|:--|
| Edges under that ID | **16,117** (27.6% of the graph) | recomputed per edge |
| Distinct `caller_file` of those edges | **3,056** (**62.2%** of the 4,912 caller-side files) | same |
| Distinct `(caller_file, caller_line)` of those edges | **15,355** | same |
| Real `caller_file:line` of those edges | **each is genuinely distinct** (15,355 different locations, not one location) | same |
| Distinct `callee_sym` of those edges | **16,117** (no duplicates) | same |
| `source` of those edges | all `static` (16,117) | same |
| `test_side` distribution | test 14,465 / src 1,652 | same |

**Caliber fact (not a defect, but it affects topology readings)**:
- Anonymous callers (call sites without a named symbol — callbacks, `map(fn)`, event handlers) are **collapsed into one bucket ID** at the `sym_id` level, so the **caller-side node count 14,879 contains 1 aggregate bucket and the real named caller count is 14,878**.
- **The edge location fields are not distorted**: the 16,117 edges sit on **15,355 different `file:line` locations** (across 3,056 files) with not one duplicated `callee_sym` — **every edge is an independent real call**; only "who is calling" got collapsed into one name. C9 (evidence fields complete) and location spot-checks both hold.
- **What suffers is topology, not the edge set**: fan-out distribution, community detection and top-N-by-caller lists get polluted by this bucket; **any statement of the form "the maximum-fanout node is 16,117" must carry this qualifier**.
- **Fix path**: assign location-unique IDs to anonymous call sites (derived from `file:line:col`), or split the bucket per call site. This is an **open item** (§12.3 item 3).

---

## 4. Fusion quality effects ★ core results

> **What this chapter answers**: the static layer already reached 99.67% of the edges — **is dynamic fusion still worth it, and where does it pay?**
> **Data source**: per-edge `source` / `sources` / `evidence_level` fields in `edges_ts.json` (read-only, recomputed live)

### 4.1 Irreplaceability per source (exclusive edges) `[measured]`

> **Definition**: a source's "exclusive edges" = edges that source can find and **no other source can**.
> **Caliber**: key = the `(caller_sym, callee_sym)` pair; **exclusive = that edge's `sources` set has size exactly 1**.

| Source | Edges (`sources` caliber) | **Exclusive** | Exclusive rate | Note |
|:--|--:|--:|--:|:--|
| **static** | 58,031 | **55,753** | 96.1% | the base plate of tsc-checker semantic resolution |
| **static-reg** | 119 | **119** | 100% | registry declarative dependencies (static resolution cannot get them) |
| **runtime** | 193 (secondary source for 2,278) | **193** | 100% | calls that only hold at runtime (see 4.4) |
| | **56,065 (exclusive total)** | | | = 58,343 − 2,278 |

> **How to read it**: all 119 `static-reg` edges **are exclusive** — they come from manual adjudication in `registry_graft.json`, which neither static resolution nor runtime can reach (a declarative registration has no call statement). This is the smallest but purest block of the graph's "third source class".

### 4.2 Fusion gain `[measured]`

| Combination | Edges | Against the strongest single layer |
|:--|--:|:--|
| static alone | 58,031 | — |
| static + graft (strongest single-layer combination) | **58,150** | baseline |
| **three-layer fusion** | **58,343** | **+193 / +0.33%** |

> **Honest conclusion**: the fusion gain here is only 0.33%. **That is not a fusion failure; it is that the static layer is that strong** — compiler-level resolution already resolved everything statically resolvable, leaving dynamic only "the bit static cannot resolve".
> 🚫 Never compare 193/58,343 with ACD's 28,379 exclusive edges (different domains, division forbidden).

### 4.3 Multi-source cross-confirmation (evidence-level promotion) `[measured]`

| Item | Value | Data source |
|:--|--:|:--|
| `sources` length = 1 (single source) | 56,065 | recomputed per edge |
| `sources` length = 2 (cross-confirmed) | **2,278** | recomputed per edge = `s14.counts.overlap` (C12 PASS) |
| Cross-confirmation rate | **3.90%** | 2,278 / 58,343 |
| Of which `sources=["runtime","static"]` | 2,278 (all) | measured `sources_sig` |
| `evidence_level` distribution | `tsc` **55,872** / `runtime` **2,471** | recomputed per edge |

> **Mechanism (the single point most worth making in this report)**: `evidence_level` **is not "the resolution method", it is "the strongest source"**. The 2,278 edges were resolved by tsc (`resolve_method=tsc_checker`) but independently hit at runtime, so their evidence level is promoted to `runtime` — the measured combination `runtime|tsc_checker = 2,278` is exactly this batch.
> ⇒ **These 2,278 are dual-evidence edges: "the compiler says it exists, runtime proves it actually ran"**, the highest-evidence batch in the graph. They are 3.90%, not 26.50% (that is ACD's number, and cross-domain comparison is forbidden).

### 4.4 What the dynamic layer really does: verify > patch `[measured]`

> **Data source**: `s14.counts` (traces left by the actual `dmerge.merge` run) plus the five closed forms in `s14.closed`

| Stage | Volume | Share | Note |
|:--|--:|--:|:--|
| ① runtime candidate records (`runtime_edges_in`) | **4,889** | 100% | call records captured by D-full |
| ② pre-ingest filtering (`filtered_total`) | **820** | 16.8% | 169 anonymous callers + 651 non-product trees |
| ③ hits on existing keys (`dup_merged`) | **3,876** | 79.3% | landed on keys static already had → only accumulate `hits`, no new edges |
| ④ new independent keys (`runtime_only`) | **193** | 3.95% | invisible to static, ingested |

**Closed forms (all five fields in `s14.closed` are `true`, each recomputable)** `[measured]`

| Closed form | Expression | Measured |
|:--|:--|:--|
| **S_a** | `edges_after = static_edges + edges_added` | 58,343 = 58,150 + 193 ✅ |
| **S_b** | static side `static_only + overlap = static_edges` | 55,872 + 2,278 = 58,150 ✅ |
| **S_c** | `Σcall_site_count` does not grow under fusion | 1,166,249 = 1,166,249 ✅ |
| **S_d** | `static_only + runtime_only + overlap = static ∪ runtime` | 55,872 + 193 + 2,278 = 58,343 ✅ |
| **S_e** | `filtered_total = candidates − ingested − duplicates` | 820 = 4,889 − 193 − 3,876 ✅ |

> **The two calibers in stage ④ must be stated together**: `dup_merged=3,876` is a **record count** (the same key hit by several runtime records), `overlap=2,278` is a **key count** (edges overlapping static after deduplication). 3,876 ÷ 2,278 ≈ 1.70, i.e. on average each overlapping edge was hit by 1.7 runtime records. 🚫 The two are neither interchangeable nor subtractable.

### 4.5 ID consistency and disambiguation `[measured]`

| Check | Result | Criterion |
|:--|:--|:--|
| `caller_sym ∉ edges.keys()` (dangling caller) | **0** | C6 PASS |
| Edge key inconsistent with in-edge `caller_sym`/`callee_sym` | **0 / 58,343** | C6b PASS |
| `source ∉ sources` set | **0** | C14 PASS |
| Self-loops `caller_sym == callee_sym` | **132** (all `static`, all with `caller_line ≠ callee_line`) | C5 PASS |

> **ID scheme**: `sym_id = sha1(normcase(posix(file)) + '#' + fn + '#' + container + '#' + name)[:16]`. ⇒ **Several same-name declarations in one file collapse into one ID** — exactly the root cause of the 10 self-loop false positives (§8.1).

### 4.6 Source-field caliber statement (important)

| Field | Meaning | 🚫 Forbidden reading |
|:--|:--|:--|
| `source` (single value) | the edge's **main source** (unique) | reading it as "found by how many sources" |
| `sources` (set) | **which sources found** that edge (1–2) | reading it as the necessary-and-sufficient condition for "multi-source = more accurate" |
| `evidence_level` | **strongest source** (`runtime > tsc`) | reading it as "resolution method" (the 2,278 `runtime\|tsc_checker` edges are the counterexample) |
| `resolve_method` | **resolution method** (`tsc_checker` / `runtime_instrument` / `s4_rule_match`) | mixing it up with `evidence_level` |
| `caller_side` / `test_side` | two **different** side calibers (§9.3) | substituting one for the other |

### 4.7 Fusion quality, summed up

| Question | Answer |
|:--|:--|
| How many edges did the dynamic layer add? | **193** (0.33%) |
| How many edges did it prove? | **2,278** (3.90% of edges received a runtime stamp) |
| How much dirty data did it block? | **820** (16.8% of candidate records never ingested) |
| Is the graph self-consistent after fusion? | S_a–S_e **all true**; dangling **0**; criteria **29/29** |

---

## 5. The static layer (tsc, compiler level) `[measured]`

> **Why "compiler level" rather than "syntax level"**: extraction runs through `channel/semantic/node/extract.js` using TypeScript `Program` + `TypeChecker`, with `resolve_method=tsc_checker` (100% of 58,031 edges); interface→implementation binding is double-checked with `checker.isTypeAssignableTo`. ⇒ **the same signal source as tsserver / an IDE's "find all references"**, not a tree-sitter syntactic approximation.

### 5.1 Data

| Item | Value | Data source |
|:--|--:|:--|
| Static edges (ingested) | **58,031** | `summary.sources0.static` |
| Static-side edges (including graft, pre-fusion) | **58,150** | `s14.counts.static_edges` |
| Execution units (`exec_units_total`) | **466** = 425 tsconfig + 41 loose | `metrics.exec_units_total` |
| Fingerprint-covered units (`units_total`) | **431** = 430 tsconfig + 1 `__loose__` | `metrics.units_total` |
| Elapsed this round | 223.44 s | `metrics.elapsed_s` |
| Degraded units | **0** | `metrics.degraded_unit_count` |

> **The 431 vs 466 calibers** (docs/caliber.md §3 note): 431 = fingerprint coverage, 466 = execution surface; the +15 difference = 5 solution roots not listed separately (−5) plus loose expanded from 1 into 21 blocks (+20). 🚫 Mixing them requires stating the caliber name.

### 5.2 From sites to edges (sites↔edges are not divisible)

| Stage | Value | Data source |
|:--|--:|:--|
| Unique call sites (`attempted_unique`) | **953,663** | `metrics.records.calls` = `site_counts.attempted_unique` (`dup_sites=0`) |
| Records before folding (trace only) | 3,677,310 | `records.calls_before_fold` |
| Folded records | 2,723,647 | `site_counts.folded_records` |
| Resolved in repo (`resolved_in_repo`) | **320,922** | `layers.combined` |
| External (`external`) | 623,782 | same |
| Unresolved (`unresolved`) | **8,959** | same |
| Ambiguous (`ambiguous`) | **0** (structurally always 0) | same |
| Ingested edges | **58,031** | `summary.sources0.static` |
| `Σcall_site_count` | **1,166,249** | summed per edge (C10 PASS) |

> 🔴 **`Σcall_site_count = 1,166,249` and `attempted_unique = 953,663` differ by 212,586 (+22.3%) — this report does not explain the difference, it only registers it as a fact**. The two values belong to two calibers, "summing an edge field" and "deduplicating sites"; the caliber document does not define their relation, and **no item-by-item attribution has been done** (registered as pending item §12.3 item 5). 🚫 Do not divide them into any conclusion other than "average sites per edge"; 🚫 do not use 1,166,249 to back out a resolution rate.
>
> **The folding of 320,922 resolved sites into 58,031 edges is the merging of several sites under one (caller,callee) key** (`call_site_count` records how many sites were merged). ⇒ **"fewer edges" does not mean "less resolved"**; the two differ only in aggregation level.

### 5.3 Shape distribution `[measured]`

**By language**

| Language | static | runtime | static-reg | Total |
|:--|--:|--:|--:|--:|
| `.ts` | 50,362 | 174 | 104 | **50,640** |
| `.tsx` | 7,243 | 17 | 13 | **7,273** |
| `.js` | 426 | 2 | 2 | **430** |

**By call shape (`call_kind`)**

| Shape | Edges | Share |
|:--|--:|--:|
| `call` | 52,738 | 90.4% |
| `new` | 3,743 | 6.4% |
| `jsx` | 1,544 | 2.6% |
| `decorator` | 135 | 0.23% |
| `super` | 64 | 0.11% |
| `object_literal_handler` | 56 | 0.10% |
| `registry_handler` | 48 | 0.08% |
| `emit_to_handler` | 10 | 0.02% |
| `route_handler` | 5 | 0.01% |

> **The last four classes (119 edges) close out "event/registration-style" calls**: `registry_handler` + `emit_to_handler` + `route_handler` + `object_literal_handler` are precisely what static resolution inherently misses and what graft plus runtime patch, at 0.20% of the graph.

**By edge endpoint module**

| Module | Edges | callers | Endpoint files | runtime | src edges |
|:--|--:|--:|--:|--:|--:|
| `packages` | 53,279 | 13,785 | 4,679 | 185 | 30,599 |
| `apps` | 3,856 | 745 | 693 | 6 | 894 |
| `vendor` | 436 | 166 | 32 | 1 | 436 |
| `benchmarks` | 417 | 93 | 75 | 0 | 417 |
| `.github` | 176 | 46 | 12 | 0 | 121 |
| `website` | 120 | 37 | 16 | 1 | 83 |
| `native` | 52 | 12 | 12 | 0 | 2 |
| `python` | 2 | 2 | 2 | 0 | 2 |
| root config (5 `vitest.*/tsdown.config.ts`) | 5 | 5 | — | 0 | 5 |

### 5.4 Conclusions

- The static layer is **the only main plate**: 58,031 / 58,343 = **99.47%** of the edges come from tsc semantic resolution, with a single auditable resolution method (`resolve_method=tsc_checker` on 100%).
- Resolution capability is not the bottleneck: `tsc_resolved_rate_excl_external` at the `combined` tier = **97.2842%** (§10.1), and the 8,959 unresolved records are classified into four classes and five buckets (§10.4).
- The static layer's boundary lies in three call classes — declarative, event-style, dynamic-key: the 193 runtime-exclusive edges and the 119 graft edges are the shadows of those three (§11).

---

## 6. The dynamic layer (runtime instrumentation)

> **This layer's nature is the same as ACD's D layer**: instrumentation covers only **the current Node process**. ⇒ when the real execution surface of an entry lives in a child process or a host, the loader cannot inject — that is a **collection boundary**, not a tooling defect.

### 6.1 Data `[measured]`

| Item | Value | Data source |
|:--|--:|:--|
| Runtime records ingested | **4,889** | `s14.runtime_edges_in` = `meta.s14_runtime_merged` |
| Accumulated hit count (sum of `hits`) | 47,198 | `s14.counts.runtime_hits_total` |
| Filtered: anonymous callers | 169 | `s14.filtered_by_kind.anonymous_caller` |
| Filtered: non-product trees | 651 | `s14.filtered_by_kind.non_product` |
| Container mismatch (traced, no edges lost) | 212 | `s14.container_mismatch_total` |
| Runtime-side self-loop records | 26 (16 sites: 13 true recursion / 3 undetermined / 0 dropped) | `self_loop.runtime` |
| **New edges ingested** | **193** | `summary.sources0.runtime` |
| Runtime test edges | **0** | `s14.runtime_test_edges` |

> **The caliber meaning of `runtime_test_edges=0`**: every call captured by D-full lands in the product tree (the sampling entry is vitest D-full, but after `prod_scope` filtering no test-tree edges remain) — **this is not "tests did not run", it is "test-surface calls were removed by criterion 1 in §2.9"**. 🚫 Reading it backwards as "no test calls were captured".

### 6.2 The real surface of the eight entries (`a1_d1.json`) `[cited]`

> **Artifact anchor**: ``a1_d1.json` (build-side evidence, not distributed)` (11,584 B / md5 **`B193035385D21B5261A1CF8B42A93571`**)
> ⚠️ **Generation statement (mandatory)**: this package was built on the **12-05 old graph generation (63,544 edges)**; its denominator 25,921 is **a different generation** from this report's anchor 58,343. ⇒ this chapter cites only its **entry-surface structure and failure classes**, and 🚫 its denominator/coverage is not computed against this graph.

| Entry | Instrumented | `seed_nodes` | `reachable_src_graph` | `reachable_all` | Closure files |
|:--|:--:|--:|--:|--:|--:|
| **tests** (vitest D-full) | ✅ **yes** | 12,279 | 5,891 | 18,170 | — |
| e2e (`vitest.e2e`) | ❌ | 2 | 1 | 2 | 5 |
| cli (`apps/cli/src/bin.ts`) | ✅ **collected** (413 records, §6.3) | 658 | 696 | 696 | 76 |
| desktop (`apps/desktop`) | ❌ | 1,960 | 1,963 | 1,963 | 230 |
| **desktop-host** | ✅ **collected** (288 records, §6.3) | 3,729 | **15,832** | 26,957 | 370 |
| web | ❌ | 1,336 | 1,337 | 1,337 | 243 |
| **mcp** | ❌ | 1,384 | **14,480** | 25,605 | 139 |
| **sdk** | ❌ | 4,139 | **16,078** | 27,203 | 403 |

> **Structural fact (rewritten per package 6 measurements)**: **all 8 entries were actually instrumented**, and **3 of them produced records** — tests 4,889 (the only source of runtime edges in this graph), cli 413, desktop-host 288; the remaining 5 are attributed through four failure classes (`TOOLING_GAP` empty). ⇒ the `Instrumented` column above is `a1_d1.json`'s **pre-collection state**; cli / desktop-host were superseded by §6.3. **Only the tests batch entered this graph** (cli / desktop-host's 701 records are a separate batch and were not merged; their net new pairs are 27, see §6.3).
> Also: `reachable_src_graph` is **static reachability** (15,832 / 16,078 / 14,480), not a surface that ran. ⇒ static reachability ≠ executable surface.

### 6.3 Negative results from five entries (`package 6`) `[cited]`

> **Artifact anchors**: `five_entries_gate.json` (2,634 B / md5 **`3BDE5487A079169EB75B79E161E39100`**) ｜ `five_entries_failure_class.json` (6,065 B / md5 **`755245B93E2E17CC75344A8256BB5104`**)

| Entry | Records | 5-tuple `t5` | **Net new pairs** |
|:--|--:|--:|--:|
| sdk | 27 | 6 | **0** |
| mcp | 19 | 4 | **0** |
| desktop | 19 | 4 | **0** |
| web | 2 | 2 | **1** |
| e2e | 0 | 0 | **0** |
| cli | 413 | 194 | **13** |
| desktop-host | 288 | 127 | **14** |
| **five entries total** | | **8** | **1** |
| **six entries total** | | **208** | **20** (union 2,954 vs gate 3,034, difference **−80**) |

> **Verdict `[cited]`**: `verdict=EXTRAPOLATION_STANDS` — the six entries net **20** pairs, far below the 1,000 gate. **The honest expectation was written as +30~+60; actual was 1.**

### 6.4 The four failure classes and mechanism proof `[cited]`

| Class | Entries | Evidence |
|:--|:--|:--|
| **`INSTRUMENTATION_BOUNDARY`** | sdk / mcp / e2e | sdk runs inside a `spawn`ed `dsh --profile sdk` child process; mcp is a Cordis plugin that never executes `apply` without a host `ctx`; e2e's worker `spawn`s a real Loader tree the instrumentation cannot enter |
| **`ENVIRONMENT_MISSING`** | desktop / web | desktop lacks `node_modules/electron` (after stubbing, import-time `Cannot read properties of undefined (reading 'getVersion')`); web under a fake DOM hits `this.card.append is not a function` |
| **`PRECONDITION_FAILED`** | e2e | running the same test bare also exits 1 (30.3 s); the `runLoaderSmoke` child process exits ≠0 |
| **`TOOLING_GAP`** | — | **empty this round** (cli/desktop-host segments both `error_files=0`) |

**Mechanism proof (the instrumentation chain itself works — instrumentation is not broken)** `[cited]`

| Entry | Instrumented modules | Raw sites | tag | `error_files` | Relocation rate |
|:--|--:|--:|--:|--:|--:|
| cli | 899 | 43,067 | 434 | **0** | **0.993711** |
| desktop-host | 893 | 17,469 | — | — | **1.0** |

### 6.5 Boundary conclusions and extrapolation ceiling

- **Transferable conclusion**: the **incremental ceiling of instrumentation coverage is set by "how many entries can be launched as independent processes", not by "how many entries exist"**. **Apart from the tests baseline**, only 2 of the 8 entries (cli / desktop-host) are Node processes that can run standalone — and those 2 already contributed 27 of the 27 pairs (13 + 14).
- **Extrapolation ceiling `[cited]`**: even if all five entries were fully engineered, the expected addition is **≈30 pairs** (33,859 × 0.88‰), **still far below the 1,000 gate** ⇒ no further investment in the runtime layer; covering those entries is a new project ("bring hosts / install trees / browsers into the collection environment").
- **Engineering cost**: inject `--import` + profile sdk into `spawn` (1–2 days, ≈14 pairs); load the real host plot (0.5–1 day, ≈13 pairs); install the Electron tree/GUI (1–2 days, ≈2 pairs); a real browser (2–3 days, ≈1 pair); loader injection into workers (1–2 days, ≈0 pairs). Total **2–3 days**.
- **Not-doing ruling `[cited]`**: `P-C-不做及理由-环境补齐-待并入.md` (3,274 B) — scheduling judged on 2026-12-05 13:40 that "no environment-completion ticket shall be opened", on three grounds (patching would not change the conclusion + priority + it is a marginal attempt rather than an omission).

---

## 7. The registry edge layer (graft) `[measured]`

| Item | Value | Data source |
|:--|--:|:--|
| Candidates (`candidates`) | **126** | `reg_graft.candidates` |
| Declared edges (`declared_edges`) | 121 | `reg_graft.declared_edges` |
| **Applied (`applied`)** | **119** | `reg_graft.applied` = in-graph count of `source=static-reg` (C13 PASS) |
| Removed by prod_scope | 2 | `reg_graft.excluded_by_prod_scope` |
| Duplicate of existing edges (`skipped_existing`) | 0 | same |
| Input file md5 | `E12808DF38C40C46DAC2EADAA658C1FF` | `reg_graft.input_md5` (`input_md5_source=computed`) |
| Edge type | `registry_dependency` | same |

**The 126 → 121 → 119 segments** `[measured]`:

| Segment | Computation | Value |
|:--|:--|--:|
| ① candidates | — | 126 |
| ② manual adjudication removals | ① − 4 (`class_method_binding` field-declaration false edges) − 1 (self-loop collapse) | 121 |
| ③ prod_scope removal | ② − 2 (either endpoint on a blocklist) | **119** |

> **Provenance strength**: `reg_graft.provenance.note` records "126 candidates, **100% manually adjudicated** (internal ticket number omitted)", with source files `a126_s4.json` (141,383 B / md5 `A830845AB99F1DECD4A0CA12E443C414`) and `edges_ts.merged.json` (26,592,343 B / md5 `6BCFF8CB18068AD1EE727B75092034E9`). ⇒ **this is the only block of edges in the graph that is "100% human-adjudicated"**, and the only declarative dependency source.

---

## 8. Two-class self-loops (`canon-2.9/v1.24`) `[measured]`

> **Rule**: for `static`/`runtime` edges whose call site lies **inside the callee's function body** → true recursion, **kept**; **outside the body / JSX / `registry_dependency` same-symbol collapse** → false positive, **dropped**. Implementation: `channel/semantic/self_loop.py`, switch `MINGJIAN_SEMANTIC_SELF_LOOP` enabled by default.

### 8.1 The four classes

| Class | Volume | Handling |
|:--|--:|:--|
| `true_recursion` | **132** | **kept** (in-graph self-loop edges = 132, C5 PASS) |
| `false_positive_collapse` (same-symbol collapse) | **10** | dropped |
| `false_positive_jsx` (JSX self-referential render) | **8** | dropped |
| `undetermined` | **0** | — |
| **Total** | **150** = `edges_before` | 150 = 132 + 18 (C5b/C5c PASS) |

### 8.2 Two root causes `[measured]`

| Root cause | Mechanism | Evidence |
|:--|:--|:--|
| **Same-symbol collapse** | `sym_id` contains only `(file, fn, container, name)`, so **several same-name declarations in one file → one ID** ⇒ a cross-declaration call is read as "calling itself" | all 10 samples state in their `why` field "call@N is not inside def@M (`X` body [a,b]); the same file has 2 bodies with that name"; `resolver.ts` has one name in 2 places, `service.spec.ts` in **10 places** |
| **JSX self-referential render** | `<Component/>` is scheduled by the framework per element, **not a function-level self-call** | all 8 samples have `call_kind=jsx` with the call site inside the component body (e.g. `CatalogRows` body [246,461], call@438) |

> **All 18 removals are individually inspectable**: the full `self_loop.dropped_keys` carries a `why` (C5d PASS, 18 = 18).

### 8.3 Runtime-side self-loops (rework traces, must be stated alongside) `[measured]`

| Caliber | Volume | Distribution |
|:--|--:|:--|
| **Record level** | 26 | `true_recursion` 20 / `undetermined` 6 |
| **Site level** (21 keys deduplicated) | 16 | 13 / 3 |
| Dropped | **0** | — |

> **Why record level 26 ≠ site level 16**: the same site was aggregated and hit several times by D-full, and `hits` counted each time. **Both calibers are traced, 🚫 never only one** (the same discipline as the comments in `dmerge.py`).
> **The caliber of `undetermined`**: kept only when "cannot be decided" (`28d53fe…`-type samples whose source body cannot be located at runtime), which **does not conflict** with criterion 4's "outside body / JSX / collapse → drop".

---

## 9. Production boundary (`prod_scope`, `canon-2.9/v1.22`)

### 9.1 The five rule classes

| Rule | Criterion |
|:--|:--|
| `tests_fixtures` | **substring**: the `tests/fixtures/` directory plus same-named files `tests/fixtures.*` |
| `snapshots` | path segment `snapshots/` |
| `scripts` | path segment `scripts/` |
| `vendor_build_lib` | `vendor/*/lib/` |
| `dir_dist_lib_build` | any path segment equal to `dist`/`lib`/`build` |

> Switch `MINGJIAN_SEMANTIC_PROD_SCOPE`, enabled by default. ⇒ **this caliber is "removal before writing", not "query-time filtering"**: removed edges are not in the graph at all (unlike criterion 1b, which deletes nothing).

### 9.2 Removal volume `[measured]`

| Item | Value | Data source |
|:--|--:|:--|
| `excluded_static_edges` | **5,497** | `prod_scope.excluded_static_edges` |
| Per-class sum | 5,498 = 4,683 `scripts` + 273 `snapshots` + 542 `tests_fixtures` | `excluded_per_class` |
| Why the difference of 1 | **one edge hits two rules of the same class** (the `tests/fixtures` substring test overlaps the segment test) | C7 PASS (5,498 − 1 = 5,497) |
| `excluded_runtime_edges` | **651** | `prod_scope.excluded_runtime_edges` |
| Relation to segment ③'s 5,547 | **5,547 = 5,495 (static, old baseline) + 50 (runtime-only) + 2 (static-reg)** — the edge-level decomposition after the `重建剔除` R1 correction (gate D19/D20 asserts this identity and forbids `5,495+651+2`); the 5,497 above is the **recomputed value on the v1.25 rebuild**. 🚫 5,495 and 5,497 must not be subtracted, and 5,547 must not be written as `5,497+50` | construction report R1 / `13_canon_gate.py` D19–D22 |

> 🔴 **`excluded_static_edges` and the `excluded_per_class` sum differ by 1 — a known, located caliber overlap, not a counting error**. 🚫 Pointing at 5,497 vs 5,498 as "the report is wrong".

### 9.3 `test_side` (criterion 1b, derived · no deletion) `[measured]`

| Bucket | Edges | Definition |
|:--|--:|:--|
| `src` (**product-source edges**) | **32,559** | neither endpoint in the test tree (segment ∈ `tests`/`__tests__`/`test`, or filename `.(spec\|test\|e2e).tsx?`) |
| `test` | 25,784 | either endpoint in the test tree |
| Total | **58,343** | C8 PASS |

> **The two side calibers 🚫 must not substitute for each other**:
> - `test_side` (criterion 1b) = **test-tree sidedness**, used for "product-source edges 32,559";
> - `caller_side` (matcher ecosystem) = `src` 31,807 / `test` 26,203 / `other` 333, decided by `fixtures/`/`benchmarks/` directories and `.spec.` filename substrings.
> ⇒ the two `src` counts differ on the same graph (32,559 vs 31,807) — **not a contradiction, but two rulers** (docs/caliber.md §2.1 (criterion 1b) expressly forbids "🚫 substituting `caller_side` for 1b").

---

## 10. The three semantic-track metrics and explicit unknowns

> **Ruler declaration**: all numbers in this chapter belong to **ruler ② (semantic track, site caliber)**. 🚫 Do not divide them by the edge calibers of chapters 3/4.
> **Anchor**: `metrics.json` `BFA548164B888243C652CA54E3601992` / `generated_at 2026-12-06T00:27:43+0800`.

### 10.1 `tsc_resolved_rate` (resolution rate · denominator excludes external · tiering mandatory) `[measured]`

| Tier | `attempted` | `resolved_in_repo` | `external` | `unresolved` | **`tsc_resolved_rate`** | Denominator (`attempted − external`) |
|:--|--:|--:|--:|--:|--:|--:|
| `shard` | 129,385 | 61,274 | 67,799 | 312 | **99.4934%** | 61,586 |
| `loose` | 824,278 | 259,648 | 555,983 | 8,647 | **96.7771%** | 268,295 |
| `combined` | **953,663** | **320,922** | **623,782** | **8,959** | **97.2842%** | 329,881 |

**Three-tier closure (C11 all PASS)**

- `shard`: 129,385 = 61,274 + 67,799 + 312 + **0**
- `loose`: 824,278 = 259,648 + 555,983 + 8,647 + **0**
- `combined`: 953,663 = 320,922 + 623,782 + 8,959 + **0** (`ambiguous` is always 0, see 10.1.1)

**Gate-1 verdict `[measured]`**: `shard 99.4934% ≥ 95%` ∧ `loose 96.7771% ≥ 95%` ⇒ **each tier passes on its own**. 🚫 Passing at `combined` may not be substituted (docs/caliber.md §3 makes this explicit).

#### 10.1.1 `ambiguous` being always 0 is structural

tsc's symbol binding is **deterministic**: a call site either binds to a unique declaration or lands in `external`/`unresolved`; **the state "pick one among same-name candidates" does not exist at compiler level**. ⇒ the old name-level metric `G1b` (the `ambiguous` rate) **does not apply to this graph**; `not_measured ≠ meets the bar` (docs/caliber.md §3).

### 10.2 `edge_evidence_rate` (edge evidence completeness · a mechanical item) `[measured]`

- **Definition**: edges carrying `caller_file:line` **and** `callee_file:line` ÷ total edges.
- **Current value**: **100.00%** (58,343 / 58,343) — recomputed per edge, C9 PASS.
- 🔴 **Mechanical 100% ≠ semantically correct**: this metric only proves "the location fields are complete", **not "semantic identity"**. Semantic correctness requires a separate oracle with stratified sampling (**not done in full; a 30-edge endpoint-level plus a 60-edge existence-level spot check exist**, see §12.3 item 1).

### 10.3 `external_share` (external share · three tiers side by side) `[measured]`

| Tier | `external_share` (shadow included) | **External-included version** (`tsc_resolved_rate_incl_external`) |
|:--|--:|--:|
| `shard` | 52.4010% | 47.3579% |
| `loose` | **67.4509%** | 31.5001% |
| `combined` | **65.4091%** | 33.6515% |

**`external_kind` composition (combined)** `[measured]`: `third_party 412,099` / `lib 162,885` / `node_builtin 48,798` = 623,782.

> 🔴 **Shadow-excluded version = N/A (docs/caliber.md §3)**: `shadows/shadows.jsonl` records rule-aggregated hit counts with no site keys ⇒ under the collapsed caliber it cannot be turned into site counts, and `(external − shadow)` would be a cross-caliber subtraction. ⇒ **this report publishes only the shadow-included version** and declares N/A here (🚫 publishing one version without declaring it).
>
> **The correct reading of an external share of 65.41%**: it means "two thirds of the call sites in this monorepo land inside third-party packages or node built-ins" — not "weak resolution capability". Likewise 🚫 do not use 65.41% to infer quality.

### 10.4 Unknowns made explicit: the four classes and five buckets of `unresolved` `[cited]`

> **Artifact anchor**: ``unresolved_breakdown.json` (build-side evidence, not distributed)` (1,155 B / 12-05 02:04, `lines=953,663` **digit-for-digit identical to this generation's site count** ⇒ usable for this generation)
> **Artifact anchor**: ``ndecl_classified.json` (build-side evidence, not distributed)` (14,378 B / 12-05 03:17, `total=8,352`, `bucket_sum_check=true`)

**Four classes (total 8,959 = `layers.combined.unresolved`)**

| Class | Volume | Meaning |
|:--|--:|:--|
| `no_declaration` | **8,352** (93.2%) | the target symbol has no declaration in tsc's view (no `.d.ts`, no third-party types) |
| `dynamic_key` | 551 | computed property key `obj[expr]()` |
| `import_specifier_no_decl` | 55 | the import specifier itself has no matching declaration |
| `require_inline_no_decl` | 1 | an inline `require()` with no declaration |

**The `no_declaration` five buckets (total 8,352)**

| Bucket | Volume | Share |
|:--|--:|--:|
| `stdlib_type_member` (member names whose receiver type degraded to `any`) | **7,086** | 84.8% |
| `external_type_member` (third-party type members) | 92 | 1.1% |
| `builtin_global` (built-in globals `Promise`/`JSON`/`console`…) | 590 | 7.1% |
| `bare_identifier_no_type` (bare identifier, untyped) | 237 | 2.8% |
| `repo_type_member_no_decl` (**in-repo type members with no declaration**) | **347** | 4.2% |

> **The five buckets are a coarse split; a seven-bucket second-level split also exists (a refinement, not a conflict)**: `stdlib_type_member` 7,086 = `stdlib_type_member` **122** + `any_receiver_member` **6,964**; `builtin_global` 590 = `builtin_global` **47** + `dynamic_import_expr` **543**; the other three buckets keep the same values (92 / 237 / 347), and both sum to 8,352 (`ndecl_final.json`, row-by-row `bucket` / `bucket2` cross-walk). ⇒ the bucket name `stdlib_type_member` is really a **mixed bucket** (only 122 are true stdlib members); 🚫 do not read it as 7,086 stdlib calls.

> **Value ranking of the five buckets**: `stdlib_type_member` 7,086 + `builtin_global` 590 = 7,676 (**91.9%**) is noise that is **structurally not meant to be resolved by name** (degraded-`any` member names / built-in globals), not "resolution failure". The one genuinely fixable item is **`repo_type_member_no_decl` 347 (4.2%)** — in-repo type members missing declarations, a real gap.
>
> **By side × extension (`side_bucket` excerpt)**: `test|stdlib_type_member 4,929` is the largest cell — **the test surface accounts for six tenths of the noise**, consistent with a repo shape that is test-heavy with scattered assertions.
>
> 🔴 **Citation discipline**: citing any `unresolved` total **requires listing the four classes and five buckets alongside**; 🚫 saying "8,959 resolution failures" (91.9% of it is structural noise).

---

## 11. Attribution summary `[measured]`

| Phenomenon | Value | Attribution | Handling / registration |
|:--|--:|:--|:--|
| Static-exclusive edges 55,753 | 95.6% | the base plate of tsc semantic resolution | — |
| Dynamic-exclusive edges 193 | 0.33% | the three classes static cannot reach: dynamic keys, host injection, anonymous containers | no further entries (§6.5) |
| Registry-exclusive 119 | 0.20% | declarative registration (no call statement) | 100% human-adjudicated (§7) |
| Cross-confirmed 2,278 | 3.90% | runtime hits on static keys | evidence level promoted to runtime |
| Self-loop false positives 18 | — | 10 same-symbol collapse + 8 JSX self-reference | dropped, rule v1.24 |
| Production-boundary removal 5,497 | 8.6% of the original graph | the five blocklists (scripts 4,683 dominant) | removed before writing |
| `unresolved` 8,959 | — | 91.9% structural noise (any member names + built-in globals) | real gap is 347 |
| Anonymous bucket 16,117 edges | 27.6% | anonymous callers collapsed in `sym_id` | open (§12.3-3) |
| D-layer unreached 22,801 | 88.0% of 25,921 | three-level gap (4,867/9,597/8,337) | another generation's graph, see §13 |

---

## 12. Boundary statements

### 12.1 Boundaries / current ceilings per layer

| Layer | What it achieved | Ceiling / boundary |
|:--|:--|:--|
| **Static (tsc)** | 58,031 edges, resolution rate 97.2842%, every edge carries a location | declarative/event-style/dynamic-key calls invisible (193 + 119 edges); semantic correctness **not done in full** (30-edge endpoint + 60-edge existence-level, §12.3 item 1) |
| **Runtime** | 4,889 records → 2,471 hits → 193 additions | hears only the current Node process; 7/8 entries not instrumentable (§6.2/6.3) |
| **Registry edges** | 126 candidates → 119 applied, 100% human-adjudicated | covers only "already registered" relations; unregistered ones are absent |
| **Self-loops** | 150 → 132, all 18 carry a `why` | the `undetermined` retention policy (not dropped) |
| **Production boundary** | 5 rule classes, 5,497 removed before writing | the 542 `tests/fixtures` edges were **not reviewed by eye one by one** (classified and counted only) |

### 12.2 Known boundaries (not defects)

| # | Boundary | Note |
|:--:|:--|:--|
| 1 | **No semantic oracle (in full)** | mechanical evidence 100% ≠ semantically correct. This graph did **no full** tsc-oracle stratified sampling plus manual review (the X single-caliber required by docs/caliber.md §5 boundary item 1); only a 30-edge endpoint-level plus a 60-edge existence-level spot check exists (0 false edges, §12.3 item 1), which **is not precision**. 🚫 No "100% precision" claim may rest on it. |
| 2 | **`meta.git_dirty=true`** | HEAD is an empty commit (0 files), so `source_commit` only reaches the "empty tree" layer; input uniqueness is carried by `input_fingerprint.json` (`content_fp.mismatch=0`) |
| 3 | **Anonymous bucket, 16,117 edges** | topology pollution; edge set and locations unaffected (§3.4) |
| 4 | **`Σcall_site_count` 1,166,249 ≠ 953,663 sites** | the 212,586 difference between two calibers is not attributed item by item (§5.2) |
| 5 | **`excluded_per_class` sums to 5,498 ≠ 5,497** | one edge double-hits, not a counting error (§9.2) |
| 6 | **`external_share` shadow-excluded = N/A** | the denominator has no site keys, not recomputable (§10.3) |
| 7 | **`G1b` (ambiguous rate) does not apply** | structurally always 0 at compiler level; `not_measured ≠ meets the bar` |
| 8 | **The "reachable surface" of 7/8 entries is static reachability** | `reachable_src_graph` ≠ execution surface |
| 9 | **The runtime trace is not bound to a commit** | `dfull_run.json` carries only `task/elapsed_s/scope/instrumented`, missing `source_commit` / `inputs_md5` / `instrument_version` ⇒ **the 193 runtime edges can only be tagged `[G-runtime-12-01 D-full]` and must not be called "results of the current code"** (staleness undecidable). A collection-side metadata gap, not a wrong edge |
| 10 | **`callee` untagged on 26,989 sites (23.71%)** | of the 113,833 raw sites, the 26,989 `callee=null` ones **enter no closed form**; runtime collection completeness is discounted accordingly (this number comes from another collection-side artifact `[cited]`, not shipped) |
| 11 | **D-full had 114 failing test files (558 cases)** | executed but unfinished, so their runtime edges may be missing and were not reconciled file by file ⇒ **4,889 is the record count of "the part that finished", not of "everything that should run"** (`[cited]`, not shipped) |

### 12.3 Open items (no estimated values filled in)

| # | Item | Status | Owner side |
|:--:|:--|:--|:--|
| 1 | Semantic oracle stratified sampling (≥20 edges per shape + manual review) | **partial**: 30 edges at endpoint level (10 per stratum, all endpoints matched) + 60 edges at existence level (20 per stratum, each traced back to one call expression, 60/60, 0 false edges; one-sided 95% upper bound 5%); full-graph precision still unmeasured; tables in [`oracle-sample-30.md`](../docs/verification/2026-12-08/oracle-sample-30.md) and [`oracle-sample-60-existence.md`](../docs/verification/2026-12-08/oracle-sample-60-existence.md) | graph quality |
| 2 | Location-level IDs for anonymous call sites (split the `<anonymous:collapsed>` bucket) | **not done** | library pipeline |
| 3 | Attribution of the `Σcall_site_count` vs site-count gap | **not done** (both ends now ship: 1,166,249 in-graph / 953,663 in the snapshot, gap 212,586; per-edge attribution still missing) | library pipeline |
| 4 | Engineering the 7 entries (Electron / browser / host loading) | **ruled out** (see §6.5) | collection environment |
| 5 | Reviewing the 542 `tests/fixtures` edges by eye | **classified and counted only** | graph quality |
| 6 | Recomputing the D-layer denominator on this generation (currently 25,921, an old generation) | **not done** | collection side |
| 7 | Public-facing report (comparisons and wording) | **separate document**, detached from this one | public |
| 8 | Coverage of isolated functions (graph nodes vs source-side declarations) | **not done** (the source-side declaration table is not shipped and cannot be recomputed, so no number is given) | graph quality |

### 12.4 Quality assurance

**① Forward: all criteria green** `[measured]`

The internal complete criteria set is **29 items**: `TOTAL 29 / PASS 29 / FAIL 0` (in a single run).

> **23 of them are recomputable inside this repository** (`scripts/verify_graph.py`; 21 when reading the zip, with the two file-level anchor checks handled by `get_graph.py`).
> The **6 items not in the repository** = `C1c` (same-batch timestamps, needs `metrics.json`), `C7` (prod_scope removal volume, needs the 63,907-edge generation before removal), `C11 × 3` (three-tier semantic-track closure, needs `metrics.json`), `C15` (cross-generation key-set reconciliation, needs the g6 graph).
> The inputs for those 6 are **not distributed with the repository or the release** ⇒ readers cannot recompute them, and **this report declares that here and does not count them as "verified"**.
> Exception inside the exception: for the **`combined` tier of `C11`**, the closure now ships as a snapshot, [`data/build_side/calls_recount.json`](../data/build_side/calls_recount.json) (954 B, md5 `35DB8BDD…`), so `external + resolved_in_repo + unresolved = lines` and the ratio can be checked on the spot; the `shard` / `loose` tiers and the counts themselves still do not ship.

**② Reverse: the criteria can fail** `[measured]`

Pointing the same assertion set in `scripts/verify_graph.py` at the **g1 old graph** (`4A127B29` / 63,786 edges):

| Result | Items |
|:--|:--|
| **13 items red** | `V01`/`V01b` (anchor md5 and bytes), `V02` (edge count), `V03`–`V05` (three-source ledger), `V11`–`V14` (four self-loop items), `V20`/`V21` (side split), `V22` (registry edges) |
| **10 still green** | `V06` (three sources sum, which the old graph also closes), `V07`–`V10` (the old graph carries its own `s14`, so the four fusion forms still close), `V15`–`V18` (four invariants), `V19` (`Σcall_site_count = S_c`, the old graph has the fields) |

> **The two natures behind those 10 "still green" items must be read separately**:
> - `V06`/`V07`–`V10`/`V19` are **closed forms** — as long as a graph came out of the same write logic they should close, and they stay green across generations. ⇒ they prove "the pipeline is stable", not "this generation is correct".
> - `V15`–`V18` are **structural invariants** (dangling / key consistency / evidence completeness / `source ∈ sources`), true across generations, with **no discriminating power** ⇒ they form a separate `INV` group, validated on **all 7 generations** (next item).
>
> **The discriminating power is carried by those 13 items**: they bind concrete values of the current graph and go red on the old one. This is "a counterexample is part of the criteria" made concrete (docs/caliber.md §10).
> **A negative case also ships with the graph and needs no old package**: `python scripts/verify_graph.py --mutate edge|split|position` takes the edge table out of the release package unchanged, alters exactly one field, and goes red on **5 / 3 / 1** items (`V02·V03·V07·V19·V21` / `V03·V04·V18` / `V17`) — **red is a pass**; real output in `docs/verification/2026-12-08/verify_graph_negative.txt`.
> The internal complete set (29 items, numbered C*) measured 11 red in the negative case — a different numbering system with broader coverage (including the 6 items that need build-side artifacts), **the two figures do not contradict each other**.

**③ Invariants: 7 generations × 4 items = 28/28 all green** `[measured]`

| Generation | Edges | Dangling callers | Edge key vs in-edge sym | Missing evidence fields | `source ∉ sources` |
|:--|--:|--:|--:|--:|--:|
| g1 (63,786) | 63,786 | **0** | **0** | **0** | **0** |
| g2 (63,907) | 63,907 | **0** | **0** | **0** | **0** |
| g3 (58,360) | 58,360 | **0** | **0** | **0** | **0** |
| g4 (58,360) | 58,360 | **0** | **0** | **0** | **0** |
| g5 (58,343) | 58,343 | **0** | **0** | **0** | **0** |
| g6 (58,343) | 58,343 | **0** | **0** | **0** | **0** |
| g7 (58,343) | 58,343 | **0** | **0** | **0** | **0** |

> ⇒ the four invariants hold **28/28 across 7 generations**: dangling never appears, edge keys never mismatch in-edge syms, evidence fields are never missing, `source` is always inside `sources`. **This is evidence that "the ID scheme and the write logic are stable across generations"**, more persuasive than a single generation's PASS.
>
> **Why list them separately**: their correctness **does not change with the generation** (they are structural properties of the write logic), so they **cannot** be validated by "goes red on an old graph" — that they stay green on the old graph is exactly the proof of "no discriminating power". The 13 discriminating items are in the table above.

### 12.5 The report's internal closure criteria C1–C15 (29 items in total)

> **Nature of the criteria**: all are **executable, single-sourced, with pinned expected values**. Groups = A anchors and closure / B consistency / C gaps and sources / D semantic track / E generations.

| Group | ID | Criterion | Expected | Measured |
|:--:|:--:|:--|:--|--:|
| A | **C1** | graph md5 = `metrics.graph.md5` | `D81BA643…` | ✅ |
| A | **C1b** | file byte size | 28,159,090 | ✅ |
| A | **C1c** | `generated_at` same batch as metrics (same minute) | `2026-12-06T00:27` | ✅ |
| A | **C2** | recomputed per edge = `summary.edge_count` | ≥58,343 | ✅ |
| A | **C3** | `static+runtime+static-reg` = total edges | 58,343 | ✅ |
| A | **C3.static / C3.runtime / C3.static-reg** | `summary.sources0[<source>]` matches per-edge counts | 58,031 / 193 / 119 | ✅✅✅ |
| A | **C4** | `s14.static_edges + edges_added` = total edges | 58,343 | ✅ |
| A | **C4b** | `static_only + overlap = static_edges` | 58,150 | ✅ |
| A | **C4c** | edges whose `sources` contain runtime = overlap + only | 2,471 | ✅ |
| B | **C5** | in-graph self-loop edge count = `self_loop.kept` | 132 | ✅ |
| B | **C5b** | `edges_before = kept + dropped` | 150 | ✅ |
| B | **C5c** | `dropped = collapse + jsx` | 18 | ✅ |
| B | **C5d** | `len(dropped_keys) = dropped` | 18 | ✅ |
| B | **C6** (invariant) | count of `caller_sym ∉ keys()` | 0 | ✅ |
| B | **C6b** (invariant) | count of edge keys inconsistent with in-edge syms | 0 | ✅ |
| B | **C8** | `test_side src+test` = total edges | 58,343 | ✅ |
| B | **C8b** | `test_side=src` edge count (criterion 1b) | 32,559 | ✅ |
| C | **C7** | `excluded_static = Σper-class − 1 (overlap)` | 5,497 | ✅ |
| C | **C9** (invariant) | `caller_file:line ∧ callee_file:line` complete | 58,343 | ✅ |
| C | **C10** | `Σcall_site_count = s14.S_c_call_site_sum` | 1,166,249 | ✅ |
| C | **C12** | edges with `sources≥2` = `s14.overlap` | 2,278 | ✅ |
| C | **C13** | `source=static-reg` edge count = `reg_graft.applied` | 119 | ✅ |
| C | **C14** (invariant) | `source ∈ sources` | 0 violations | ✅ |
| D | **C11.shard / .loose / .combined** | `attempted = resolved+external+unresolved+ambiguous` | each of the three tiers | ✅✅✅ |
| E | **C15** | symmetric key-set difference before/after B′ | 0 | ✅ |

---

### 12.6 Reconciliation with the production-side v2.0 report (cross-document)

> **Context**: the build side keeps another same-generation final report (`追平ACD图报告-最终技术报告-20261205.md`, 847 lines / md5 `9DB8B1CC84EBCE35CB3FAD3EED0A4A3F`, **not distributed with this repo**), anchored at `97CD5EDE…` / 58,343 edges — the **same graph as this repo's `D81BA643…` / 58,343 edges, before and after desensitization**. Five items carry the same name but different wording. After re-checking each against the build-side **evidence archive** (`重建剔除-证据-20261205` / `G-R-证据-20261205`, neither shipped): two of them are **the same quantity at a different generation or granularity** (not errors — the decomposition is given in the table), and the other three need the caliber named when cited.

| # | Item | This repo (public desensitized version) | Production-side v2.0 | Handling |
|:--:|:--|:--|:--|:--|
| 1 | Graph anchor | `D81BA643E78D2C27873813ED3E893DA1` / 28,159,090 B | `97CD5EDEABD44DCAB712D25A950A5B92` / 28,159,245 B | same graph before/after desensitization, **edges unchanged item by item** (note at the end of §2.1); always name the version when citing |
| 2 | `prod_scope` static exclusions | **5,497** (current-slot `excluded_static_edges`, recomputed on the v1.25 rebuild; C7 PASS) | written as **5,495** (static removal on the old baseline 63,544 / 63,786) | **three quantities, not a contradiction**: `5,495` = old-baseline static removal; `5,547 = 5,495 + 50 + 2` = the g2→g3 edge-level total (fixed by gate D19/D20); `5,497` = recomputed on the current slot. 🚫 none of the three may be subtracted from or substituted for another (the earlier "differs by 2" reading is withdrawn) |
| 3 | Bucketing the 8,352 `no_declaration` sites | **5 buckets** (coarse split, `ndecl_classified.json`) | **7 buckets** (second-level split, `ndecl_final.json`, each row carrying `bucket` / `bucket2`) | **a refinement, not a conflict**: `122 + 6,964 = 7,086`, `47 + 543 = 590`, the other three buckets keep the same values (92 / 237 / 347), and both sum to 8,352. Name the granularity when citing either set; 🚫 do not read 7,086 as "7,086 stdlib calls" (only 122 truly are) |
| 4 | cli / desktop-host status | §6.2 in this version **now says** "collected (413 / 288 records)" | §5.1 says the same | aligned (§6.2 previously reused the pre-collection placeholder table) |
| 5 | Caller-side split | §9.3 `caller_side`: src 31,807 / test 26,203 / other 333 (whole graph 58,343) | §2: "static 58,031 = 32,305 + 25,726" | both call themselves "caller-side" yet use different bases (58,343 vs 58,031). **This repo uses only the §9.3 set**; name the caliber when citing |

> 🚫 **Forbidden**: ① subtracting or substituting any two of `5,495` (old baseline) / `5,497` (current slot) / `5,547` (three-part total); ② treating a 7-bucket sub-item and a 5-bucket item as independent calibers and comparing magnitudes (they are in a **containment** relation — only add/subtract to check); ③ substituting `32,305 / 25,726` for `31,807 / 26,203`. All three yield wrong conclusions.

---

## 13. gap_class distribution (D layer, another generation's artifact)

> 🔴 **Generation statement (mandatory; omitting it is a violation)**: the data in this chapter comes from `a1_d1.json` (**the 12-05 old graph generation**, whose denominator is based on the 63,544-edge graph); its **denominator 25,921** is **a different generation** from this report's anchor 58,343. ⇒ it serves only to describe **dynamic-layer capability and gap structure**; 🚫 do not subtract/divide it against this graph's edge count, 🚫 do not treat it as "this graph's coverage".

### 13.1 Denominator and closure

| Item | Value | Caliber |
|:--|--:|:--|
| **Denominator** (`denominator`) | **25,921** | static graph nodes ∩ src (G-S side split: `TEST_RE` path segments / `.test.`/`.spec.`/`.e2e.` filenames) |
| Target set (`target_set`) | 14,464 | `nt − GAP_UNREACHABLE` (no SIMD segment in TS; **not to be divided by ACD's 14,375**) |
| Non-test surface (`nt`) | 22,801 | `nt_no_inbound 5,099 + nt_with_inbound 17,702` |
| Touched (`touched`) | **3,120** | runtime records recomputed one by one with the same formula |
| `coverage` | **12.0366%** | 3,120 / 25,921 |

**One closed form** `[measured]`: **25,921 = 3,120 + 4,867 + 9,597 + 8,337** (denominator = touched + three-level gap, difference 0).

### 13.2 The three-level gap

| Class | Volume | Share | Definition |
|:--|--:|--:|:--|
| `GAP_UNEXECUTED` | **4,867** | 21.3% | reachable from the tests entry but not executed |
| `GAP_UNINSTRUMENTED` | **9,597** | 42.1% | reachable from non-test entries whose entry is not instrumented |
| `GAP_UNREACHABLE` | **8,337** | 36.6% | unreachable from any entry |

> **Priority**: `UNEXECUTED > UNINSTRUMENTED > UNREACHABLE` (the tests entry is instrumented and executed, so "not touched" is attributed to "not executed" first).
> **Order-swapped comparison** (`gap_class_alt_priority`): if "entry not instrumented" were ranked first, `UNEXECUTED` would collapse from 4,867 to **13** and `UNINSTRUMENTED` would rise from 9,597 to **14,451** — **the same function batch, two attributions**. ⇒ 🔴 **citing a gap count requires the priority criterion name**, otherwise the same number reads as two different conclusions.

### 13.3 Module-level breakdown (top 6 of 20)

| Module | Denominator | Touched | Unexecuted | Uninstrumented | Unreachable |
|:--|--:|--:|--:|--:|--:|
| `packages/client` | 6,124 | 646 | 1,837 | 1,727 | 1,914 |
| `packages/experimental` | 4,444 | 395 | 871 | 1,053 | 2,125 |
| `packages/api` | 1,597 | 102 | 133 | 666 | 696 |
| `apps/desktop` | 920 | 222 | 90 | 514 | 94 |
| `packages/session` | 899 | 238 | 137 | 221 | 303 |
| `packages/core` | 724 | 82 | 124 | 343 | 175 |

> **How to read it**: `packages/client` has both the largest denominator and the largest unreachable count (1,914) — **the runtime surface of UI components depends on host rendering, so neither static reachability nor execution gets there**; `apps/desktop` has the highest touched rate (24.1%) because it owns an independently executable process.
>
> 🔴 **The module table has a portion not assigned to any module (stated honestly)**: the 20 modules total `denom 19,942` and `touched 2,387`, differing from the overall 25,921 / 3,120 by **5,979 / 733** — i.e. roughly 23% of the denominator lies on paths "not assigned to the 20 modules". 🚫 Do not add the 20 items into a total; the two places are self-consistent inside `a1_d1.json` (`gap_sum_check=true`), and **the incompleteness of the module split is a known boundary of that package** (registered in §12.3-6).

---

## 14. The auditable chain

### 14.1 Recompute commands (each runnable)

> All 9 below run against the **release package**, no unzipping needed. `ZIP` denotes `release/dsh-ts-callgraph-d81ba643.zip`.

```powershell
$ZIP = 'release\dsh-ts-callgraph-d81ba643.zip'

# 0) fetch the graph + verify the release package md5 (expect a9f8078dcecae8521958d385b8de0c35)
python scripts/get_graph.py --check

# 1) graph member md5 (computed from inside the zip; expect D81BA643E78D2C27873813ED3E893DA1)
python -X utf8 -c "import zipfile,hashlib;z=zipfile.ZipFile(r'$ZIP');print(hashlib.md5(z.read('edges_ts.json')).hexdigest().upper())"

# 2) graph member bytes (expect 28159090)
python -X utf8 -c "import zipfile;z=zipfile.ZipFile(r'$ZIP');print(z.getinfo('edges_ts.json').file_size)"

# 3) edge count recomputed per edge (expect 58343)
python -X utf8 -c "import json,zipfile;d=json.loads(zipfile.ZipFile(r'$ZIP').read('edges_ts.json'));print(sum(len(v) for v in d['edges'].values()))"

# 4) source ledger (expect static 58031 / runtime 193 / static-reg 119)
python -X utf8 -c "import json,collections,zipfile;d=json.loads(zipfile.ZipFile(r'$ZIP').read('edges_ts.json'));print(collections.Counter(e['source'] for v in d['edges'].values() for e in v.values()))"

# 5) cross-confirmation (expect 2278)
python -X utf8 -c "import json,zipfile;d=json.loads(zipfile.ZipFile(r'$ZIP').read('edges_ts.json'));print(sum(1 for v in d['edges'].values() for e in v.values() if len(e['sources'])>=2))"

# 6) self-loops (expect 132)
python -X utf8 -c "import json,zipfile;d=json.loads(zipfile.ZipFile(r'$ZIP').read('edges_ts.json'));print(sum(1 for v in d['edges'].values() for e in v.values() if e['caller_sym']==e['callee_sym']))"

# 7) all criteria: 21 when reading the zip / 23 when reading a bare file, all expected PASS
python scripts/verify_graph.py

# 8) self-check: caller keys 14,879 / edges 58,343
python scripts/query.py --selfcheck

# 9) re-export the edge table: expect 58,343 rows (excluding the header)
python scripts/export_csv.py
```

> **Negative case (the criteria can fail)**: pointing the same assertion set at the old-generation graph g1 (`4A127B29…` / 63,786 edges) turns **13 items red**. g1 is a build-side historical artifact and **is not distributed**, so this negative case **cannot be run by a reader**; the measured result is recorded in [`VERIFICATION.md`](../VERIFICATION.md). **This is an explicit boundary and is not counted as "verified".**

### 14.2 The graph can be consumed edge by edge downstream (this repository provides no API)

The graph is not "a file that exists only for the report". Build-side there is also a **local read-only service** that ran a consumption chain over the same graph; that service and its workspace ID **are not distributed with the repository or the release**, and this section only registers the outcome:

- measured chain: `createDecoder → decodePhysicalHeader`, with `call_sites: ["packages/session/session-format-v1-to-v2/src/codec.ts:79"]`, `call_site_count: 8`, `evidence_level: tsc`, `resolve_method: tsc_checker`, `gap_class: HAS_INBOUND`;
- the same fields are **identical field by field** on `scripts/query.py --callees session-format-v1-to-v2/src/codec.ts` (readers can re-verify in the repository: see the commands in §14.1 and the "queries" section of [`README.md`](../README.md));
- the service reads exactly `edges_ts.json` from this package (same file, same graph anchor).

> **What this chain proves**: the graph can be consumed edge by edge by a third party — **each edge's call-site locations can be resolved one by one** (the `call_sites` array). ⇒ "the graph is an artifact" is not "the graph is a json file".

---

## 15. Glossary

| Term | Definition |
|:--|:--|
| **DSH** | DeepSeek Harness: the object this report maps (a pnpm workspace monorepo, MIT / Cordis plugin system). `DSH` is an abbreviation, not a different graph |
| **Production edge (criterion 1)** | an edge whose both endpoint file paths avoid the five non-product tree blocklists → **58,343** |
| **Product-source edge (criterion 1b)** | a production edge with `test_side=src` (neither endpoint in the test tree) → **32,559**; filtered at query time, nothing deleted |
| **Exclusive edge** | `sources` set size exactly 1 |
| **Cross-confirmed edge** | `sources` set size ≥2 (all `runtime+static` in this graph) |
| **Evidence level** | `runtime > tsc semantics > grammar > LLM inference`; this graph has no LLM layer |
| **`evidence_level`** | the strongest **source** tag, not a resolution method |
| **`resolve_method`** | resolution method: `tsc_checker` / `runtime_instrument` / `s4_rule_match` |
| **Two-class self-loops** | true recursion kept / outside-body·JSX·collapse dropped (`canon-2.9/v1.24`) |
| **Anonymous bucket** | the single `sym_id` `<anonymous:collapsed>` into which anonymous callers are collapsed (16,117 edges) |
| **site** | the syntax node of one call expression (span key v2b, six parts) |
| **edge** | the unique `(caller_sym, callee_sym)` pair; one edge may aggregate several sites |
| **Generation** | one md5 of the graph file; the 7 generations of this report are in §2.2 |

---

## 16. Gap register (estimated values are forbidden)

| # | Gap | Status | Needed? | Owner side |
|:--:|:--|:--|:--|:--|
| 1 | Semantic oracle sampling | **not done in full** (30-edge endpoint + 60-edge existence-level; tables in `docs/verification/2026-12-08/oracle-sample-30.md` and `oracle-sample-60-existence.md`) | **needed** (mandated by docs/caliber.md §5 boundary item 1) | graph quality |
| 2 | Anonymous bucket split | not done | needed (affects topology) | library pipeline |
| 3 | Attribution of the site/edge difference | not done | needed (caliber self-consistency) | library pipeline |
| 4 | Recompute the D layer on this generation | not done | needed (otherwise 25,921 is stale) | collection side |
| 5 | Engineering the 7 entries | **ruled out** | not needed (ceiling ≈30 pairs) | collection environment |
| 6 | Eyeballing the 542 `tests/fixtures` edges | classified only | optional | graph quality |
| 7 | Public-facing report | not written | **separate document** (this one must not go out directly) | public |

---

## Appendix A · Generation table

| Gen | md5 | Edges | Time | Key change |
|:--:|:--|--:|:--|:--|
| g1 | `4A127B29` | 63,786 | 12-02T04:28:50 | v1.1 report anchor (old) |
| g2 | `FDAE6952` | 63,907 | 12-02T04:28:50 | graft 121 ingested |
| g3 | `4AB9BB99` | 58,360 | 12-02T04:28:50 | prod_scope removed 5,547 |
| g4 | `7F2781EC` | 58,360 | 12-05T17:09:54 | pipeline rebuild (idempotent) |
| g5 | `F3F82089` | 58,343 | 12-05T19:10:44 | two-class self-loops −18/+1 |
| g6 | `38B0B2C7` | 58,343 | 12-05T19:58:37 | — |
| **g7** | **`D81BA643`** | **58,343** | **12-06T00:27:56** | **B′ backfill (0 edge-set difference)** |

## Appendix B · Audit ledger (cited external artifacts)

> Only item 1 is distributed inside the **release package**; the rest are build-side artifacts, **not distributed with the repository or the release**, and their md5 values are registered here solely to trace where the report's numbers come from.

| # | Artifact | Location | Size | md5 |
|:--:|:--|:--|--:|:--|
| 1 | **The graph itself** | `release/dsh-ts-callgraph-d81ba643.zip#edges_ts.json` | 28,159,090 B | `D81BA643E78D2C27873813ED3E893DA1` |
| 2 | Semantic-track metrics | build-side `metrics.json` (not distributed) | 769,849 B | `BFA548164B888243C652CA54E3601992` |
| 3 | Input fingerprint | build-side `input_fingerprint.json` (not distributed) | 81,214 B | `0CFE8C88D7C745E7A7F61D85D8F62E5C` |
| 4 | Eight-entry table | build-side `a1_d1.json` (not distributed) | 11,584 B | `B193035385D21B5261A1CF8B42A93571` |
| 5 | Five-entry gate | build-side `five_entries_gate.json` (not distributed) | 2,634 B | `3BDE5487A079169EB75B79E161E39100` |
| 6 | Failure classes | build-side `five_entries_failure_class.json` (not distributed) | 6,065 B | `755245B93E2E17CC75344A8256BB5104` |
| 7 | Not-doing ruling | build-side `P-C-不做及理由-环境补齐-待并入.md` (not distributed) | 3,274 B | — |
| 8 | unresolved four classes | build-side `unresolved_breakdown.json` (not distributed) | 1,155 B | — |
| 9 | no_decl five buckets | build-side `ndecl_classified.json` (not distributed) | 14,378 B | — |
| 10 | graft candidates | build-side `a126_s4.json` (not distributed) | 141,383 B | `A830845AB99F1DECD4A0CA12E443C414` |
| 11 | Pre-fusion graph | build-side `edges_ts.merged.json` (not distributed) | 26,592,343 B | `6BCFF8CB18068AD1EE727B75092034E9` |
| 12 | In-repo audit scripts | `scripts/{get_graph,verify_graph,query,export_csv}.py` | — | see [VERIFICATION.md](../VERIFICATION.md) |

## Appendix C · Audit artifacts: four internal JSONs ↔ three in-repo scripts

| Internal artifact (not distributed) | Content | In-repo equivalent |
|:--|:--|:--|
| `facts_edges.json` | full in-graph statistics (ledger / distribution / self-loops / fan-out / nodes) | `scripts/verify_graph.py` + `scripts/query.py --selfcheck` |
| `facts_extra.json` | module distribution / dynamic landing points / site buckets / invariants across generations | `scripts/verify_graph.py` (`SIDE`/`SITE`/`INV` groups) |
| `checks_chain.json` | 29 criteria + segment-by-segment reconciliation of the 7-generation chain | `scripts/verify_graph.py` (23 items; 6 depend on build-side artifacts) |
| `checks_negative.json` | the 13 negative-case results | recorded in [VERIFICATION.md](../VERIFICATION.md) (g1 not distributed) |

## Appendix D · The delivered call graph (ready to take away)

| Deliverable | Path | Scale | md5 |
|:--|:--|--:|:--|
| **Full edge table (CSV)** | `DSH-TS调用图-v1.0-edges.csv` (**inside the release package only**; in-repo, re-export with one command: `python scripts/export_csv.py --from-json`) | **58,343 rows / 11,669,487 B** (utf-8-sig, opens straight in Excel) | `DCDD8EA309E48C412321FAFCA9A88C3D` |
| **Boundary abstract (JSON)** | `summary.json` (abstract: **inside the release package only**; scale and ledger highlights also in §2 of this report and in `VERIFICATION.md`) | 3,255 B ｜ statistics + top-ten hotspots + caliber notes | `F4936D92D3F2D17BFF4BD53991011CA2` |
| **Evidence viewer (in repo)** | `viewer/dsh-viewer.html` (one file, double-click; four slices, 521 nodes / 641 edges, 1.49% / 1.10% of the full graph, not the whole graph) | 328,400 B | `33196D097CF89A04232A763654A9575E` |
| **Symbol-name table (in repo)** | `data/symbols.json` (`sym_id` → function name, 34,785 / 34,910 = 99.64%, backfilled from 953,663 build-side records) | 1,431,946 B | `5C466A39DC9DA304EC17D9BB82F8D918` |

**CSV fields (15 columns)**

| Column | Meaning |
|:--|:--|
| `caller_sym` / `callee_sym` | 16-char symbol ID (`sha1(file#fn#container#name)[:16]`) |
| `caller_file` / `caller_line` | **call-site location** (a real, resolvable `file:line`) |
| `callee_file` / `callee_line` | **callee declaration location** |
| `call_kind` | `call` / `new` / `jsx` / `decorator` / `super` / the four handler classes |
| `call_site_count` | how many call sites that edge aggregates |
| `source` | main source (`static` / `runtime` / `static-reg`) |
| `sources` | all sources that found the edge, joined with `+` (`runtime+static` = cross-confirmed) |
| `evidence_level` | strongest source (`runtime` > `tsc`) |
| `resolve_method` | resolution method (`tsc_checker` / `runtime_instrument` / `s4_rule_match`) |
| `lang` | `ts` / `tsx` / `js` |
| `caller_side` / `test_side` | two side calibers (🚫 not interchangeable, see §9.3) |

**Three ways to use it**

1. **Find "who calls X"**: filter by `callee_file` + `callee_line` (or match `callee_sym` exactly).
2. **Find "who X calls"**: match `caller_sym` exactly → that row set is the complete out-edge set.
3. **Filter trustworthy edges**: `sources` containing `runtime` (2,278 rows) = dual-evidence edges; `source=static-reg` (119 rows) = human-adjudicated edges.

> ⚠️ **The CSV shares the graph's generation**: once the graph is repacked (md5 changes) this CSV is stale and must be re-exported with `scripts/export_csv.py`. 🚫 Never mix two generations.

---

> **Every number in this report can be recomputed against the release package with the ten commands in §14.1. If anything disagrees with the release package, the package governs and this report is void and must be reissued.**
>
> Companions: `README.md` (how to use it), [`docs/caliber.md`](../docs/caliber.md) (caliber and boundaries), [`FULL_GRAPH.md`](../FULL_GRAPH.md) (fetching the graph and package members), [`VERIFICATION.md`](../VERIFICATION.md) (this run's raw output). The seven-generation chain is in Appendix A.




