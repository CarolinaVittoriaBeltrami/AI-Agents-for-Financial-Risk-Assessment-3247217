"""a24_publish_v3.py — publishes the v3 reporting correction of the S1
supplement additively to the existing private repository. Payload frozen
first (all v3 files, b05 outputs, decisions with DEC-S1-005), then
delivery_manifest.sha256 / delivery_inventory.json regenerated, then ONE
additive commit (parent = head, ref updated force=false), then verification
(remote tree == local exactly; only S1-dir paths and README changed relative
to the parent; fresh zipball verified against the delivered manifest; 0
unexpected payload files) and a receipt saved OUTSIDE the payload.
"""
import base64
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\Users\carol\vix-agent-c\results\audit\publication_scripts")
import pubgh  # noqa: E402

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"
AUD_REL = "results/audit/S1_supplement_20261127_124513"
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
RECEIPT_DIR = rf"C:\Users\carol\vix-agent-c\results\audit\publication_{STAMP}"
LOG_PATH = None
LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")


def log(msg):
    print(msg)
    if LOG_PATH:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def blob_sha(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def rebuild():
    files = []
    for dp, dn, fn in os.walk(AUD):
        for name in sorted(fn):
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, AUD).replace(os.sep, "/")
            if rel in ("delivery_manifest.sha256", "delivery_inventory.json"):
                continue
            files.append((rel, sha256(full), os.path.getsize(full)))
    files.sort()
    inv = {"delivery_id": "S1_supplement_20261127_124513", "manifest_version": 4,
           "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "note": ("v3 reporting-correction delivery: payload frozen before manifest; "
                    "inventory lists every delivered file except itself and the manifest"),
           "files": [{"path": r, "bytes": b, "sha256": s} for r, s, b in files],
           "file_count": len(files)}
    with open(os.path.join(AUD, "delivery_inventory.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(inv, f, indent=2)
    allf = files + [("delivery_inventory.json",
                     sha256(os.path.join(AUD, "delivery_inventory.json")),
                     os.path.getsize(os.path.join(AUD, "delivery_inventory.json")))]
    allf.sort()
    with open(os.path.join(AUD, "delivery_manifest.sha256"), "w", encoding="utf-8", newline="") as f:
        f.write("".join(f"{s}  {r}\n" for r, s, b in allf))
    return allf


def readme_update(current):
    if "methodological_comparison_v3.md" in current:
        return None
    gh_web = f"https://github.com/{pubgh.SLUG}/blob/main"
    addition = (
        "\n\n### Reporting correction (2026-11-28) — current supplementary report\n\n"
        "The consolidated 63-row table built from the saved confirmatory files "
        f"([`outputs/b05_saved_comparisons_table.csv`]({gh_web}/{AUD_REL}/outputs/b05_saved_comparisons_table.csv)) "
        "corrects the v2.0 pass-pattern narrative. Current supplementary report: "
        f"[`audit_addendum_v3.md`]({gh_web}/{AUD_REL}/audit_addendum_v3.md); corrected comparison: "
        f"[`methodological_comparison_v3.md`]({gh_web}/{AUD_REL}/methodological_comparison_v3.md). "
        "Saved PASS totals (test partition): workflow 6/7, 5/7, 3/7; Agent A 4/7, 4/7, 0/7; "
        "Agent B 1/7, 0/7, 0/7 for -2%, -1.5%, -3%; Agent B primary test Model 3 Brier "
        "0.030499679270367466. 63/63 saved rows agree with Agent C's recomputation (0 conflicts). "
        "These counts do not replace the pre-specified H1 rule. "
        f"Manifest: [`delivery_manifest.sha256`]({gh_web}/{AUD_REL}/delivery_manifest.sha256).\n")
    return current + addition


def main():
    global LOG_PATH
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    LOG_PATH = os.path.join(RECEIPT_DIR, "a24_publish_log.txt")
    token, _ = pubgh.get_token()
    allf = rebuild()
    local = {}
    for rel, s256, size in allf:
        data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
        local[rel] = blob_sha(data)
    man_local = open(os.path.join(AUD, "delivery_manifest.sha256"), "rb").read()
    local["delivery_manifest.sha256"] = blob_sha(man_local)

    s, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if s != 200 or not repo.get("private") or \
            (repo.get("owner") or {}).get("login", "").lower() != pubgh.OWNER.lower():
        raise SystemExit("repository state check failed")
    s, ref = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/ref/heads/main", token)
    head = ref["object"]["sha"]
    s, hc = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/commits/{head}", token)
    if s != 200:
        raise SystemExit("head commit fetch failed")
    parent = head
    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{head}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in tree.get("tree", []) if t.get("type") == "blob"}
    expected = {f"{AUD_REL}/{rel}": sha for rel, sha in local.items()}
    drift = {p for p, sha in expected.items() if remote.get(p) != sha}
    log(f"drifted/missing payload files: {sorted(p.split('/')[-1] for p in drift)}")

    s, rm = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref=main", token)
    current = base64.b64decode(rm["content"]).decode("utf-8")
    readme_new = readme_update(current)
    changed_readme = readme_new is not None

    entries = []
    if drift or changed_readme:
        upload = set(drift)
        if changed_readme:
            upload.add("__README__")
        for path in sorted(upload):
            if path == "__README__":
                data = readme_new
                sha = blob_sha(data)
                path = "README.md"
            else:
                rel = path.split(f"{AUD_REL}/", 1)[1]
                data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
                sha = local[rel]
            s, resp = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/blobs", token,
                                       {"content": base64.b64encode(data.encode("utf-8") if isinstance(data, str) else data).decode("ascii"),
                                        "encoding": "base64"})
            if s != 201 or resp.get("sha") != sha:
                raise SystemExit(f"blob mismatch: {path}")
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": sha})
        s, newtree = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/trees", token,
                                      {"base_tree": hc["tree"]["sha"], "tree": entries})
        if s != 201:
            raise SystemExit(f"tree failed: {s}")
        s, newc = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/commits", token,
                                   {"message": ("Reporting correction of the S1 comparison: one "
                                                "consolidated table from the 63 saved confirmatory "
                                                "rows; saved PASS totals and B Model 3 Brier corrected; "
                                                "0 conflicts between saved sources and recomputation"),
                                    "tree": newtree["sha"], "parents": [head]})
        if s != 201:
            raise SystemExit(f"commit failed: {s}")
        s, _ = pubgh.gh_request("PATCH", f"/repos/{pubgh.SLUG}/git/refs/heads/main", token,
                                {"sha": newc["sha"], "force": False})
        if s != 200:
            raise SystemExit("ref update failed")
        head = newc["sha"]
        log(f"correction commit created: {head}")
    else:
        log("no drift and no README change; nothing to commit")

    # verification
    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{head}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in tree.get("tree", []) if t.get("type") == "blob"}
    mism = [p for p, sha in expected.items() if remote.get(p) != sha]
    if mism:
        raise SystemExit(f"tree still differs: {mism}")
    if readme_new is not None and remote.get("README.md") != blob_sha(readme_new):
        raise SystemExit("README not updated as expected")
    if readme_new is None:
        cur_text = ""
        s, rm2 = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref={head}", token)
        if s == 200:
            cur_text = base64.b64decode(rm2["content"]).decode("utf-8")
        if "methodological_comparison_v3.md" not in cur_text:
            raise SystemExit("README lacks the v3 correction section")
    s, ptree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{parent}?recursive=1", token)
    pblobs = {t["path"]: t["sha"] for t in ptree.get("tree", []) if t.get("type") == "blob"}
    changed_outside = [p for p in set(remote) | set(pblobs)
                       if remote.get(p) != pblobs.get(p) and not p.startswith(f"{AUD_REL}/")
                       and not (p == "README.md" and changed_readme)]
    if changed_outside:
        raise SystemExit(f"files changed outside the supplement dir: {changed_outside}")
    log("remote tree == local delivery exactly; only S1-dir paths (and README) changed")

    s, zdata = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/zipball/{head}",
                                token, accept="application/vnd.github+json", raw=True)
    if s != 200:
        raise SystemExit("zipball download failed")
    dl = os.path.join(RECEIPT_DIR, "fresh_download")
    if os.path.exists(dl):
        shutil.rmtree(dl)
    os.makedirs(dl, exist_ok=True)
    open(os.path.join(dl, "zipball.zip"), "wb").write(zdata)
    extract_root = r"C:\Users\carol\vix-dl-s1v3"
    if os.path.exists(extract_root):
        shutil.rmtree(extract_root)
    os.makedirs(extract_root, exist_ok=True)
    extracted = os.path.join(extract_root, head[:12])
    with zipfile.ZipFile(os.path.join(dl, "zipball.zip")) as z:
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
    man_dl = open("\\\\?\\" + os.path.normpath(
        os.path.join(extracted, AUD_REL, "delivery_manifest.sha256")), "rb").read()
    if man_local != man_dl:
        raise SystemExit("delivered manifest differs from local")
    rows = [m.groups() for m in (LINE.match(l) for l in man_dl.decode("utf-8").splitlines()) if m]
    checked, problems = 0, []
    for expected_sha, rel in rows:
        p = "\\\\?\\" + os.path.normpath(os.path.join(extracted, AUD_REL, rel.replace("/", os.sep)))
        if not os.path.isfile(p):
            problems.append(f"missing: {rel}")
            continue
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != expected_sha:
            problems.append(f"hash mismatch: {rel}")
        else:
            checked += 1
    listed = {rel for _, rel in rows}
    unexpected = []
    sup_dir = os.path.normpath(os.path.join(extracted, AUD_REL))
    for dp, dn, fn in os.walk(sup_dir):
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, sup_dir).replace(os.sep, "/")
            if rel not in listed and rel != "delivery_manifest.sha256":
                unexpected.append(rel)
    if problems or unexpected:
        raise SystemExit(json.dumps({"problems": problems, "unexpected": unexpected}))
    log(f"fresh zipball verified: {checked}/{len(rows)} manifest rows hash-verified; 0 unexpected payload files")

    s, repo2 = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if not (repo2.get("private") and repo2.get("default_branch") == "main"):
        raise SystemExit("final privacy/branch check failed")

    meta = json.load(open(os.path.join(AUD, "transcripts", "final_export_metadata_s1.json"),
                          encoding="utf-8"))
    receipt = {
        "verified_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "repository": repo["html_url"], "owner": repo["owner"]["login"],
        "visibility": repo["visibility"], "branch": repo["default_branch"],
        "previous_head": parent, "commit": head, "commit_parents": [parent],
        "history": ("linear additive commits only; no amend, no force-push, visibility unchanged"),
        "tree_verification": {"remote_blobs": len(remote), "mismatches": [],
                              "only_s1_paths_and_readme_changed": True},
        "fresh_download": {"zipball_bytes": len(zdata), "extracted_root": extracted,
                           "manifest_rows": len(rows), "files_hash_verified": checked,
                           "unexpected_payload_files": unexpected, "problems": []},
        "delivery_files": len(allf) + 1,
        "delivery_manifest": f"{AUD_REL}/delivery_manifest.sha256",
        "delivery_manifest_sha256": sha256(os.path.join(AUD, "delivery_manifest.sha256")),
        "delivery_inventory_sha256": sha256(os.path.join(AUD, "delivery_inventory.json")),
        "final_export": meta,
        "corrections_in_this_delivery": [
            "workflow -1.5% SP-only vs expanding FAIL (5/7)",
            "workflow -3%: three comparisons PASS (3/7)",
            "Agent A -2%/-1.5% SP-only vs fixed and expanding FAIL (4/7 each)",
            "Agent B primary test Model 3 Brier 0.030499679270367466",
            "63/63 saved rows verified with 0 conflicts against the prior recomputation",
        ],
        "limitations": [
            "final completeness of the session export is as-of-export only",
            "no complete API request capture claimed",
            "V26/V27/V31/V35 remain non verificabile / non eseguito",
            "B04/B11/B12/B13 cells remain non valutabili (controlled experiments not executed)",
            "C's own B09 status remains 'Sospetto', pending human review",
            "researcher approval is not independent human numerical verification",
            "PASS counts describe saved test-partition rows and do not replace the pre-specified H1 rule",
        ],
        "publication_method": ("GitHub REST Git Data API; token from Windows Credential "
                               "Manager, never printed; no git/gh binary; additive commit "
                               "with force=false ref update"),
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
    }
    receipt_path = os.path.join(RECEIPT_DIR, "receipt_s1_v3_reporting.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    log(f"RECEIPT: {receipt_path}")
    log(f"COMMIT: {head}")
    log(f"REPO: {repo['html_url']}")


if __name__ == "__main__":
    main()
