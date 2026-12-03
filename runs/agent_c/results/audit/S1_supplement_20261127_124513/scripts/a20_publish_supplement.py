"""a20_publish_supplement.py — additive publication of the complete S1
supplement to the existing private repository (no force-push, no amend, no
visibility change), with README update and full verification + receipt.

Idempotent: if the remote head is already the S1 delivery commit, creation is
skipped and only verification + receipt run.
"""
import base64
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\Users\carol\vix-agent-c\results\audit\publication_scripts")
import pubgh  # noqa: E402

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"
AUD_REL = "results/audit/S1_supplement_20261127_124513"
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
RECEIPT_DIR = rf"C:\Users\carol\vix-agent-c\results\audit\publication_{STAMP}"
LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def blob_sha(data):
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def rebuild_manifest():
    files = []
    for dp, dn, fn in os.walk(AUD):
        for name in sorted(fn):
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, AUD).replace(os.sep, "/")
            if rel == "delivery_manifest.sha256":
                continue
            files.append((rel, sha256(full), os.path.getsize(full)))
    files.sort()
    inventory = {"delivery_id": "S1_supplement_20261127_124513", "manifest_version": 1,
                 "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                 "files": [{"path": r, "bytes": b, "sha256": s} for r, s, b in files],
                 "file_count": len(files)}
    with open(os.path.join(AUD, "delivery_inventory.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(inventory, f, indent=2)
    with open(os.path.join(AUD, "delivery_manifest.sha256"), "w", encoding="utf-8", newline="") as f:
        f.write("".join(f"{s}  {r}\n" for r, s, b in files))
    inv_rel = "delivery_inventory.json"
    for row in inventory["files"]:
        if row["path"] == inv_rel:
            row["sha256"] = sha256(os.path.join(AUD, inv_rel))
            row["bytes"] = os.path.getsize(os.path.join(AUD, inv_rel))
    with open(os.path.join(AUD, "delivery_inventory.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(inventory, f, indent=2)
    return files


def build_readme(token):
    s, rm = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref=main", token)
    if s != 200:
        raise SystemExit(f"README fetch failed: HTTP {s}")
    readme = base64.b64decode(rm["content"]).decode("utf-8")
    if "S1_supplement" in readme:
        return None  # already updated
    base_url = f"https://github.com/{pubgh.SLUG}/blob/main"
    section = f"""

---

## Supplementary audit S1 (2026-11-27) — current supplementary report

The directory [`results/audit/S1_supplement_20261127_124513/`]({base_url}/{AUD_REL}) contains the
complete supplementary audit (authorization of 2026-11-27, verbatim in its
`decisions.md`). Current supplementary report: [`audit_addendum.md`]({base_url}/{AUD_REL}/audit_addendum.md).
It **extends** the original audit and **explicitly supersedes** one earlier
statement: the v1–v3 caveat that Agent B's post-refit validation diagnostics
are "partially in-sample" is withdrawn — code-level verification
([`outputs/b02_calibration_reconciliation.json`]({base_url}/{AUD_REL}/outputs/b02_calibration_reconciliation.json))
shows Agent B's reported validation numbers come exclusively from train-only
fits (Agent C documentation error, corrected; no Agent B implication). All
other original conclusions stand unchanged.

Direct links: [`audit_extension_protocol.md`]({base_url}/{AUD_REL}/audit_extension_protocol.md) ·
[`methodological_comparison.md`]({base_url}/{AUD_REL}/methodological_comparison.md) ·
[`coverage_matrix.csv`]({base_url}/{AUD_REL}/coverage_matrix.csv) ·
[`bias_coverage.csv`]({base_url}/{AUD_REL}/bias_coverage.csv) ·
[`audit_records_addendum.json`]({base_url}/{AUD_REL}/audit_records_addendum.json) ·
[`delivery_manifest.sha256`]({base_url}/{AUD_REL}/delivery_manifest.sha256) ·
[final session export metadata]({base_url}/{AUD_REL}/transcripts/final_export_metadata_s1.json).
No Word reports were produced in the supplement; the approved closeout reports
remain under `docs/`.
"""
    return (readme + section).encode("utf-8")


def verify_and_receipt(token, out, files, new_blobs, rm_sha):
    s, ref = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/ref/heads/main", token)
    commit_sha = ref["object"]["sha"]
    s, commit = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/commits/{commit_sha}", token)
    parent = commit["parents"][0]["sha"]
    s, new_tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{commit_sha}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in new_tree.get("tree", []) if t.get("type") == "blob"}
    s, base_tree_full = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{parent}?recursive=1", token)
    base_blobs = {t["path"]: t["sha"] for t in base_tree_full.get("tree", [])
                  if t.get("type") == "blob"}
    problems = []
    for rel, sha in new_blobs.items():
        path = f"{AUD_REL}/{rel}"
        if remote.get(path) != sha:
            problems.append(f"new file wrong/missing: {path}")
    if rm_sha is not None and remote.get("README.md") != rm_sha:
        problems.append("README.md not updated correctly")
    if rm_sha is None and "S1_supplement" not in _readme_text(token, commit_sha):
        problems.append("README.md lacks the supplement section")
    for path, sha in base_blobs.items():
        if path == "README.md":
            continue
        if remote.get(path) != sha:
            problems.append(f"prior file changed unexpectedly: {path}")
    added = sorted(set(remote) - set(base_blobs))
    unexpected = [p for p in added if p != "README.md" and not p.startswith(f"{AUD_REL}/")]
    if unexpected:
        problems.append(f"unexpected added paths: {unexpected}")
    out["tree_verification"] = {"remote_blobs": len(remote), "added": len(added),
                                "problems": problems}
    if problems:
        raise SystemExit(json.dumps(problems, indent=1))

    s, zdata = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/zipball/{commit_sha}",
                                token, accept="application/vnd.github+json", raw=True)
    if s != 200:
        raise SystemExit(f"zipball download failed: HTTP {s}")
    dl = os.path.join(RECEIPT_DIR, "fresh_download")
    if os.path.exists(dl):
        shutil.rmtree(dl)
    os.makedirs(dl, exist_ok=True)
    zip_path = os.path.join(dl, "zipball.zip")
    open(zip_path, "wb").write(zdata)
    extract_root = r"C:\Users\carol\vix-dl-s1"
    if os.path.exists(extract_root):
        shutil.rmtree(extract_root)
    os.makedirs(extract_root, exist_ok=True)
    extracted = os.path.join(extract_root, commit_sha[:12])
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            parts = info.filename.split("/", 1)
            if len(parts) != 2:
                continue
            target = os.path.normpath(os.path.join(extracted, parts[1]))
            if info.filename.endswith("/"):
                os.makedirs(target, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(info) as src, open("\\\\?\\" + target, "wb") as dst:
                shutil.copyfileobj(src, dst)

    man_local = open(os.path.join(AUD, "delivery_manifest.sha256"), "rb").read()
    man_dl = open("\\\\?\\" + os.path.normpath(
        os.path.join(extracted, AUD_REL, "delivery_manifest.sha256")), "rb").read()
    if man_local != man_dl:
        raise SystemExit("Delivered manifest differs from local manifest.")
    rows = [m.groups() for m in
            (LINE.match(l) for l in man_dl.decode("utf-8").splitlines()) if m]
    checked, problems = 0, []
    for expected, rel in rows:
        p = "\\\\?\\" + os.path.normpath(os.path.join(extracted, AUD_REL, rel.replace("/", os.sep)))
        if not os.path.isfile(p):
            problems.append(f"missing: {rel}")
            continue
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != expected:
            problems.append(f"hash mismatch: {rel}")
        else:
            checked += 1
    spot = ["results/audit/C_authorized_20261122_172107/audit_report_v3.md",
            "results/audit/C_authorized_20261122_172107/transcripts/auditor_session_closeout.json",
            "docs/Report_Agent_C_chiusura_approvata.docx"]
    for pth in spot:
        if not os.path.isfile("\\\\?\\" + os.path.normpath(os.path.join(extracted, pth.replace("/", os.sep)))):
            problems.append(f"prior file missing in fresh download: {pth}")
    out["fresh_download"] = {"zipball_bytes": len(zdata), "extracted_root": extracted,
                             "manifest_rows": len(rows), "files_hash_verified": checked,
                             "problems": problems, "prior_files_spot_check": spot}
    if problems:
        raise SystemExit("Fresh-download verification failed.")

    s, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if not (repo.get("private") and repo.get("default_branch") == "main"):
        raise SystemExit("Final private/default-branch check failed.")
    out["final_check"] = {"private": repo["private"], "default_branch": repo["default_branch"]}

    os.makedirs(RECEIPT_DIR, exist_ok=True)
    meta = json.load(open(os.path.join(AUD, "transcripts", "final_export_metadata_s1.json"),
                          encoding="utf-8"))
    receipt = {
        "verified_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "repository": repo["html_url"], "owner": repo["owner"]["login"],
        "visibility": repo["visibility"], "branch": repo["default_branch"],
        "base_commit": parent, "commit": commit_sha, "commit_parents": [parent],
        "history": ("additive commit on top of the closeout deliver commit; no amend, "
                    "no force-push, visibility unchanged"),
        "tree_verification": out["tree_verification"],
        "fresh_download": out["fresh_download"],
        "delivery_files_committed": len(files) + 1,
        "delivery_manifest": f"{AUD_REL}/delivery_manifest.sha256",
        "delivery_manifest_sha256": sha256(os.path.join(AUD, "delivery_manifest.sha256")),
        "final_export": meta,
        "limitations": [
            "final completeness of the session export is as-of-export only (session open at export time)",
            "no complete API request capture claimed",
            "per-date risk-bin membership for workflow/agent_a remains non eseguito (V35)",
            "B04/B11/B12/B13 taxonomy cells remain non valutabili (controlled experiments not executed)",
            "researcher approval is not independent human numerical verification",
        ],
        "publication_method": out["push_method"],
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
    }
    receipt_path = os.path.join(RECEIPT_DIR, "publication_receipt_s1.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    out["receipt_path"] = receipt_path
    print(json.dumps(out, indent=2))


def _readme_text(token, ref):
    s, rm = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref={ref}", token)
    return base64.b64decode(rm["content"]).decode("utf-8") if s == 200 else ""


def main():
    token, _ = pubgh.get_token()
    out = {}
    files = rebuild_manifest()
    out["delivery_files"] = len(files)

    s, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if s != 200 or not repo.get("private") or \
            (repo.get("owner") or {}).get("login", "").lower() != pubgh.OWNER.lower():
        raise SystemExit(f"Repository state check failed: HTTP {s}")
    out["repository"] = {"private": repo["private"], "owner": repo["owner"]["login"],
                         "default_branch": repo["default_branch"], "html_url": repo["html_url"]}

    s, ref = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/ref/heads/main", token)
    head = ref["object"]["sha"]
    s, commit = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/commits/{head}", token)
    is_resume = commit["commit"]["message"].startswith("Add supplementary audit S1")

    # local blob map
    new_blobs = {}
    for rel, s256, size in files:
        data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
        new_blobs[rel] = blob_sha(data)

    if is_resume:
        out["resumed"] = True
        out["commit"] = head
        out["push_method"] = ("GitHub REST Git Data API; additive commit (parent = previous head); "
                              "ref updated with force=false; no amend, no force-push")
        rm_sha = None
        verify_and_receipt(token, out, files, new_blobs, rm_sha)
        return

    # creation path
    readme_new = build_readme(token)
    if readme_new is None:
        raise SystemExit("README already contains the supplement section; refusing to duplicate.")
    rm_sha = blob_sha(readme_new)
    out["base_commit"] = head
    out["readme_updated"] = True
    entries = []
    for rel, sha in new_blobs.items():
        data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
        s, resp = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/blobs", token,
                                   {"content": base64.b64encode(data).decode("ascii"),
                                    "encoding": "base64"})
        if s != 201 or resp.get("sha") != sha:
            raise SystemExit(f"blob upload mismatch for {rel}: HTTP {s}")
        entries.append({"path": f"{AUD_REL}/{rel}", "mode": "100644", "type": "blob", "sha": sha})
    s, resp = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/blobs", token,
                               {"content": base64.b64encode(readme_new).decode("ascii"),
                                "encoding": "base64"})
    if s != 201 or resp.get("sha") != rm_sha:
        raise SystemExit("README blob upload mismatch")
    entries.append({"path": "README.md", "mode": "100644", "type": "blob", "sha": rm_sha})
    s, base = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/commits/{head}", token)
    s, tree = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/trees", token,
                               {"base_tree": base["commit"]["tree"]["sha"], "tree": entries})
    if s != 201:
        raise SystemExit(f"tree creation failed: HTTP {s}")
    s, new_commit = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/commits", token,
                                     {"message": ("Add supplementary audit S1 (methodological "
                                                  "comparison, taxonomy coverage, B-provenance "
                                                  "correction) with delivery manifest"),
                                      "tree": tree["sha"], "parents": [head]})
    if s != 201:
        raise SystemExit(f"commit creation failed: HTTP {s}")
    s, _ = pubgh.gh_request("PATCH", f"/repos/{pubgh.SLUG}/git/refs/heads/main", token,
                            {"sha": new_commit["sha"], "force": False})
    if s != 200:
        raise SystemExit(f"ref update failed: HTTP {s}")
    out["commit"] = new_commit["sha"]
    out["push_method"] = ("GitHub REST Git Data API; additive commit (parent = previous head); "
                          "ref updated with force=false; no amend, no force-push")
    verify_and_receipt(token, out, files, new_blobs, rm_sha)


if __name__ == "__main__":
    main()
