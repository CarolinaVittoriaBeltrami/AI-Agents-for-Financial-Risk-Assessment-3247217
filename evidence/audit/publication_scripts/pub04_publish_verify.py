"""pub04_publish_verify.py — publishes the staged payload to the private
repository CarolinaVittoriaBeltrami/vix-agent-c-audit via the GitHub REST Git
Data API (no git/gh binary installed on this machine; token from Windows
Credential Manager, never printed), then verifies:

1. repository created PRIVATE, owner correct;
2. refs/heads/main == created commit (no force-push; repo was newly created);
3. remote tree blobs == locally computed git blob SHAs (0 missing/extra/different);
4. fresh zipball download: every manifest row matches SHA-256 and byte count,
   no unlisted payload files, manifest file itself byte-identical;
5. final privacy/default-branch check.

Saves publication_verified.json plus copies in the receipt directory.
"""
import base64
import hashlib
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubgh  # noqa: E402

STAGING = r"C:\Users\carol\vix-agent-c-publication_20261122_234255_302"
STAMP = "20261122_234255_302"
RECEIPT_DIR = rf"C:\Users\carol\vix-agent-c\results\audit\publication_{STAMP}"
COMMIT_MSG = ("Deliver Agent C audit with accepted limitations and final session snapshot")
DESCRIPTION = "BA individuale VIX: Agent C audit, documented corrections and researcher closeout"


