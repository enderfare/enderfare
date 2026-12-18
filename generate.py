import os
import re
from datetime import datetime
from pathlib import Path

import requests

USER = "enderfare"
DATE_OF_BIRTH: datetime | None = datetime(year=2004, month=8, day=22)

ACCENT = "A371F7"
ACCENT_ANSI = "95"

HEADERS = {"Accept": "application/vnd.github+json"}

METRICS_URL = f"https://commit-history.com/embed/{USER}"
METRIC_MATCH = r">([\d,]+)\s[^<]+<"
METRICS = {
    "prs": "prs",
    "issues": "issues",
    "reviews": "reviews",
}

ICON_BASE = "https://raw.githubusercontent.com/devicons/devicon/master/icons"
ICON_OVERRIDES = {
    "cpp": f"{ICON_BASE}/cplusplus/cplusplus-original.svg",
    "git": "https://www.vectorlogo.zone/logos/git-scm/git-scm-icon.svg",
}
ICON_MATCH = r"&:([\w-]+)"


def compute_age() -> str:
    if DATE_OF_BIRTH is None:
        return ""
    today = datetime.now()
    return str(int((today - DATE_OF_BIRTH).days / 365))


def fetch_metrics_data() -> dict[str, str]:
    data = {}

    for key, metric in METRICS.items():
        response = requests.get(
            METRICS_URL,
            params={"metric": metric},
            timeout=30,
        )
        response.raise_for_status()

        match = re.search(METRIC_MATCH, response.text)
        if match is None:
            raise RuntimeError(f"Could not extract {metric!r} metric")

        data[key] = match.group(1).replace(",", "")

    return data


def fetch_user_data() -> dict[str, str]:
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        HEADERS["Authorization"] = f"Bearer {token}"

    user = requests.get(
        f"https://api.github.com/users/{USER}",
        headers=HEADERS,
        timeout=30,
    )
    user.raise_for_status()
    user = user.json()

    search = requests.get(
        "https://api.github.com/search/commits",
        params={
            "q": f"author:{USER}",
            "sort": "committer-date",
            "order": "desc",
            "per_page": 1,
        },
        headers=HEADERS,
        timeout=30,
    )
    search.raise_for_status()
    search = search.json()
    commits = search["total_count"]
    last_commit_date = datetime.fromisoformat(
        search["items"][0]["commit"]["committer"]["date"].replace("Z", "+00:00")
    )

    return {
        "commits": f"{commits:,}",
        "followers": f"{user['followers']:,}",
        "repos": f"{user['public_repos']:,}",
        "last_commit": last_commit_date.strftime("%d %b %Y"),
        "last_commit_repo": search["items"][0]["repository"]["full_name"],
    }


def generate_icons(text: str) -> str:
    def replace(match: re.Match) -> str:
        name = match.group(1).lower()
        src = ICON_OVERRIDES.get(name, f"{ICON_BASE}/{name}/{name}-original.svg")
        return f'<img src="{src}" width="24" height="24" />'

    return re.sub(ICON_MATCH, replace, text)


def generate_readme(data: dict[str, str]) -> None:
    base = Path("base.md").read_text()
    rendered = generate_icons(base).format(
        **data, accent=ACCENT, accent_ansi=ACCENT_ANSI
    )
    rendered = re.sub(
        r"^\s*<img [^>]*message=&[^>]*/>[^\S\n]*\n",
        "",
        rendered,
        flags=re.MULTILINE,
    )
    Path("README.md").write_text(rendered)


def main():
    data = fetch_user_data()
    data.update(fetch_metrics_data())
    data["age"] = compute_age()
    generate_readme(data)


if __name__ == "__main__":
    main()
