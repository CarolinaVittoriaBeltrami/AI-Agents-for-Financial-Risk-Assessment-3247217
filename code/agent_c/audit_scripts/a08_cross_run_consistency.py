"""a08_cross_run_consistency.py — Agent C check a08 (C8) + clarification sweep.

1. Shared-input identity across workflow / agent_a / agent_b (actual package
   contents compared file by file, not assumed).
2. Independent-evaluator script identity across evaluations and with
   src/verification (inputs/verification).
3. Publication records assessed from documents only (no remote access).
4. Clarification/asymmetric-guidance sweep of decision logs and transcripts.
Standard library only.
"""
import csv
import hashlib
import json
import os
import re

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107", "outputs")
LONG = "\\\\?\\"


def sha256(path):
    h = hashlib.sha256()
    with open(LONG + path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    shared = json.load(open(os.path.join(OUT, "a01_shared_inputs.json"), encoding="utf-8"))
    runs = ["workflow", "agent_a", "agent_b"]
    keys = ["plan.md", "AGENTS.md", "clarifications.md", "data/README.md",
            "pyproject.toml", "uv.lock"]
    ai_files = shared["agent_a"].get("analyst_inputs/*", [])
    table = {}
    for k in keys + ["analyst_inputs/" + f for f in ai_files]:
        table[k] = {r: shared[r].get(k) for r in runs}
    identical_ab = {k: (v["agent_a"] == v["agent_b"] and v["agent_a"] is not None)
                    for k, v in table.items()}
    different = {k: v for k, v in table.items() if len({h for h in v.values() if h}) > 1}
    summary = {
        "files_compared": len(table),
        "agent_a_vs_agent_b_identical": identical_ab,
        "any_A_vs_B_difference": {k: v for k, v in identical_ab.items() if not v},
        "workflow_vs_A_B_differences": different,
        "analyst_inputs_listing": ai_files,
    }

    # evaluator script identity
    ev = {}
    paths = {
        "verification_src_evaluate": os.path.join(ROOT, "inputs", "verification", "src", "verification", "evaluate.py"),
        "a_eval_archive_evaluate": os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                                "agent_a_evaluation_20261117_182907", "archive", "evaluate.py"),
        "a_eval_archive_validate": os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                                "agent_a_evaluation_20261117_182907", "archive", "validate_predictions.py"),
        "b_eval_archive_evaluate": None,
        "verification_src_validate": os.path.join(ROOT, "inputs", "verification", "src", "verification", "validate_predictions.py"),
    }
    # find agent_b archived evaluator
    b_eval_dir = os.path.join(ROOT, "inputs", "verification", "results", "verification",
                              "agent_b_evaluation_20261119_194851_241", "tools", "engine")
    if os.path.isdir(b_eval_dir):
        for fn in os.listdir(b_eval_dir):
            ev["b_eval_tools/" + fn] = sha256(os.path.join(b_eval_dir, fn))
    for k, p in paths.items():
        if p and os.path.isfile(LONG + p):
            ev[k] = sha256(p)
    summary["evaluator_hashes"] = ev
    summary["evaluate_src_vs_agentA_archive_identical"] = (
        ev.get("verification_src_evaluate") == ev.get("a_eval_archive_evaluate"))
    summary["validate_src_vs_agentA_archive_identical"] = (
        ev.get("verification_src_validate") == ev.get("a_eval_archive_validate"))
    # agent_b evaluator engine files listed for manual comparison
    with open(os.path.join(OUT, "a08_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # clarification sweep across decision logs and transcripts
    sweep = []
    targets = []
    for run, base in [("workflow", "inputs/workflow/results/workflow"),
                      ("agent_a", "inputs/agent_a/results/agent_a"),
                      ("agent_b", "inputs/agent_b/results/agent_b")]:
        targets.append((run, os.path.join(ROOT, base, "decisions.md")))
        tr = os.path.join(ROOT, base, "transcripts")
        if os.path.isdir(tr):
            for fn in os.listdir(tr):
                targets.append((run, os.path.join(tr, fn)))
    rx = re.compile(r"clarif|chiedo chiarimento|asymmetric|asimmetr|guidance|stop and ask|critical ambigu", re.I)
    for run, p in targets:
        if not os.path.isfile(LONG + p):
            continue
        try:
            with open(LONG + p, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError as e:
            sweep.append({"run": run, "file": p, "error": str(e)})
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if rx.search(line):
                sweep.append({"run": run, "file": os.path.basename(p), "line": i,
                              "text": line.strip()[:300]})
    with open(os.path.join(OUT, "a08_clarification_sweep.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["run", "file", "line", "text", "error"])
        w.writeheader()
        for s in sweep:
            w.writerow({k: s.get(k, "") for k in w.fieldnames})
    print(json.dumps({"shared_inputs": summary["any_A_vs_B_difference"],
                      "analyst_inputs_listing": ai_files,
                      "evaluate_identical_A_vs_src": summary["evaluate_src_vs_agentA_archive_identical"],
                      "validate_identical_A_vs_src": summary["validate_src_vs_agentA_archive_identical"],
                      "b_eval_tools": {k: v for k, v in ev.items() if k.startswith("b_eval")},
                      "sweep_hits": len(sweep)}, indent=2))


if __name__ == "__main__":
    main()
