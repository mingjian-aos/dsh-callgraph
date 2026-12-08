# Caliber

> This document states **how to read**, and carries no value table — values live in exactly one place: the graph itself (`edges_ts.json`) and the report.
> Every criterion name here can be reproduced with `scripts/verify_graph.py` or `scripts/query.py`.
>
> **Provenance**: this text is the **public derivative** of an internal caliber table (v1.25 / 2026-12-06). It keeps only "how to read, how to compute, what is forbidden"; the internal version carries the ticket chain, a 7-generation evolution changelog and per-item counterexamples, and is **not distributed with this repository**.

---

## 0. Three iron rules

1. **Single source of truth**: one number is defined in exactly one place. Every number in the report, the README or the guide must fall back to some field of the graph.
2. **No subtraction/division across calibers**: this repository holds three rulers simultaneously (§1). Dividing across them is a violation, not an "approximation".
3. **Criterion names must be spelled out in full**: bare "coverage", "no-in-edge", "dead code" are violations. Each criterion name below is a **complete phrase**; abbreviating it changes its meaning.

---

## 0.1 Transcription bans (for citers, and for models)

Once a number here gets restated, it most often deforms in these three places. These are hard rules, not advice.

1. **`5,495` / `5,547` / `5,497` are three different quantities: do not subtract them, do not substitute one for another.** `5,495` = static removal on the old baseline (older-generation graph); `5,547 = 5,495 + 50 + 2` = the g2→g3 edge-level total (hard-coded by gate D19/D20, the `5,495+651+2` spelling is forbidden); `5,497` = the value recomputed on the v1.25 rebuild. "Differs by 2" or "differs by 50" are both wrong.
2. **No subtraction/division across rulers.** There is no conversion factor between the site ruler (953,663 call sites, `Σcall_site_count = 1,166,249`) and the edge ruler (58,343); the D-layer denominator 25,921 was built on an older-generation graph (63,544 edges) and cannot be computed against this graph.
3. **No cross-domain arithmetic.** Edge counts, fusion gains and the notion of "coverage" between this graph and acd-callgraph (C/C++) are not divisible and not comparable — the denominators differ.

Two more that get crossed often:

- **"Coverage" is not a criterion of this repository**: the correct spelling is `product-source edges 32,559 (criterion 1b, filtered at query time, no edges deleted) / production edges 58,343 (criterion 1)`.
- **"100% evidence completeness" does not mean "this graph is correct"**: it only says every edge's position fields are complete.

---

## 0.2 Minimal glossary (12 entries)

| Term | One-line definition |
|:--|:--|
| edge | the unique binary key `(caller_sym, callee_sym)`; one edge may aggregate several call sites |
| site | the syntax node of one call expression (six-part span key); no conversion factor to edges |
| criterion 1 | write-time criterion: both endpoints avoid the five non-product trees ⇒ the whole graph, 58,343 |
| criterion 1b | query-time filter: production edges whose both endpoints avoid the test tree ⇒ 32,559 (no edges deleted) |
| source | the layer that produced this edge: `static` / `static-reg` / `runtime` — only these three |
| evidence level | coverage of that edge by an independent source: `tsc` / `runtime`; both hitting it = twin-certified |
| fusion | multi-source results merged on the `(caller, callee)` key; the part that only stamps evidence without adding edges is not "added edges" |
| twin-certified | tsc says it exists, runtime proves it ran ⇒ 2,278 edges (3.90%) |
| anonymous aggregate bucket | the bucket anonymous call sites collapse into, a single literal ID ⇒ 16,117 edges (27.6%) |
| unresolved | records that have a call site but no resolved target ⇒ 8,959 (four classes / five buckets) |
| resolution rate | a site-ruler ratio: `resolved_in_repo / (total − external)` = 320,922 / 329,881 |
| D layer / gap | the three-level gap on the index ruler; denominator 25,921 built on an older-generation graph, not computable against this graph |

---

## 1. Three rulers (not interconvertible)

| Ruler | Carrier | What the denominator is | Where it applies |
|:--|:--|:--|:--|
| **① In-graph ruler** | `edges_ts.json` (58,343 edges) | edges / nodes / paths | scale, ledger, fusion, self-loops, side split |
| **② Semantic-track ruler** | build-side `metrics.json` + call-site records (953,663 sites) | **call sites** | resolution rate, external share, unresolved classes |
| **③ Index/impact ruler** | build-side `code_index` + D-layer denominator (25,921) | **function blocks / files / graph-nodes∩src** | dynamic reach rate, three-level gap |

