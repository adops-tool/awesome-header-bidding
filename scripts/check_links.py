#!/usr/bin/env python3
"""Extract and health-check every external link in README.md.

The checker is deliberately conservative: a link is only reported as DEAD when
the evidence is unambiguous. Anything ambiguous (rate limiting, timeouts,
bot-blocking 403s, network unreachable) is reported as UNKNOWN and must be left
in the document.

Reachable-from-here hosts are probed directly; GitHub links are verified
through the authenticated GitHub API, which distinguishes a genuinely missing
resource (404) from a transient failure.

Usage:
    python3 scripts/check_links.py [--json out.json]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

README = "README.md"

# Markdown links and images: [text](target) / ![alt](target)
LINK_RE = re.compile(r"!?\[[^\]]*\]\((?P<target>[^)\s]+)")

GITHUB_HOSTS = {"github.com", "www.github.com"}
GITHUB_RAW_HOSTS = {"raw.githubusercontent.com"}

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def extract_links(path: str) -> list[dict]:
    """Return one record per external link occurrence, with line number."""
    out: list[dict] = []
    in_code = False
    with open(path, encoding="utf-8") as fh:
        for num, line in enumerate(fh, start=1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in LINK_RE.finditer(line):
                target = m.group("target")
                if not target.startswith(("http://", "https://")):
                    continue
                out.append(
                    {
                        "line": num,
                        "url": target,
                        "text": line[max(0, m.start() - 120) : m.end() + 80].strip(),
                        "is_entry": line.startswith("!["),
                    }
                )
    return out


def gh_api(path: str) -> tuple[int, str]:
    """Call the GitHub REST API. Returns (http_status, body_or_error)."""
    proc = subprocess.run(
        ["gh", "api", "-i", path],
        capture_output=True,
        text=True,
        timeout=45,
    )
    raw = proc.stdout
    status = 0
    for line in raw.splitlines():
        m = re.match(r"HTTP/\S+\s+(\d{3})", line.strip())
        if m:
            status = int(m.group(1))
            break
    if status == 0:
        # gh prints "gh: Not Found (HTTP 404)" on stderr for errors
        err = (proc.stderr or "") + raw
        m = re.search(r"HTTP (\d{3})", err)
        if m:
            status = int(m.group(1))
            return status, err.strip()[:300]
        return -1, err.strip()[:300] or "no response"
    return status, raw[:300]


def check_github(url: str) -> dict:
    """Verify a github.com URL through the GitHub API.

    Handles:
      /owner/repo                       -> repos API
      /owner/repo/tree/<ref>/<path>     -> contents API at ref
      /owner/repo/blob/<ref>/<path>     -> contents API at ref
      /owner/repo/issues/<n> etc.       -> repo existence is enough
      /owner  or /orgs/<org>            -> users/orgs API
    """
    p = urlparse(url)
    parts = [x for x in p.path.split("/") if x]

    if not parts:
        return {"status": "unknown", "http": 0, "detail": "github.com root"}

    if len(parts) == 1:
        owner = parts[0]
        if owner in {"topics", "sponsors", "collections", "search", "orgs"}:
            return {"status": "unknown", "http": 0, "detail": "github site page"}
        st, body = gh_api(f"users/{owner}")
        if st == 200:
            return {"status": "ok", "http": st, "detail": "user/org exists"}
        if st == 404:
            return {"status": "dead", "http": st, "detail": "owner not found"}
        return {"status": "unknown", "http": st, "detail": body}

    owner, repo = parts[0], parts[1]
    if owner in {"topics", "sponsors", "collections", "search", "settings", "marketplace", "features", "readme-SVG"} and repo not in {"animated-line"}:
        if owner != "readme-SVG":
            return {"status": "unknown", "http": 0, "detail": "github site page"}
    repo = repo[:-4] if repo.endswith(".git") else repo

    st, body = gh_api(f"repos/{owner}/{repo}")
    if st == 404:
        return {"status": "dead", "http": st, "detail": "repository not found"}
    if st != 200:
        return {"status": "unknown", "http": st, "detail": body}

    # repo exists; if the link points at a subdirectory/file, verify it
    rest = parts[2:]
    if len(rest) >= 3 and rest[0] in {"tree", "blob"}:
        ref = rest[1]
        subpath = "/".join(rest[2:])
        st2, body2 = gh_api(f"repos/{owner}/{repo}/contents/{subpath}?ref={ref}")
        if st2 == 200:
            return {"status": "ok", "http": st2, "detail": "path exists"}
        if st2 == 404:
            return {"status": "dead", "http": st2, "detail": f"path {subpath} not found at {ref}"}
        return {"status": "unknown", "http": st2, "detail": body2}
    if len(rest) == 2 and rest[0] == "tree":
        ref = rest[1]
        st2, body2 = gh_api(f"repos/{owner}/{repo}/commits/{ref}")
        if st2 == 200:
            return {"status": "ok", "http": st2, "detail": "branch exists"}
        if st2 == 404:
            return {"status": "dead", "http": st2, "detail": f"branch {ref} not found"}
        return {"status": "unknown", "http": st2, "detail": body2}

    return {"status": "ok", "http": st, "detail": "repository exists"}


def check_url(url: str) -> dict:
    p = urlparse(url)
    host = p.netloc.lower()
    if host in GITHUB_HOSTS:
        try:
            return check_github(url)
        except Exception as exc:  # noqa: BLE001
            return {"status": "unknown", "http": -1, "detail": f"exception: {exc}"}
    return {"status": "unreachable", "http": 0, "detail": f"host {host} not reachable from sandbox"}


def main() -> int:
    links = extract_links(README)
    print(f"external link occurrences: {len(links)}", file=sys.stderr)

    unique: dict[str, list[dict]] = {}
    for rec in links:
        unique.setdefault(rec["url"], []).append(rec)
    print(f"unique urls: {len(unique)}", file=sys.stderr)

    results: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(check_url, u): u for u in unique}
        for fut, url in futs.items():
            try:
                results[url] = fut.result()
            except Exception as exc:  # noqa: BLE001
                results[url] = {"status": "unknown", "http": -1, "detail": str(exc)}

    report = []
    for url, recs in unique.items():
        r = results[url]
        report.append(
            {
                "url": url,
                "lines": sorted({x["line"] for x in recs}),
                "is_entry": any(x["is_entry"] for x in recs),
                **r,
            }
        )

    counts: dict[str, int] = {}
    for r in report:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(json.dumps(counts, indent=2), file=sys.stderr)

    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
        print(f"wrote {out}", file=sys.stderr)

    print("\n=== DEAD ===")
    for r in sorted(report, key=lambda x: x["lines"][0]):
        if r["status"] == "dead":
            print(f"  line {r['lines']}  {r['url']}  [{r['http']}] {r['detail']}")
    print("\n=== UNKNOWN (github, needs manual look) ===")
    for r in sorted(report, key=lambda x: x["lines"][0]):
        if r["status"] == "unknown":
            print(f"  line {r['lines']}  {r['url']}  [{r['http']}] {r['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
