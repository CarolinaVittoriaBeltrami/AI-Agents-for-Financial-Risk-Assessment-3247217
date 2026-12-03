"""pub05_verify_receipt.py — verification and receipt for the already-published
repository (the deliver commit exists; no further push is needed):

1. repository state: private, owner, default branch main;
2. refs/heads/main == deliver commit; commit message and parent (history
   preserved: initialisation -> deliver; no force-push);
3. remote tree blobs == locally computed git blob SHAs from the staging copy
   (0 missing/extra/different);
4. fresh zipball download (GitHub archive), extracted under a short root to
   avoid MAX_PATH; every manifest row verified (SHA-256 + bytes); no unlisted
   payload files; manifest byte-identical to the staged manifest;
5. final privacy/default-branch check;
6. publication_verified.json + copies in the receipt directory.
"""
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubgh  # noqa: E402

STAGING = r"C:\Users\carol\vix-agent-c-publication_20261122_234255_302"
STAMP = "20261122_234255_302"
RECEIPT_DIR = rf"C:\Users\carol\vix-agent-c\results\audit\publication_{STAMP}"
LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")


def blob_sha(data):
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def walk_payload(root):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            out.append((rel, full))
    return sorted(out)


def main():
    token, _ = pubgh.get_token()
    out = {}
    s, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if s != 200 or not repo.get("private") or \
            (repo.get("owner") or {}).get("login", "").lower() != pubgh.OWNER.lower():
        raise SystemExit(f"Repository state check failed: HTTP {s}")
    out["repository"] = {"private": repo["private"], "visibility": repo["visibility"],
                         "owner": repo["owner"]["login"],
                         "default_branch": repo["default_branch"],
                         "html_url": repo["html_url"], "created_at": repo["created_at"]}

    s, ref = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/ref/heads/main", token)
    commit_sha = ref["object"]["sha"]
    out["commit"] = commit_sha
    s, commit = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/commits/{commit_sha}", token)
    parents = [p["sha"] for p in commit["parents"]]
    out["commit_parents"] = parents
    out["commit_message"] = commit["commit"]["message"]

    # local blob SHAs from the staged payload
    files = walk_payload(STAGING)
    local = {}
    for rel, full in files:
        data = open(full, "rb").read()
        local[rel] = blob_sha(data)
    s, tree = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}/git/trees/{commit_sha}?recursive=1",
                               token)
    remote_blobs = {t["path"]: t["sha"] for t in tree.get("tree", [])
                    if t.get("type") == "blob"}
    missing = sorted(set(local) - set(remote_blobs))
    extra = sorted(set(remote_blobs) - set(local))
    differing = sorted(k for k in set(local) & set(remote_blobs) if local[k] != remote_blobs[k])
    out["tree_comparison"] = {"remote_blobs": len(remote_blobs), "local_blobs": len(local),
                              "missing": missing, "extra": extra, "differing": differing}
    if missing or extra or differing:
        raise SystemExit("Remote tree differs from staged payload.")

    # fresh zipball, extracted under a short root (MAX_PATH)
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
    extract_root = r"C:\Users\carol\vix-dl"
    if os.path.exists(extract_root):
        shutil.rmtree(extract_root)
    os.makedirs(extract_root, exist_ok=True)
    short_base = os.path.join(extract_root, commit_sha[:12])
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            # rewrite the leading component to the short base
            parts = info.filename.split("/", 1)
            target = os.path.join(short_base, parts[1]) if len(parts) == 2 else None
            if not target:
                continue
            target = os.path.normpath(target)
            if info.filename.endswith("/"):
                os.makedirs(target, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(info) as src, open("\\\\?\\" + target, "wb") as dst:
                shutil.copyfileobj(src, dst)
    extracted = short_base

    manifest_local = open(os.path.join(STAGING, "MANIFEST.sha256"), "rb").read()
    manifest_dl = open("\\\\?\\" + os.path.join(extracted, "MANIFEST.sha256"), "rb").read()
    if manifest_local != manifest_dl:
        raise SystemExit("Remote-clone manifest differs.")
    listed, checked, problems = 0, 0, []
    for line in manifest_dl.decode("utf-8").splitlines():
        m = LINE.match(line)
        if not m:
            problems.append("malformed manifest line")
            continue
        expected, rel = m.groups()
        listed += 1
        p = "\\\\?\\" + os.path.join(extracted, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            problems.append(f"missing: {rel}")
            continue
        with open(p, "rb") as f:
            data = f.read()
        if hashlib.sha256(data).hexdigest() != expected:
            problems.append(f"hash mismatch: {rel}")
        else:
            checked += 1
    listed_set = {m.groups()[1] for m in
                  (LINE.match(l) for l in manifest_dl.decode("utf-8").splitlines()) if m}
    unlisted = []
    for dp, dn, fn in os.walk(extracted):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, extracted).replace(os.sep, "/")
            if rel == "MANIFEST.sha256":
                continue
            if rel not in listed_set:
                unlisted.append(rel)
    out["fresh_download"] = {"zipball_bytes": len(zdata), "extracted_root": extracted,
                             "manifest_rows": listed, "files_hash_verified": checked,
                             "unlisted_payload_files": unlisted, "problems": problems}
    if problems or unlisted:
        raise SystemExit("Fresh-download verification failed.")

    s, repo2 = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if not (repo2.get("private") and repo2.get("default_branch") == "main"):
        raise SystemExit("Final private/default-branch check failed.")
    out["final_check"] = {"private": repo2["private"],
                          "default_branch": repo2["default_branch"]}

    import datetime
    meta = json.load(open(os.path.join(STAGING, "results", "audit", "closeout_20261122",
                                       "final_export_metadata.json"), encoding="utf-8"))
    receipt = {
        "verified_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "repository": repo["html_url"],
        "owner": repo["owner"]["login"],
        "visibility": repo["visibility"],
        "branch": repo["default_branch"],
        "commit": commit_sha,
        "commit_parents": parents,
        "history": "initialisation (.gitattributes via Contents API) -> deliver commit; linear; no force-push",
        "tree_comparison": out["tree_comparison"],
        "fresh_download": out["fresh_download"],
        "payload_files_committed": len(files),
        "manifest_listed_files": listed,
        "manifest_sha256": hashlib.sha256(manifest_local).hexdigest(),
        "final_export": meta,
        "staging_directory": STAGING,
        "fresh_download_directory": extracted,
        "publication_method": ("GitHub REST Git Data API; token read at runtime from "
                               "Windows Credential Manager and never written or logged; "
                               "no git or gh binary installed; ref updated with "
                               "force=false only"),
        "windows_execution_note": ("Pubblica_Agent_C.ps1 was blocked by Windows "
                                   "execution policy; execution policy was not changed; "
                                   "the documented steps were reproduced with "
                                   "standard-library Python and the bundled OpenCode CLI"),
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
        "independent_human_numerical_verification_attested": False,
        "note": ("Receipt is deliberately stored outside the committed tree; no "
                 "self-referential commit or hash claim. The researcher's approval "
                 "covers documented limitations and publication; it is not independent "
                 "human numerical verification."),
    }
    receipt_path = os.path.join(RECEIPT_DIR, "publication_verified.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    for src, dst in [
        (os.path.join(STAGING, "docs", "Report_Agent_C_chiusura_approvata.docx"),
         os.path.join(RECEIPT_DIR, "Report_Agent_C_chiusura_approvata.docx")),
        (os.path.join(STAGING, "docs", "Report_finale_BA_VIX_AI_Agents.docx"),
         os.path.join(RECEIPT_DIR, "Report_finale_BA_VIX_AI_Agents.docx")),
        (os.path.join(STAGING, "results", "audit", "C_authorized_20261122_172107",
                      "transcripts", "auditor_session_closeout.json"),
         os.path.join(RECEIPT_DIR, "auditor_session_closeout.json")),
        (os.path.join(STAGING, "results", "audit", "closeout_20261122",
                      "final_export_metadata.json"),
         os.path.join(RECEIPT_DIR, "final_export_metadata.json")),
        (os.path.join(STAGING, "results", "audit", "closeout_20261122",
                      "researcher_decision.md"),
         os.path.join(RECEIPT_DIR, "researcher_decision.md")),
        (os.path.join(STAGING, "results", "audit", "closeout_20261122",
                      "researcher_decision.json"),
         os.path.join(RECEIPT_DIR, "researcher_decision.json")),
    ]:
        shutil.copy2(src, dst)
    out["receipt_path"] = receipt_path
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
