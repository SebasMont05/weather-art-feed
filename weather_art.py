"""Weather-matched art wallpapers for Projectivy's Overflight plugin.

Checks the current local weather (Open-Meteo, no API key), picks public-domain
paintings from the Art Institute of Chicago that match the mood, and writes
wallpapers.json in the format Overflight reads.

Settings come from environment variables (GitHub repo secrets/variables):
  WEATHER_LAT, WEATHER_LON   your location (required)
  TEMP_UNIT                  fahrenheit (default) or celsius
  WALLPAPER_COUNT            how many paintings per feed (default 12)
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.parse
import urllib.request

UA = "weather-art-feed (Projectivy Overflight)"
AIC_SEARCH = "https://api.artic.edu/api/v1/artworks/search"
# The museum blocks Android TV's image loader, so the workflow copies each
# painting to this repo's "images" branch and the feed points there.
IIIF = ("https://raw.githubusercontent.com/"
        + os.environ.get("GITHUB_REPOSITORY", "SebasMont05/weather-art-feed")
        + "/images/{id}.jpg")

# mood -> (label, art search phrases)
MOODS = {
    "golden":  ("Golden hour", ["sunset", "sunrise", "evening light", "dusk"]),
    "clear":   ("Clear skies", ["sunlight landscape", "summer garden", "blue sky", "meadow"]),
    "night":   ("Clear night", ["moonlight", "night", "nocturne", "stars"]),
    "partly":  ("Partly cloudy", ["clouds landscape", "sky", "river landscape"]),
    "overcast": ("Overcast", ["overcast", "grey day", "cloudy", "harbor"]),
    "fog":     ("Fog", ["fog", "mist", "haze"]),
    "rain":    ("Rain", ["rain", "rainy day", "wet street", "umbrella"]),
    "snow":    ("Snow", ["snow", "winter", "ice", "frost"]),
    "storm":   ("Storm", ["storm", "stormy sea", "tempest", "shipwreck"]),
}


def get_json(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": UA, "AIC-User-Agent": UA,
        "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def weather(lat, lon, unit):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "timezone": "auto",
        "current": "weather_code,is_day,temperature_2m",
        "daily": "sunrise,sunset", "forecast_days": 1,
        "temperature_unit": unit})
    return get_json("https://api.open-meteo.com/v1/forecast?" + q)


def pick_mood(w):
    cur = w["current"]
    code, is_day = cur["weather_code"], cur["is_day"]
    if code >= 95:
        return "storm"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    if code in (45, 48):
        return "fog"
    if code == 3:
        return "overcast"
    # clear / mostly clear: check golden hour (within 1h of sunrise or sunset)
    now = dt.datetime.fromisoformat(cur["time"])
    for key in ("sunrise", "sunset"):
        t = dt.datetime.fromisoformat(w["daily"][key][0])
        if abs((now - t).total_seconds()) <= 3600:
            return "golden"
    if not is_day:
        return "night"
    return "partly" if code == 2 else "clear"


def search_art(phrase):
    body = {
        "q": phrase,
        "query": {"bool": {"filter": [
            {"term": {"is_public_domain": True}},
            {"term": {"artwork_type_id": 1}},  # paintings
            {"exists": {"field": "image_id"}},
        ]}},
        "fields": ["id", "title", "artist_title", "date_display",
                   "image_id", "thumbnail"],
        "limit": 100,
    }
    out = []
    for a in get_json(AIC_SEARCH, body).get("data", []):
        t = a.get("thumbnail") or {}
        w, h = t.get("width") or 0, t.get("height") or 0
        # close to TV shape (little cropping) and big enough for a sharp 3000px copy
        if a.get("image_id") and h and 1.3 <= w / h <= 2.1 and w >= 3000:
            out.append(a)
    return out


def main():
    lat, lon = os.environ.get("WEATHER_LAT"), os.environ.get("WEATHER_LON")
    if not lat or not lon:
        sys.exit("Set WEATHER_LAT and WEATHER_LON (repo secrets).")
    unit = os.environ.get("TEMP_UNIT", "fahrenheit")
    count = int(os.environ.get("WALLPAPER_COUNT", "12"))

    w = weather(lat, lon, unit)
    mood = pick_mood(w)
    label, phrases = MOODS[mood]
    temp = round(w["current"]["temperature_2m"])
    deg = "°F" if unit == "fahrenheit" else "°C"

    pool, seen = [], set()
    for p in phrases:
        for a in search_art(p):
            if a["id"] not in seen:
                seen.add(a["id"])
                pool.append(a)

    # Same picks for the same mood within a 3-hour block, so the feed only
    # changes when the weather changes or every few hours.
    now = dt.datetime.fromisoformat(w["current"]["time"])
    random.Random(f"{mood}-{now:%Y-%m-%d}-{now.hour // 3}").shuffle(pool)

    feed = [{
        "title": a["title"],
        "author": " · ".join(x for x in (a.get("artist_title"), a.get("date_display")) if x),
        "location": f"{label} · {temp}{deg}",
        "tags": ["weather", mood],
        "url_img": IIIF.format(id=a["image_id"]),
    } for a in pool[:count]]

    if not feed:
        sys.exit(f"No art found for mood {mood}; keeping previous feed.")
    with open("wallpapers.json", "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=2)
    print(f"{label} ({mood}), {temp}{deg}: wrote {len(feed)} wallpapers")


if __name__ == "__main__":
    main()
