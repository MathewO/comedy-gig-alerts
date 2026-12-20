"""stand-up.co.uk Sheffield guide: covers City Hall (Last Laugh, tours) and Foundry."""
import html
import re
import time
from datetime import datetime

from ..http import get
from ..model import Event

NAME = "standup"
URL = "https://stand-up.co.uk/comedy-sheffield"
MAX_PAGES = 15

_CARD = re.compile(r'<article class="public-event-card".*?</article>', re.S)


def _field(pattern: str, card: str) -> str:
    m = re.search(pattern, card, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def _parse_start(date: str, clock: str) -> datetime:
    date = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", date)
    day = datetime.strptime(date, "%a %d %b %Y")
    clock = clock.strip("() ").lower()
    fmt = "%I:%M%p" if ":" in clock else "%I%p"
    t = datetime.strptime(clock, fmt)
    return day.replace(hour=t.hour, minute=t.minute)


def fetch() -> list[Event]:
    events: dict[str, Event] = {}
    for page in range(1, MAX_PAGES + 1):
        cards = _CARD.findall(get(URL if page == 1 else f"{URL}?page={page}"))
        new = 0
        for card in cards:
            if _field(r'public-event-card-town"[^>]*>(.*?)<', card) != "Sheffield":
                continue
            url = _field(r'public-event-card-cta"\s*href="([^"]+)"', card)
            if not url or url in events:
                continue
            venue = _field(r'public-event-card-venue"[^>]*>(.*?)<', card)
            events[url] = Event(
                title=_field(r'public-event-card-title">(.*?)<', card),
                start=_parse_start(
                    _field(r"<strong>(.*?)</strong>", card),
                    _field(r'public-event-card-time">(.*?)<', card),
                ),
                venue=re.sub(r",\s*Sheffield$", "", venue),
                url=url,
                source=NAME,
                # the card used a CSS background until the site moved the picture into an <img>; accept either
                image=_field(r'<img[^>]*\ssrc="([^"]+)"', card) or _field(r"background-image:\s*url\('([^']+)'\)", card) or None,
            )
            new += 1
        if not cards or not new:
            break
        time.sleep(1)
    return list(events.values())
