import asyncio
import json
import ssl
import sys

import edge_tts

req = json.load(sys.stdin)
marks = []


def signed(value, unit):
    """10, "10%" and "+10%" all become "+10%", the only form edge-tts takes"""
    text = str(value).strip().removesuffix(unit)
    return (text if text[:1] in ("+", "-") else "+" + text) + unit


async def speak():
    marks.clear()
    talk = edge_tts.Communicate(req["text"], req["name"], rate=signed(req.get("rate", 0), "%"), pitch=signed(req.get("pitch", 0), "Hz"), boundary="WordBoundary")
    with open(req["out"], "wb") as f:
        async for part in talk.stream():
            if part["type"] == "audio":
                f.write(part["data"])
            elif part["type"] == "WordBoundary":
                marks.append([part["text"], part["offset"] / 1e7, (part["offset"] + part["duration"]) / 1e7])


async def main():
    for wait in (2, 5, 10, None):  # the service sometimes closes the connection; retry after a pause
        try:
            return await speak()
        except (edge_tts.exceptions.EdgeTTSException, OSError, asyncio.TimeoutError) as e:
            if isinstance(e, ssl.SSLError) or isinstance(getattr(e, "certificate_error", None), ssl.SSLError):  # trying again does not help
                sys.exit("No safe connection to the speech service: this network puts its own certificate in between, as sandboxes and offices do.\n"
                         "Run the command on another network, or take another voice: python3 studio.py tools. Until then the video keeps the estimated times.")
            if wait is None:
                sys.exit(f"The speech service did not answer after four tries ({type(e).__name__}: {e}). Is there internet here? In a sandbox, speech.platform.bing.com has to be allowed.")
            await asyncio.sleep(wait)

asyncio.run(main())
print(json.dumps({"marks": marks}))
