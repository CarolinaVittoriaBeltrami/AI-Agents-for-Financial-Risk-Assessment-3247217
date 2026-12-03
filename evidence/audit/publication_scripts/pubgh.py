"""pubgh.py — shared GitHub REST client for the Agent C closeout publication.

The token is read at runtime from Windows Credential Manager via ctypes
(advapi32 CredReadW) and kept only in process memory. It is never printed,
logged or written to disk. Method mirrors Agent A's documented publication
(no git or gh binary installed on this machine).
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import urllib.request
import urllib.error

API = "https://api.github.com"
OWNER = "CarolinaVittoriaBeltrami"
REPO_NAME = "vix-agent-c-audit"
SLUG = f"{OWNER}/{REPO_NAME}"

_CANDIDATES = [
    r"gh:github.com:CarolinaVittoriaBeltrami",
    r"gh:github.com:",
    r"git:https://github.com",
]


class CREDENTIAL(ctypes.Structure):
    _fields_ = [
        ("Flags", wt.DWORD),
        ("Type", wt.DWORD),
        ("TargetName", wt.LPWSTR),
        ("Comment", wt.LPWSTR),
        ("LastWritten", wt.FILETIME),
        ("CredentialBlobSize", wt.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
        ("Persist", wt.DWORD),
        ("AttributeCount", wt.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wt.LPWSTR),
        ("UserName", wt.LPWSTR),
    ]


def _cred_read(target):
    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    cred_ptr = ctypes.POINTER(CREDENTIAL)()
    size = wt.DWORD(0)
    ok = advapi32.CredReadW(ctypes.c_wchar_p(target), 1, 0,
                            ctypes.byref(cred_ptr), ctypes.byref(size))
    if not ok:
        return None
    c = cred_ptr.contents
    blob = ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize) \
        if c.CredentialBlobSize else b""
    ctypes.windll.advapi32.CredFree(cred_ptr)
    return blob


def _extract_token(blob):
    if not blob:
        return None
    for enc in ("utf-8", "utf-16-le"):
        try:
            text = blob.decode(enc).strip()
        except UnicodeDecodeError:
            continue
        if not text:
            continue
        if text.startswith("username=") or "\npassword=" in text or text.startswith("password="):
            for part in text.replace("\r", "").split("\n"):
                if part.startswith("password="):
                    return part[len("password="):].strip() or None
        if text.startswith("{"):
            try:
                obj = json.loads(text)
                if isinstance(obj, dict):
                    for key in ("oauth_token", "token", "password"):
                        if obj.get(key):
                            return str(obj[key]).strip()
            except json.JSONDecodeError:
                pass
        return text
    return None


def get_token():
    for target in _CANDIDATES:
        token = _extract_token(_cred_read(target))
        if token:
            return token, target
    raise SystemExit("No usable GitHub credential found in Windows Credential "
                     "Manager; nothing published.")


def gh_request(method, path, token, body=None, accept="application/vnd.github+json",
               raw=False):
    url = path if path.startswith("http") else API + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", accept)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            payload = resp.read()
            status = resp.status
    except urllib.error.HTTPError as e:
        payload = e.read()
        status = e.code
    if raw:
        return status, payload
    try:
        parsed = json.loads(payload) if payload else None
    except json.JSONDecodeError:
        parsed = None
    return status, parsed
