"""a23_publish_correction.py — publishes the corrected S1 delivery (v2) to the
existing private repository. Payload files are frozen FIRST, then the delivery
manifest and inventory are generated, then ONE additive commit is created
(parent = current head, ref updated with force=false; no amend, no force-push),
then verification (remote tree == local exactly; only S1-dir paths changed;
fresh zipball checked against the delivered manifest) and a receipt saved
OUTSIDE the payload.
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
    inv = {"delivery_id": "S1_supplement_20261127_124513", "manifest_version": 3,
           "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "note": ("correction delivery: payload frozen before manifest; inventory lists "
                    "every delivered file except itself and the manifest; the manifest "
                    "lists every file except itself, including this inventory"),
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


def readme_update(token, current):
    if "audit_addendum_v2.md" in current:
        return None
    marker = "Current supplementary report: [`audit_addendum.md`]"
    if marker not in current:
        marker = "Current supplementary report:"
    gh_web = "https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit/blob/main"
    addition = (
        "\n\n### Correction delivery (2026-11-27, focused correction)\n\n"
        "The focused correction supersedes parts of the S1 supplement: the current "
        "supplementary report is now "
        f"[`audit_addendum_v2.md`]({gh_web}/{AUD_REL}/audit_addendum_v2.md) "
        "and the corrected comparison is "
        f"[`methodological_comparison_v2.md`]({gh_web}/{AUD_REL}/methodological_comparison_v2.md). "
        "Confirmed C errors corrected: the workflow's incremental validation delta "
        "(now +0.00358243017, point estimate; the earlier +0.000416/CI claim was Agent A's "
        "number and no workflow validation CI exists), the Platt fit accounting "
        "(sklearn 1.9.1 `ensemble='auto'`→True: 5 (estimator, calibrator) pairs on "
        "expanding windows, averaged, no separate full-training fit), and the "
        "S&P-only final-selection asymmetry (present structurally in BOTH A — 12 of 28 "
        "eligible — and B — 8 of 8; only the workflow is fully symmetric). "
        "v1 documents are preserved alongside. "
        f"Manifest: [`delivery_manifest.sha256`]({gh_web}/{AUD_REL}/delivery_manifest.sha256).\n")
    if marker in current:
        idx = current.index(marker)
        return current[:idx] + addition + "\n" + current[idx:]
    return current + addition


def main():
    global LOG_PATH
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    LOG_PATH = os.path.join(RECEIPT_DIR, "a23_publish_log.txt")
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
    parent = head
    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{head}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in tree.get("tree", []) if t.get("type") == "blob"}
    expected = {f"{AUD_REL}/{rel}": sha for rel, sha in local.items()}
    drift = {p for p, sha in expected.items() if remote.get(p) != sha}
    log(f"drifted/missing payload files: {sorted(p.split('/')[-1] for p in drift)}")

    # README update
    s, rm = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref=main", token)
    current = base64.b64decode(rm["content"]).decode("utf-8")
    readme_new = readme_update(token, current)
    changed_readme = readme_new is not None

    entries = []
    if drift or changed_readme:
        upload = set(drift)
        if changed_readme:
            upload.add("__README__")
        for path in sorted(upload):
            if path == "__README__":
                data = readme_new.encode("utf-8")
                sha = blob_sha(data)
                path = "README.md"
            else:
                rel = path.split(f"{AUD_REL}/", 1)[1]
                data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
                sha = local[rel]
            s, resp = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/blobs", token,
                                       {"content": base64.b64encode(data).decode("ascii"),
                                        "encoding": "base64"})
            if s != 201 or resp.get("sha") != sha:
                raise SystemExit(f"blob mismatch: {path}")
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": sha})
        s, newtree = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/trees", token,
                                      {"base_tree": hc["tree"]["sha"], "tree": entries})
        if s != 201:
            raise SystemExit(f"tree failed: {s}")
        s, newc = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/commits", token,
                                   {"message": ("Correct S1 supplement (workflow validation delta, "
                                                "Platt fit accounting, S&P-only fairness, taxonomy "
                                                "traceability); consistent delivery manifest"),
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
    if readme_new is not None and remote.get("README.md") != blob_sha(readme_new.encode("utf-8")):
        raise SystemExit("README not updated as expected")
    if readme_new is None:
        s, rm2 = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/contents/README.md?ref={head}", token)
        cur = base64.b64decode(rm2["content"]).decode("utf-8") if s == 200 else ""
        if "audit_addendum_v2.md" not in cur:
            raise SystemExit("README lacks the correction section")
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
    extract_root = r"C:\Users\carol\vix-dl-s1c"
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
    # unexpected payload files (files in the delivered supplement dir not listed)
    listed = {rel for _, rel in rows}
    unexpected = []
    for dp, dn, fn in os.walk(os.path.normpath(os.path.join(extracted, AUD_REL))):
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, os.path.normpath(os.path.join(extracted, AUD_REL))).replace(os.sep, "/")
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
        "previous_head": parent, "commit": head,
        "commit_parents": [parent],
        "history": ("linear additive commits only: closeout deliver -> S1 supplement -> "
                    "alignment -> correction; no amend, no force-push, visibility unchanged"),
        "delivery_integrity_note": ("the previous S1 delivery had 27/28 manifest matches "
                                    "(DEC-S1-003 appended to decisions.md after manifest "
                                    "generation); this delivery froze the payload before "
                                    "manifest generation and supersedes it"),
        "tree_verification": {"remote_blobs": len(remote), "mismatches": [],
                              "only_s1_paths_changed": True},
        "fresh_download": {"zipball_bytes": len(zdata), "extracted_root": extracted,
                           "manifest_rows": len(rows), "files_hash_verified": checked,
                           "unexpected_payload_files": unexpected, "problems": []},
        "delivery_files": len(allf) + 1,
        "delivery_manifest": f"{AUD_REL}/delivery_manifest.sha256",
        "delivery_manifest_sha256": sha256(os.path.join(AUD, "delivery_manifest.sha256")),
        "delivery_inventory_sha256": sha256(os.path.join(AUD, "delivery_inventory.json")),
        "final_export": meta,
        "limitations": [
            "final completeness of the session export is as-of-export only",
            "no complete API request capture claimed",
            "V26/V27/V31/V35 remain non verificabile / non eseguito",
            "B04/B11/B12/B13 cells remain non valutabili (controlled experiments not executed)",
            "C's own B09 status remains 'Sospetto', pending human review",
            "researcher approval is not independent human numerical verification",
        ],
        "publication_method": ("GitHub REST Git Data API; token from Windows Credential "
                               "Manager, never printed; no git/gh binary; additive commit "
                               "with force=false ref update"),
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
    }
    receipt_path = os.path.join(RECEIPT_DIR, "receipt_s1_correction.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    log(f"RECEIPT: {receipt_path}")
    log(f"COMMIT: {head}")
    log(f"REPO: {repo['html_url']}")


if __name__ == "__main__":
    main()
