# Reaching research sources

Read by `idleflow:market-researcher`, `idleflow:stack-researcher`, `idleflow:library-scout`, `idleflow:test-designer` and `idleflow:edge-researcher`. Reach a source through its machine endpoint first (Bash with `curl -s` or `gh`); fall back to the page only after that. Cite the page a human can open for the fact, plus `via <endpoint>` when the fact came from the endpoint.

## A tool or library: three kinds of source

Each tool or library gets at least three sources of different kinds, each named with its URL and the date seen:
1. **Official docs or README**: the only acceptable source for an install command; quote it exactly, unadapted.
2. **Its repository**: last release or commit, licence, open-issue health; maintained means a release or substantive commit within 12 months.
3. **One independent source**: not its makers and not vendor marketing; one that compares, measures or standardises it. "Widely used" comes only from here.

Prefer sources from the last 18 months. When sources disagree, write both and say so.

## Routes, first choice first

| Fact | Route |
|---|---|
| Latest release, its date | GitHub API `repos/<owner>/<repo>/releases?per_page=5` (a monorepo publishes one release per package: pick the package's), then `repos/<owner>/<repo>/tags?per_page=5` |
| Last commit, licence, stars, open issues | GitHub API `repos/<owner>/<repo>` (`pushed_at`, `license.spdx_id`, `stargazers_count`, `open_issues_count`) |
| Issues people open (complaints, bugs) | GitHub API `search/issues?q=repo:<owner>/<repo>+<words>&sort=reactions` |
| npm version, licence, repository | `curl -s https://registry.npmjs.org/<pkg>/latest` |
| npm downloads | `curl -s https://api.npmjs.org/downloads/point/last-month/<pkg>` |
| PyPI version, licence, project links | `curl -s https://pypi.org/pypi/<pkg>/json` |
| crates.io version and downloads | `curl -s https://crates.io/api/v1/crates/<crate>` |
| Go module version | `curl -s https://proxy.golang.org/<module>/@latest` |
| Developer discussion, first-hand | Hacker News: `curl -s 'https://hn.algolia.com/api/v1/search?query=<words>&tags=story'` (comments: `tags=comment`); Stack Overflow: `curl -s 'https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=votes&q=<words>&site=stackoverflow'` |
| Buyer reviews (G2, Capterra, Trustpilot, app stores), Reddit | WebSearch for the quoted complaint, then WebFetch on the result; when that is refused and a browser tool is available in this session (a `mcp__*browser*`, `mcp__playwright__*` or `mcp__claude-in-chrome__*` tool), open the page with it; otherwise the source is unreachable |
| Official docs, install commands | WebFetch on the docs page; for a repository README, GitHub API `repos/<owner>/<repo>/readme` with the header `Accept: application/vnd.github.raw` |

A "GitHub API `<path>`" route is GitHub's public REST API, no login needed: call `gh api '<path>'` when `gh auth status` succeeds, otherwise `curl -s -A "research-client/1.0" 'https://api.github.com/<path>'` (add `-H '<header>'` where the row names one). In the path, join words with `+` and percent-encode other characters. Unauthenticated, GitHub allows 60 requests an hour and 10 searches a minute: ask only for what the claim needs; a rate-limit `403` or `429` goes under `unreachable:`. A private or GitHub Enterprise repository answers only through `gh` with a login.

Send a plain `User-Agent` with `curl` (`-A "research-client/1.0"`), never one naming the human or the project.

## When a source cannot be reached

Do not retry the same URL. List it under `unreachable:` with the status (`403`, `timeout`) and what you used instead. A fact only that source had stays out, or is marked `unverified`. Anything the vendor itself wrote or published is never first-hand: label it `vendor-sourced`, and say in the summary how many sources behind a conclusion are first-hand.
