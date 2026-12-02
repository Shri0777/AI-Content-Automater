"""Canned repositories for demo roundups, and the demo model's roundup.

Every repository here is invented: the owner is "demo-org" and every link
points at example.com, a domain reserved for examples. They stand in for
GitHub's search (newsroom/github.py) in demo mode, whatever the topic.
"""

import re
from datetime import timedelta

from django.utils import timezone

from demo.guides import DEMO_NOTE

# name | description | stars | licence | language, all fictional.
DEMO_REPOSITORIES = """
tidy-logs | Folds noisy log files into short, readable summaries. | 18400 | MIT | Go
quick-serve | Serves any folder over HTTPS with one command. | 12950 | Apache-2.0 | Rust
note-vault | Keeps encrypted notes in plain Markdown files. | 9870 | MIT | TypeScript
shell-buddy | Explains a shell command before you run it. | 7420 | MIT | Python
pixel-trim | Shrinks images for the web without visible loss. | 6310 | BSD-3-Clause | C
data-sieve | Finds and removes duplicate rows in large CSV files. | 5180 | MIT | Python
port-watch | Shows which programs listen on which network ports. | 4260 | MIT | Go
cron-pilot | Checks cron schedules and says when each job runs next. | 3390 | MIT | Go
diff-lens | Shows changes between two folders side by side. | 2870 | GPL-3.0 | Rust
env-guard | Warns when a secret is about to be committed. | 2140 | MIT | Go
api-mock | Answers like your API from a short example file. | 1730 | MIT | Python
task-tide | Runs a project's scripts from one short menu. | 1260 | MIT | Python
"""
DEMO_ITEMS = 4
ITEM_PATTERN = re.compile(r"^\d+\. (\S+)\nLink: \S+\nWhat it is: (.+)$", re.MULTILINE)


def demo_repositories(query):
    """Return the demo records, the same for every search."""
    records = []
    for days, line in enumerate(DEMO_REPOSITORIES.strip().splitlines(), start=1):
        name, description, stars, licence, language = line.split(" | ")
        records.append(
            {
                "key": f"demo:{name}",
                "full_name": f"demo-org/{name}",
                "name": name,
                "url": f"https://example.com/demo/repos/{name}",
                "description": description,
                "stars": int(stars),
                "licence": licence,
                "language": language,
                "pushed_at": timezone.now() - timedelta(days=days),
            }
        )
    return records


def demo_roundup(article):
    """Return a demo roundup: the first DEMO_ITEMS repositories in the
    article, each with its own description, and a cover that counts them."""
    items = []
    for full_name, description in ITEM_PATTERN.findall(article.text)[:DEMO_ITEMS]:
        items.append(
            {"name": full_name, "detail": description, "chips": [], "checks": []}
        )
    return {
        "guide_kind": "list",
        "items": items,
        "headline": f"{len(items)} picks: {article.title}"[:90],
        "caption": f"{article.title}. {DEMO_NOTE}",
        "points": [],
        "figure": {},
        "takeaway": "",
    }
