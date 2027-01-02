"""Looks out of a window in Hanoi, and writes today's weather to data/today.json.

It is made of what the airport of Hanoi reports every half an hour, and of its forecast for the hours to come. The weather
service of the USA passes both on, in the public domain and without a key: https://aviationweather.gov/data/api/
If anything fails the old file is left untouched. The book only looks at it on the day it was written, so then it goes without.
"""
import datetime
import json
import pathlib
import urllib.request

OUT = pathlib.Path(__file__).resolve().parent / "data/today.json"
HANOI = datetime.timezone(datetime.timedelta(hours=7))
SKIES = "clear", "clouds", "fog", "drizzle", "rain", "thunder"     # from the calmest to the wildest
LASTS = {"thunder": 1, "rain": 2, "drizzle": 2, "fog": 3}          # for how many hours of the day something has to last to be the weather of that day; clouds need half of it


def ask(what):
    request = urllib.request.Request(f"https://aviationweather.gov/api/data/{what}&ids=VVNB&format=json", headers={"User-Agent": "pop-up-book"})
    with urllib.request.urlopen(request, timeout=20) as answer:
        return json.load(answer)


def wildness(part):
    """What a report, or a part of the forecast, means for somebody outside, as a place in SKIES."""
    codes, miles = (part.get("wxString") or "").split(), part.get("visib")
    falls = [c for c in codes if any(k in c for k in ("RA", "DZ", "SN", "SG", "PL", "GR", "GS"))]
    if any("TS" in c and not c.startswith("VC") for c in codes):
        return 5
    if any("DZ" not in c and (not c.startswith("-") or "SH" in c) for c in falls):
        return 4
    if falls:
        return 3
    if isinstance(miles, (int, float)) and miles < 1.9:                # three kilometres
        return 2
    return int(any(c.get("cover") in ("BKN", "OVC", "OVX") for c in part.get("clouds") or []))


def hours(reports, forecast, today):
    """How wild it is in every hour from six in the morning until ten in the evening: as it was reported, or else as it is forecast."""
    out = []
    for h in range(6, 22):
        begin = datetime.datetime(today.year, today.month, today.day, h, tzinfo=HANOI).timestamp()
        parts = ([r for r in reports if begin <= r["obsTime"] < begin + 3600]
                 or [p for p in forecast if p["timeFrom"] < begin + 3600 and begin < p["timeTo"] and (p.get("probability") or 100) >= 40])
        if parts:
            out.append(max(map(wildness, parts)))
    return out


def weather(reports, forecast, today):
    """The weather of a day: its sky, and the lowest and the highest temperature of the last 24 hours."""
    day, warm = hours(reports, forecast, today), [r["temp"] for r in reports if r.get("temp") is not None]
    if not day or not warm:
        raise ValueError("no reports")
    sky = next(k for k in range(5, -1, -1) if sum(h >= k for h in day) >= LASTS.get(SKIES[k], len(day) / 2))
    return {"date": today.isoformat(), "sky": SKIES[sky], "low": round(min(warm)), "high": round(max(warm))}


def main():
    forecast = ask("taf?time=valid")
    found = weather(ask("metar?hours=24"), forecast[0]["fcsts"] if forecast else [], datetime.datetime.now(HANOI).date())
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(found) + "\n")
    print("Hanoi on {date}: {sky}, {low} to {high} degrees".format(**found))


if __name__ == "__main__":
    main()
