"""What happened after uploading: reads videos/results.csv, finds what is normal for this channel, and says what to make next. channel.py can fill the file."""
import csv
import datetime
import io
import re
from statistics import median

from . import channel
from .paths import WORK

FILE = WORK / "videos" / "results.csv"
NEEDED, TRAITS, SHARES = ("where", "date", "title", "views", "checked"), ("format", "opening", "idea"), ("stayed", "watched")
COLUMNS = (*NEEDED, *TRAITS, *SHARES, "project", "channel", "link")

# Starting points, from one study of 3,098 Shorts of cartoon channels (skill vlow-results). Change them once your own numbers say otherwise.
SETTLED = 7    # days online before a video counts
WINDOW = 20    # the latest videos that are compared; also: this many without a hit means another idea
HIT = 3        # times normal
EARLY = 10     # fewer videos than this say nothing yet
AGAIN = 5      # videos to make in the format of a hit
# Our own limits
GROUP = 3      # videos that share something before it is worth naming
SMALL = 100    # below this normal, a few friends can make a hit
LATEST = 5     # newest videos shown
OLD = 14       # days until the numbers should be read again


class ResultsError(Exception):
    pass


def _table(path):
    """-> (the rows as they are in the file, what separates its columns)"""
    text = path.read_text(encoding="utf-8-sig")
    mark = max(",;\t", key=text.split("\n", 1)[0].count)
    rows = csv.DictReader(io.StringIO(text), delimiter=mark, skipinitialspace=True)
    rows.fieldnames = [(n or "").strip().lower() for n in rows.fieldnames or []]
    return rows, mark


def update(names, path=FILE, today=None):
    """Read channels again and save their videos in the file. names: from channel.parse(); none = every channel in the file. -> [(channel, added, updated)], notes"""
    today, rows, mark, columns, notes, done = today or datetime.date.today(), [], ",", list(COLUMNS), [], []
    if path.exists():
        table, mark = _table(path)
        rows = [r for r in table if any(isinstance(v, str) and v.strip() for v in r.values())]
        if bad := [r["title"] for r in rows if r.get(None)]:
            raise ResultsError(f"{path.name}: \"{bad[0]}\" has more parts than the first line. Put quotes around a text with a comma first")
        columns = [n for n in table.fieldnames if n] + [n for n in COLUMNS if n not in table.fieldnames]
    names = names or list(dict.fromkeys(c for r in rows if (c := channel.parse(r.get("channel") or ""))))
    if not names:
        raise ResultsError("no channel is known yet. Name it once, such as: python3 studio.py results @name")
    for name in names:
        found, said = channel.read(name)
        done.append((name, *channel.merge(rows, found, today)))
        notes += [n for n in said if n not in notes]
    rows.sort(key=lambda r: ((r.get("where") or "").lower(), r.get("date") or ""))
    out = io.StringIO()
    table = csv.DictWriter(out, columns, delimiter=mark, lineterminator="\n", extrasaction="ignore")
    table.writeheader()
    table.writerows({n: r.get(n) or "" for n in columns} for r in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out.getvalue(), encoding="utf-8")
    return done, notes


