# DSH · TypeScript Call Graph (compiler-level static + runtime fusion)

## 30-second summary

> For readers and models that only want the conclusion, or need to restate it. Every number is bound to graph anchor `D81BA643…`; calibers in [`docs/caliber.md`](docs/caliber.md) §0.1 and §0.2.

- **Target**: DeepSeek Harness (TypeScript monorepo, `0.2.2-rc.1`, provenance commit `2474deb…`); static main source is the `tsc 6.0.3` type checker
- **Scale**: **58,343 edges / 34,911 graph nodes / 14,879 callers**; callee-only 28,913; self-loops 132 (real recursion; 18 collapsed/JSX false positives removed separately)
- **Sources**: `static` 58,031 + `static-reg` 119 + `runtime` 193 = 58,343; the static side already reaches 58,150 (**99.67%**), fusion adds only 193 edges (0.33%)
- **Evidence**: every edge carries `caller_file:line` and `callee_file:line` (**100.00%**, 58,343 / 58,343); **2,278 edges twin-certified** by tsc and runtime together (3.90%)
- **Two ratios most often mixed up**: semantic-track resolution rate **97.2842%** (320,922 / 329,881, **site ruler**); product-source edges **32,559 (criterion 1b) / production edges 58,343 (criterion 1)** — not called "coverage"
- **Gaps made public**: anonymous aggregate bucket **16,117** (27.6%), unresolved **8,959** (four classes / five buckets), and the D-layer gap denominator 25,921 built on an older-generation graph
- **Not claimed**: edge-level precision / recall **not measured**; "100% evidence" only proves position fields are complete, not that semantics are right
- **License**: data and docs CC BY 4.0 (attribution + keep graph md5 and commit), scripts MIT

**Read before restating**: `5,495` / `5,547` / `5,497` are three different quantities and **must not be subtracted**; the site ruler and the edge ruler have no conversion factor; this graph and acd-callgraph are not divisible. Details: [`docs/caliber.md`](docs/caliber.md) §0.1.

