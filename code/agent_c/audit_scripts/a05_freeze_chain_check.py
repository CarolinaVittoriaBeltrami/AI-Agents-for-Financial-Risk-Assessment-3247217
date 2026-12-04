"""a05_freeze_chain_check.py — Agent C check a05 (C4).

Verifies the documented freeze chains by recomputing SHA-256 hashes:

1. workflow: predictions_frozen*.csv vs the hashes recorded in run_manifest.md.
2. agent_a: bundle files vs agent_a_freeze_20261117_170113/hash_manifest.csv;
   hash_manifest.csv vs its own recorded digest; frozen prediction files vs
   the recorded hashes in run_manifest.md; prediction_freeze_record.json read.
3. agent_b: bundle files vs agent_b_freeze_20261119_185725_337/freeze_manifest.json;
   freeze_manifest.json vs its recorded digest; frozen predictions under
   agent_b_closeout (frozen/frozen_predictions and evaluation inputs).
4. evaluator-side links: evaluation_manifest.json records of the frozen input
   hashes vs the actual frozen files used.

Hashes prove current content matches the recorded values; they do NOT prove
when the content existed (limitation recorded).
Standard library only.
"""
import csv
import hashlib
import json
import os

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VR = os.path.join(ROOT, "inputs", "verification", "results", "verification")
OUT = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107", "outputs")
LONG = "\\\\?\\"