- **① vs ②**: one edge can aggregate several call sites (`Σcall_site_count = 1,166,249` against 953,663 unique sites) ⇒ **sites↔edges are not divisible**.
- **② vs ③**: sites (line-level call locations) vs function blocks (declarations) ⇒ **not divisible**.
- **① vs ③**: the D-layer denominator 25,921 was built on an **older-generation graph** (63,544 edges) ⇒ **not computable against this graph's 58,343**.

- **Where each published ratio's numerator/denominator comes from**: [`../data/denominators.json`](../data/denominators.json) (computed from the graph by `scripts/build_denominators.py`). The three entries with `recomputable=false` are exactly the ratios under rulers ② and ③ that **cannot be derived inside this repository** — they are flagged, not dressed up as recomputable.

---

## 2. Criterion dictionary

### 2.1 Edge shapes

| Criterion name | Definition | Field in graph |
|:--|:--|:--|
| **Production edge (criterion 1)** | an edge whose both endpoint paths avoid the five non-product tree blocklists | written to the graph under this criterion ⇒ the whole graph, 58,343 |
| **Product-source edge (criterion 1b)** | a production edge whose both endpoints avoid the test tree | `test_side=src` ⇒ 32,559 (**query-time filter, no deletion**) |
| **Test-tree edge** | `test_side=test` ⇒ 25,784 | derived field |
| **Edge** | unique binary key `(caller_sym, callee_sym)`; one edge may aggregate several sites | `edges[caller][callee]` |
| **Site** | the syntax node of one call expression; six-part span key | `call_site_count` / semantic-track records |
| **Call shape** | `call` / `new` / `jsx` / `decorator` / `super` / `object_literal_handler` / `registry_handler` / `emit_to_handler` / `route_handler` | `call_kind` |

> 🔴 **The difference between criterion 1 and 1b is "write-time vs query-time"**, not "which is more accurate". Citing both requires spelling both out: `58,343 (criterion 1) / 32,559 (criterion 1b)`. 🚫 Saying "the graph only has 32,559 edges" (the graph plainly holds 58,343).
>
> 🔴 **`test_side` and `caller_side` are two different rulers**: `test_side` (criterion 1b) judges test-tree sidedness; `caller_side` (`src/test/other`) is decided by directory plus filename substrings, including `fixtures/`, `benchmarks/`, `.spec.` and so on. The two `src` counts differ on the same graph (**32,559 vs 31,807**) and **that is not a contradiction**. 🚫 Substituting `caller_side` for 1b.

### 2.2 Sources and evidence

| Criterion name | Definition | Field in graph |
|:--|:--|:--|
| **Main source (`source`)** | the **single** main source of that edge | `static` / `static-reg` / `runtime` |
| **Discovery set (`sources`)** | **which** sources found that edge (1–2) | `["runtime","static"]` etc. |
| **Exclusive edge** | `sources` set size exactly 1 ⇒ no other source can find it | 56,065 (total) |
| **Cross-confirmed edge** | `sources` set size ≥2 | 2,278 |
| **Evidence level (`evidence_level`)** | the **strongest source** of that edge: `runtime` > `tsc` | not a resolution method! |
| **Resolution method (`resolve_method`)** | **how** that edge was resolved | `tsc_checker` / `runtime_instrument` / `s4_rule_match` |

> 🔴 **The most misread spot**: `evidence_level` and `resolve_method` are not the same thing.
> The 2,278 edges combine `evidence_level=runtime` with `resolve_method=tsc_checker` — **resolved by the compiler, proven to run by runtime**. This is the graph's highest-evidence batch, not a "runtime guess".
>
> 🚫 Do not read `source` (main source) as "found by how many sources" (that is `sources`); 🚫 do not swap 2,471 (edges whose `sources` contain runtime) with 193 (runtime-exclusive).

### 2.3 Fusion

