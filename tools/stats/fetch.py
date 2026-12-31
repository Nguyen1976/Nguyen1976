"""Fetches all-time GitHub stats and streaks into data/stats.json.

Uses the same tokens as tools/city/fetch.py (PROFILE_TOKEN, else GITHUB_TOKEN).
If the fetch fails, the previous stats.json is left untouched.
"""
import datetime
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from city.fetch import USER, graphql  # noqa: E402

DATA = pathlib.Path(__file__).resolve().parent / "data"

PROFILE = """query($login: String!) {
  user(login: $login) {
    name
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes { stargazerCount }
    }
    contributionsCollection { contributionYears }
  }
}"""


def years_query(years):
    # a contributionsCollection may span at most one year, so ask once per calendar year
    parts = "".join(f"""
    y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{
      totalCommitContributions
      contributionCalendar {{ weeks {{ contributionDays {{ date contributionCount }} }} }}
    }}""" for y in years)
    return "query($login: String!) {\n  user(login: $login) {" + parts + "\n  }\n}"


def streaks(days, today):
    """Current and longest runs of active days, as [length, first day, last day].

    `days` maps date -> contributions. A still-empty today does not break the current streak.
    """
    runs = []
    for d in sorted(d for d, n in days.items() if n and d <= today):
        if runs and (d - runs[-1][2]).days == 1:
            runs[-1] = [runs[-1][0] + 1, runs[-1][1], d]
        else:
            runs.append([1, d, d])
    none = [0, None, None]
    longest = max(runs, key=lambda r: r[0], default=none)
    current = runs[-1] if runs and (today - runs[-1][2]).days <= 1 else none
    return current, longest


def fetch(token, today):
    user = graphql(token, PROFILE, {"login": USER})["user"]
    years = user["contributionsCollection"]["contributionYears"]
    colls = graphql(token, years_query(years), {"login": USER})["user"].values() if years else []
    days, commits = {}, 0
    for coll in colls:
        commits += coll["totalCommitContributions"]
        for w in coll["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[datetime.date.fromisoformat(d["date"])] = d["contributionCount"]
    current, longest = streaks(days, today)
    iso = lambda run: [run[0], *(d and d.isoformat() for d in run[1:])]
    first = min((d for d, n in days.items() if n), default=None)
    return {
        "updated": today.isoformat(),
        "name": user["name"] or USER,
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "commits": commits,
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contributed_to": user["repositoriesContributedTo"]["totalCount"],
        "contributions": sum(days.values()),
        "first_day": first and first.isoformat(),
        "current_streak": iso(current),
        "longest_streak": iso(longest),
    }


def main():
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("error: set PROFILE_TOKEN or GITHUB_TOKEN")
    try:
        stats = fetch(token, datetime.datetime.now(datetime.timezone.utc).date())
    except Exception as ex:  # noqa: BLE001
        sys.exit(f"error: GitHub fetch failed, keeping previous stats: {ex}")
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n")
    print(f"stats: {stats}")


if __name__ == "__main__":
    main()
