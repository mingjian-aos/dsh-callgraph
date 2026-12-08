# FAQ

> The 14 questions we get most, answered with numbers this repository can recompute.
> Definitions and gaps: [`caliber.md`](caliber.md). Commands and expected output: [`reproduce.md`](reproduce.md).

---

### 1. Why is it not called "coverage"?

Because this tooling produces no line or branch coverage, and calling it coverage would collide with gcov's meaning. Two criterion names are used instead: **product-source edges 32,559** (filtered at query time, nothing deleted) and **production edges 58,343** (the write-time caliber). Why both hold at once: [`caliber.md`](caliber.md) §2.1.

### 2. What are the 25,784 edges between 32,559 and 58,343?

Test-tree edges (`criterion 1b`), filtered out at query time but **never deleted from the graph**. That is why one graph can present both a "product view 32,559" and a "full view 58,343": deleting edges makes the two numbers mutually exclusive, filtering does not.

### 3. Fusion only added 0.33% — did runtime instrumentation fail?

It ran; there were simply **no new edges to add**. Of 4,889 runtime records, 3,876 (79.3%) hit keys the static layer already had and dedupe to 2,278 edges — for those, fusion only stamps runtime evidence. The static layer already covers 58,150 / 58,343 = 99.67%; that is the ceiling.

### 4. Then what does fusion actually contribute?

**It promotes the evidence level of 2,278 edges** from `tsc` (the compiler says the edge exists) to `runtime` (runtime proves it actually ran). That is 3.90% of the graph and its highest-evidence batch. The selling point is not more coverage; it is clearer provenance per edge.

### 5. What is `<anonymous:collapsed>`, and does it break the graph?

It is the aggregate bucket for anonymous call sites, carrying 16,117 edges (27.6%). Those edges hold 15,355 **distinct real** `(file, line)` locations and 16,117 distinct `callee_sym` values — **locations are intact; only the caller identity is collapsed into one name**.

Consequences: maximum fan-out 16,117 is meaningless (real named callers: 14,878), and caller-ranked top-N plus community detection get polluted. The fix (location-unique IDs) is **not implemented**.

### 6. Do you have precision / recall?

**Not measured.** There was no semantic oracle sampling; "evidence completeness 100%" only means the location fields are complete, **not that the semantics are correct**. Reading 100% as accuracy is a misreading.

### 7. Why is the graph not in git?

`edges_ts.json` is 28 MB unpacked; in git it would make the repository un-clonable. It ships as a ~4.1 MiB release zip and the scripts read it directly with the stdlib `zipfile` — **no unzipping needed**. See [`anchors.md`](anchors.md) and [`../FULL_GRAPH.md`](../FULL_GRAPH.md).

### 8. What is the relationship between `D81BA643…` and `97CD5EDE…`?

`D81BA643E78D2C27873813ED3E893DA1` (28,159,090 B) is the **release anchor** — the package you can download now. `97CD5EDEABD44DCAB712D25A950A5B92` (28,159,245 B) is the **pre-scrub original anchor**, kept only as a provenance record and **never distributed**. Criteria bind to the release anchor; running `verify_graph.py` against the old anchor must go red — that is a designed negative case.

### 9. How is the 97.2842% semantic-track rate recomputed?

**From a snapshot, not from the graph.** Numerator and denominator come from [`data/build_side/calls_recount.json`](../data/build_side/calls_recount.json) (954 B, md5 `35DB8BDD…`, shipped):

```
953,663 = external 623,782 + resolved_in_repo 320,922 + unresolved 8,959   ← closure identity
320,922 ÷ (953,663 − 623,782) = 320,922 ÷ 329,881 = 97.2842%
```

If the closure fails, the snapshot was edited — `build_denominators.py` and check S7 in `smoke_test.py` both go red. **The counts themselves were recounted too**: over the md5-pinned **705.1 MB** site-level source, scanning the `"resolution"` field line by line, all three items match the snapshot exactly — log: [`verification/2026-12-08/recount_calls.txt`](verification/2026-12-08/recount_calls.txt). You do not hold that source (it does not ship), so **your check stops at snapshot md5 + closure**; our recount log only documents that the numbers were not copied. The row's status lives in [`../data/build_side/PROVENANCE.md`](../data/build_side/PROVENANCE.md) and does not pretend to be one of the 14 rows computable against the graph.

### 10. `git_dirty=true` — what does it mean, and is the result still trustworthy?

The working tree had uncommitted changes when the graph was built. This repository **prints that in the results table instead of hiding it**: the graph md5 binds to the exact working tree of that run, while the commit is the most recent commit. A fully clean re-run needs the engine (not in this repo), so what you get here is a reproducible self-consistency check, not a byte-identical rebuild.

### 11. Can you produce a graph with the same criteria for my repository?

Use the issue track's **feasibility channel**: leave the repo URL and size (package count / TS file count / monorepo or not). We reply **once** with a feasibility judgment and **make no schedule commitment**. The engine is not distributed, so this is not a download-and-run service.

### 12. Can the data be used commercially, and how do I attribute?

Report and graph data are **CC BY 4.0**: commercial use and adaptation allowed, conditioned on **attribution plus keeping the graph md5 and provenance commit**; `scripts/` is **MIT**. Scope table and attribution terms: [`../LICENSING.md`](../LICENSING.md); machine-readable citation: [`../CITATION.cff`](../CITATION.cff).

### 13. Is the viewer (`viewer/`) a whole-graph browser?

No. It carries four slices only (521 nodes / 641 edges together, 1.49% / 1.10% of the full graph), built around "a local picture you can actually read": the highest-fan-out `main`, the anonymous bucket, the most-called-from-src `effect`, and the densest dual-evidence neighbourhood. Both the footer and the right panel say "not the full graph". Whole-graph queries go through `scripts/query.py`; never read the viewer's edge count as a total. The shell's structure and interaction come from the same author's [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph) `viewer/` (MIT); only wording and data were swapped, and `export_views.py` re-exports from the zip.

### 14. Where do the function names on nodes come from, if the graph only has `sym_id`?

The graph indeed stores only 16-char `sym_id` values. Names are backfilled by `sym_id` into [`../data/symbols.json`](../data/symbols.json): the input is the build-side `calls.jsonl` (**739,344,540 B**, md5 `12F4653F3D2D7CCE9C1532A4356CA8DC`, 953,663 lines), hitting **34,785 / 34,910** (99.64%) with 0 name conflicts. The remaining 125 are nodes synthesised by instrumentation and appear as "unnamed synthetic" in the viewer. The table ships with the repo, carries no timestamp, and can be checked against that md5.