| Criterion name | Definition | Value |
|:--|:--|--:|
| **Fusion gain** | fused edges − strongest single layer (static+graft) | 58,343 − 58,150 = **+193 / +0.33%** |
| **Static side (pre-fusion)** | `static` + `static-reg` | 58,150 |
| **Dynamic candidate records** | call records captured at runtime (unfiltered) | 4,889 |
| **Pre-ingest filtering** | anonymous callers 169 + non-product trees 651 | 820 (16.8%) |
| **Hit existing keys** | records landing on keys the static layer already had | 3,876 (record level) |
| **Overlapping keys** | edges overlapping static after deduplication | 2,278 (key level) |
| **Dynamic additions** | independent keys invisible to static | 193 |

> 🔴 `3,876` (records) and `2,278` (keys) **are not interchangeable and not subtractable**. 3,876 ÷ 2,278 ≈ 1.70, i.e. on average each overlapping edge was hit by 1.7 runtime records.
>
> Five closed forms (all `true` in `s14.closed`):
> - **S_a** `edges_after = static_edges + edges_added`
> - **S_b** `static_only + overlap = static_edges`
> - **S_c** `Σcall_site_count` does not grow under fusion
> - **S_d** `static_only + runtime_only + overlap = edges in graph`
> - **S_e** `filtered_total = candidates − ingested − duplicates`

### 2.4 Self-loops

**Two-class self-loops (`canon-2.9/v1.24`)**: edges with `caller_sym == callee_sym` are handled in two ways —

| Class | Criterion | Handling |
|:--|:--|:--|
| **True recursion** (`true_recursion`) | the call site lies inside the callee's function body | **kept** (132) |
| **Same-symbol collapse** (`false_positive_collapse`) | same file, same name, several declarations ⇒ one `sym_id` | dropped (10) |
| **JSX self-referential render** (`false_positive_jsx`) | `<Component/>` is scheduled by the framework, not a function-level self-call | dropped (8) |
| **Undetermined** (`undetermined`) | static analysis cannot decide | kept |

> 🚫 Do **not** say "self-loops were not cleaned up" because 132 remain — those are true recursion; dropping them would be the error.

### 2.5 Production boundary (removed before writing the graph, `canon-2.9/v1.22`)

Five rule classes: `tests/fixtures` (substring), `snapshots/`, `scripts/`, `vendor/*/lib/`, any path segment matching `dist|lib|build`. Enabled by default (`MINGJIAN_SEMANTIC_PROD_SCOPE`).

> 🔴 The removal total `5,497` differs from the per-class sum `5,498` **by 1**: one edge hits two rules of the same class (substring test overlapping segment test). **This is a known, located overlap, not a counting error.**
>
> 🔴 The production boundary is **removal before writing** (the edge is not in the graph); criterion 1b is **query-time filtering** (the edge is in the graph). The two must not be conflated.

### 2.6 The anonymous aggregate bucket

`<anonymous:collapsed>` = call sites without a named symbol (callbacks, `map(fn)`, event handlers) collapsed at the `sym_id` level into **one single ID**.

| Fact | Value |
|:--|--:|
| Edges under that ID | 16,117 (27.6%) |
| `caller_file` covered | 3,056 |
| Distinct `file:line` | 15,355 |
| Distinct `callee_sym` | 16,117 (no duplicates) |

> ⇒ **Locations are real, the ID is not.** Any statement about "the maximum-fanout node" or "top N by caller" must carry this qualifier. The real named caller count is 14,878, not 14,879.

### 2.7 Three-level gap (D layer, another generation's caliber)

| Class | Definition | Priority |
|:--|:--|:--|
| `GAP_UNEXECUTED` | reachable from instrumented entries (tests) but never executed | **high** |
| `GAP_UNINSTRUMENTED` | reachable from untested entries whose entry is not instrumented | medium |
| `GAP_UNREACHABLE` | unreachable from any entry | low |

> 🔴 **Same function batch, two attributions**: swapping the priority order collapses `UNEXECUTED` from 4,867 to 13 and lifts `UNINSTRUMENTED` from 9,597 to 14,451. ⇒ **citing a gap count requires the priority criterion name**, or the same number gets read as two different conclusions.

---

## 3. The three semantic-track metrics (site caliber, not edge caliber)

| Criterion name | Definition | This graph |
|:--|:--|:--|
| **`tsc_resolved_rate`** | `resolved_in_repo ÷ (attempted − external)`, **computed per tier** | reported separately for `shard` / `loose` / `combined` |
| **`edge_evidence_rate`** | edges carrying `caller_file:line` ∧ `callee_file:line` ÷ total edges | 100.00% (**mechanical**, see §8-1) |
| **`external_share`** | `external ÷ attempted` | 65.41% (`combined`) |
| **`tsc_resolved_rate_incl_external`** | `resolved ÷ attempted` | 33.65% (`combined`) |

