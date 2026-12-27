"""ElevenLabs voice, SFX and music through its HTTP API. Used by tools/{voice,sfx,music}/elevenlabs."""
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

# a regional server can be chosen with ELEVENLABS_API_BASE, such as https://api.eu.residency.elevenlabs.io
BASE = os.environ.get("ELEVENLABS_API_BASE", "https://api.elevenlabs.io").rstrip("/")


def post(path, body):
    request = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs rejected the request ({e.code}): {e.read().decode(errors='replace')[:600]}")
    except urllib.error.URLError as e:
        sys.exit(f"ElevenLabs cannot be reached: {e.reason}")


def pick(req, **names):
    return {api: req[ours] for ours, api in names.items() if req.get(ours) is not None}


def words(alignment):
    """Times per letter -> [[word, start, end]]"""
    out, now = [], None
    for c, a, b in zip(alignment["characters"], alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]):
        if c.isspace():
            now = None
        elif now is None:
            now = [c, a, b]
            out.append(now)
        else:
            now[0] += c
            now[2] = b
    return out


req = json.load(sys.stdin)
answer = {}
if req["kind"] == "voice":
    if not req.get("voice_id"):
        sys.exit("set voice.voice_id in video.json to a voice ID from the ElevenLabs account")
    body = {"text": req["text"], "model_id": req.get("model", "eleven_multilingual_v2"), **pick(req, settings="voice_settings", language="language_code")}
    data = json.loads(post(f"/v1/text-to-speech/{urllib.parse.quote(req['voice_id'], safe='')}/with-timestamps", body))
    audio = base64.b64decode(data["audio_base64"])
    if data.get("alignment"):
        answer["marks"] = words(data["alignment"])
elif req["kind"] == "sfx":
    audio = post("/v1/sound-generation", {"text": req["prompt"], **pick(req, seconds="duration_seconds", prompt_influence="prompt_influence", model="model_id")})
else:
    if not req.get("prompt"):
        sys.exit("set music.prompt in video.json to a description of the music")
    audio = post("/v1/music", {"prompt": req["prompt"], "music_length_ms": int(req["seconds"] * 1000), "force_instrumental": True, **pick(req, model="model_id")})
with open(req["out"], "wb") as f:
    f.write(audio)
print(json.dumps(answer))
