"""
NOAA METAR fetcher — for Polymarket weather temperature bots
Fetches live airport weather station observations (the same data
source Polymarket uses to resolve temperature markets).

Usage:
    pip install requests
    python noaa_metar.py
"""

import requests
from datetime import datetime, timezone


# ── Station IDs for cities with active Polymarket markets ──────────────────
STATIONS = {
    "Miami": "KMIA",
    "Chicago": "KORD",
    "New York": "KJFK",
    "Seattle": "KSEA",
    "Atlanta": "KATL",
    "Los Angeles": "KLAX",
    "Tokyo": "RJTT",
    "London": "EGLL",
    "Paris": "LFPG",
    "Singapore": "WSSS",
    "Sydney": "YSSY",
    "Toronto": "CYYZ",
    "Seoul": "RKSS",
    "Shanghai": "ZSPD",
    "Hong Kong": "VHHH",
}

BASE_URL = "https://aviationweather.gov/api/data/metar"


# ── Core fetch function ─────────────────────────────────────────────────────
def fetch_metar(station_id: str) -> dict | None:
    """
    Fetch the latest METAR observation for a single station.
    Returns a parsed dict or None if the request fails.
    """
    params = {
        "ids": station_id,
        "format": "json",
        "hours": 1,  # only fetch last 1 hour of obs
    }
    try:
        resp = requests.get(BASE_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            print(f"  [!] No data returned for {station_id}")
            return None
        return data[0]  # most recent observation
    except requests.RequestException as e:
        print(f"  [!] Request failed for {station_id}: {e}")
        return None


# ── Unit conversions ────────────────────────────────────────────────────────
def c_to_f(celsius: float) -> float:
    return round(celsius * 9 / 5 + 32, 1)


def parse_observation(raw: dict, city_name: str) -> dict:
    """
    Extract the fields we care about for Polymarket temperature markets.
    METAR temps are always in Celsius — we convert to both F and C.
    """
    temp_c = raw.get("temp")  # current temp in °C
    dewp_c = raw.get("dewp")  # dew point in °C
    obs_time = raw.get("reportTime")  # ISO timestamp

    temp_f = c_to_f(temp_c) if temp_c is not None else None
    dewp_f = c_to_f(dewp_c) if dewp_c is not None else None

    return {
        "city": city_name,
        "station": raw.get("icaoId"),
        "time_utc": obs_time,
        "temp_c": temp_c,
        "temp_f": temp_f,
        "dewpoint_c": dewp_c,
        "dewpoint_f": dewp_f,
        "wind_kts": raw.get("wspd"),
        "wind_dir": raw.get("wdir"),
        "visibility": raw.get("visib"),
        "raw_metar": raw.get("rawOb"),  # full METAR string for debugging
    }


# ── Polymarket edge detection ───────────────────────────────────────────────
def check_bracket(temp_f: float, low: float, high: float) -> dict:
    """
    Given a live temperature and a Polymarket bracket (e.g. 80–81°F),
    return how close we are and whether it's already in range.
    """
    in_range = low <= temp_f <= high
    pct_to_low = round((temp_f - low) / (high - low) * 100, 1)

    return {
        "bracket": f"{low}–{high}°F",
        "current_f": temp_f,
        "in_range": in_range,
        "distance_f": round(temp_f - low, 1)
        if temp_f < low
        else (round(temp_f - high, 1) if temp_f > high else 0),
        "pct_through": max(0, min(100, pct_to_low)),
    }


# ── Main: fetch all cities ──────────────────────────────────────────────────
def fetch_all() -> list[dict]:
    results = []
    print(
        f"\nFetching METAR observations — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
    )
    print(f"{'City':<14} {'Station':<8} {'Temp °F':>8} {'Temp °C':>8}  {'Time (UTC)'}")
    print("─" * 62)

    for city, station_id in STATIONS.items():
        raw = fetch_metar(station_id)
        if raw is None:
            continue

        obs = parse_observation(raw, city)
        results.append(obs)

        temp_f_str = f"{obs['temp_f']}°F" if obs["temp_f"] is not None else "N/A"
        temp_c_str = f"{obs['temp_c']}°C" if obs["temp_c"] is not None else "N/A"
        time_str = obs["time_utc"][:16] if obs["time_utc"] else "N/A"

        print(f"{city:<14} {station_id:<8} {temp_f_str:>8} {temp_c_str:>8}  {time_str}")

    return results


# ── Example: check a specific Polymarket bracket ────────────────────────────
def demo_bracket_check(results: list[dict]):
    print("\n── Bracket check example (Miami 80–81°F) ──────────────────────")
    miami = next((r for r in results if r["city"] == "Miami"), None)
    if miami and miami["temp_f"] is not None:
        result = check_bracket(miami["temp_f"], low=80.0, high=81.0)
        print(f"  Current temp : {result['current_f']}°F")
        print(f"  Bracket      : {result['bracket']}")
        print(f"  In range     : {'YES — trade Yes!' if result['in_range'] else 'No'}")
        if not result["in_range"]:
            direction = "below" if result["distance_f"] < 0 else "above"
            print(f"  Distance     : {abs(result['distance_f'])}°F {direction} bracket")
        print(f"  % through    : {result['pct_through']}%")
    else:
        print("  Miami data unavailable.")


# ── Single-station quick fetch (useful in a bot loop) ───────────────────────
def get_current_temp_f(city: str) -> float | None:
    """
    Minimal helper — just returns current temp in °F for a given city name.
    Use this inside your bot's main loop.

    Example:
        temp = get_current_temp_f("Miami")
        if temp and 80 <= temp <= 81:
            place_buy_order("Miami 80-81F Yes")
    """
    station_id = STATIONS.get(city)
    if not station_id:
        raise ValueError(f"Unknown city: {city}. Add it to STATIONS dict.")

    raw = fetch_metar(station_id)
    if raw is None:
        return None

    temp_c = raw.get("temp")
    return c_to_f(temp_c) if temp_c is not None else None


# ── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    observations = fetch_all()
    demo_bracket_check(observations)

    print("\n── Raw METAR string for Miami (for debugging) ─────────────────")
    miami_raw = next((r for r in observations if r["city"] == "Miami"), None)
    if miami_raw:
        print(f"  {miami_raw['raw_metar']}")

    print("\nDone. In your bot loop, call get_current_temp_f('Miami') every 20 min.")