> 🔴 **The three tiers must not be merged into one pass**: `combined` passing does not substitute for `shard` / `loose` passing individually.
> 🔴 **Shadow-excluded version = N/A**: `shadows.jsonl` records rule-aggregated hit counts with no site keys ⇒ under the collapsed caliber it cannot be turned into site counts, and `(external − shadow)` would become a cross-caliber subtraction. This repository publishes only the shadow-included version and declares N/A.
> 🔴 **`ambiguous` is structurally always 0**: tsc's symbol binding is deterministic; the "pick one among same-name candidates" state does not exist at compiler level. ⇒ the old name-level `ambiguous` rate metric **does not apply to this graph**; `not_measured ≠ meets the bar`.

> ✅ **What you recompute them from**: the inputs of these four rows ship as an aggregate snapshot, [`../data/build_side/calls_recount.json`](../data/build_side/calls_recount.json) (954 B, md5 `35DB8BDD…`), carrying `lines 953,663` / `external 623,782` / `resolved_in_repo 320,922` / `unresolved 8,959` plus the four-class/nineteen-cell unresolved matrix. The closure `external + resolved_in_repo + unresolved = lines` and the ratios **can all be computed inside the repository**; whether **the counts themselves** were counted right needs a recount over site-level records (953,663 call sites with `file:line`), which is not shipped. See [`../data/build_side/PROVENANCE.md`](../data/build_side/PROVENANCE.md).

---

## 4. Unresolved: four classes, five buckets (unknowns made explicit)

**Four classes**: `no_declaration` (no declaration) / `dynamic_key` (computed property key) / `import_specifier_no_decl` / `require_inline_no_decl`.
**`no_declaration` five buckets**: `stdlib_type_member` (member name whose receiver type degraded to `any`) / `external_type_member` / `builtin_global` / `bare_identifier_no_type` / `repo_type_member_no_decl`.

> 🔴 **Citing any `unresolved` total requires listing the four classes and five buckets alongside**. 🚫 Reading "8,959 unresolved" as "8,959 resolution failures" — 91.9% of them are structural noise (degraded-`any` member names plus built-in globals); the only bucket that might genuinely be fixable is `repo_type_member_no_decl`.

---

## 5. Known boundaries (not defects)

| # | Boundary | Note |
|:--:|:--|:--|
| 1 | **No semantic oracle** | mechanical evidence 100% ≠ semantically correct. No stratified sampling plus manual review was done. 🚫 Do not claim "100% precision" from it. |
| 2 | **`git_dirty=true` / HEAD is an empty tree** | `source_commit` only reaches the "empty tree commit" layer; input uniqueness is carried by build-side fingerprints (not distributed) |
| 3 | **Anonymous bucket, 16,117 edges** | pollutes topology metrics; the edge set and locations are unaffected (§2.6) |
| 4 | **`Σcall_site_count` ≠ site count** | 1,166,249 vs 953,663; the gap between the two calibers is not attributed edge by edge |
| 5 | **prod_scope per-class sum off by 1** | one edge hits two rules (§2.5) |
| 6 | **`external_share` shadow-excluded = N/A** | the denominator has no site keys |
| 7 | **`ambiguous` always 0 cannot serve as a passed criterion** | structural, not measured |
| 8 | **"Reachable surface" of 7/8 entries is static reachability** | `reachable_src_graph` ≠ execution surface; entries that cannot be instrumented contribute 0 edges |
| 9 | **The runtime trace is not bound to a commit** | `dfull_run.json` lacks `source_commit` / `inputs_md5` / `instrument_version` ⇒ the 193 runtime edges must not be called "results of the current code" |
| 10 | **`callee` untagged on 26,989 sites (23.71%)** | the `callee=null` subset of 113,833 raw sites; enters no closed form |
| 11 | **D-full had 114 failing test files (558 cases)** | executed but unfinished and not reconciled file by file ⇒ 4,889 is "the part that finished", not everything |

---

## 6. Gap attribution (six classes)

