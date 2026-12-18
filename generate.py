import os
import re
from pathlib import Path

import requests

USER = "enderfare"

HEADERS = {"Accept": "application/vnd.github+json"}

ICON_BASE = "https://raw.githubusercontent.com/devicons/devicon/master/icons"
ICON_OVERRIDES = {
    "cpp": f"{ICON_BASE}/cplusplus/cplusplus-original.svg",
    "git": "https://www.vectorlogo.zone/logos/git-scm/git-scm-icon.svg",
}
ICON_MATCH = r"&:([\w-]+)"


def generate_icons(text: str) -> str:
    def replace(match: re.Match) -> str:
        name = match.group(1).lower()
        src = ICON_OVERRIDES.get(name, f"{ICON_BASE}/{name}/{name}-original.svg")
        return f'<img src="{src}" width="24" height="24" />'

    return re.sub(ICON_MATCH, replace, text)


def fetch_data() -> dict[str, str]:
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
        params={"q": f"author:{USER}", "per_page": 1},
        headers=HEADERS,
        timeout=30,
    )
    search.raise_for_status()
    commits = search.json()["total_count"]

    return {
        "commits": f"{commits:,}",
        "followers": f"{user['followers']:,}",
        "repos": f"{user['public_repos']:,}",
    }


def generate_readme(data: dict[str, str]) -> None:
    base = Path("base.md").read_text()
    Path("README.md").write_text(generate_icons(base).format(**data))


if __name__ == "__main__":
    generate_readme(fetch_data())
