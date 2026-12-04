"""Fetch everything the cards show from the GitHub GraphQL API.

Runs inside GitHub Actions with the built-in GITHUB_TOKEN, so no secrets
need to be created. Only public data is read.
"""

import io
import json
import urllib.parse
import urllib.request

API = "https://api.github.com/graphql"

REPO_FIELDS = """
  name description url stargazerCount forkCount pushedAt isFork
  owner { login }
  primaryLanguage { name }
"""

QUERY = """
query($login: String!) {
  user(login: $login) {
    login name bio websiteUrl
    avatarUrl(size: 96)
    socialAccounts(first: 6) { nodes { provider displayName url } }
    status { message }
    followers { totalCount }
    pullRequests { totalCount }
    allRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    repos: repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false,
                        orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        %(repo)s
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    recent: repositories(first: 5, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false,
                         orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 10) {
                nodes { oid messageHeadline committedDate author { user { login } } }
              }
            }
          }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes { ... on Repository { %(repo)s } }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
""" % {"repo": REPO_FIELDS}

LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

# WMO weather codes (used by Open-Meteo) -> what the window shows
def _weather_from_code(code):
    if code in (0, 1):
        return "clear"
    if code in (2, 3, 45, 48):
        return "cloudy"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if code in (95, 96, 99):
        return "storm"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    return "clear"


def _get_json(url, data=None, headers=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def graphql(token, login):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    res = _get_json(API, body, {
        "Authorization": f"bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "pixel-studio-readme",
    })
    if res.get("errors"):
        raise RuntimeError("GitHub API error: " + "; ".join(e.get("message", "") for e in res["errors"]))
    if not res.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub user '{login}' not found")
    return res["data"]["user"]


def avatar_pixels(url, n=24):
    """Download the avatar and shrink it to n x n colours (needs Pillow)."""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "pixel-studio-readme"})
        with urllib.request.urlopen(req, timeout=30) as r:
            img = Image.open(io.BytesIO(r.read())).convert("RGB")
    except Exception:
        return None
    img = img.resize((n, n), Image.LANCZOS)
    return ["%02x%02x%02x" % img.getpixel((x, y)) for y in range(n) for x in range(n)]


def weather_for(city):
    """Current weather for a city name via Open-Meteo (free, no key). None on failure."""
    if not city:
        return None
    try:
        q = urllib.parse.urlencode({"name": city, "count": 1})
        geo = _get_json(f"https://geocoding-api.open-meteo.com/v1/search?{q}")
        place = (geo.get("results") or [None])[0]
        if not place:
            return None
        q = urllib.parse.urlencode({"latitude": place["latitude"], "longitude": place["longitude"], "current": "weather_code"})
        cur = _get_json(f"https://api.open-meteo.com/v1/forecast?{q}")
        return _weather_from_code(int(cur["current"]["weather_code"]))
    except Exception:
        return None


SOCIAL_LABELS = {
    "LINKEDIN": "LinkedIn", "TWITTER": "X", "INSTAGRAM": "Instagram", "YOUTUBE": "YouTube",
    "MASTODON": "Mastodon", "BLUESKY": "Bluesky", "FACEBOOK": "Facebook", "REDDIT": "Reddit",
    "TWITCH": "Twitch", "NPM": "npm", "HOMETOWN": "Hometown",
}


def profile_links(u):
    """Links from your GitHub profile: social accounts plus the Website field."""
    links = []
    for a in (u.get("socialAccounts") or {}).get("nodes", []):
        provider = a.get("provider") or "GENERIC"
        if provider == "GENERIC":
            label = a.get("displayName") or "Link"
            if label.startswith("http"):
                label = urllib.parse.urlparse(label).netloc.replace("www.", "") or "Link"
        else:
            label = SOCIAL_LABELS.get(provider, provider.title())
        links.append({"kind": provider.lower(), "label": label, "url": a["url"]})
    site = (u.get("websiteUrl") or "").strip()
    if site:
        if not site.startswith(("http://", "https://")):
            site = "https://" + site
        links.append({"kind": "website", "label": "Portfolio", "url": site})
    links.sort(key=lambda l: {"linkedin": 0, "website": 1}.get(l["kind"], 2))
    return links[:4]


def to_profile(u):
    """Turn the raw API response into the data the cards expect."""
    login = u["login"]
    profile_repo = login.lower()

    def mine(r):
        return r and r["name"].lower() != profile_repo

    repos = [r for r in u["repos"]["nodes"] if mine(r)]

    # languages: total bytes across your own repos
    sizes = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    languages = [k for k, _ in sorted(sizes.items(), key=lambda kv: -kv[1])]

    # monitor: latest commits from the most recently pushed repos
    commits = []
    for r in u["recent"]["nodes"]:
        if not mine(r) or not r.get("defaultBranchRef"):
            continue
        hist = (r["defaultBranchRef"].get("target") or {}).get("history", {}).get("nodes", [])
        for c in hist:
            author = ((c.get("author") or {}).get("user") or {}).get("login")
            if author and author.lower() != login.lower():
                continue
            commits.append({"repo": r["name"], "sha": c["oid"][:7], "msg": c["messageHeadline"], "at": c["committedDate"]})
    commits.sort(key=lambda c: c["at"], reverse=True)
    commits = commits[:8]
    # keep commits from the same repo together, newest repo first
    order = []
    for c in commits:
        if c["repo"] not in order:
            order.append(c["repo"])
    commits = [c for repo in order for c in commits if c["repo"] == repo]

    # featured projects: every pinned repo (GitHub allows 6), else the 4 most recently updated
    pinned = [r for r in u["pinnedItems"]["nodes"] if mine(r)]
    picks = pinned[:6] if pinned else repos[:4]
    featured = [{
        "name": r["name"],
        "description": r.get("description"),
        "stars": r["stargazerCount"],
        "forks": r["forkCount"],
        "language": (r.get("primaryLanguage") or {}).get("name"),
        "url": r["url"],
    } for r in picks]

    cc = u["contributionsCollection"]
    calendar = [
        {"date": d["date"], "count": d["contributionCount"], "level": LEVEL.get(d["contributionLevel"], 0)}
        for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]
    ]

    return {
        "login": login,
        "name": u.get("name") or login,
        "bio": u.get("bio") or "",
        "status": ((u.get("status") or {}).get("message") or "").strip(),
        "followers": u["followers"]["totalCount"],
        "public_repos": u["allRepos"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"],
        "prs": u["pullRequests"]["totalCount"],
        "total_contributions": cc["contributionCalendar"]["totalContributions"],
        "languages": languages,
        "commits_log": commits,
        "repos": [{"name": r["name"], "pushed_at": r["pushedAt"]} for r in repos],
        "featured": featured,
        "calendar": calendar,
        "avatar_url": u["avatarUrl"],
        "links": profile_links(u),
    }


def fetch(token, login, city=None):
    raw = graphql(token, login)
    profile = to_profile(raw)
    profile["avatar_pixels"] = avatar_pixels(profile["avatar_url"])
    w = weather_for(city)
    if w:
        profile["weather"] = w
    return profile
