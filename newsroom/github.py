"""Open-source repositories from GitHub's public search, for roundup posts.

GitHub's repository search needs no key. Its documented limit without one
is 10 searches a minute, so answers are cached for SEARCH_CACHE_SECONDS
(every plan on the same topic shares one search) and each search counts
towards the daily "github" request cap (newsroom/budgets.py).

Each repository becomes a record of facts GitHub states: its full name,
link, description, stars, licence, main language and last push. A roundup
post (studio/roundup_items.py) may only say what its records say.

Only repositories worth recommending are kept, in plain code:
- not archived and not a fork, and pushed to in the last MAX_IDLE_DAYS;
- at least MIN_STARS stars;
- an open licence GitHub recognises ("NOASSERTION" means it could not
  tell, as for "fair-code" licences, so the repository is left out);
- a main language (lists of links such as "awesome-..." have none: they
  are reading lists, not tools);
- a description, so there is something true to say about it.
"""

import hashlib
from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from core import web
from newsroom.feeds import parse_date
from newsroom.fetching import get_with_redirects

MIN_STARS = 200
MAX_IDLE_DAYS = 365
RESULTS_PER_SEARCH = 30
SEARCH_CACHE_SECONDS = 6 * 60 * 60
MAX_DESCRIPTION_LENGTH = 300
UNKNOWN_LICENCES = ["", "NOASSERTION", "OTHER"]
# GitHub asks API clients to name the version they were written for.
API_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def search_address(query, now):
    """Return the API address that searches for query's best repositories."""
    pushed_since = (now - timedelta(days=MAX_IDLE_DAYS)).date().isoformat()
    filters = f"stars:>={MIN_STARS} archived:false fork:false pushed:>={pushed_since}"
    params = {
        "q": f"{query} {filters}",
        "sort": "stars",
        "order": "desc",
        "per_page": RESULTS_PER_SEARCH,
    }
    return f"{settings.GITHUB_SEARCH_URL}?{urlencode(params)}"


def search_page(query):
    """Return the GitHub page a person can open to see the same search."""
    params = {"q": query, "type": "repositories", "s": "stars", "o": "desc"}
    return f"https://github.com/search?{urlencode(params)}"


def repository_record(found):
    """Return the record of one search result, or None if it is not kept."""
    licence = (found.get("license") or {}).get("spdx_id") or ""
    description = " ".join((found.get("description") or "").split())
    pushed_at = parse_date(found.get("pushed_at"))
    if found.get("archived") or found.get("fork") or licence in UNKNOWN_LICENCES:
        return None
    if not description or not found.get("language") or pushed_at is None:
        return None
    if int(found.get("stargazers_count") or 0) < MIN_STARS:
        return None
    return {
        "key": f"github:{found['full_name'].lower()}",
        "full_name": found["full_name"],
        "name": found["name"],
        "url": found["html_url"],
        "description": description[:MAX_DESCRIPTION_LENGTH],
        "stars": int(found["stargazers_count"]),
        "licence": licence,
        "language": found["language"],
        "pushed_at": pushed_at,
    }


def search_repositories(query):
    """Return the records of query's best repositories, most stars first.

    Raises core.errors.ProviderError if GitHub cannot be asked (over the
    daily cap, rate limited or down).
    """
    cache_key = f"github-search:{hashlib.sha256(query.encode()).hexdigest()}"
    records = cache.get(cache_key)
    if records is None:
        headers = {**API_HEADERS, "User-Agent": settings.NEWS_USER_AGENT}
        address = search_address(query, timezone.now())
        answer = get_with_redirects(address, headers, "github")
        records = []
        for found in web.parse_json(answer.content).get("items", []):
            record = repository_record(found)
            if record is not None:
                records.append(record)
        cache.set(cache_key, records, SEARCH_CACHE_SECONDS)
    return records
