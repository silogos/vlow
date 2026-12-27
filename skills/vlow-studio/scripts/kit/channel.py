"""Reads the public list of videos of a channel: title, day and views. It signs in nowhere and downloads no video.

YouTube: the channel's own feeds, the latest 15 Shorts and the latest 15 long videos, with nothing to install. Older ones, and TikTok, only if yt-dlp is installed.
"""
import datetime
import html
import json
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

DEPTH = 28  # videos per kind: the 20 that are compared, and the newest that do not count yet
KINDS = {"YouTube Shorts": ("UUSH", "shorts"), "YouTube": ("UULF", "videos")}  # name: (its feed, its page)
FIELDS = "%(.{id,title,view_count,timestamp,upload_date,webpage_url})j"


class ChannelError(Exception):
    pass


def parse(text):
    """'@name', a link or a channel id -> how it is written in results.csv, such as youtube.com/@name. None if it is not a channel."""
    text = text.strip().rstrip("/")
    if re.fullmatch(r"@[\w.\-]+", text):
        return "youtube.com/" + text
    if re.fullmatch(r"UC[\w-]{22}", text):
        return "youtube.com/channel/" + text
    m = re.match(r"(?:https?://)?(?:www\.|m\.)?((?:youtube\.com/(?:@[\w.\-%]+|channel/UC[\w-]{22}|c/[^/?#]+|user/[^/?#]+))|(?:tiktok\.com/@[\w.\-]+))(?:[/?#].*)?$", text)
    return m[1] if m else None


def _get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "VLOW", "Accept-Language": "en"}), timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return ""
        raise ChannelError(f"{url} answered with error {e.code}. Try again later, or write the rows by hand")
    except OSError as e:
        raise ChannelError(f"cannot reach {url.split('/')[2]} ({getattr(e, 'reason', e)}). Check the internet connection; a sandboxed agent has to ask for network access")


def _ytdlp(*args):
    """-> one dict per video. A video that cannot be read is left out."""
    r = subprocess.run([shutil.which("yt-dlp"), "--ignore-config", "--no-warnings", "--ignore-errors", "--skip-download", "--print", FIELDS, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]


def _row(v, where, channel):
    if v.get("view_count") is None or not (v.get("timestamp") or v.get("upload_date")):
        return None
    day = datetime.datetime.fromtimestamp(v["timestamp"]).date().isoformat() if v.get("timestamp") else f"{v['upload_date'][:4]}-{v['upload_date'][4:6]}-{v['upload_date'][6:]}"
    return {"where": where, "date": day, "title": " ".join(v["title"].split()), "views": str(v["view_count"]), "link": v["webpage_url"], "channel": channel}


def _feed(cid, where, channel):
    out = []
    for e in re.findall(r"(?s)<entry>.*?</entry>", _get(f"https://www.youtube.com/feeds/videos.xml?playlist_id={KINDS[where][0]}{cid[2:]}")):
        link, title, day, views = (re.search(p, e) for p in (r'<link[^>]*href="([^"]+)"', r"(?s)<title>(.*?)</title>", r"<published>([^<]+)<", r'views="(\d+)"'))
        if link and title and day and views:
            out.append({"where": where, "date": datetime.datetime.fromisoformat(day[1].replace("Z", "+00:00")).astimezone().date().isoformat(), "title": " ".join(html.unescape(title[1]).split()),
                        "views": views[1], "link": link[1], "channel": channel})
    return out


def _video(link):
    """The id inside a link, the same for /shorts/ID and watch?v=ID"""
    m = re.search(r"(?:/shorts/|[?&]v=|youtu\.be/|/video/)([\w-]+)", link or "")
    return m[1] if m else link


def read(channel, known=()):
    """channel: from parse(). known: links already in the file, which are read again too. -> (rows, notes)"""
    ytdlp = shutil.which("yt-dlp")
    if channel.startswith("tiktok"):
        if not ytdlp:
            raise ChannelError("reading a TikTok channel needs yt-dlp, which is not installed. Write the rows by hand, or ask the user whether to install it")
        rows = [r for v in _ytdlp("--flat-playlist", "--playlist-end", str(DEPTH), f"https://www.{channel}") if (r := _row(v, "TikTok", channel))]
        if not rows:
            raise ChannelError(f"{channel} shows no videos. Check the name")
        return rows, []
    cid = channel.rsplit("/", 1)[1] if "/channel/" in channel else None
    if not cid:
        page = _get(f"https://www.{channel}")
        found = re.search(r'"externalId":"(UC[\w-]{22})"', page)
        if not found:
            raise ChannelError(f"{channel} " + ("does not show its id. Use the link that starts with youtube.com/channel/UC... (in YouTube Studio: Settings, Channel, Advanced settings)" if page else "does not exist. Check the name, with the @ in front"))
        cid = found[1]
    with ThreadPoolExecutor(2) as pool:
        lists = dict(zip(KINDS, pool.map(lambda w: _feed(cid, w, channel), KINDS)))
    notes, full = [], [w for w in lists if len(lists[w]) >= 15]
    if full and ytdlp:
        def older(where):
            have = {_video(r["link"]) for r in lists[where]}
            ids = [v["id"] for v in _ytdlp("--flat-playlist", "--playlist-end", str(DEPTH), f"https://www.youtube.com/channel/{cid}/{KINDS[where][1]}") if v["id"] not in have]
            page = "https://www.youtube.com/" + ("shorts/" if where == "YouTube Shorts" else "watch?v=")
            return [r | {"link": page + _video(r["link"])} for v in (_ytdlp(*(page + i for i in ids)) if ids else []) if (r := _row(v, where, channel))]
        with ThreadPoolExecutor(2) as pool:
            for where, more in zip(full, pool.map(older, full)):
                lists[where] += more
    elif full:
        notes.append(f"Only the latest 15 of each kind can be read this way ({', '.join(full)}). Older ones: write the rows by hand, or with yt-dlp installed they are read too.")
    rows = [r for w in lists for r in lists[w]]
    if not rows:
        raise ChannelError(f"{channel} shows no public videos")
    return rows, notes


def merge(rows, new, today):
    """Bring what was read into the rows of the file: known videos get their new views, the rest is added. What somebody wrote about a video stays. -> (added, updated)"""
    links = {_video(r["link"]): r for r in rows if r.get("link")}
    names = {(r.get("where", "").lower(), " ".join(r.get("title", "").lower().split())): r for r in rows if not r.get("link")}
    added = updated = 0
    for n in new:
        old = links.get(_video(n["link"])) or names.pop((n["where"].lower(), n["title"].lower()), None)
        if old is None:
            old = {}
            rows.append(old)
            added += 1
        else:
            updated += 1
        old.update(n, checked=today.isoformat())
    return added, updated
