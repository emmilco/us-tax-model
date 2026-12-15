#!/usr/bin/env python3
"""Watch irs.gov and tax.ny.gov for a tax year's publications, with no inference: report what posted.

    irs_watch.py [--year N] [--ref REF] [--notify] [--dry-run]
    irs_watch.py --self-test

What it watches, for the year N (default: one past the newest year adopted in years.json at REF):
  - every row of tools/sources/<N>.json at REF with "draft": true: its final address
    (www.irs.gov/pub/irs-pdf/<id>.pdf) and its draft address (the row's URL);
  - the ids tools/irs_watch.json at REF lists for N that the catalog does not hold yet: both addresses;
  - New York: every row of tools/sources/ny/<N-1>.json at REF not already in ny/<N>.json, at its address
    with the year substituted (a row whose address names no year is watched only when it carries an
    edition_marker, which the page must print for N).
REF defaults to next, which leads main until a release; the archive manifest (sources/<N>/manifest.json)
is read from REF too.

Every address is asked for its headers (curl HEAD, in parallel). A document is downloaded into a fresh
temporary directory only when it may be news: an address not seen before whose Last-Modified is later than
the catalogued draft's posted date (catalog rows) or that answers at all (the other addresses), or an
address whose status, Last-Modified or length changed since the last run. Its first pages are read with
pdftotext in a subprocess. Classification:
  - a final: the first year printed (after the IRS draft cover page, if any) is N; a placeholder page
    ("Placeholder page", "not yet available") is not a final, nor is an earlier edition;
  - a reposted draft: a catalogued draft whose bytes (SHA-256) differ from the manifest's; a newer
    Last-Modified with the same bytes is not news;
  - a new draft: an uncatalogued id whose draft address prints N first;
  - New York: a PDF that is not the "not yet available" page, or an HTML page that prints its marker for N;
  - unreadable: a downloaded PDF with no year in its first pages is reported, to be looked at by hand.

State, in <git common dir>/irs-watch/state.json (untracked): the headers and classification of every
address (so an unchanged address is not downloaded again) and what --notify has reported (an item is
reported again only when its bytes change). --dry-run sends nothing and writes no state.

The report is printed always. --notify sends it with `notify send --source tax-formalization` only when
there is news, one mail per run at most. Exit 0 news or not; 1 on the watcher's own failure (git, a
missing tool, most addresses unreachable), and then, with --notify, one failure mail.
The archive refresh itself (fetching into sources/, flipping catalog rows) is not done here: the report
names it as the next step.
"""
import argparse
import email.utils
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "tools/irs_watch.json"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
IRS = "https://www.irs.gov/pub/"
NY_HOST = "https://www.tax.ny.gov/"
COVER = "The draft you are looking for begins on the next page"
PLACEHOLDERS = ("Placeholder page", "not yet available")
YEAR = re.compile(r"(?<![\d/.-])(20\d\d)(?![\d/-])")
NEWS = ("final", "draft-changed", "draft-new", "ny-posted", "unreadable")
TITLES = {
    "final": "Finals posted (the IRS final address holds the {year} edition)",
    "draft-changed": "Drafts reposted with changed bytes (differ from the archived copy)",
    "draft-new": "New {year} drafts of documents not yet in the catalog",
    "ny-posted": "New York {year} documents posted",
    "unreadable": "Downloaded, but no year found in the first pages: look by hand",
}
HEAD_WORKERS = 8
GET_WORKERS = 4