def read(path):
    """-> (rows, what must be fixed). A row that must be fixed is left out."""
    rows, _ = _table(path)
    if lost := [n for n in NEEDED if n not in rows.fieldnames]:
        raise ResultsError(f"{path.name} has no column {', '.join(lost)}. The first line must be: {','.join(COLUMNS)}")
    out, fix, seen = [], [], set()
    for row in rows:
        r = {k: (v or "").strip() for k, v in row.items() if k and not isinstance(v, list)}
        if not any(r.values()):
            continue
        wrong = [f"{n} is empty" for n in NEEDED if not r.get(n)]
        if row.get(None):
            wrong.append("it has more parts than the first line. Put quotes around a text with a comma")
        for n in ("date", "checked"):
            try:
                r[n] = r[n] and datetime.date.fromisoformat(r[n])
            except ValueError:
                wrong.append(f"{n} \"{r[n]}\" must look like 2026-12-31")
        if r["views"] and not re.fullmatch(r"\d+", r["views"]):
            wrong.append(f"views \"{r['views']}\" must be a whole number without signs, such as 1500")
        for n in SHARES:
            if r.get(n) and not re.fullmatch(r"\d+(\.\d+)?", r[n]):
                wrong.append(f"{n} \"{r[n]}\" must be a percentage without the sign, such as 62.5")
        if not wrong and r["checked"] < r["date"]:
            wrong.append("checked is before date")
        key = (r["where"].lower(), r.get("channel", "").lower(), r.get("link") or (r["date"], r["title"].lower()))
        if not wrong and key in seen:
            wrong.append("it is in the list twice. Keep one row per video and update its numbers")
        seen.add(key)
        if wrong:
            fix.append(f"line {rows.line_num}, \"{r['title'][:40]}\": {'; '.join(wrong)}")
            continue
        out.append({**r, "views": int(r["views"]), **{n: float(r[n]) if r.get(n) else None for n in SHARES}})
    return out, fix


def groups(rows, name):
    """Videos that share a word in one column, best first. -> [{value, videos, times, hits}]"""
    found = {}
    for r in rows:
        if r.get(name):
            found.setdefault(r[name].lower(), []).append(r)
    out = [{"value": g[0][name], "videos": len(g), "times": round(median(r["times"] for r in g), 1), "hits": sum(r["hit"] for r in g)} for g in found.values() if len(g) >= GROUP]
    return sorted(out, key=lambda g: -g["times"])


def advice(rows, after, normal):
    """-> (one word, a sentence). `after`: videos posted after the last hit, new ones too"""
    hits = [r for r in rows if r["hit"]]
    if len(rows) < EARLY:
        return "early", f"Too early to judge: {len(rows)} of {EARLY} videos. Keep the format, and make the idea and the opening different each time."
    if hits and after < AGAIN:
        n = AGAIN - after
        return "again", f"\"{hits[-1]['title']}\" is a hit. Make the next {'video' if n == 1 else f'{n} videos'} in the same format, {'' if n == 1 else 'each '}with a new idea."
    if hits:
        return "compare", f"The last hit is {after} videos ago. Find what the hits share and the others do not, and build the next {AGAIN} on it."
    if len(rows) < WINDOW:
        return "opening", f"No hit yet in {len(rows)} videos. Keep the format, and change the idea and the opening. Judge it at {WINDOW}."
    return "change", f"No hit in the last {WINDOW} videos: this idea brings about {normal:,.0f} views each time. For more, change the idea of the channel, not the posting time."


