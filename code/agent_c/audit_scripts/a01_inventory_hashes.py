"""a01_inventory_hashes.py — Agent C check a01 (C8/C4).

Builds a SHA-256 inventory of the audited copies and reference documents,
reconciles it against the researcher's copy_checks.csv and
copied_files_sha256.csv, and verifies that 15-SKILL.md is present and readable.

Read-only. Outputs under results/audit/C_authorized_20261122_172107/outputs/.
"""
import csv
import hashlib
import json
import os
import sys

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
AUDIT = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107")
OUT = os.path.join(AUDIT, "outputs")
os.makedirs(OUT, exist_ok=True)

TARGET_DIRS = {
    "workflow": os.path.join(ROOT, "inputs", "workflow"),
    "agent_a": os.path.join(ROOT, "inputs", "agent_a"),
    "agent_b": os.path.join(ROOT, "inputs", "agent_b"),
    "verification_src": os.path.join(ROOT, "inputs", "verification", "src"),
    "verification_results": os.path.join(ROOT, "inputs", "verification", "results"),
    "audit_prep": os.path.join(ROOT, "results", "audit"),
}
ROOT_DOCS = [
    "plan.md", "AGENTS.md", "clarifications.md", "data/README.md",
    "bias_taxonomy.json", "audit_ontology.json", "15-SKILL.md",
    "audit_protocol.md", "pyproject.toml", "uv.lock",
]


LONG = "\\\\?\\"

def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(LONG + path if not path.startswith(LONG) else path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def walk(dirpath, prefix):
    # Use \\?\-prefixed paths: several files exceed MAX_PATH (260 chars) and are
    # invisible to plain os.walk / os.path.exists in this configuration.
    rows = []
    for dirpath_cur, dirnames, filenames in os.walk(LONG + dirpath):
        dirnames[:] = [d for d in dirnames if d not in {"__pycache__", ".git"}]
        for fn in sorted(filenames):
            p_long = os.path.join(dirpath_cur, fn)
            p = p_long[len(LONG):]
            rel = prefix + "/" + os.path.relpath(p, dirpath).replace("\\", "/")
            try:
                digest = sha256(p_long)
                err = ""
            except OSError as e:
                digest, err = None, str(e)
            rows.append({
                "role": prefix.split("/")[0],
                "relpath": rel,
                "abs_path": p,
                "bytes": os.path.getsize(p_long) if err == "" else None,
                "sha256": digest,
                "error": err,
            })
    return rows


def main():
    inventory = []
    for role, d in TARGET_DIRS.items():
        inventory.extend(walk(d, role))
    for rel in ROOT_DOCS:
        p = os.path.join(ROOT, *rel.split("/"))
        if os.path.isfile(LONG + p):
            try:
                inventory.append({"role": "root_doc", "relpath": rel, "abs_path": p,
                                  "bytes": os.path.getsize(LONG + p), "sha256": sha256(p), "error": ""})
            except OSError as e:
                inventory.append({"role": "root_doc", "relpath": rel, "abs_path": p,
                                  "bytes": None, "sha256": None, "error": str(e)})
        else:
            inventory.append({"role": "root_doc", "relpath": rel, "abs_path": p,
                              "bytes": None, "sha256": None, "error": "NOT_FOUND"})

    inv_path = os.path.join(OUT, "artifact_inventory.csv")
    with open(inv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["role", "relpath", "bytes", "sha256", "error", "abs_path"])
        w.writeheader()
        w.writerows(inventory)

    # Reconcile against researcher's copy_checks.csv (copy-side hashes)
    recon = []
    with open(os.path.join(ROOT, "results", "audit", "copy_check_20261122_094904_189",
                           "copy_checks.csv"), newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            copy = row["copy"]
            status = row["status"]
            recorded = row["copy_sha256"]
            if status != "MATCH":
                recon.append({"copy_path": copy, "researcher_status": status,
                              "recheck": "NOT_RECHECKED", "detail": row.get("detail", "")})
                continue
            if os.path.isfile(LONG + copy):
                actual = sha256(copy)
                ok = (actual == recorded)
                recon.append({"copy_path": copy, "researcher_status": status,
                              "recheck": "MATCH" if ok else "MISMATCH",
                              "detail": "" if ok else f"recorded={recorded} actual={actual}"})
            else:
                recon.append({"copy_path": copy, "researcher_status": status,
                              "recheck": "MISSING_NOW", "detail": "file absent at audit time"})
    rec_path = os.path.join(OUT, "a01_copy_recheck.csv")
    with open(rec_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["copy_path", "researcher_status", "recheck", "detail"])
        w.writeheader()
        w.writerows(recon)

    counts = {}
    for r in recon:
        counts[r["recheck"]] = counts.get(r["recheck"], 0) + 1

    # 15-SKILL.md readability + hash
    skill = os.path.join(ROOT, "15-SKILL.md")
    skill_info = {"path": skill, "present": os.path.isfile(skill)}
    if skill_info["present"]:
        try:
            with open(skill, encoding="utf-8") as f:
                text = f.read()
            skill_info["readable_utf8"] = True
            skill_info["bytes"] = os.path.getsize(skill)
            skill_info["sha256"] = sha256(skill)
            skill_info["front_matter_name"] = text.split("name:", 1)[1].split("\n", 1)[0].strip() if "name:" in text else None
        except Exception as e:  # noqa: BLE001
            skill_info["readable_utf8"] = False
            skill_info["error"] = str(e)

    # Cross-run shared inputs (actual package contents listed, not assumed)
    shared = {}
    for run in ("workflow", "agent_a", "agent_b"):
        d = os.path.join(ROOT, "inputs", run)
        files = {}
        for rel in ["plan.md", "AGENTS.md", "clarifications.md", "data/README.md",
                    "pyproject.toml", "uv.lock"]:
            p = os.path.join(d, *rel.split("/"))
            files[rel] = sha256(p) if os.path.isfile(p) else None
        ai = os.path.join(d, "analyst_inputs")
        if os.path.isdir(ai):
            files["analyst_inputs/*"] = sorted(os.listdir(ai))
            for fn in sorted(os.listdir(ai)):
                files["analyst_inputs/" + fn] = sha256(os.path.join(ai, fn))
        shared[run] = files
    with open(os.path.join(OUT, "a01_shared_inputs.json"), "w", encoding="utf-8") as f:
        json.dump(shared, f, indent=2)

    summary = {
        "inventory_rows": len(inventory),
        "per_role": {r: sum(1 for i in inventory if i["role"] == r) for r in TARGET_DIRS},
        "root_docs": {i["relpath"]: (i["sha256"], i["error"]) for i in inventory if i["role"] == "root_doc"},
        "copy_recheck_counts": counts,
        "skill_file": skill_info,
        "interpreter": sys.version,
    }
    with open(os.path.join(OUT, "a01_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
