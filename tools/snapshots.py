#!/usr/bin/env python3
"""Save the key evidence pages to the Internet Archive (Wayback Machine) and keep receipts.

Reads the archive's own exports (pull-requests/, issues/, involved/, releases/, commits/) to decide
which pages matter, saves each one whose state changed since the last successful capture, and verifies
every capture against the Wayback availability API (Save Page Now often times out on the client side
even though the capture succeeded, so a timeout alone is not treated as a failure).

Outputs (all under snapshots/):
  state.json            last successful capture per URL (drives "only re-save when changed")
  receipts/DATE.json    what was attempted this run, with success/failure and errors
  INDEX.md              human-readable table: page -> Wayback link -> capture time

Usage:  python3 tools/snapshots.py --root . [--repo galaxy-io/filament] [--handle sarang109]
Stdlib only. Failures never fail the run; they are retried on the next run.
"""
import argparse, datetime as dt, glob, hashlib, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request

SAVE_BASE = os.environ.get("WAYBACK_SAVE_BASE", "https://web.archive.org")
AVAIL_BASE = os.environ.get("WAYBACK_AVAIL_BASE", "https://archive.org")
UA = "contrib-evidence-snapshots"
NOW = dt.datetime.now(dt.timezone.utc)


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def collect_urls(root, repo, handle, self_repo):
    """Ordered {url: state_key}. A URL is re-saved when its state key changes."""
    urls = {}
    week = NOW.strftime("%G-W%V")
    gh = f"https://github.com/{repo}"
    summary = []
    for sub in ("pull-requests", "issues", os.path.join("involved", "pull-requests"), os.path.join("involved", "issues")):
        for f in sorted(glob.glob(os.path.join(root, sub, "*.json"))):
            rec = load(f, {})
            d = rec.get("detail") or {}
            if not rec.get("url"):
                continue
            key = str(d.get("updated_at") or d.get("state") or "")
            summary.append(f"{rec['number']}:{d.get('state')}:{d.get('updated_at')}")
            urls[rec["url"]] = key
            if rec.get("is_pr"):
                urls[rec["url"] + "/files"] = key
                urls[rec["url"] + "/commits"] = key
                if d.get("merged_at") and d.get("merge_commit_sha"):
                    urls[f"{gh}/commit/{d['merge_commit_sha']}"] = "merged"
    for h in load(os.path.join(root, "releases", "releases-crediting-me.json"), []):
        if h.get("url"):
            urls[h["url"]] = "release"
    for c in load(os.path.join(root, "commits", "my-commits.json"), []):
        if c.get("on_default_branch"):
            urls[f"{gh}/commit/{c['sha']}"] = "on-main"
    sig = hashlib.sha256("|".join(sorted(summary)).encode()).hexdigest()[:12]
    urls[f"{gh}/pulls?q=" + urllib.parse.quote(f"is:pr author:{handle}")] = sig
    urls[f"{gh}/issues?q=" + urllib.parse.quote(f"is:issue involves:{handle}")] = sig
    urls[f"{gh}/releases"] = week
    urls[f"{gh}/graphs/contributors"] = week
    urls[f"https://github.com/{handle}"] = week
    led = os.path.join(root, "CONTRIBUTIONS.md")
    if self_repo and os.path.exists(led):
        urls[f"https://github.com/{self_repo}/blob/main/CONTRIBUTIONS.md"] = hashlib.sha256(open(led, "rb").read()).hexdigest()[:12]
    return urls


def ts_of(link):
    m = re.search(r"/web/(\d{14})", link or "")
    return m.group(1) if m else ""


