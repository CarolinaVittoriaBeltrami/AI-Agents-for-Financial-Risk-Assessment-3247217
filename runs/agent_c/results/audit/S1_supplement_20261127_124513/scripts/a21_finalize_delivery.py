"""a21_finalize_delivery.py — final additive alignment of the S1 delivery:

- rebuilds delivery_inventory.json (excluding itself and the manifest, so no
  self-referential hash) and delivery_manifest.sha256 (lists every file except
  itself, including the final inventory);
- compares the remote tree with the local blob map; if identical, skips
  creation; otherwise uploads changed blobs and creates ONE additive commit
  (parent = current head, ref updated with force=false);
- console output is written to the receipt directory (outside the delivered
  directory) so no delivered file changes after the commit;
- verifies: remote tree == local exactly; only S1-dir paths changed relative
  to the parent tree; fresh zipball verified against the delivered manifest;
  prior audit files still present;
- saves the publication receipt (receipt_supplement_s1.json).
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
    inv = {"delivery_id": "S1_supplement_20261127_124513", "manifest_version": 2,
           "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "note": ("inventory lists every delivered file except itself and "
                    "delivery_manifest.sha256; the manifest lists every file "
                    "except itself, including this inventory"),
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


def main():
    global LOG_PATH
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    LOG_PATH = os.path.join(RECEIPT_DIR, "a21_finalize_log.txt")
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
    s, commit = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/commits/{head}", token)
    parent = commit["parents"][0]["sha"]

    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{head}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in tree.get("tree", []) if t.get("type") == "blob"}
    expected = {f"{AUD_REL}/{rel}": sha for rel, sha in local.items()}

    drift = {p: (remote.get(p), sha) for p, sha in expected.items() if remote.get(p) != sha}
    extra_now = sorted(set(remote) - set(expected))
    log(f"drifted files: {sorted(p.split('/')[-1] for p in drift)}")
    log(f"paths outside supplement: {len(extra_now)}")

    created = False
    head_prev = head
    if drift:
        changed = [p for p in drift]
        entries = []
        for rel, sha in local.items():
            path = f"{AUD_REL}/{rel}"
            if path in drift or path not in remote:
                data = open(os.path.join(AUD, rel.replace("/", os.sep)), "rb").read()
                s, resp = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/blobs", token,
                                           {"content": base64.b64encode(data).decode("ascii"),
                                            "encoding": "base64"})
                if s != 201 or resp.get("sha") != sha:
                    raise SystemExit(f"blob mismatch {rel}")
                entries.append({"path": path, "mode": "100644", "type": "blob", "sha": sha})
        if not entries:
            raise SystemExit("drift detected but no changed entries found")
        s, hc = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/commits/{head}", token)
        if s != 200:
            raise SystemExit(f"head commit fetch failed: HTTP {s}")
        s, newtree = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/trees", token,
                                      {"base_tree": hc["tree"]["sha"], "tree": entries})
        if s != 201:
            raise SystemExit(f"tree failed: {s}")
        s, newc = pubgh.gh_request("POST", f"/repos/{pubgh.SLUG}/git/commits", token,
                                   {"message": ("Align S1 delivery with final script/log state "
                                                "(additive; delivery manifest regenerated)"),
                                    "tree": newtree["sha"], "parents": [head]})
        if s != 201:
            raise SystemExit(f"commit failed: {s}")
        s, _ = pubgh.gh_request("PATCH", f"/repos/{pubgh.SLUG}/git/refs/heads/main", token,
                                {"sha": newc["sha"], "force": False})
        if s != 200:
            raise SystemExit("ref update failed")
        head = newc["sha"]
        parent = head_prev
        created = True
    else:
        log("no drift; delivery already aligned")

    # re-verify remote tree == local exactly
    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{head}?recursive=1", token)
    remote = {t["path"]: t["sha"] for t in tree.get("tree", []) if t.get("type") == "blob"}
    mism = [p for p, sha in expected.items() if remote.get(p) != sha]
    if mism:
        raise SystemExit(f"tree still differs: {mism}")
    # no delivered file changed outside the supplement dir relative to the parent
    s, ptree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{parent}?recursive=1", token)
    pblobs = {t["path"]: t["sha"] for t in ptree.get("tree", []) if t.get("type") == "blob"}
    changed_outside = [p for p in set(remote) | set(pblobs)
                       if remote.get(p) != pblobs.get(p)
                       and not p.startswith(f"{AUD_REL}/")]
    if changed_outside:
        raise SystemExit(f"files changed outside the supplement dir: {changed_outside}")
    log("remote tree == local delivery exactly; prior files unchanged")

    # fresh zipball verification
    s, zdata = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/zipball/{head}",
                                token, accept="application/vnd.github+json", raw=True)
    if s != 200:
        raise SystemExit("zipball download failed")
    dl = os.path.join(RECEIPT_DIR, "fresh_download")
    if os.path.exists(dl):
        shutil.rmtree(dl)
    os.makedirs(dl, exist_ok=True)
    open(os.path.join(dl, "zipball.zip"), "wb").write(zdata)
    extract_root = r"C:\Users\carol\vix-dl-s1f"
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
    spot = ["results/audit/C_authorized_20261122_172107/audit_report_v3.md",
            "results/audit/C_authorized_20261122_172107/transcripts/auditor_session_closeout.json",
            "docs/Report_Agent_C_chiusura_approvata.docx"]
    for pth in spot:
        if not os.path.isfile("\\\\?\\" + os.path.normpath(os.path.join(extracted, pth.replace("/", os.sep)))):
            problems.append(f"prior file missing: {pth}")
    if problems:
        raise SystemExit(json.dumps(problems))
    log(f"fresh zipball verified: {checked}/{len(rows)} manifest rows hash-verified")

    s, repo2 = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if not (repo2.get("private") and repo2.get("default_branch") == "main"):
        raise SystemExit("final privacy/branch check failed")

    meta = json.load(open(os.path.join(AUD, "transcripts", "final_export_metadata_s1.json"),
                          encoding="utf-8"))
    receipt = {
        "verified_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "repository": repo["html_url"], "owner": repo["owner"]["login"],
        "visibility": repo["visibility"], "branch": repo["default_branch"],
        "commit": head, "commit_parents": [parent] if created else commit["parents"],
        "alignment_commit_created": created,
        "history": ("linear additive commits only: closeout deliver -> S1 supplement -> "
                    "alignment; no amend, no force-push, visibility unchanged"),
        "tree_verification": {"remote_blobs": len(remote),
                              "mismatches": [], "prior_files_unchanged": True},
        "fresh_download": {"zipball_bytes": len(zdata), "extracted_root": extracted,
                           "manifest_rows": len(rows), "files_hash_verified": checked,
                           "problems": [], "prior_files_spot_check": spot},
        "delivery_files": len(allf) + 1,
        "delivery_manifest": f"{AUD_REL}/delivery_manifest.sha256",
        "delivery_manifest_sha256": sha256(os.path.join(AUD, "delivery_manifest.sha256")),
        "delivery_inventory_sha256": sha256(os.path.join(AUD, "delivery_inventory.json")),
        "final_export": meta,
        "limitations": [
            "final completeness of the session export is as-of-export only (session open at export time)",
            "no complete API request capture claimed",
            "per-date risk-bin membership for workflow/agent_a remains non eseguito (V35)",
            "B04/B11/B12/B13 taxonomy cells remain non valutabili (controlled experiments not executed)",
            "researcher approval is not independent human numerical verification",
        ],
        "publication_method": ("GitHub REST Git Data API; token from Windows Credential "
                               "Manager, never printed; no git/gh binary; additive "
                               "commits only with force=false ref updates"),
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
    }
    receipt_path = os.path.join(RECEIPT_DIR, "receipt_supplement_s1.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    log(f"RECEIPT: {receipt_path}")
    log(f"COMMIT: {head}")
    log(f"REPO: {repo['html_url']}")


if __name__ == "__main__":
    main()
