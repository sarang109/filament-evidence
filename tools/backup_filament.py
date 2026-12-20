#!/usr/bin/env python3
"""Backup evidence of your contributions to an open-source GitHub repo.

Usage:
    python3 backup_filament.py                      # defaults below
    python3 backup_filament.py --out ~/filament-evidence --snapshots
    GH_TOKEN=... python3 backup_filament.py         # token is optional but avoids rate limits

What it does (safe to re-run; each run refreshes the archive):
  1. code/       full `git clone --mirror` (all branches, tags, refs/pull/*) + dated .bundle
  2. commits/    every commit by you, with the PRs and first release tag that contain it
  3. issues/ pull-requests/   JSON export of your issues and PRs (bodies, comments, reviews, files)
  4. releases/   all releases + the ones that credit your PRs or commits
  5. snapshots/  (optional --snapshots) Internet Archive "Save Page Now" for the key URLs
  6. CONTRIBUTIONS.md, README.md, MANIFEST.sha256 (SHA-256 of every exported file)

Needs: python3 (stdlib only) and git. No third-party packages.
"""
import argparse, datetime as dt, hashlib, json, os, re, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request

API = os.environ.get("GH_API_URL", "https://api.github.com")
TODAY = dt.date.today().isoformat()


def log(msg):
    print(msg, flush=True)
    with open(os.path.join(OUT, "run.log"), "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now().isoformat(timespec='seconds')} {msg}\n")


def sh(args, cwd=None, check=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}\n{r.stderr.strip()}")
    return r.stdout


# ---------------------------------------------------------------- GitHub API
def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    try:  # fall back to the gh CLI's login if present
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip() or None
    except FileNotFoundError:
        return None


def api(path, params=None):
    url = path if path.startswith("http") else API + path
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = {"Accept": "application/vnd.github+json", "User-Agent": "contrib-evidence-backup"}
    t = token()
    if t:
        h["Authorization"] = f"Bearer {t}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < 2:
                time.sleep(15 * (attempt + 1))
                continue
            raise
    return None


def api_all(path, params=None):
    out, page = [], 1
    while True:
        chunk = api(path, {**(params or {}), "per_page": 100, "page": page})
        if not chunk:
            break
        out.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    return out


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- steps
def step_mirror(repo, out, mirror_dir=None, bundle_dir=None):
    """mirror_dir/bundle_dir default to <out>/code; CI points them at a temp dir so big files stay out of git."""
    code = bundle_dir or os.path.join(out, "code")
    os.makedirs(code, exist_ok=True)
    mirror = os.path.join(mirror_dir or code, repo.split("/")[1] + ".git")
    os.makedirs(os.path.dirname(mirror), exist_ok=True)
    url = f"https://github.com/{repo}.git"
    if os.path.isdir(mirror):
        log("mirror: updating existing mirror")
        sh(["git", "remote", "update", "--prune"], cwd=mirror)
    else:
        log("mirror: cloning (first run can take a few minutes)")
        sh(["git", "clone", "--mirror", url, mirror])
    bundle = os.path.join(code, f"{repo.split('/')[1]}-{TODAY}.bundle")
    sh(["git", "bundle", "create", bundle, "--all"], cwd=mirror)
    n = sh(["git", "rev-list", "--all", "--count"], cwd=mirror).strip()
    log(f"mirror: {n} commits; bundle {os.path.basename(bundle)}")
    return mirror


def step_commits(mirror, out, name_regex, handle):
    """Commits by you + which PR heads and which first release tag contain each."""
    fmt = "%H|%h|%aI|%an|%ae|%cn|%s"
    rows = []
    seen = set()
    # A commit belongs to a PR if it is on that PR's branch and NOT already on the default branch
    # (otherwise every later PR that merged main in would "contain" it).
    own = {}
    for ref in sh(["git", "for-each-ref", "--format=%(refname)", "refs/pull/*/head"], cwd=mirror).split():
        n = int(ref.split("/")[2])
        for c in sh(["git", "rev-list", ref, "^HEAD"], cwd=mirror, check=False).split():
            own.setdefault(c, set()).add(n)
    for pat in name_regex:
        txt = sh(["git", "log", "--all", "-i", f"--author={pat}", f"--format={fmt}"], cwd=mirror, check=False)
        for line in txt.splitlines():
            full = line.split("|", 1)[0]
            if full in seen:
                continue
            seen.add(full)
            H, h, d, an, ae, cn, subj = line.split("|", 6)
            if re.match(r"^Merge [0-9a-f]{40} into [0-9a-f]{40}$", subj):
                continue  # GitHub's synthetic PR test-merge commits, not authored work
            prs = set(own.get(H, ()))
            prs |= {int(m) for m in re.findall(r"\(#(\d+)\)", subj)}  # squash-merge commits name their PR
            prs = sorted(prs)
            on_main = subprocess.run(["git", "merge-base", "--is-ancestor", H, "HEAD"], cwd=mirror).returncode == 0
            tags = sh(["git", "tag", "--contains", H, "--sort=creatordate"], cwd=mirror, check=False).split()
            first = next((t for t in tags if re.match(r"^v\d", t)), tags[0] if tags else "")
            rows.append(dict(sha=H, short=h, date=d, author=an, email=ae, committer=cn, subject=subj,
                             prs=prs, on_default_branch=on_main, first_release_tag=first))
    rows.sort(key=lambda r: r["date"])
    save_json(os.path.join(out, "commits", "my-commits.json"), rows)
    log(f"commits: {len(rows)} commits by you")
    return rows