def report(path=FILE, today=None):
    """-> {file, fix, places: [{where, channel, videos, new, normal, latest, hits, weak, together, shares, next, why, notes}]}, one place per channel and kind"""
    today, places = today or datetime.date.today(), []
    rows, fix = read(path)
    known = {}  # rows without a channel belong to the only one there is
    for r in rows:
        known.setdefault(r["where"].lower(), {}).setdefault(r.get("channel", "").lower(), r.get("channel", ""))
    only = {w: next(iter(names)) for w, c in known.items() if len(names := {n for n in c if n}) == 1}
    place = lambda r: (r["where"].lower(), r.get("channel", "").lower() or only.get(r["where"].lower(), ""))
    for where in dict.fromkeys(map(place, rows)):
        mine = sorted((r for r in rows if place(r) == where), key=lambda r: r["date"])
        counted = [r for r in mine if (r["checked"] - r["date"]).days >= SETTLED]
        last, notes = counted[-WINDOW:], []
        normal = median(r["views"] for r in last) if last else 0
        for r in last:
            r["times"] = round(r["views"] / max(normal, 1), 1)
            r["hit"], r["weak"] = r["views"] >= HIT * max(normal, 1), 0 < normal >= r["views"] * HIT
        hits = [r for r in last if r["hit"]]
        after = len(mine) - 1 - mine.index(hits[-1]) if hits else len(mine)
        step, why = advice(last, after, normal)
        if len(last) >= GROUP and normal < SMALL:
            notes.append(f"With a normal of {normal:g} views, a few shares can make a hit. Do not build a plan on it yet.")
        if len(last) >= EARLY and all(r["views"] < normal for r in last[-AGAIN:]):
            notes.append(f"The last {AGAIN} videos are all below normal.")
        if (days := (today - max(r["checked"] for r in mine)).days) > OLD:
            notes.append(f"These numbers are {days} days old. Read them again before deciding.")
        for name in TRAITS:
            words = [r[name].lower() for r in last if r.get(name)]
            if len(words) >= EARLY and len(set(words)) == len(words):
                notes.append(f"Every video has its own {name}, so nothing can be compared. Use the same word for the same kind.")
        if bare := sum(not any(r.get(n) for n in TRAITS) for r in last):
            notes.append(f"{bare} of these {len(last)} videos have no format, opening and idea yet. Fill them in, or nothing can be found in common.")
        shares = {}
        for name in SHARES:
            of = lambda want: [r[name] for r in last if r[name] is not None and r["hit"] == want]
            if len(of(True)) + len(of(False)) >= GROUP:
                shares[name] = {"hits": median(of(True)) if of(True) else None, "others": median(of(False)) if of(False) else None}
        places.append({"where": mine[0]["where"], "channel": next((r["channel"] for r in mine if r.get("channel")), ""), "videos": len(mine), "new": len(mine) - len(counted), "compared": len(last), "normal": normal, "latest": [{**r, "counts_from": r["date"] + datetime.timedelta(SETTLED)} for r in mine[:-LATEST - 1:-1]], "hits": hits, "weak": [r for r in last if r["weak"]],
                       "together": {n: g for n in TRAITS if (g := groups(last, n))}, "shares": shares, "next": step, "why": why, "notes": notes})
    return {"file": path, "fix": fix, "places": places}


def create(path=FILE):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(",".join(COLUMNS) + "\n", encoding="utf-8")


def show(data):
    many = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
    for p in data["places"]:
        print(p["where"] + (f", {p['channel']}" if p["channel"] else "") + f": {many(p['videos'], 'video')}" + (f", {p['new']} not counted yet (online for less than {SETTLED} days)" if p["new"] else ""))
        if p["compared"] >= GROUP:
            print(f"  Normal here: {p['normal']:,.0f} views, the middle of the last {p['compared']}")
        print("  Newest first:")
        for r in p["latest"]:
            print(f"    {r['date']}  {r['views']:>11,}  " + (f"{r['times']:>5}x" if "times" in r and p["compared"] >= GROUP else f"{'new' if r['counts_from'] > r['checked'] else '':>6}") + f"  {r['title']}" + (f" (counts from {r['counts_from']})" if r["counts_from"] > r["checked"] else ""))
        for name, rows in ((f"Hits, {HIT} times normal or more", p["hits"]), (f"Weak, 1/{HIT} of normal or less", p["weak"])):
            if rows:
                print(f"  {name}:")
            for r in rows:
                print(f"    {r['date']}  {r['views']:>11,}  {r['times']:>5}x  {r['title']}" + "".join(f" | {r[t]}" for t in TRAITS if r.get(t)))
        if p["together"]:
            print(f"  Shared by {GROUP} videos or more, best first:")
            for name, found in p["together"].items():
                for g in found:
                    print(f"    {name:<8} {g['value']}: {g['videos']} videos, middle {g['times']}x normal, {many(g['hits'], 'hit')}")
        for name, s in p["shares"].items():
            print(f"  {name}: " + ", ".join(f"{k} {v:g}%" for k, v in s.items() if v is not None))
        print(f"  Next: {p['why']}")
        for n in p["notes"]:
            print(f"  Note: {n}")
        print()
    for x in data["fix"]:
        print(f"  Fix {x}")
