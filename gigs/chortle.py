"""Names of comedians currently touring the UK, from Chortle's tour index (one page per letter).

Used by run.py to recognise comedians whose venue listing carries no genre label. The last good
list is saved in state/chortle_acts.json and used if the site cannot be reached.
"""
import json
import re
import time
import urllib.parse
from pathlib import Path

from .http import get

CACHE = Path(__file__).resolve().parents[1] / "state" / "chortle_acts.json"
_SHOW = re.compile(r'href="/shows/tour/[a-z0-9]/\d+/_?([^"]*)"')


def acts() -> list[str]:
    """Lower-case act names (the part of each tour title before the colon)."""
    found: set[str] = set()
    try:
        for letter in "abcdefghijklmnopqrstuvwxyz":
            for slug in _SHOW.findall(get(f"https://www.chortle.co.uk/shows/tour/{letter}", retries=1)):
                name = urllib.parse.unquote(slug).replace("_", " ").split(":")[0]
                name = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
                if name:
                    found.add(name)
            time.sleep(1)
    except Exception:  # site down or changed: fall back to the saved list
        found = set()
    if len(found) >= 50:   # a plausible full read: save it
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(sorted(found), indent=1), encoding="utf-8")
        return sorted(found)
    return json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else []
