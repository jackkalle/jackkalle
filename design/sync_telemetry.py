"""Fetch live GitHub profile and repository telemetry using only GitHub's native API.

Zero third-party dependencies (Python standard library only). Uses GITHUB_TOKEN
when running inside GitHub Actions for higher rate limits and GraphQL
contribution history, and falls back gracefully to GitHub's public REST API
locally. Writes design/telemetry.json and rebuilds all SVG plates.
"""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "design" / "telemetry.json"
USERNAME = "jackkalle"
FEATURED_REPOS = [
    ("Knatsar-Antivirus", "Security engineering and endpoint detection"),
    ("Barter-Knatsar", "Exchange and transactional platform engineering"),
    ("tarian", "Systems tooling and defensive infrastructure"),
    ("unicorn", "Full-stack application engineering"),
]


def api_request(url: str, method: str = "GET", payload: dict | None = None) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "kalle-llc-profile-telemetry/2027",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_graphql_contributions() -> list[int]:
    """Fetch last 24 weeks of weekly contribution totals via GitHub GraphQL (requires token)."""
    if not os.environ.get("GITHUB_TOKEN", "").strip():
        return []
    query = {
        "query": """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """,
        "variables": {"login": USERNAME},
    }
    try:
        res = api_request("https://api.github.com/graphql", method="POST", payload=query)
        weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
        return totals[-24:]
    except Exception:
        return []


def collect() -> dict:
    user = api_request(f"https://api.github.com/users/{USERNAME}")
    repos: list[dict] = []
    page = 1
    while page <= 5:
        batch = api_request(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed&page={page}"
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    owned = [r for r in repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos)

    # Aggregate primary languages by repository count across owned repos (fallback to all repos if sparse)
    pool = owned if len([r for r in owned if r.get("language")]) >= 5 else repos
    lang_counts: dict[str, int] = {}
    for r in pool:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    total_lang_repos = sum(lang_counts.values()) or 1
    top_langs = sorted(lang_counts.items(), key=lambda kv: kv[1], reverse=True)[:5]
    languages = [
        {"name": name, "count": cnt, "pct": round((cnt / total_lang_repos) * 100.0, 1)}
        for name, cnt in top_langs
    ]

    # Build 24-bucket activity cadence (GraphQL if token available, otherwise recent push cadence across repos)
    weekly = fetch_graphql_contributions()
    source_label = "GITHUB GRAPHQL"
    if not weekly:
        source_label = "GITHUB REST API"
        # Derive 24 monthly/bi-weekly activity buckets from repo pushed_at & public events
        now = datetime.now(timezone.utc)
        buckets = [0] * 24
        for r in owned:
            pushed = r.get("pushed_at")
            if not pushed:
                continue
            dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
            days_ago = max(0, (now - dt).days)
            idx = 23 - min(23, days_ago // 15)
            buckets[idx] += 1
        try:
            events = api_request(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")
            for ev in events:
                created = ev.get("created_at")
                if not created:
                    continue
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                days_ago = max(0, (now - dt).days)
                idx = 23 - min(23, days_ago // 4)
                buckets[idx] += 2
        except Exception:
            pass
        weekly = buckets

    # Featured repository snapshots
    by_lower = {r["name"].lower(): r for r in repos}
    featured = []
    for repo_name, fallback_desc in FEATURED_REPOS:
        info = by_lower.get(repo_name.lower())
        if info is None:
            try:
                info = api_request(f"https://api.github.com/repos/{USERNAME}/{repo_name}")
            except Exception:
                info = {}
        pushed_raw = info.get("pushed_at") or info.get("updated_at") or ""
        updated_str = pushed_raw[:10] if pushed_raw else "ACTIVE"
        desc = (info.get("description") or "").strip() or fallback_desc
        lang = info.get("language")
        if not lang:
            try:
                lang_map = api_request(f"https://api.github.com/repos/{USERNAME}/{repo_name}/languages")
                if isinstance(lang_map, dict) and lang_map:
                    lang = max(lang_map.items(), key=lambda kv: kv[1])[0]
            except Exception:
                lang = None
        featured.append(
            {
                "name": info.get("name") or repo_name,
                "url": info.get("html_url") or f"https://github.com/{USERNAME}/{repo_name}",
                "description": desc,
                "fallback": fallback_desc,
                "language": lang or "Systems",
                "stars": int(info.get("stargazers_count", 0)),
                "forks": int(info.get("forks_count", 0)),
                "updated": updated_str,
            }
        )

    wat = timezone(timedelta(hours=1))
    synced_wat = datetime.now(wat).strftime("%Y-%m-%d %H:%M WAT")

    return {
        "username": USERNAME,
        "synced_wat": synced_wat,
        "source": source_label,
        "public_repos": int(user.get("public_repos", len(repos))),
        "original_repos": len(owned),
        "followers": int(user.get("followers", 0)),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "active_languages": len(lang_counts),
        "languages": languages,
        "activity_series": weekly,
        "featured_repos": featured,
    }


def main() -> int:
    try:
        snapshot = collect()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        if OUT_PATH.exists():
            print(f"WARN: Live GitHub API unreachable ({exc}); keeping cached {OUT_PATH.name}")
            return 0
        print(f"ERROR: Failed to fetch telemetry: {exc}", file=sys.stderr)
        return 1

    OUT_PATH.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"SYNCED: {OUT_PATH.relative_to(ROOT)} ({snapshot['public_repos']} repos, {snapshot['total_stars']} stars, {snapshot['followers']} followers)")

    build_script = ROOT / "design" / "build_assets.py"
    if build_script.exists() and "--no-build" not in sys.argv:
        subprocess.run([sys.executable, str(build_script)], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