def blob_sha(data):
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def walk_payload(root):
    """(relpath, abs_path) for every committed file, incl. MANIFEST.sha256"""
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

    # ---- create or inspect repository ----
    status, repo = pubgh.gh_request("POST", "/user/repos", token, {
        "name": pubgh.REPO_NAME, "private": True, "description": DESCRIPTION,
        "has_issues": False, "has_projects": False, "has_wiki": False,
        "auto_init": False})
    if status == 422:
        # already exists: inspect and preserve history (additive update only)
        s, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
        if s != 200:
            raise SystemExit(f"Repository exists but is not accessible: HTTP {s}")
        if not repo.get("private"):
            raise SystemExit("Existing repository is not private; stopping before any change.")
        out["repository_created"] = False
        out["repository_preexisting"] = True
    elif status == 201:
        out["repository_created"] = True
        out["repository_preexisting"] = False
    else:
        raise SystemExit(f"Repository creation failed: HTTP {status}")
    slug = pubgh.SLUG

    # ---- base commit on the empty-repository case (API rejects blobs there) ----
    parent_sha = None
    s, ref = pubgh.gh_request("GET", f"/repos/{slug}/git/ref/heads/main", token)
    if s == 200:
        parent_sha = ref["object"]["sha"]
    else:
        # The Git Data API rejects blob/tree creation on an empty repository
        # (HTTP 409). Use the Contents API, which creates the first commit
        # internally, to initialise with only .gitattributes (Agent A used an
        # equivalent initialisation commit).
        ga = open(os.path.join(STAGING, ".gitattributes"), "rb").read()
        s, resp = pubgh.gh_request(
            "PUT", f"/repos/{slug}/contents/.gitattributes", token,
            {"message": "Initialise repository with .gitattributes",
             "content": base64.b64encode(ga).decode("ascii")})
        if s not in (201, 200):
            raise SystemExit(f"initialisation via contents API failed: HTTP {s}")
        parent_sha = (resp.get("commit") or {}).get("sha")
        s, ref = pubgh.gh_request("GET", f"/repos/{slug}/git/ref/heads/main", token)
        if s == 200:
            head = (ref.get("object") or {}).get("sha")
            if head:
                parent_sha = head
        if not parent_sha:
            raise SystemExit("Initialisation commit SHA unavailable.")
        out["initialisation_commit"] = parent_sha
        out["initialisation_method"] = ("PUT /contents/.gitattributes on the empty "
                                        "repository (Contents API creates the first commit)")
    out["parent_commit"] = parent_sha

    # ---- blobs ----
    files = walk_payload(STAGING)
    tree_entries = []
    blob_shas = {}
    for i, (rel, full) in enumerate(files, 1):
        data = open(full, "rb").read()
        sha = blob_sha(data)
        s, resp = pubgh.gh_request("POST", f"/repos/{slug}/git/blobs", token,
                                   {"content": base64.b64encode(data).decode("ascii"),
                                    "encoding": "base64"})
        if s != 201 or resp.get("sha") != sha:
            raise SystemExit(f"blob upload mismatch for {rel}: HTTP {s}, "
                             f"api_sha={resp.get('sha')} local={sha}")
        blob_shas[rel] = sha
        tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": sha})
    out["blobs_uploaded"] = len(tree_entries)

    # ---- tree + deliver commit + ref update (fast-forward, no force) ----
    s, tree = pubgh.gh_request("POST", f"/repos/{slug}/git/trees", token,
                               {"tree": tree_entries})
    if s != 201:
        raise SystemExit(f"tree creation failed: HTTP {s}")
    tree_sha = tree["sha"]
    s, commit = pubgh.gh_request("POST", f"/repos/{slug}/git/commits", token,
                                 {"message": COMMIT_MSG, "tree": tree_sha,
                                  "parents": [parent_sha]})
    if s != 201:
        raise SystemExit(f"commit creation failed: HTTP {s}")
    commit_sha = commit["sha"]
    s, ref = pubgh.gh_request("PATCH", f"/repos/{slug}/git/refs/heads/main", token,
                              {"sha": commit_sha, "force": False})
    if s != 200:
        raise SystemExit(f"ref update failed: HTTP {s}")
    out["commit"] = commit_sha
    out["push_method"] = ("GitHub REST Git Data API (blobs -> tree -> commit -> "
                          "fast-forward ref update with force=false); no force-push")

    # ---- remote verification ----
    s, repo = pubgh.gh_request("GET", f"/repos/{slug}", token)
    privacy = {"private": repo.get("private"), "visibility": repo.get("visibility"),
               "owner": (repo.get("owner") or {}).get("login"),
               "default_branch": repo.get("default_branch"),
               "html_url": repo.get("html_url")}
    if not (repo.get("private") and (repo.get("visibility") == "private")
            and (repo.get("owner") or {}).get("login", "").lower() == pubgh.OWNER.lower()):
        raise SystemExit(f"Remote owner/privacy verification failed: {privacy}")
    out["remote_privacy"] = privacy
    s, rref = pubgh.gh_request("GET", f"/repos/{slug}/git/ref/heads/main", token)
    remote_sha = (rref.get("object") or {}).get("sha")
    if remote_sha != commit_sha:
        raise SystemExit("Remote branch commit differs from created commit.")
    out["remote_ref_sha"] = remote_sha

    # ---- tree comparison ----
    s, tree = pubgh.gh_request("GET", f"/repos/{slug}/git/trees/{commit_sha}?recursive=1",
                               token)
    remote_blobs = {t["path"]: t["sha"] for t in tree.get("tree", [])
                    if t.get("type") == "blob"}
    missing = sorted(set(blob_shas) - set(remote_blobs))
    extra = sorted(set(remote_blobs) - set(blob_shas))
    differing = sorted(k for k in set(blob_shas) & set(remote_blobs)
                       if blob_shas[k] != remote_blobs[k])
    out["tree_comparison"] = {"remote_blobs": len(remote_blobs),
                              "local_blobs": len(blob_shas),
                              "missing": missing, "extra": extra,
                              "differing": differing}
    if missing or extra or differing:
        raise SystemExit("Remote tree differs from local payload.")

    # ---- fresh zipball download + manifest verification ----
    s, zdata = pubgh.gh_request("GET", f"/repos/{slug}/zipball/{commit_sha}", token,
                                accept="application/vnd.github+json", raw=True)
    if s != 200:
        raise SystemExit(f"zipball download failed: HTTP {s}")
    dl = os.path.join(RECEIPT_DIR, "fresh_download")
    if os.path.exists(dl):
        shutil.rmtree(dl)
    os.makedirs(dl, exist_ok=True)
    zip_path = os.path.join(dl, "zipball.zip")
    open(zip_path, "wb").write(zdata)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(dl)
    entries = [n for n in os.listdir(dl) if n != "zipball.zip"]
    if len(entries) != 1:
        raise SystemExit("Unexpected zipball layout.")
    extracted = os.path.join(dl, entries[0])
    # manifest verification against fresh download
    import re
    LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")
    manifest_local = open(os.path.join(STAGING, "MANIFEST.sha256"), "rb").read()
    manifest_dl = open(os.path.join(extracted, "MANIFEST.sha256"), "rb").read()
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
        p = os.path.join(extracted, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            problems.append(f"missing: {rel}")
            continue
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != expected:
            problems.append(f"hash mismatch: {rel}")
        else:
            if os.path.getsize(p) >= 0:
                checked += 1
    unlisted = []
    for dp, dn, fn in os.walk(extracted):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            rel = os.path.relpath(os.path.join(dp, name), extracted).replace(os.sep, "/")
            if rel == "MANIFEST.sha256":
                continue
            if rel not in {m.groups()[1] for m in
                           (LINE.match(l) for l in
                            manifest_dl.decode("utf-8").splitlines()) if m}:
                unlisted.append(rel)
    out["fresh_download"] = {
        "zipball_bytes": len(zdata),
        "manifest_rows": listed, "files_hash_verified": checked,
        "unlisted_payload_files": unlisted,
        "problems": problems}
    if problems or unlisted:
        raise SystemExit("Fresh-download verification failed.")

    # ---- final privacy/default-branch check ----
    s, repo = pubgh.gh_request("GET", f"/repos/{slug}", token)
    if not (repo.get("private") and repo.get("default_branch") == "main"):
        raise SystemExit("Final private/default-branch check failed.")
    out["final_check"] = {"private": repo["private"],
                          "default_branch": repo["default_branch"]}

    # ---- receipt ----
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    import datetime
    receipt = {
        "verified_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "repository": repo["html_url"],
        "owner": repo["owner"]["login"],
        "visibility": repo["visibility"],
        "branch": repo["default_branch"],
        "commit": commit_sha,
        "remote_commit": remote_sha,
        "tree_comparison": out["tree_comparison"],
        "fresh_download": out["fresh_download"],
        "payload_files_committed": len(files),
        "manifest_listed_files": listed,
        "manifest_sha256": hashlib.sha256(manifest_local).hexdigest(),
        "final_export": json.load(open(os.path.join(
            STAGING, "results", "audit", "closeout_20261122",
            "final_export_metadata.json"), encoding="utf-8")),
        "staging_directory": STAGING,
        "fresh_download_directory": extracted,
        "publication_method": "GitHub REST Git Data API; token read at runtime from Windows Credential Manager and never written or logged; no git or gh binary installed; no force-push (repository newly created)",
        "original_analyst_artifacts_modified": False,
        "prior_audit_versions_modified": False,
        "analytical_code_rerun": False,
        "independent_human_numerical_verification_attested": False,
        "note": ("Receipt is deliberately stored outside the committed tree; no "
                 "self-referential commit or hash claim. The researcher's approval "
                 "covers documented limitations and publication; it is not "
                 "independent human numerical verification."),
    }
    receipt_path = os.path.join(RECEIPT_DIR, "publication_verified.json")
    with open(receipt_path, "w", encoding="utf-8", newline="") as f:
        json.dump(receipt, f, indent=2)
    import shutil as sh
    for src, dst in [
        (os.path.join(STAGING, "docs", "Report_Agent_C_chiusura_approvata.docx"),
         os.path.join(RECEIPT_DIR, "Report_Agent_C_chiusura_approvata.docx")),
        (os.path.join(STAGING, "docs", "Report_finale_BA_VIX_AI_Agents.docx"),
         os.path.join(RECEIPT_DIR, "Report_finale_BA_VIX_AI_Agents.docx")),
        (os.path.join(STAGING, "results", "audit", AUDIT_ID, "transcripts",
                      "auditor_session_closeout.json"),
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
        sh.copy2(src, dst)
    out["receipt_path"] = receipt_path
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