| Gap | Attribution | Judgment |
|:--|:--|:--|
| Static resolution cannot reach (193 edges) | dynamic keys / host injection / anonymous containers | structural boundary, patched with runtime |
| Declarative registration (119 edges) | no call statement, only registration | 100% manual adjudication, patched |
| 8,959 unresolved sites | 91.9% structural noise | register gap, not a resolution-capability problem |
| 7 entries with 0 edges | instrumentation only hears the current process | ruled out (ceiling ≈30 pairs) |
| Anonymous callers | `sym_id` collapse | to be fixed (§8-3) |
| 22,801 unreached in D layer | three-level gap | another generation's denominator, needs recomputation |

---

## 7. Three "do not read it this way"

1. **Do not use the 0.33% fusion gain to argue "this tool is weak"** — the static layer already reached 99.67%, and the remaining 0.33% is what static analysis cannot get in principle (dynamic keys, host injection). Fusion's job is to **stamp** (2,278 edges), not to **lay edges**.
2. **Do not use the 100% evidence rate to argue "this graph is right"** — that only proves the location fields are complete.
3. **Do not divide this repository's numbers by acd-callgraph's** — different domains (TS vs C/C++), different source shapes, different denominator definitions.

---

## 8. Five misjudgments we made ourselves (the same traps a reader will hit)

These are detours we actually took while reading this graph; they are written down so readers can skip them:

| # | Misjudgment | Fact |
|:--:|:--|:--|
| 1 | "An IDE's call hierarchy is more accurate" | **Same signal source**: extraction runs through `Program` + `TypeChecker`, `resolve_method=tsc_checker` covers 100% of static edges, and interface→implementation is double-checked with `isTypeAssignableTo`. Identical to tsserver. |
| 2 | "Only the tests entry ran in the dynamic layer, so it did nothing" | **All 8 entries were actually instrumented**: 3 produced records (tests 4,889 / cli 413 / desktop-host 288), the other 5 have their failures classified into four classes **with mechanism proof** (cli `error_files=0`, relocation rate 0.9937 ⇒ the instrumentation chain works; the blocker is the process boundary). Only the tests batch entered the graph. |
| 3 | "The 7 entries were not attempted this round" | **All 8 were run**: 3 collected, 5 failed. Six entries together netted 20 pairs, far under the threshold ⇒ the conclusion is "not worth patching", not "not attempted". |
| 4 | "The rebuild was not done" | The production slot was rebuilt (graph anchor 12-06); the defect is that **the report side still anchored to the old generation**, not the graph side. |
| 5 | "132 self-loops remain — not cleaned up" | Those 132 are **true recursion**; the 18 dropped were collapses and JSX false positives. |

---

## 9. What may be cited / needs qualification / is forbidden

**Citable directly (with md5 + commit)**

- Total edges, node counts, the three-source ledger, exclusive edges, cross-confirmation, fusion gain, the two self-loop classes, the side calibers, resolution rates (three tiers), unresolved four classes and five buckets.

**Requires qualification**

- "precision/accuracy" → **not measured**, must not be used;
- "coverage" → **no such caliber**; say "product-source edges 32,559 / production edges 58,343";
- "maximum fan-out 16,117" → must carry the "anonymous aggregate bucket" qualifier;
- gap counts → must carry the priority criterion name;
- comparing any edge or node count with ACD → **forbidden** (§0-2).

**Forbidden**

- any ratio obtained by dividing/subtracting across calibers (derivations beyond `193 ÷ 58,343`, sites↔edges);
- treating `evidence_level` as a resolution method;
- treating `dup_merged 3,876` as "added edges";
- using `external_share 65.41%` to infer "weak resolution capability".

---

## 10. Criteria discipline

- The expected values in `scripts/verify_graph.py` are **pinned and bound to the current graph md5**; when the graph changes the criteria must be re-aligned — **changing criteria to accommodate the current graph is not allowed**.
- **Structural invariants** (dangling / key consistency / evidence completeness / `source ∈ sources`) hold across generations and carry no discriminating power ⇒ they form a separate `INV` group, validated on **all 7 generations**, and cannot serve as evidence that "this graph is correct".
- **Criteria must be able to fail**: pointed at an old-generation graph, discriminating items must go red. Measured: **13 items go red** (V01/V01b/V02/V03–V05/V11–V14/V20–V22); the other 10 are closed-form or invariant items.