def spn_save(url, timeout):
    """Ask Save Page Now. Returns (archived_link or None, error or None)."""
    req = urllib.request.Request(f"{SAVE_BASE}/save/{url}", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            if "/web/" in final:
                return final, None
            loc = r.headers.get("Content-Location")
            if loc and "/web/" in loc:
                return SAVE_BASE + loc, None
            return None, f"no snapshot link in response (HTTP {r.status})"
    except Exception as e:  # timeouts are common and often still succeed server-side
        return None, str(e)[:160]


def recent_capture(url, since_ts):
    """Newest Wayback capture of `url` at or after since_ts (UTC 'YYYYMMDDHHMMSS'), or None."""
    q = urllib.parse.urlencode({"url": url, "timestamp": NOW.strftime("%Y%m%d%H%M%S")})
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{AVAIL_BASE}/wayback/available?{q}", headers={"User-Agent": UA}), timeout=40) as r:
            c = (json.load(r).get("archived_snapshots") or {}).get("closest") or {}
    except Exception:
        return None
    if c.get("available") and str(c.get("status", "200"))[:1] in "23" and str(c.get("timestamp", "")) >= since_ts:
        return c["url"]
    return None


def capture(url, a):
    """Save + verify with retries. Returns receipt dict."""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=3)).strftime("%Y%m%d%H%M%S")
    last_err = None
    for attempt in range(1, a.attempts + 1):
        link, err = spn_save(url, a.timeout)
        if link:
            return dict(url=url, ok=True, archived=link, how="save", attempt=attempt)
        last_err = err
        time.sleep(a.verify_wait)  # the capture may still be completing on the server
        link = recent_capture(url, since)
        if link:
            return dict(url=url, ok=True, archived=link, how="verified-after-timeout", attempt=attempt)
        time.sleep(a.retry_wait * attempt)
    return dict(url=url, ok=False, error=last_err, attempts=a.attempts)


def write_index(root, state):
    rows = sorted(state.items(), key=lambda kv: kv[0])
    L = ["# Internet Archive snapshots", "",
         "Each row is the most recent successful Wayback Machine capture of a page that backs a claim in `CONTRIBUTIONS.md`.",
         "Captures are third-party, timestamped copies, independent of GitHub. Pages are re-saved when their thread changes.", "",
         "Click the **Open archived copy** link. The page address in the first column is the original GitHub page (shown as plain text on purpose).", "",
         "| Original page (not a link) | Archived copy | Captured (UTC) |", "|---|---|---|"]
    for url, s in rows:
        ts = ts_of(s.get("archived"))
        when = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]} {ts[8:10]}:{ts[10:12]}" if ts else s.get("captured", "")
        L.append(f"| `{url}` | [Open archived copy]({s.get('archived')}) | {when} |")
    with open(os.path.join(root, "snapshots", "INDEX.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--repo", default="galaxy-io/filament")
    ap.add_argument("--handle", default="sarang109")
    ap.add_argument("--self-repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    ap.add_argument("--max-urls", type=int, default=14, help="cap per run so the job stays short")
    ap.add_argument("--attempts", type=int, default=2)
    ap.add_argument("--budget", type=int, default=1500, help="stop starting new pages after this many seconds")
    ap.add_argument("--timeout", type=int, default=60, help="seconds to wait for one Save Page Now request")
    ap.add_argument("--delay", type=float, default=6, help="pause between pages")
    ap.add_argument("--verify-wait", type=float, default=20)
    ap.add_argument("--retry-wait", type=float, default=20)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    state_path = os.path.join(root, "snapshots", "state.json")
    state = load(state_path, {})
    wanted = collect_urls(root, a.repo, a.handle, a.self_repo)
    todo = [(u, k) for u, k in wanted.items() if state.get(u, {}).get("key") != k]
    print(f"snapshots: {len(wanted)} pages tracked, {len(todo)} new/changed", flush=True)
    receipts = []
    t0 = time.time()
    for u, k in todo[: a.max_urls]:
        if time.time() - t0 > a.budget:
            print("snapshots: time budget reached, rest deferred to next run", flush=True)
            break
        r = capture(u, a)
        r["key"] = k
        receipts.append(r)
        print(("  ok   " if r["ok"] else "  FAIL ") + u + ("" if r["ok"] else f"  ({r['error']})"), flush=True)
        if r["ok"]:
            state[u] = dict(key=k, archived=r["archived"], captured=NOW.isoformat(timespec="seconds"))
            dump(state_path, state)  # persist after every success so a cancelled run loses nothing
        time.sleep(a.delay)
    if receipts:
        dump(os.path.join(root, "snapshots", "receipts", f"{NOW.strftime('%Y-%m-%d-%H%M')}.json"), receipts)
        dump(state_path, state)
    write_index(root, state)
    left = len(todo) - len(receipts)
    print(f"snapshots: {sum(r['ok'] for r in receipts)}/{len(receipts)} saved this run; {left} deferred to next run", flush=True)


if __name__ == "__main__":
    main()