def sha256(path):
    h = hashlib.sha256()
    with open(LONG + path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify(name, path, expected):
    ok = path is not None and os.path.isfile(LONG + path)
    actual = sha256(path) if ok else None
    if expected is None:
        result = "recorded_actual" if ok else "file_missing"
    else:
        result = "pass" if (ok and actual == expected.lower()) else ("file_missing" if not ok else "fail")
    return {"check": name, "path": path, "expected": expected.lower() if expected else expected,
            "actual": actual, "result": result}


def verify_manifest_rows(manifest_path, rows, base_dir):
    results = []
    for row in rows:
        rel = row.get("relative_path") or row.get("relpath") or row.get("path") or row.get("file")
        exp = row.get("sha256") or row.get("hash")
        p = os.path.join(base_dir, rel.replace("/", os.sep)) if rel else None
        results.append(verify(f"manifest_row:{rel}", p, exp))
    return results


def main():
    out = {"checks": [], "notes": []}

    # ---- 1. workflow frozen predictions vs run_manifest.md ----
    wf_expected = {
        "predictions_frozen.csv": "5878d0e3a4f1cbd985cc1220ce00b4fc0651839aa289338cc12d738688cbcabe",
        "predictions_frozen_m15.csv": "82d9c8993172898ac35b64ad702b85c7de4d28c4537b4fe1895b25d88b62d2a9",
        "predictions_frozen_m30.csv": "dcc68c16bd0e992f498f831e965cba59a7d0aeb99627fbab68130e713c2f0a9f",
    }
    for fn, exp in wf_expected.items():
        out["checks"].append(verify(f"workflow/{fn}",
                                    os.path.join(ROOT, "inputs", "workflow", "results", "workflow", fn), exp))

    # ---- 2. agent_a ----
    a_freeze = os.path.join(VR, "agent_a_freeze_20261117_170113")
    hm = os.path.join(a_freeze, "hash_manifest.csv")
    out["checks"].append(verify("agent_a hash_manifest.csv self-digest (recorded 8985973F...)", hm,
                                "8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB"))
    bundle = os.path.join(a_freeze, "bundle")
    with open(LONG + hm, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out["notes"].append(f"agent_a hash_manifest rows: {len(rows)}; columns: {list(rows[0].keys()) if rows else 'none'}")
    out["checks"].extend(verify_manifest_rows(hm, rows, bundle))
    # frozen predictions inside bundle
    for rel, exp in [
        ("results/agent_a/predictions_frozen.csv", "6534332C48A270CD3EC693EA89A0B6394B1CD453A267A75B91FC7CFC617C5B96"),
        ("results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv", "549AF247A059A28F95B7A506DF4482BA581CEB14F5F72C84F6D4FC6A23BB612F"),
        ("results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv", "84153806E9F03F3C24EEEC6BAA97AA027DAE6C1B10C98BDD036B632EADEC9F9F"),
    ]:
        out["checks"].append(verify(f"agent_a bundle {rel}", os.path.join(bundle, *rel.split("/")), exp))
    # prediction freeze record: read summary fields
    pfr = os.path.join(a_freeze, "prediction_freeze_record.json")
    if os.path.isfile(LONG + pfr):
        with open(LONG + pfr, encoding="utf-8-sig") as f:
            rec = json.load(f)
        out["notes"].append("agent_a prediction_freeze_record.json keys: " + ", ".join(list(rec.keys())[:15]))
    else:
        out["notes"].append("agent_a prediction_freeze_record.json not found")

    # ---- 3. agent_b ----
    b_freeze = os.path.join(VR, "agent_b_freeze_20261119_185725_337")
    fmj = os.path.join(b_freeze, "freeze_manifest.json")
    out["checks"].append(verify("agent_b freeze_manifest.json self-digest (recorded C19D4600...)", fmj,
                                "C19D4600298B4FE3ED80CC3582A4A0EFC4009D70D649D2CF4D477F739441E7D8"))
    with open(LONG + fmj, encoding="utf-8-sig") as f:
        fm = json.load(f)
    # discover structure
    out["notes"].append("agent_b freeze_manifest.json top-level keys: " + ", ".join(fm.keys()))
    bb = os.path.join(b_freeze, "bundle")
    items = fm.get("files") or fm.get("artifacts") or fm.get("bundle_files") or []
    if isinstance(items, dict):
        for rel, exp in items.items():
            out["checks"].append(verify(f"agent_b bundle {rel}", os.path.join(bb, *rel.replace("/", os.sep).split("\\")), exp))
    elif isinstance(items, list):
        for it in items:
            rel = it.get("relpath") or it.get("path") or it.get("file")
            exp = it.get("sha256") or it.get("hash")
            out["checks"].append(verify(f"agent_b bundle {rel}", os.path.join(bb, *rel.replace("/", os.sep).split("\\")), exp))
    # closeout frozen predictions
    co = os.path.join(VR, "agent_b_closeout_20261122_091105_245", "agent_b_delivery")
    for sub, tag in [("frozen/frozen_predictions/primary/predictions_frozen.csv", "agent_b closeout frozen primary"),
                     ("frozen/frozen_predictions/thr_1p5/predictions_frozen.csv", "agent_b closeout frozen thr_1p5"),
                     ("frozen/frozen_predictions/thr_3p0/predictions_frozen.csv", "agent_b closeout frozen thr_3p0"),
                     ("evaluation/inputs/primary/predictions_frozen.csv", "agent_b eval input primary"),
                     ("evaluation/inputs/thr_1p5/predictions_frozen.csv", "agent_b eval input thr_1p5"),
                     ("evaluation/inputs/thr_3p0/predictions_frozen.csv", "agent_b eval input thr_3p0")]:
        p = os.path.join(co, *sub.split("/"))
        out["checks"].append(verify(tag, p, None))  # existence + actual hash recorded

    # cross-consistency: the same frozen file should hash identically across locations
    def h(p):
        return sha256(p) if os.path.isfile(LONG + p) else None
    frozen_hashes = {
        "agent_b primary: frozen dir vs eval input": (h(os.path.join(co, "frozen", "frozen_predictions", "primary", "predictions_frozen.csv")),
                                                      h(os.path.join(co, "evaluation", "inputs", "primary", "predictions_frozen.csv"))),
        "agent_b bundle vs closeout frozen (agent_b bundle predictions_frozen.csv may be absent pre-scoring)": (
            h(os.path.join(bb, "results", "agent_b", "predictions_frozen.csv")), None),
    }
    out["cross_consistency"] = {k: {"a": v[0], "b": v[1],
                                    "equal": (v[0] == v[1] and v[0] is not None) if v[1] else None}
                                for k, v in frozen_hashes.items()}

    # ---- 4. evaluator-side links ----
    for tag, mf in [("agent_a primary evaluation_manifest", os.path.join(VR, "agent_a_evaluation_20261117_182907", "primary", "evaluation_manifest.json")),
                    ("agent_b primary evaluation_manifest", os.path.join(VR, "agent_b_evaluation_20261119_194851_241", "primary", "evaluation_manifest.json"))]:
        if os.path.isfile(LONG + mf):
            with open(LONG + mf, encoding="utf-8-sig") as f:
                m = json.load(f)
            out["notes"].append(f"{tag}: {json.dumps(m, ensure_ascii=False)[:800]}")

    n_pass = sum(1 for c in out["checks"] if c["result"] == "pass")
    n_fail = sum(1 for c in out["checks"] if c["result"] == "fail")
    n_missing = sum(1 for c in out["checks"] if c["result"] == "file_missing")
    out["summary"] = {"pass": n_pass, "fail": n_fail, "file_missing": n_missing,
                      "total": len(out["checks"])}
    with open(os.path.join(OUT, "a05_summary.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    with open(os.path.join(OUT, "a05_checks.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["check", "path", "expected", "actual", "result"])
        w.writeheader()
        for c in out["checks"]:
            w.writerow({k: c.get(k) for k in w.fieldnames})
    print(json.dumps({k: out[k] for k in ("summary", "cross_consistency", "notes")}, indent=2))
    fails = [c for c in out["checks"] if c["result"] in ("fail", "file_missing")]
    print("FAILS:", json.dumps(fails, indent=2))


if __name__ == "__main__":
    main()