> **Mingjian AOS** · Agent Operating System · tool bus / permissions / tasks / long-term memory / personal gateway · [profile](https://github.com/mingjian-aos) (this page is one piece: the TypeScript landing of the M3 call-graph engine)

> **中文版**：[`README.md`](README.md)（本页是它的英文对照，数字与链接一致；如两版表述有出入，以中文版为准）

> A function-level call graph for a real TypeScript monorepo (DeepSeek Harness):
> **58,343 edges / 14,879 callers**, built on the TypeScript compiler's own type checker
> (`tsc 6.0.3`, `resolve_method=tsc_checker` on 100% of static edges) and fused with runtime
> instrumentation plus a declaration-registry layer. Research preview: this repository
> ships **data, method and criteria**, not a product and not an engine.
>
> Empirically, **every edge answers three questions: who calls whom, whether that line is a
> real call site, and which layer produced this conclusion.**

> **The full graph is not in git.** `edges_ts.json` is **28 MB** unpacked — download the zip
> from **[Releases](https://github.com/mingjian-aos/dsh-callgraph/releases/latest)** (about
> **4.1 MiB**, MD5 published), or run one command: `python scripts/get_graph.py`.
> Download and verification details: [`FULL_GRAPH.md`](FULL_GRAPH.md).

> **Verification status (2026-12-08):** 23 self-consistency
> criteria (21 when reading the zip; the two file-level anchor checks are covered by the fetch
> script) **all PASS**, `query.py --selfcheck` **14,879 / 58,343 PASS**, CSV re-export
> **58,343 rows identical**; graph md5 `d81ba643…`. Commands and raw output:
> [`VERIFICATION.md`](VERIFICATION.md). **This is not a third-party audit** — it is a
> reproducible self-consistency check.

**Three-minute path**: the **Results** table below (three headline numbers) → **Source ledger**
(the three things we think are scarce) → **What it is not** plus **the anonymous bucket**
(the part we did not solve).

Status: **research preview**

Issues are open on exactly two tracks:

- **Data / criteria challenge** — bring the criterion name and the graph md5 bound to the number you question;
- **Graph-building feasibility** (you want the same criteria applied to your own repository) — leave the repo URL and size; we reply **once** with a feasibility judgment, **with no schedule commitment**.

**Not accepted**: feature requests of the "can it support language/framework X" kind.

**PRs are not accepted for now**: this repo publishes data; to change a number or a script, open one of the two issue tracks first so the criteria are aligned.

---

## What it is / what it is not

**What it is**

- A construction method and a quantified result for a **TS/TSX/JS function-level call graph**;
- A complete empirical run on a real monorepo, fusing **three source kinds**: tsc semantic resolution, runtime instrumentation, declaration-registry rules;
- A **checkable** report: every number is marked `[measured]` (direct artifact plus field path) or `[derived]` (formula given), and **subtraction/division across criteria is forbidden**;
- A set of **criteria that can fail**: `scripts/verify_graph.py` pins expected values for 23 checks, plus a negative case (pointing it at the old graph must go red); the negative case also ships — `--mutate edge|split|position` alters one field each and goes red on 5 / 3 / 1 items.

**What it is not** (equally important)

- Not an IDE, not a static-analysis product, not a graph editor — **`viewer/` is an evidence viewer for four local slices only (1.49% / 1.10% of the full graph), not a whole-graph browser** (inspect the full set with `query.py` or the CSV);
- Not an engine: **the graph builder is not in this repo**; what ships here is data, method, criteria and caliber;
- **Makes no accuracy claim**: edge-level precision / recall are **not measured** (no semantic oracle sampling). "Evidence 100% complete" only proves the location fields are complete, **not that the semantics are correct**;
- Makes no "coverage" claim: this tooling produces no line/branch coverage; calling it coverage would collide with gcov's meaning;
- No cross-language promise: the only empirically covered object is one TS/TSX/JS repository.

---

## Results (DeepSeek Harness)

| Metric | Value |
|---|---:|
| Graph anchor MD5 | `D81BA643E78D2C27873813ED3E893DA1` (28,159,090 B, 2026-12-06 00:28) |
| Graph anchor (release package) | `dsh-ts-callgraph-d81ba643.zip` — 4,340,389 B / md5 `a9f8078dcecae8521958d385b8de0c35` |
| Provenance commit (`git_dirty=true`) | `2474deb60fbb8f21efd6e9034c1cee57cdeb7789` |
| Upstream version (`package.json`) | `0.2.2-rc.1` |
| tsc version | `6.0.3` |
| Caller nodes | **14,879** (including one anonymous aggregate bucket, see below) |
| Callee-only nodes | 28,913 |
| Graph nodes (caller ∪ callee) | **34,911** |
| Edges | **58,343** |
| Static-only edges | **55,753** (95.57%) |
| Edges confirmed by ≥2 sources | **2,278** (3.90%) |
| Edges added by runtime fusion | **193** (0.33%) |
| Semantic-track resolution rate (external excluded) | **97.2842%** (320,922 / 329,881) |
| Edge evidence completeness | **100.00%** (58,343 / 58,343) |
| Dangling IDs | **0** (0 dangling callers / 0 misplaced edge keys) |
| Test-tree edges (criterion 1b, filtered at query time) | 25,784 (product-source edges **32,559**) |

> **This row differs from the others not in "can it be computed" but in "what you compute it from"**: the semantic-track rate (320,922 / 329,881) needs the fate of 953,663 call sites. The graph only holds 58,343 aggregated edges, so this row uses a **build-side aggregate snapshot** instead: [`data/build_side/calls_recount.json`](data/build_side/calls_recount.json) (954 B, md5 `35DB8BDD…`, shipped) carries the closure `external 623,782 + resolved_in_repo 320,922 + unresolved 8,959 = 953,663`, so both the closure and the ratio **can be computed inside the repository**. Those counts are not copied numbers: we recounted them once over the md5-pinned **705.1 MB** site-level source (`calls.jsonl`, `12F4653F…`), and all three items (`external` / `resolved_in_repo` / `unresolved`) **match the snapshot exactly** (log: [`docs/verification/2026-12-08/recount_calls.txt`](docs/verification/2026-12-08/recount_calls.txt)). The source itself does not ship, so a reader's check stops at snapshot md5 + the closure identity.

> **Where each percentage's denominator comes from**: [`data/denominators.json`](data/denominators.json) splits ratios into two tiers — **T1**, 14 rows whose numerator and denominator are in-graph field paths, computable one by one against `D81BA643`; **T2**, 3 rows (semantic-track rate, external share, D-layer reach) whose inputs come from the aggregate snapshots in [`data/build_side/`](data/build_side/) (md5-pinned, shipped), computable as ratios with each row stating **how far the check goes**. The file is computed from the graph and snapshots by [`scripts/build_denominators.py`](scripts/build_denominators.py); `--check` verifies it is in sync, and S7 in `smoke_test.py` goes FAIL if a snapshot is edited without the index following.

> **Why "coverage" is deliberately avoided**: the two criterion names used are "**product-source edges 32,559 / production edges 58,343**". The former is produced by a query-time filter that deletes nothing; the latter is the write-time caliber. Why both can hold at once: [`docs/caliber.md`](docs/caliber.md) §2.1.

> **This graph's numbers cannot be divided by or compared with the ACD (FFmpeg) set**: different domains, different source shapes — ACD's fusion added 24.9%, this graph's fusion added only 0.33%. The reason is in **Source ledger** below; this is a difference we put on the table deliberately, not an omission.

### Where this graph sits: what it compares, and what it does not

**It does not compare edge counts, and it does not compare coverage.** Comparing edge counts across domains means dividing by different denominators; comparing coverage needs a semantic oracle, which we did not do and will not pretend to have done. What can be compared — and only needs self-evidence — is the **shape of the evidence**:

| Evidence shape | Typical practice | What it gives / does not give |
|:--|:--|:--|
| Name level | text indexes such as `ctags` / `cscope` | where a name occurs; same-name different-definition is not separated, no call-target binding |
| Index level | LSP / code indexes such as SCIP and Kythe | references and call hierarchy, down to the definition; binding quality depends on how much type information the indexer holds, and dynamic dispatch or generated code often degrades |
| Semantic level | compilers / type checkers such as tsc and clang | call targets bound to a concrete declaration, with positions; macros, template instantiation and runtime dispatch are structural blind spots |
| Runtime level | instrumentation / tracing such as FATE and eBPF | calls that actually executed; branches never taken stay invisible, and it needs entries that can run as independent processes |

This graph is **mostly semantic level plus a small runtime patch**: 58,150 / 58,343 comes from tsc semantic resolution, runtime adds only 193 edges (0.33%), and 2,278 more carry dual evidence. The sister repository [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph) runs the opposite mix (39.6% runtime) — that is C function pointers, **not it measuring harder and not us cutting corners**.

> The table above describes **evidence shapes only** and judges no specific tool's implementation quality; tools inside one row differ widely. To really compare "whose graph is more accurate on the same code" there is exactly one method: one codebase, several tools, edge-by-edge reconciliation (overlap / precision). **We did not do that**, so this repository publishes no "better than X" conclusion.

Four things written only on our own ledger, none of which needs anyone else to be worse:

1. every edge carries `caller_file:line` and `callee_file:line` (100.00%, 58,343 / 58,343);
2. evidence grade is queryable: 55,872 edges at `tsc`, 2,471 at `runtime`, of which 2,278 hold both;
3. gaps are **named buckets**, not blanks: 16,117 edges in the anonymous aggregate bucket, 8,959 unresolved split into four classes / five buckets, and the old-generation D-layer denominator declared and forbidden from being divided by this graph;
4. every percentage's numerator and denominator can be computed from the shipped artifacts (14 rows in-graph as T1, 3 rows with snapshots as T2 — see [`data/denominators.json`](data/denominators.json)).


### Source ledger (3 edge-producing classes / 3 engines)

| Layer | Method | Edges as main source | Exclusive contribution (edges no other layer can find) |
|:--:|:--|--:|--:|
| S | tsc semantic resolution (`Program` + `TypeChecker`; interface→implementation double-checked with `isTypeAssignableTo`) | **58,031** | **55,753** |
| S-reg | Declaration registry (manually adjudicated registration dependencies, no call statement) | **119** | **119** |
| D | Runtime instrumentation (V8/loader capture + symbol back-solving) | **193** | **193** |

> The two columns use different criteria and **must not be summed**. "Exclusive contribution" is already included in the main-source count. `Σ main source = 58,343`.
>
> **Three engines, only 3 edge tags ever produced**: `static` / `static-reg` / `runtime`. There is no fourth class, and no LLM layer (frozen at 0 edges in this graph).

> **Why fusion only added 0.33%**: the static layer already reached **99.67%** (58,150 / 58,343). Of 4,889 runtime records, **3,876 records (79.3%) hit keys the static layer already had**, deduping to 2,278 edges — for those edges fusion can only stamp runtime evidence, not add edges. **The selling point of this graph is not "covering more"; it is "every edge's provenance is clearer".**

**The mechanism behind the 2,278 cross-confirmed edges**: tsc says the edge exists, runtime proves it actually ran ⇒ evidence level is promoted from `tsc` to `runtime`. This is the highest-evidence batch in the whole graph (3.90%).

---

## One structural feature you must know: the anonymous aggregate bucket

One caller ID in the graph is `<anonymous:collapsed>`, and **16,117 edges (27.6%)** hang under it.

| Item | Value |
|---|---:|
| Edges under that ID | 16,117 |
| Distinct `caller_file` covered | 3,056 (62.2% of the 4,912 caller-side files) |
| Distinct `(file, line)` of those edges | **15,355** (each location is real and distinct) |
| Distinct `callee_sym` of those edges | 16,117 (no duplicates) |

⇒ **Edge locations are not distorted; the problem is only that "who is calling" got collapsed into one name.** Therefore:

- maximum fan-out **16,117 is meaningless**; the real named callers are **14,878**;
- top-N ranking by caller and community detection get polluted by this bucket;
- the fix is to assign location-unique IDs to anonymous call sites, **not done yet** ([`docs/caliber.md`](docs/caliber.md) §2.6; the boundary itself is logged in §5, item 3).

---

## Start here (zero install, 30 seconds)

```bash
python scripts/get_graph.py            # one-off: download + verify md5, lands in release/ (~4.1 MiB, no need to unzip)
python scripts/query.py --selfcheck    # should print 14,879 / 58,343, exit code 0
```

Three real queries (actual output of this graph):

| You want | Command | Output highlights |
|---|---|---|
| What a call site calls | `python scripts/query.py --at vendor/cordis/src/registry.ts:320 --limit 2` | `registry.ts:320 -> fiber.ts:357` ｜ sites=364 ｜ source=static ｜ evidence=tsc |
| All out-edges of a file | `python scripts/query.py --callees session-format-v1-to-v2/src/codec.ts --limit 3` | 9 callers / 19 out-edges; one of them `sources=runtime+static` (dual evidence) |
| Who calls a location | `python scripts/query.py --callers codec.ts:79` | 0 hits — because 79 is a **call-site** line, not a callee declaration line; use `--at` for out-edges by location |

> **Why you cannot query by function name**: the graph stores only 16-char `sym_id` values (`sha1(file#fn#container#name)[:16]`), **never function names**. Names live in a separate table, [`data/symbols.json`](data/symbols.json) (34,785 of them, 99.64%, backfilled from 953,663 build-side site records, md5-pinned to `12F4653F3D2D7CCE9C1532A4356CA8DC`): look up the `sym_id` there, or locate a file:line with `--at`/`--callees` first, or use the CSV.

`--limit` truncates printing only, totals are always reported; `--json` gives machine-readable output; exit codes 0 success / 1 no hit / 2 bad arguments / 3 self-check mismatch.

**Want something graphical**: just double-click [`viewer/dsh-viewer.html`](viewer/dsh-viewer.html) — one self-contained file with the data inlined, no server, nothing to install. Four slices (`main` with its 173 outgoing edges / the anonymous bucket / the most-called-from-src `effect` / the densest dual-evidence neighbourhood); click a node for per-edge evidence (which layers saw it, the call-site line). The slices total 521 nodes / 641 edges, 1.49% / 1.10% of the full graph, and both the footer and the right panel say "not the full graph"; whole-graph queries still go through `query.py`. The data is re-exported from the zip plus `data/symbols.json` by `scripts/export_views.py`, and S8 in `smoke_test.py` fails if the html and the json drift apart.

The CSV stays for Excel and batch work: `DSH-TS调用图-v1.0-edges.csv` (15 columns, opens straight in Excel; edges whose `sources` contain `runtime` are the dual-evidence ones).

---

## Reproduce (three levels, pick what you need)

### Step 0: fetch the graph first (one-off, ~30 seconds)

A fresh `git clone` has **no graph and no zip** — the 28 MB JSON is not in git. Pick either:

```bash
python scripts/get_graph.py     # download + verify md5, lands in release/ (~4.1 MiB)
```

```powershell
# or download manually (Windows PowerShell)
Invoke-WebRequest "https://github.com/mingjian-aos/dsh-callgraph/releases/latest/download/dsh-ts-callgraph-d81ba643.zip" -OutFile release\dsh-ts-callgraph-d81ba643.zip
```

**No need to unzip**: `query.py` / `verify_graph.py` / `export_csv.py` all read the zip directly. Once you have it, run `python scripts/query.py --selfcheck`, which should print **14,879 / 58,343** (exit code 0). When the graph is missing, the scripts print the download URL themselves.

| Level | What you do | Bar |
|---|---|---|
| **L0** | Read the report and CSV only; compare md5 | Zero — nothing to install |
| **L1-a** | `python scripts/verify_graph.py` — 23 self-consistency criteria, expect **all PASS** | Python, ~20 s |
| **L1-b** | `python scripts/export_csv.py` — re-export the edge table from the zip, expect **58,343 rows** | Python, ~10 s |
| **L1-c** | `python scripts/smoke_test.py` — 9 doc criteria (files present / anchors agree / links reachable / zh-en numerals agree / cited scripts exist / zh-en structure agrees / denominator index pinned to this graph / viewer data self-consistent), expect **9/9 PASS** | Python, ~1 s |
| **L1-d** | `python scripts/build_denominators.py --check` — are the 14 ratios' denominators still in sync with the graph | needs the graph, ~2 s |
| **L1-e** | `python scripts/export_views.py` — re-export the viewer's four slices and the html, expect 4 slices / 521 nodes | needs the graph, ~5 s |
| **L2** | Build a graph end-to-end for a small TS project | **the engine is not in this repo** |
| **L3** | Full re-run over DeepSeek Harness (466 execution units / 431 fingerprint units) | durations not instrumented per run, **no cumulative figure published** |

> **L2 / L3 preconditions**: the graph builder **is not shipped with the repo or the release**. What ships here is data, method, criteria and caliber. To get the same criteria applied to your own repository, open an issue with the repo URL and size.

**Definitions of every number, known boundaries, and 6 classes of gap attribution**: [`docs/caliber.md`](docs/caliber.md). That document deliberately contains no value table — values live in exactly one place: the report and the graph itself.

---

## How to use it once you have it

1. **Get the graph**: one command, `python scripts/get_graph.py` (download + verify md5, lands in `release/`); or download it manually from Releases into `release/`. **No unzipping** — the scripts read the package with the stdlib `zipfile`. **No dependencies, standard library only** (Python 3.9+).
2. **Inspect one edge**: `python scripts/query.py --edge 00021fedc9cf45ae 283170cd46cfa035`
   → `registry.ts:320 -> fiber.ts:357` ｜ `kind=call` ｜ `sites=364` ｜ `source=static` ｜ `evidence=tsc` ｜ `method=tsc_checker` ｜ `side=src/src`
3. **Export the edge table**: `python scripts/export_csv.py` → `DSH-TS调用图-v1.0-edges.csv` (15 columns).

**This repo does not provide an engine-side `query_call_graph` API**; what you get here is a read-only script.

---

## License and boundaries

- **Report and graph data**: CC BY 4.0 (citable; attribution plus the md5 and commit must be kept)
- **Scripts in this repo**: MIT
- Canonical license texts: [`LICENSE`](LICENSE) (**full CC BY 4.0 text**, covering `report/`, `docs/`, root documents and the graph data distributed via Releases) / [`LICENSE-MIT.txt`](LICENSE-MIT.txt) (`scripts/`)
- Why root `LICENSE` holds only CC BY 4.0: GitHub and most compliance scanners read **one** `LICENSE`; putting an index or a bilingual summary there gets flagged as `NOASSERTION`. Both canonical texts are present in full: **data and docs under CC BY 4.0 (attribution + keeping the graph md5 and commit), scripts under MIT** — each applies only within its own scope and they do not stand in for each other.
- The dual-license **scope table, attribution conditions and third-party statement**: [`LICENSING.md`](LICENSING.md); the difference between the **two anchors** (release anchor `D81BA643…` / build-side original anchor `97CD5EDE…`) and how to check them: [`docs/anchors.md`](docs/anchors.md).
- **DeepSeek Harness source**: not in this repo. To reproduce, obtain `2474deb…` yourself under its MIT terms.
- This repo distributes **analysis results only** (symbol IDs, file paths, line numbers, counts) and **no source fragments**.
- This repo has **no affiliation, sponsorship or endorsement relationship** with DeepSeek; product names and marks belong to their owners and are mentioned here only in factual statements.

---

## About

**Mingjian AOS (Agent Operating System)** — manages five things: tool bus, permissions, tasks, long-term memory, personal gateway.
**It does not manage models and does not build an IDE.**

This repo is one public empirical run of the **call-graph engine** in the TypeScript domain. C/C++ is a separate line (see [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph)); both lines share one set of caliber discipline, **but their numbers are not mutually computable**.

The same upstream DSH (0.2.2-rc.1) also underpins the multi-role agent cluster suite [mingjianaoscluster](https://github.com/mingjian-aos/mingjianaoscluster) (central dispatch + resident roles, Windows, MIT); this call graph can serve as a reference for understanding DSH internals and plugin mechanics.

**What we can prove covers exactly this one graph** — 58,343 edges, 23 criteria, the gap ledger fully open; other projects are not un-buildable, they simply were not built for you in this repo, so the numbers bind to this one graph md5 and do not extrapolate.

For citation use [`CITATION.cff`](CITATION.cff) (authors, release anchor and build-side original anchor); version and repackaging records live in [`CHANGELOG.md`](CHANGELOG.md).

Reading routes: [`README.md`](README.md) (Chinese, authoritative) · [`导读.en.md`](导读.en.md) (15-minute guide, with the figure) · [`docs/faq.en.md`](docs/faq.en.md) (the 12 common questions) · [`docs/reproduce.md`](docs/reproduce.md) (level-by-level reproduction) · [`docs/caliber.en.md`](docs/caliber.en.md) (caliber table) · [`report/DSH-TS调用图技术报告-v1.0.en.md`](report/DSH-TS调用图技术报告-v1.0.en.md) (full English edition of the report; the Chinese edition governs).

