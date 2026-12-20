"""Find project releases that have no blog post yet, and gather the material
for drafting one. Used by .github/workflows/release-posts.yml.

The website itself is the source of truth:

* Projects are the pages under content/project/; a project takes part if its
  front matter has a link of type `code` to a GitHub repository.
* A post covers the releases listed in its front matter under `releases:`,
  as `owner/repo@vX.Y.Z`. A project's newest *covered* version is the highest
  version over all posts.

A release is new if it is a published (not draft, not pre-release) minor or
major release (patch number 0), newer than the newest covered version of its
project, and the newest such release. Patch releases never get a post of
their own; the draft mentions those since the last covered release.

A release is skipped if a pull request from the branch `post/<slug>` exists,
open or closed (closing the draft PR without merging means "no post for this
release"), or if content/post/<slug>/ exists already.

Usage:
  release_posts.py detect               JSON list of new releases on stdout
  release_posts.py inputs <json-item>   writes .agent/input/ for one release

Standard library only. GH_TOKEN (read access) avoids the API rate limit.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
SITE = Path(".")
THIS_REPO = os.environ.get("GITHUB_REPOSITORY", "fariedabuzaid/fariedabuzaid.github.io")
VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def api(path: str, raw: bool = False):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "release-posts",
    })
    token = os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
    return body.decode("utf-8", "replace") if raw else json.loads(body)


def front_matter(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def version(tag: str):
    m = VERSION.match(tag)
    return tuple(int(x) for x in m.groups()) if m else None


def projects():
    """{repo (lower case): (repo as written, project dir)} for every project
    page with a GitHub code link."""
    out = {}
    for page in sorted(SITE.glob("content/project/*/index.md")):
        fm = front_matter(page)
        # links: entries are "- type: code" followed by "url: ..."
        for m in re.finditer(r"-\s*type:\s*code\s*\n\s*url:\s*(\S+)", fm):
            gh = re.match(r"https://github\.com/([^/\s]+/[^/\s#?]+?)(?:\.git)?/?$", m.group(1))
            if gh:
                out[gh.group(1).lower()] = (gh.group(1), page.parent.name)
    return out


def covered():
    """{repo (lower case): highest covered version tuple}."""
    out = {}
    for page in SITE.glob("content/post/*/index.md"):
        fm = front_matter(page)
        m = re.search(r"^releases:\s*\n((?:\s+-\s*.+\n?)+)", fm, re.M)
        if not m:
            continue
        for item in re.findall(r"-\s*['\"]?([^'\"\s]+)['\"]?", m.group(1)):
            repo, _, tag = item.partition("@")
            v = version(tag)
            if v and v > out.get(repo.lower(), (-1,)):
                out[repo.lower()] = v
    return out


def slug_for(repo: str, v) -> str:
    name = repo.split("/")[1].lower()
    return f"{name}-v{v[0]}" if v[1] == 0 else f"{name}-v{v[0]}-{v[1]}"


def pr_exists(branch: str) -> bool:
    owner = THIS_REPO.split("/")[0]
    q = urllib.parse.urlencode({"state": "all", "head": f"{owner}:{branch}"})
    return bool(api(f"/repos/{THIS_REPO}/pulls?{q}"))


def releases(repo: str):
    """Published releases with a semantic version, oldest first."""
    rel = [r for r in api(f"/repos/{repo}/releases?per_page=100")
           if not r["draft"] and not r["prerelease"] and version(r["tag_name"])]
    return sorted(rel, key=lambda r: version(r["tag_name"]))


def detect():
    done = covered()
    new = []
    for key, (repo, project) in projects().items():
        try:
            rel = releases(repo)
        except urllib.error.HTTPError as e:
            print(f"{repo}: cannot list releases ({e.code})", file=sys.stderr)
            continue
        last = done.get(key, (-1,))
        later = [r for r in rel if version(r["tag_name"]) > last]
        candidates = [r for r in later if version(r["tag_name"])[2] == 0]
        if not candidates:
            print(f"{repo}: nothing new (covered up to {last})", file=sys.stderr)
            continue
        top = candidates[-1]
        v = version(top["tag_name"])
        slug = slug_for(repo, v)
        if (SITE / "content/post" / slug).exists():
            print(f"{repo}: content/post/{slug} exists but does not list {top['tag_name']} "
                  "under releases:; add it there to mark it as covered", file=sys.stderr)
            continue
        if pr_exists(f"post/{slug}"):
            print(f"{repo}: a PR from post/{slug} exists (open or closed); skipped", file=sys.stderr)
            continue
        covers = [r["tag_name"] for r in later if version(r["tag_name"]) <= v]
        print(f"{repo}: new release {top['tag_name']} -> post/{slug}", file=sys.stderr)
        new.append({"repo": repo, "project": project, "tag": top["tag_name"], "slug": slug,
                    "covers": covers,
                    "since": ".".join(map(str, last)) if last[0] >= 0 else None})
    print(json.dumps(new))


def inputs(item: dict):
    out = SITE / ".agent/input"
    out.mkdir(parents=True, exist_ok=True)
    repo, tag = item["repo"], item["tag"]
    by_tag = {r["tag_name"]: r for r in releases(repo)}
    notes = []
    for t in item["covers"]:
        r = by_tag[t]
        notes.append(f"# {r['name'] or t}\n\nTag {t}, published {r['published_at'][:10]}, "
                     f"{r['html_url']}\n\n{r['body'] or '(no release notes)'}\n")
    (out / "releases.md").write_text("\n\n".join(notes), encoding="utf-8")
    ref = urllib.parse.quote(tag)
    candidates = ["README.md", "CHANGELOG.md", f"docs/announcements/{tag}.md"]
    fetched = []
    for path in candidates:
        try:
            text = api(f"/repos/{repo}/contents/{urllib.parse.quote(path)}?ref={ref}", raw=True)
        except urllib.error.HTTPError:
            continue
        name = path.replace("/", "__")
        (out / name).write_text(text, encoding="utf-8")
        fetched.append(name)
    info = dict(item, files=fetched, release_url=by_tag[tag]["html_url"],
                published=by_tag[tag]["published_at"][:10])
    (out / "release.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    if sys.argv[1:2] == ["detect"]:
        detect()
    elif sys.argv[1:2] == ["inputs"] and len(sys.argv) == 3:
        inputs(json.loads(sys.argv[2]))
    else:
        sys.exit(__doc__)