def api_text(path, accept):
    h = {"Accept": accept, "User-Agent": "contrib-evidence-backup"}
    t = token()
    if t:
        h["Authorization"] = f"Bearer {t}"
    with urllib.request.urlopen(urllib.request.Request(API + path, headers=h), timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def graphql(query, variables):
    h = {"Content-Type": "application/json", "User-Agent": "contrib-evidence-backup"}
    t = token()
    if t:
        h["Authorization"] = f"Bearer {t}"
    body = json.dumps({"query": query, "variables": variables}).encode()
    with urllib.request.urlopen(urllib.request.Request(API + "/graphql", data=body, headers=h), timeout=60) as r:
        return json.load(r)


def search_issues(q):
    items, page = [], 1
    while True:
        j = api("/search/issues", {"q": q, "sort": "created", "order": "asc", "per_page": 100, "page": page})
        items += j["items"]
        if len(items) >= j["total_count"] or not j["items"]:
            break
        page += 1
        time.sleep(2)
    return items


def login(u):
    return (u or {}).get("login") or (u or {}).get("name") or "?"


def fetch_thread(repo, n, is_pr, handle):
    """Everything on one issue/PR: body, comments, reviews, inline review comments, timeline events, diff."""
    base = f"/repos/{repo}"
    rec = {"number": n, "is_pr": is_pr, "url": f"https://github.com/{repo}/{'pull' if is_pr else 'issues'}/{n}", "errors": {}}

    def get(key, fn):
        try:
            rec[key] = fn()
        except Exception as e:  # keep going, record the gap
            rec[key] = [] if key != "detail" else {}
            rec["errors"][key] = str(e)
            log(f"api: #{n} {key} failed ({e})")

    if is_pr:
        get("detail", lambda: api(f"{base}/pulls/{n}"))
        get("commits", lambda: api_all(f"{base}/pulls/{n}/commits"))
        get("files", lambda: [{k: f.get(k) for k in ("filename", "status", "additions", "deletions")}
                              for f in api_all(f"{base}/pulls/{n}/files")])  # patches live in the mirror/diff
        get("reviews", lambda: api_all(f"{base}/pulls/{n}/reviews"))
        get("review_comments", lambda: api_all(f"{base}/pulls/{n}/comments"))
    else:
        get("detail", lambda: api(f"{base}/issues/{n}"))
    get("comments", lambda: api_all(f"{base}/issues/{n}/comments"))
    get("timeline", lambda: api_all(f"{base}/issues/{n}/timeline"))
    me = re.compile(r"@" + re.escape(handle) + r"\b", re.I)
    mine = lambda u: login(u).lower() == handle.lower()
    texts = [rec["detail"].get("body") or ""] + [c.get("body") or "" for k in ("comments", "reviews", "review_comments")
                                                  for c in rec.get(k, [])]
    rec["stats"] = dict(
        my_comments=sum(mine(c.get("user")) for c in rec.get("comments", [])),
        my_reviews=sum(mine(c.get("user")) for c in rec.get("reviews", [])),
        my_inline_comments=sum(mine(c.get("user")) for c in rec.get("review_comments", [])),
        mentions_of_me=sum(len(me.findall(t)) for t in texts),
        i_am_author=mine(rec["detail"].get("user")),
        participants=sorted({login(c.get("user")) for k in ("comments", "reviews", "review_comments")
                             for c in rec.get(k, [])} | {login(rec["detail"].get("user"))}))
    diff = None
    if is_pr:
        try:
            diff = api_text(f"{base}/pulls/{n}", "application/vnd.github.v3.diff")
        except Exception as e:
            rec["errors"]["diff"] = str(e)
    return rec, diff


SKIP_EVENTS = {"commented", "reviewed", "line-commented", "commit-commented"}  # already exported in full


def render_md(rec, handle):
    d, n = rec["detail"], rec["number"]
    me = handle.lower()
    tag = lambda u: f"@{login(u)}" + (" **(me)**" if login(u).lower() == me else "")
    L = [f"# {'PR' if rec['is_pr'] else 'Issue'} #{n}: {d.get('title','')}", "",
         f"- URL: {rec['url']}", f"- State: {'merged' if d.get('merged_at') else d.get('state')}",
         f"- Opened by: {tag(d.get('user'))} on {(d.get('created_at') or '')[:10]}"]
    if d.get("merged_at"):
        L.append(f"- Merged: {d['merged_at']} by {tag(d.get('merged_by'))} (commit `{d.get('merge_commit_sha')}`)")
    if rec["is_pr"]:
        L.append(f"- Branch: `{(d.get('head') or {}).get('ref')}` -> `{(d.get('base') or {}).get('ref')}` · "
                 f"+{d.get('additions')} / -{d.get('deletions')} in {d.get('changed_files')} files · {len(rec['commits'])} commits")
    if d.get("labels"):
        L.append("- Labels: " + ", ".join(l["name"] for l in d["labels"]))
    s = rec["stats"]
    L += [f"- My activity here: {s['my_comments']} comments, {s['my_reviews']} reviews, {s['my_inline_comments']} inline comments; "
          f"mentions of me: {s['mentions_of_me']}", f"- Participants: {', '.join('@' + p for p in s['participants'])}",
          "", "## Description", "", d.get("body") or "_(empty)_", "", "## Discussion (chronological)", ""]
    ev = []
    for c in rec.get("comments", []):
        ev.append((c["created_at"], "comment", c.get("user"), c.get("body"), c["html_url"]))
    for c in rec.get("reviews", []):
        ev.append((c.get("submitted_at") or "", f"review: {c.get('state')}", c.get("user"), c.get("body"), c.get("html_url")))
    for c in rec.get("review_comments", []):
        loc = f"`{c.get('path')}`" + (f":{c.get('line') or c.get('original_line')}" if (c.get("line") or c.get("original_line")) else "")
        txt = (f"On {loc}\n\n```diff\n{c.get('diff_hunk','')}\n```\n\n" if c.get("diff_hunk") else f"On {loc}\n\n") + (c.get("body") or "")
        ev.append((c["created_at"], "inline review comment", c.get("user"), txt, c["html_url"]))
    for e in rec.get("timeline", []):
        k = e.get("event")
        if k in SKIP_EVENTS or not k:
            continue
        when = e.get("created_at") or (e.get("author") or {}).get("date") or ""
        who = e.get("actor") or e.get("author")
        extra = e.get("message") or (e.get("label") or {}).get("name") or (e.get("assignee") or {}).get("login") \
            or (e.get("requested_reviewer") or {}).get("login") or ((e.get("source") or {}).get("issue") or {}).get("html_url") or e.get("commit_id") or ""
        ev.append((when, f"event: {k}", who, str(extra), None))
    for when, kind, who, text, link in sorted(ev, key=lambda x: x[0] or ""):
        L.append(f"### {when} · {tag(who)} · {kind}" + (f" · [link]({link})" if link else ""))
        if text and text.strip():
            L += ["", "\n".join("> " + ln for ln in text.strip().splitlines())]
        L.append("")
    return "\n".join(L) + "\n"


def step_api(repo, handle, out):
    """Every issue/PR you opened, plus every thread you commented on, reviewed, or were mentioned in."""
    authored = search_issues(f"repo:{repo} author:{handle}")
    involved = {}
    for qual in ("involves", "commenter", "reviewed-by"):  # involves = author/assignee/mentioned/commenter
        try:
            for it in search_issues(f"repo:{repo} {qual}:{handle}"):
                involved[it["number"]] = it
        except Exception as e:
            log(f"api: search {qual} skipped ({e})")
        time.sleep(2)
    mine_nums = {i["number"] for i in authored}
    others = [v for k, v in sorted(involved.items()) if k not in mine_nums]
    log(f"api: {len(authored)} authored; {len(others)} other threads you took part in or were mentioned in")
    records, other_records = [], []
    for group, sink, authored_flag in ((authored, records, True), (others, other_records, False)):
        for it in group:
            n, is_pr = it["number"], "pull_request" in it
            rec, diff = fetch_thread(repo, n, is_pr, handle)
            sub = ("pull-requests" if is_pr else "issues") if authored_flag else os.path.join("involved", "pull-requests" if is_pr else "issues")
            save_json(os.path.join(out, sub, f"{n:05d}.json"), rec)
            os.makedirs(os.path.join(out, sub), exist_ok=True)
            with open(os.path.join(out, sub, f"{n:05d}.md"), "w", encoding="utf-8") as f:
                f.write(render_md(rec, handle))
            if diff:
                with open(os.path.join(out, sub, f"{n:05d}.diff"), "w", encoding="utf-8") as f:
                    f.write(diff)
            rec["_sub"] = sub
            sink.append(rec)
    # commit comments (repo-wide list, filtered to you / mentions of you)
    try:
        me = re.compile(r"@" + re.escape(handle) + r"\b", re.I)
        cc = [c for c in api_all(f"/repos/{repo}/comments")
              if login(c.get("user")).lower() == handle.lower() or me.search(c.get("body") or "")]
        save_json(os.path.join(out, "commits", "commit-comments.json"), cc)
        log(f"api: {len(cc)} commit comments involving you")
    except Exception as e:
        log(f"api: commit comments skipped ({e})")
    # GitHub Discussions (GraphQL; needs a token)
    try:
        q = """query($q:String!){search(query:$q,type:DISCUSSION,first:50){nodes{... on Discussion{number title url createdAt author{login} body
          comments(first:100){nodes{author{login} body createdAt url replies(first:50){nodes{author{login} body createdAt url}}}}}}}}"""
        g = graphql(q, {"q": f"repo:{repo} involves:{handle}"})
        nodes = [x for x in (g.get("data", {}).get("search", {}) or {}).get("nodes", []) if x]
        save_json(os.path.join(out, "discussions", "involved.json"), nodes)
        log(f"api: {len(nodes)} GitHub Discussions involving you")
    except Exception as e:
        log(f"api: discussions skipped ({e})")
    return records, other_records


def step_releases(repo, handle, records, commits, out):
    rel = api_all(f"/repos/{repo}/releases")
    save_json(os.path.join(out, "releases", "all-releases.json"), rel)
    nums = {r["number"] for r in records}
    shorts = {c["short"][:7] for c in commits}
    pat = [re.escape(handle)] + [rf"/(?:issues|pull)/{n}\b|#{n}\b" for n in nums] + [re.escape(s) for s in shorts]
    rx = re.compile("|".join(pat), re.I)
    hits = []
    for r in rel:
        lines = [l.strip() for l in (r.get("body") or "").splitlines() if rx.search(l)]
        if lines:
            hits.append(dict(tag=r["tag_name"], published=(r.get("published_at") or "")[:10],
                             url=r["html_url"], lines=lines))
    save_json(os.path.join(out, "releases", "releases-crediting-me.json"), hits)
    log(f"releases: {len(rel)} total, {len(hits)} credit your work")
    return hits


def step_snapshots(urls, out):
    """Internet Archive Save Page Now. Politely rate-limited. `urls` is {url: state_key};
    a URL is re-archived only when its state key changes (e.g. open -> merged)."""
    memo_path = os.path.join(out, "snapshots", "memo.json")
    memo = json.load(open(memo_path)) if os.path.exists(memo_path) else {}
    res = []
    for u, key in urls.items():
        if memo.get(u) == key:
            continue
        try:
            req = urllib.request.Request("https://web.archive.org/save/" + u,
                                         headers={"User-Agent": "contrib-evidence-backup"})
            with urllib.request.urlopen(req, timeout=120) as r:
                res.append(dict(url=u, state=key, status=r.status, archived=r.geturl()))
                memo[u] = key
        except Exception as e:
            res.append(dict(url=u, state=key, error=str(e)))
        time.sleep(8)
    if res:
        save_json(os.path.join(out, "snapshots", f"wayback-{TODAY}.json"), res)
        save_json(memo_path, memo)
    log(f"snapshots: {sum('archived' in r for r in res)}/{len(res)} new/changed pages archived")


def write_ledger(repo, handle, records, commits, hits, out, others=()):
    by_pr = {}
    for c in commits:
        for p in c["prs"]:
            by_pr.setdefault(p, []).append(c)
    credit = {}
    for h in hits:
        for line in h["lines"]:
            for m in re.finditer(r"#(\d+)", line):
                credit.setdefault(int(m.group(1)), set()).add(h["tag"])
    L = [f"# Contribution ledger: {repo}", "",
         f"Contributor: `{handle}` · generated {TODAY} · every row is verifiable against `code/` (mirror) and the JSON exports.", "",
         "| # | Type | Title | State | Created | Merged | Commits by me | Comments by others | Release credit | Link | Full transcript |",
         "|---|------|-------|-------|---------|--------|---------------|--------------------|----------------|------|-----------------|"]
    for r in records:
        d = r.get("detail") or {}
        merged = (d.get("merged_at") or "")[:10]
        state = "merged" if merged else d.get("state", "?")
        cm = len(by_pr.get(r["number"], []))
        rc = ", ".join(sorted(credit.get(r["number"], []))) or "-"
        others_n = sum(1 for k in ("comments", "reviews", "review_comments") for c in r.get(k, [])
                       if ((c.get("user") or {}).get("login") or "").lower() != handle.lower())
        tr = f"[{r['_sub']}/{r['number']:05d}.md]({r['_sub']}/{r['number']:05d}.md)" if r.get("_sub") else "-"
        L.append(f"| {r['number']} | {'PR' if r['is_pr'] else 'Issue'} | {d.get('title','')} | {state} | "
                 f"{(d.get('created_at') or '')[:10]} | {merged or '-'} | {cm} | {others_n if r.get('_sub') else '-'} | {rc} | {r['url']} | {tr} |")
    L += ["", "## Commits authored by me", "",
          "| Date | SHA | Subject | PR(s) | On main | First release |", "|---|---|---|---|---|---|"]
    for c in commits:
        L.append(f"| {c['date'][:10]} | `{c['short']}` | {c['subject'].replace('|', '/')} | "
                 f"{', '.join('#'+str(p) for p in c['prs']) or '-'} | {'yes' if c['on_default_branch'] else 'no'} | "
                 f"{c['first_release_tag'] or '-'} |")
    if others:
        L += ["", "## Other threads I commented on, reviewed, or was @-mentioned in", "",
              "| # | Type | Title | State | My comments | My reviews | Mentions of me | Link | Full transcript |",
              "|---|------|-------|-------|-------------|------------|----------------|------|-----------------|"]
        for r in others:
            d, st = r.get("detail") or {}, r.get("stats") or {}
            state = "merged" if d.get("merged_at") else d.get("state", "?")
            L.append(f"| {r['number']} | {'PR' if r['is_pr'] else 'Issue'} | {d.get('title','')} | {state} | "
                     f"{st.get('my_comments',0) + st.get('my_inline_comments',0)} | {st.get('my_reviews',0)} | {st.get('mentions_of_me',0)} | "
                     f"{r['url']} | [{r['_sub']}/{r['number']:05d}.md]({r['_sub']}/{r['number']:05d}.md) |")
    L += ["", "## Release notes that credit my work", ""]
    for h in hits or []:
        L.append(f"- **{h['tag']}** ({h['published']}) {h['url']}")
        L += [f"  - {l}" for l in h["lines"]]
    with open(os.path.join(out, "CONTRIBUTIONS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def write_manifest(out):
    lines = []
    for root, dirs, files in os.walk(out):
        dirs[:] = [d for d in dirs if d not in (".git", "code")]
        for fn in sorted(files):
            if fn in ("MANIFEST.sha256", "run.log"):  # run.log keeps growing after the manifest is written
                continue
            p = os.path.join(root, fn)
            lines.append(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {os.path.relpath(p, out)}")
    # bundle hashes too (the mirror folder itself is skipped, bundles are single files)
    codedir = os.path.join(out, "code")
    for fn in (os.listdir(codedir) if os.path.isdir(codedir) else []):
        if fn.endswith(".bundle"):
            p = os.path.join(out, "code", fn)
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            lines.append(f"{h.hexdigest()}  code/{fn}")
    with open(os.path.join(out, "MANIFEST.sha256"), "w") as f:
        f.write("\n".join(sorted(lines, key=lambda s: s.split("  ", 1)[1])) + "\n")


def write_readme(repo, handle, out, api_ok):
    txt = f"""# {repo} - evidence archive for {handle}

Last backup: {TODAY}

| Folder | Contents |
|---|---|
| `CONTRIBUTIONS.md` | Ledger: every PR/issue/commit with state, dates, SHAs, release credit |
| `code/` | Full git mirror (all branches, tags, `refs/pull/*`) and dated `.bundle` files |
| `commits/` | `my-commits.json`: my commits, containing PRs, first release tag |
| `pull-requests/`, `issues/` | JSON per item: body, comments, reviews, changed files{'' if api_ok else ' (API export was unavailable on this run)'} |
| `releases/` | All releases; `releases-crediting-me.json` = the ones that credit my work |
| `snapshots/` | Internet Archive snapshot receipts |
| `MANIFEST.sha256` | SHA-256 of every exported file (integrity check: `shasum -a 256 -c MANIFEST.sha256`) |

Restore the code from the bundle: `git clone filament-YYYY-MM-DD.bundle filament`.
Keep this folder private (it contains other people's comments) and copy it to a second location.
Re-run: `python3 tools/backup_filament.py`
"""
    p = os.path.join(out, "README.md")
    if not os.path.exists(p):  # never overwrite a README the owner has customised
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)


# ---------------------------------------------------------------- main
def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="galaxy-io/filament")
    ap.add_argument("--handle", default="sarang109", help="your GitHub username")
    ap.add_argument("--author", action="append",
                    default=["sarang", "kulkarni"], help="git author name/email regex (repeatable)")
    ap.add_argument("--out", default=os.path.expanduser("~/filament-evidence"))
    ap.add_argument("--mirror-dir", help="where to keep the bare mirror (default: <out>/code)")
    ap.add_argument("--bundle-dir", help="where to write the dated .bundle (default: <out>/code)")
    ap.add_argument("--snapshots", action="store_true", help="also save new/changed pages to the Internet Archive")
    ap.add_argument("--skip-api", action="store_true", help="git-only run (no GitHub API calls)")
    ap.add_argument("--commit", action="store_true", help="git-commit exports (not code/) in the archive folder")
    a = ap.parse_args()
    OUT = os.path.abspath(a.out)
    os.makedirs(OUT, exist_ok=True)

    mirror = step_mirror(a.repo, OUT, a.mirror_dir, a.bundle_dir)
    commits = step_commits(mirror, OUT, a.author, a.handle)
    records, others, hits, api_ok = [], [], [], False
    if not a.skip_api:
        try:
            records, others = step_api(a.repo, a.handle, OUT)
            hits = step_releases(a.repo, a.handle, records + others, commits, OUT)
            api_ok = True
        except Exception as e:
            log(f"api: FAILED ({e}); continuing with git-only data. Set GH_TOKEN and re-run.")
    if not api_ok:  # fall back to the newest saved summary + release credits from an earlier run
        sums = sorted(f for f in os.listdir(os.path.join(OUT, "pull-requests")) if f.startswith("summary-")) \
            if os.path.isdir(os.path.join(OUT, "pull-requests")) else []
        if sums:
            s = json.load(open(os.path.join(OUT, "pull-requests", sums[-1]), encoding="utf-8"))
            records = [dict(number=i["number"], is_pr=i["type"] == "PR", url=i["url"],
                            detail=dict(title=i["title"], state=i["state"], created_at=i["created_at"],
                                        merged_at=i.get("merged_at") or ("x" * 10 if i["state"] == "merged" else None)))
                       for i in s["items"]]
            log(f"ledger: using saved summary {sums[-1]} ({len(records)} items)")
        rp = os.path.join(OUT, "releases", "releases-crediting-me.json")
        if os.path.exists(rp):
            hits = json.load(open(rp, encoding="utf-8"))
            for h in hits:
                h.setdefault("published", "")
    write_ledger(a.repo, a.handle, records, commits, hits, OUT, others)
    if a.snapshots and records:
        urls = {r["url"]: f"{(r.get('detail') or {}).get('state')}|{(r.get('detail') or {}).get('merged_at')}"
                for r in records}
        urls.update({h["url"]: "release" for h in hits})
        step_snapshots(urls, OUT)
    write_readme(a.repo, a.handle, OUT, api_ok)
    write_manifest(OUT)
    if a.commit:
        if not os.path.isdir(os.path.join(OUT, ".git")):
            sh(["git", "init", "-q"], cwd=OUT)
            open(os.path.join(OUT, ".gitignore"), "w").write("code/\n")
        sh(["git", "add", "-A"], cwd=OUT)
        sh(["git", "commit", "-q", "-m", f"evidence backup {TODAY}"], cwd=OUT, check=False)
        log("committed exports (push this folder to a PRIVATE repo for off-site safety)")
    log(f"done -> {OUT}")


if __name__ == "__main__":
    main()