class WatchError(Exception):
    pass


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise WatchError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def show_json(ref, path, missing_ok=False):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        if missing_ok:
            return None
        raise WatchError(f"git show {ref}:{path}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def lm_date(lm):
    try:
        return email.utils.parsedate_to_datetime(lm).date() if lm else None
    except (TypeError, ValueError):
        return None


def edition(pages):
    """The first year printed, after the IRS draft cover page; None when no year is printed."""
    if pages and COVER in pages[0]:
        pages = pages[1:]
    m = YEAR.search("\n".join(pages))
    return int(m.group(1)) if m else None


def is_placeholder(pages):
    text = "\n".join(pages)
    return any(p in text for p in PLACEHOLDERS)


# --- What to watch ---------------------------------------------------------------------------------

def targets(ref, year):
    """([{url, id, role, posted, sha, marker}], notes); role: final, draft, gating-final, gating-draft, ny."""
    catalog = show_json(ref, f"tools/sources/{year}.json", missing_ok=True)
    notes = [] if catalog is not None else [f"no catalog tools/sources/{year}.json at {ref}: IRS drafts not watched"]
    catalog = catalog or []
    manifest = show_json(ref, f"sources/{year}/manifest.json", missing_ok=True) or {"documents": []}
    shas = {d["id"]: d.get("sha256") for d in manifest["documents"]}
    ids = {row["id"] for row in catalog}
    out = []
    for row in catalog:
        if not row.get("draft"):
            continue
        posted = row.get("draft_posted")
        out.append({"url": f"{IRS}irs-pdf/{row['id']}.pdf", "id": row["id"], "role": "final", "posted": posted})
        out.append({"url": row["url"], "id": row["id"], "role": "draft", "posted": posted,
                    "sha": shas.get(row["id"])})
    config = show_json(ref, CONFIG, missing_ok=True) or {}
    for doc in config.get(str(year), {}).get("us", []):
        if doc in ids:
            continue
        out.append({"url": f"{IRS}irs-pdf/{doc}.pdf", "id": doc, "role": "gating-final"})
        out.append({"url": f"{IRS}irs-dft/{doc}--dft.pdf", "id": doc, "role": "gating-draft"})
    out += ny_targets(ref, year)
    for t in out:
        if not (t["url"].startswith(IRS) or t["url"].startswith(NY_HOST)):
            raise WatchError(f"{t['id']}: address outside the watched hosts: {t['url']}")
    return out, notes


def ny_targets(ref, year):
    prior = show_json(ref, f"tools/sources/ny/{year - 1}.json", missing_ok=True) or []
    have = {row["id"] for row in show_json(ref, f"tools/sources/ny/{year}.json", missing_ok=True) or []}
    out = []
    for row in prior:
        url, prev = row["url"], str(year - 1)
        if row["id"] in have or not url.startswith(NY_HOST):
            continue
        if prev in url:
            url = url.replace(f"/{prev}/", f"/{year}/").replace(f"_{prev}", f"_{year}").replace(f"-{prev}.", f"-{year}.")
            if prev in url:
                continue
            out.append({"url": url, "id": row["id"], "role": "ny", "html": row.get("format") == "html"})
        elif row.get("edition_marker"):
            out.append({"url": url, "id": row["id"], "role": "ny", "html": True,
                        "marker": row["edition_marker"].format(year=year)})
    return out


# --- The network: curl and pdftotext in subprocesses --------------------------------------------------

class Net:
    def __init__(self, tmp):
        self.tmp = Path(tmp)

    def head(self, url):
        """(status, Last-Modified, length); status 0 when curl failed."""
        r = subprocess.run(["curl", "-sIL", "--proto", "=https", "--proto-redir", "=https", "--max-time", "60",
                            "-A", UA, url], capture_output=True, text=True, errors="replace")
        if r.returncode:
            return 0, None, None
        block = r.stdout.replace("\r", "").strip().split("\n\n")[-1].split("\n")
        m = re.match(r"HTTP/\S+\s+(\d+)", block[0])
        fields = {}
        for line in block[1:]:
            k, _, v = line.partition(":")
            fields[k.strip().lower()] = v.strip()
        return (int(m.group(1)) if m else 0), fields.get("last-modified"), fields.get("content-length")

    def get(self, url, html=False):
        """(sha256, [page texts]) of the document; raises WatchError on failure."""
        path = self.tmp / hashlib.sha256(url.encode()).hexdigest()[:16]
        r = subprocess.run(["curl", "-sL", "--fail", "--proto", "=https", "--proto-redir", "=https", "--max-time",
                            "300", "--max-filesize", "100000000", "-A", UA, "-o", str(path), url],
                           capture_output=True, text=True)
        if r.returncode:
            raise WatchError(f"download failed (curl {r.returncode}): {url}")
        data = path.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if html:
            return sha, [re.sub(r"<[^>]+>", " ", data.decode("utf-8", errors="replace"))]
        t = subprocess.run(["pdftotext", "-l", "3", "-q", str(path), "-"], capture_output=True, timeout=120)
        return sha, t.stdout.decode("utf-8", errors="replace").split("\f")


# --- The watch ------------------------------------------------------------------------------------

def needs_download(t, sig, seen):
    status, lm, _ = sig
    if status != 200:
        return False
    if t["url"] in seen:
        return seen[t["url"]]["sig"] != list(sig)
    if t["role"] in ("final", "draft") and t.get("posted"):
        d = lm_date(lm)
        return d is None or d > date.fromisoformat(t["posted"])
    return True


def classify(t, year, sha, pages):
    if t["role"] == "ny":
        if t.get("marker"):
            return "ny-posted" if t["marker"] in pages[0] else "ny-absent"
        if is_placeholder(pages):
            return "placeholder"
        if t.get("html"):
            return "ny-posted" if str(year) in pages[0] else "ny-absent"
        return "ny-posted"
    if is_placeholder(pages):
        return "placeholder"
    ed = edition(pages)
    if t["role"] == "draft":
        return "draft-same" if sha == t.get("sha") else "draft-changed"
    if ed is None:
        return "unreadable"
    if t["role"] in ("final", "gating-final"):
        return "final" if ed == year else "older"
    return "draft-new" if ed == year else "draft-older"


def watch(ref, year, net, state):
    """Returns (items, warnings); updates state['seen']."""
    ts, notes = targets(ref, year)
    seen = state.setdefault("seen", {})
    with ThreadPoolExecutor(HEAD_WORKERS) as pool:
        sigs = list(pool.map(lambda t: net.head(t["url"]), ts))
    failed = [t for t, s in zip(ts, sigs) if s[0] == 0]
    if ts and len(failed) * 2 > len(ts):
        raise WatchError(f"{len(failed)} of {len(ts)} addresses did not answer (network down?)")
    warnings = notes + [f"no answer: {t['url']}" for t in failed]
    fetch = [(t, s) for t, s in zip(ts, sigs) if needs_download(t, s, seen)]

    def one(pair):
        t, s = pair
        try:
            return net.get(t["url"], html=t.get("html", False))
        except (WatchError, subprocess.TimeoutExpired, OSError) as e:
            return e

    with ThreadPoolExecutor(GET_WORKERS) as pool:
        got = dict(zip((t["url"] for t, _ in fetch), pool.map(one, fetch)))
    items = []
    for t, s in zip(ts, sigs):
        url = t["url"]
        if s[0] == 0:
            continue
        if url in got:
            res = got[url]
            if isinstance(res, Exception):
                warnings.append(str(res))
                continue
            sha, pages = res
            seen[url] = {"sig": list(s), "kind": classify(t, year, sha, pages), "sha": sha}
        elif url not in seen or seen[url]["sig"] != list(s):
            seen[url] = {"sig": list(s), "kind": "absent" if s[0] != 200 else "not-newer", "sha": None}
        entry = seen[url]
        if entry["kind"] in NEWS:
            items.append({"kind": entry["kind"], "id": t["id"], "url": url, "lm": s[1], "sha": entry["sha"]})
    return items, warnings


def report(year, ref, items, warnings, reported):
    new = [i for i in items if reported.get(i["url"]) != i["sha"]]
    lines = [f"IRS and New York watch, tax year {year}, catalog at {ref}, {date.today().isoformat()}", ""]
    if not new:
        lines.append("Nothing new has posted." + (f" ({len(items)} items reported earlier still stand.)" if items else ""))
    for kind in NEWS:
        group = [i for i in new if i["kind"] == kind]
        if group:
            lines.append(TITLES[kind].format(year=year) + ":")
            lines += [f"  {i['id']}  {i['url']}  (Last-Modified {i['lm'] or 'none'})" for i in group]
            lines.append("")
    if any(i["kind"] != "ny-posted" for i in new):
        lines += ["Next step (IRS): the archive refresh (task T-322; the year's adoption plan, ADOPTION.md step 1): refetch",
                  "these into sources/, flip the catalog rows, and move the evidence pages. This watcher only detects.", ""]
    if any(i["kind"] == "ny-posted" for i in new):
        lines += [f"Next step (New York): archive them in the New York catalog for {year} (tools/sources/ny/{year}.json),",
                  "as the New York year handling (ny/2026-11-14_ny_year_handling.md) describes. This watcher only detects.", ""]
    if warnings:
        lines.append("Warnings (not news; retried next run):")
        lines += [f"  {w}" for w in warnings]
    return new, "\n".join(lines).rstrip() + "\n"


def send(subject, body, tmp, dedupe):
    f = Path(tmp) / "body.txt"
    f.write_text(body)
    r = subprocess.run(["notify", "send", "--source", "tax-formalization", "--subject", subject,
                        "--body-file", str(f), "--dedupe-key", dedupe], capture_output=True, text=True)
    if r.returncode:
        raise WatchError(f"notify send failed: {r.stderr.strip() or r.stdout.strip()}")


def state_path():
    common = Path(git("rev-parse", "--git-common-dir").strip())
    return (common if common.is_absolute() else ROOT / common) / "irs-watch" / "state.json"


def run(args, net, tmp, sender=send, path=None):
    """One watch; returns the report text. Raises WatchError on the watcher's own failure."""
    ref = args.ref
    year = args.year or max(show_json(ref, "years.json")["adopted"]) + 1
    path = path or state_path()
    state = json.loads(path.read_text()) if path.exists() else {}
    ys = state.setdefault(str(year), {})
    items, warnings = watch(ref, year, net, ys)
    reported = ys.setdefault("reported", {})
    new, text = report(year, ref, items, warnings, reported)
    if args.notify and new and not args.dry_run:
        dedupe = hashlib.sha256(json.dumps(sorted((i["url"], i["sha"]) for i in new)).encode()).hexdigest()[:24]
        sender(f"Tax {year}: {len(new)} IRS/NY publication(s) posted", text, tmp, dedupe)
        for i in new:
            reported[i["url"]] = i["sha"]
    if not args.dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_state = path.with_suffix(".json.tmp")
        tmp_state.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
        tmp_state.replace(path)
    return text


# --- Self-test on canned headers and texts (no network) -----------------------------------------------

def self_test():
    import types
    catalog = [
        {"id": "f1", "url": f"{IRS}irs-dft/f1--dft.pdf", "draft": True, "draft_posted": "2026-06-01"},
        {"id": "f2", "url": f"{IRS}irs-dft/f2--dft.pdf", "draft": True, "draft_posted": "2026-06-01"},
        {"id": "i3", "url": f"{IRS}irs-dft/i3--dft.pdf", "draft": True, "draft_posted": "2026-06-01"},
        {"id": "i4", "url": f"{IRS}irs-dft/i4--dft.pdf", "draft": True, "draft_posted": "2026-06-01"},
        {"id": "f9", "url": f"{IRS}irs-pdf/f9.pdf"},
    ]
    files = {
        "years.json": {"adopted": [2025]},
        "tools/sources/2026.json": catalog,
        "sources/2026/manifest.json": {"documents": [{"id": "f1", "sha256": "s-f1"}, {"id": "f2", "sha256": "s-f2"},
                                                     {"id": "i3", "sha256": "s-i3"}, {"id": "i4", "sha256": "s-i4"}]},
        CONFIG: {"2026": {"us": ["p9", "f9"]}},
        "tools/sources/ny/2025.json": [
            {"id": "ny_a", "url": f"{NY_HOST}pdf/2025/inc/a_2025_fill_in.pdf"},
            {"id": "ny_b", "url": f"{NY_HOST}pdf/2025/inc/b_2025.pdf"},
            {"id": "ny_t", "url": f"{NY_HOST}pit/file/tax-tables/t-2025.htm", "format": "html"},
            {"id": "ny_h", "url": f"{NY_HOST}forms/current-forms/it/h.htm", "format": "html",
             "edition_marker": "{year} Form H"},
            {"id": "ny_law", "url": "https://legislation.nysenate.gov/pdf/laws/TAX601/"},
            {"id": "ny_cur", "url": f"{NY_HOST}pdf/current_forms/st/st1.pdf"},
        ],
    }
    old, new_lm, same_day = "Wed, 17 Dec 2025 22:10:41 GMT", "Mon, 14 Dec 2026 10:00:00 GMT", "Mon, 01 Jun 2026 09:00:00 GMT"
    cover = COVER + ".\nCaution: DRAFT"
    heads = {
        f"{IRS}irs-pdf/f1.pdf": (200, new_lm, "10"),       # a 2026 final: news
        f"{IRS}irs-dft/f1--dft.pdf": (200, same_day, "9"),  # draft unchanged (same day as posted)
        f"{IRS}irs-pdf/f2.pdf": (200, old, "8"),            # the 2025 final, older than the draft: not fetched
        f"{IRS}irs-dft/f2--dft.pdf": (200, new_lm, "7"),    # reposted with changed bytes: news
        f"{IRS}irs-pdf/i3.pdf": (200, new_lm, "6"),         # placeholder: not news
        f"{IRS}irs-dft/i3--dft.pdf": (200, new_lm, "5"),    # newer date, same bytes: not news
        f"{IRS}irs-pdf/i4.pdf": (404, new_lm, "5"),         # unposted (404 page with a date): not fetched
        f"{IRS}irs-dft/i4--dft.pdf": (0, None, None),       # no answer: a warning
        f"{IRS}irs-pdf/p9.pdf": (200, old, "4"),            # gating, 2025 edition: not news
        f"{IRS}irs-dft/p9--dft.pdf": (200, new_lm, "3"),    # gating, 2026 draft: news
        f"{NY_HOST}pdf/2026/inc/a_2026_fill_in.pdf": (200, new_lm, "2"),  # NY placeholder PDF
        f"{NY_HOST}pdf/2026/inc/b_2026.pdf": (200, new_lm, "2"),          # NY posted: news
        f"{NY_HOST}pit/file/tax-tables/t-2026.htm": (404, None, None),
        f"{NY_HOST}forms/current-forms/it/h.htm": (200, new_lm, "1"),     # marker still 2025: not news
    }
    texts = {
        f"{IRS}irs-pdf/f1.pdf": ("x-f1", ["Form\nF1 Something 2026\nfor the year 2026"]),
        f"{IRS}irs-dft/f2--dft.pdf": ("x-f2", [cover, "TREASURY/IRS DRAFT\nTAX YEAR\n2026"]),
        f"{IRS}irs-pdf/i3.pdf": ("x-i3", ["IRS.GOV Placeholder page\nThis page has been posted as a placeholder"]),
        f"{IRS}irs-dft/i3--dft.pdf": ("s-i3", [cover, "2026 Instructions"]),
        f"{IRS}irs-pdf/p9.pdf": ("x-p9", ["Publication 9\nFor use in preparing\n2025 Returns\nchanges for 2026"]),
        f"{IRS}irs-dft/p9--dft.pdf": ("y-p9", [cover, "DRAFT\nFor use in preparing\n2026 Returns"]),
        f"{NY_HOST}pdf/2026/inc/a_2026_fill_in.pdf": ("n-a", ["This form is not yet available for the 2026 tax year"]),
        f"{NY_HOST}pdf/2026/inc/b_2026.pdf": ("n-b", ["IT-B\nFor the year January 1, 2026"]),
        f"{NY_HOST}forms/current-forms/it/h.htm": ("n-h", ["<h1>2025 Form H</h1> mentions 2026"]),
    }

    class FakeNet:
        def __init__(self):
            self.gets, self.heads = [], []

        def head(self, url):
            self.heads.append(url)
            return heads[url]

        def get(self, url, html=False):
            self.gets.append(url)
            return texts[url]

    failures = []

    def check(name, cond):
        if not cond:
            failures.append(name)

    # Unit checks of the parsers.
    check("edition skips the draft cover", edition([cover + " 2019", "x 2026"]) == 2026)
    check("edition ignores dates and revision numbers", edition(["Rev. 12/2025 OMB 1545-0074 2026"]) == 2026)
    check("edition none", edition(["no year"]) is None)
    check("lm parse", lm_date(new_lm) == date(2026, 12, 14) and lm_date("junk") is None)

    with tempfile.TemporaryDirectory() as tmp:
        global show_json
        real_show = show_json
        def fake_show(ref, path, missing_ok=False):
            if path not in files and not missing_ok:
                raise WatchError(path)
            return files.get(path)
        show_json = fake_show
        try:
            sent = []
            sender = lambda subj, body, t, d: sent.append((subj, body, d))
            path = Path(tmp) / "state" / "state.json"
            args = types.SimpleNamespace(ref="next", year=None, notify=True, dry_run=True)
            net = FakeNet()
            text = run(args, net, tmp, sender, path)
            check("dry run writes no state", not path.exists())
            check("dry run sends nothing", not sent)
            for want in ("f1  ", "f2  ", "p9  ", "ny_b  ", "Next step (IRS)", "Next step (New York)", "no answer: " + f"{IRS}irs-dft/i4--dft.pdf"):
                check(f"report names {want.strip()}", want in text)
            for unwanted in ("i3  ", "ny_a  ", "ny_h  ", "f2.pdf", "ny_law", "ny_cur", "f9"):
                check(f"report omits {unwanted.strip()}", unwanted not in text)
            check("old final not downloaded", f"{IRS}irs-pdf/f2.pdf" not in net.gets)
            check("same-day draft not downloaded", f"{IRS}irs-dft/f1--dft.pdf" not in net.gets)
            check("404 not downloaded", f"{IRS}irs-pdf/i4.pdf" not in net.gets)
            check("a configured id already in the catalog is not watched", not any("/f9" in u for u in net.heads))

            args.dry_run = False
            net = FakeNet()
            run(args, net, tmp, sender, path)
            check("one mail per run", len(sent) == 1 and "4 IRS/NY" in sent[0][0])
            check("state written", path.exists())
            net = FakeNet()
            text = run(args, net, tmp, sender, path)
            check("nothing mailed twice", len(sent) == 1 and "Nothing new" in text)
            check("unchanged addresses not downloaded again", net.gets == [])

            # f2 reposted again (new bytes): reported again; unchanged items stay quiet.
            heads[f"{IRS}irs-dft/f2--dft.pdf"] = (200, "Tue, 15 Dec 2026 10:00:00 GMT", "77")
            texts[f"{IRS}irs-dft/f2--dft.pdf"] = ("x-f2b", [cover, "2026"])
            text = run(args, FakeNet(), tmp, sender, path)
            check("a change is reported again", len(sent) == 2 and "f2  " in sent[1][1] and "f1  " not in sent[1][1])

            # Without --notify the state caches headers but records nothing as reported.
            heads[f"{IRS}irs-pdf/i3.pdf"] = (200, "Wed, 16 Dec 2026 10:00:00 GMT", "66")
            texts[f"{IRS}irs-pdf/i3.pdf"] = ("x-i3b", ["2026 Instructions for I3"])
            args.notify = False
            run(args, FakeNet(), tmp, sender, path)
            args.notify = True
            run(args, FakeNet(), tmp, sender, path)
            check("a plain run does not consume news", len(sent) == 3 and "i3  " in sent[2][1])

            # A year with no catalog yet: a warning, and New York is still watched.
            args.year = 2027
            text = run(args, FakeNet(), tmp, sender, path)
            check("no catalog is a warning", "no catalog tools/sources/2027.json" in text)
            args.year = None

            # Most addresses unreachable: the watcher's own failure.
            for k in heads:
                heads[k] = (0, None, None)
            try:
                run(args, FakeNet(), tmp, sender, path)
                check("network down raises", False)
            except WatchError:
                pass
        finally:
            show_json = real_show

    for f in failures:
        print(f"FAIL {f}")
    print(f"irs_watch self-test: {'failed' if failures else 'ok'} ({len(failures)} failures)")
    return 1 if failures else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--year", type=int)
    ap.add_argument("--ref", default="next")
    ap.add_argument("--notify", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    with tempfile.TemporaryDirectory(prefix="irs-watch-") as tmp:
        try:
            print(run(args, Net(tmp), tmp), end="")
            return 0
        except Exception as e:  # the watcher's own failure: report it, and mail it once with --notify
            msg = f"irs_watch.py failed: {e}\n\n{traceback.format_exc()}"
            print(msg, file=sys.stderr)
            if args.notify and not args.dry_run:
                try:
                    send("Tax watch: the IRS/NY watcher failed", msg, tmp, "irs-watch-failure-" + date.today().isoformat())
                except Exception as e2:
                    print(f"and the failure mail failed: {e2}", file=sys.stderr)
            return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
