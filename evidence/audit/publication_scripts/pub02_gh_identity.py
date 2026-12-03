"""pub02_gh_identity.py — verifies GitHub identity and the target repository
state. Prints only non-sensitive values (login, id, repo state). The token is
never printed or written.
"""
import json
import sys

import pubgh


def main():
    token, target = pubgh.get_token()
    print(f"credential_target_used: {target}")
    print("token_read: True (value not printed)")
    status, user = pubgh.gh_request("GET", "/user", token)
    if status != 200:
        print(f"GitHub identity check FAILED: HTTP {status}")
        sys.exit(1)
    login = user["login"]
    print(f"authenticated_login: {login}")
    if login.lower() != pubgh.OWNER.lower():
        print(f"Signed in as {login}; expected {pubgh.OWNER}. Nothing published.")
        sys.exit(1)
    status, repo = pubgh.gh_request("GET", f"/repos/{pubgh.SLUG}", token)
    if status == 200:
        state = {
            "repository_exists": True,
            "full_name": repo.get("full_name"),
            "private": repo.get("private"),
            "visibility": repo.get("visibility"),
            "owner": (repo.get("owner") or {}).get("login"),
            "default_branch": repo.get("default_branch"),
            "html_url": repo.get("html_url"),
            "pushed_at": repo.get("pushed_at"),
        }
    elif status == 404:
        state = {"repository_exists": False}
    else:
        print(f"Repository check FAILED: HTTP {status}")
        sys.exit(1)
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()
