import time
import math
import requests
import pyttsx3
from typing import Dict, Tuple, Optional


# -----------------------------
# Config
# -----------------------------
HOME_LAT = 47.65313       # <-- your latitude
HOME_LON = -122.15437     # <-- your longitude
RADIUS_KM = 10.0       # announce when within this radius
POLL_SEC = 8


# If you have OpenSky credentials (recommended for rate limits), set them here:
# Prefer client credentials; fallback to username/password if needed.
OPENSKY_CLIENT_ID = "dasarun@live.com-api-client"     # "your_client_id"
OPENSKY_CLIENT_SECRET = "9mLfOdDBo1AbigPrEJGvuTRXu4rTdKVO" # "your_client_secret"
OPENSKY_USER = None          # "your_username"
OPENSKY_PASS = None          # "your_password"

# OpenSky OAuth token endpoint (client_credentials grant)
OPENSKY_TOKEN_URL = "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"
_token_cache: Dict[str, object] = {}

# Don't re-announce same aircraft within this many seconds
ANNOUNCE_TTL_SEC = 15 * 60

# Basic airline mapping by ICAO callsign prefix (extend as needed)
AIRLINE_BY_ICAO = {
    "AAL": "American Airlines",
    "ASA": "Alaska Airlines",
    "DAL": "Delta Air Lines",
    "SWA": "Southwest Airlines",
    "UAL": "United Airlines",
    "FFT": "Frontier Airlines",
    "JBU": "JetBlue",
    "NKS": "Spirit Airlines",
}

# Cache for origin/destination lookups to avoid extra API calls
_route_cache: Dict[str, Tuple[float, Optional[str], Optional[str]]] = {}

# -----------------------------
# Helpers
# -----------------------------
def haversine_km(lat1, lon1, lat2, lon2) -> float:
    # Earth radius km
    R = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def bbox_for_radius_km(lat: float, lon: float, r_km: float) -> Tuple[float, float, float, float]:
    # rough conversion: 1 deg lat ~ 111km; lon shrinks by cos(lat)
    dlat = r_km / 111.0
    dlon = r_km / (111.0 * math.cos(math.radians(lat)) + 1e-9)
    min_lat = lat - dlat
    max_lat = lat + dlat
    min_lon = lon - dlon
    max_lon = lon + dlon
    return (min_lat, max_lat, min_lon, max_lon)

def speak(text: str, engine) -> None:
    print(text)
    engine.say(text)
    engine.runAndWait()

def normalize_callsign(callsign: Optional[str]) -> Optional[str]:
    if not callsign:
        return None
    cs = callsign.strip()
    return cs if cs else None

def parse_callsign(callsign: str) -> Tuple[str, str]:
    # Split callsign into airline ICAO prefix + flight number when possible.
    prefix = ""
    number = ""
    for ch in callsign:
        if ch.isalpha() and not number:
            prefix += ch
        else:
            number += ch
    return prefix.upper(), number.strip()

# -----------------------------
# OpenSky fetch
# -----------------------------
def get_opensky_bearer() -> str:
    cached_token = _token_cache.get("access_token")
    expires_at = _token_cache.get("expires_at", 0)
    now = time.time()
    if cached_token and now < float(expires_at):
        return str(cached_token)

    data = {
        "grant_type": "client_credentials",
        "client_id": OPENSKY_CLIENT_ID,
        "client_secret": OPENSKY_CLIENT_SECRET,
    }
    r = requests.post(OPENSKY_TOKEN_URL, data=data, timeout=15)
    r.raise_for_status()
    payload = r.json()
    token = payload.get("access_token")
    if not token:
        raise RuntimeError("OpenSky token response missing access_token")
    expires_in = float(payload.get("expires_in", 300))
    _token_cache["access_token"] = token
    _token_cache["expires_at"] = now + max(60, expires_in - 30)
    return token

def fetch_opensky_states(min_lat, max_lat, min_lon, max_lon):
    url = "https://opensky-network.org/api/states/all"
    params = {"lamin": min_lat, "lomin": min_lon, "lamax": max_lat, "lomax": max_lon}

    headers = {}
    auth = None
    if OPENSKY_CLIENT_ID and OPENSKY_CLIENT_SECRET:
        token = get_opensky_bearer()
        headers["Authorization"] = f"Bearer {token}"
    elif OPENSKY_USER and OPENSKY_PASS:
        auth = (OPENSKY_USER, OPENSKY_PASS)

    r = requests.get(url, params=params, auth=auth, headers=headers, timeout=15)
    r.raise_for_status()
    return r.json()

def fetch_route_for_callsign(callsign: str, lookback_sec: int = 24 * 3600) -> Tuple[Optional[str], Optional[str]]:
    now = time.time()
    cache_key = f"cs:{callsign}"
    cached = _route_cache.get(cache_key)
    if cached and now - cached[0] < 30 * 60:
        return cached[1], cached[2]

    url = "https://opensky-network.org/api/flights/callsign"
    params = {
        "callsign": callsign.strip(),
        "begin": int(now - lookback_sec),
        "end": int(now),
    }

    headers = {}
    auth = None
    if OPENSKY_CLIENT_ID and OPENSKY_CLIENT_SECRET:
        token = get_opensky_bearer()
        headers["Authorization"] = f"Bearer {token}"
    elif OPENSKY_USER and OPENSKY_PASS:
        auth = (OPENSKY_USER, OPENSKY_PASS)

    r = requests.get(url, params=params, auth=auth, headers=headers, timeout=15)
    if r.status_code == 404:
        _route_cache[cache_key] = (now, None, None)
        return None, None
    r.raise_for_status()
    flights = r.json() or []
    if not flights:
        _route_cache[cache_key] = (now, None, None)
        return None, None

    with_dest = [f for f in flights if f.get("estArrivalAirport")]
    latest = max(with_dest or flights, key=lambda f: f.get("lastSeen", 0))
    origin = latest.get("estDepartureAirport")
    dest = latest.get("estArrivalAirport")
    _route_cache[cache_key] = (now, origin, dest)
    return origin, dest

def fetch_route_for_aircraft(icao24: str, lookback_sec: int = 24 * 3600) -> Tuple[Optional[str], Optional[str]]:
    now = time.time()
    cached = _route_cache.get(icao24)
    if cached and now - cached[0] < 30 * 60:
        return cached[1], cached[2]

    url = "https://opensky-network.org/api/flights/aircraft"
    params = {
        "icao24": icao24,
        "begin": int(now - lookback_sec),
        "end": int(now),
    }

    headers = {}
    auth = None
    if OPENSKY_CLIENT_ID and OPENSKY_CLIENT_SECRET:
        token = get_opensky_bearer()
        headers["Authorization"] = f"Bearer {token}"
    elif OPENSKY_USER and OPENSKY_PASS:
        auth = (OPENSKY_USER, OPENSKY_PASS)

    r = requests.get(url, params=params, auth=auth, headers=headers, timeout=15)
    if r.status_code == 404:
        # OpenSky returns 404 when no flights are found for the timeframe.
        _route_cache[icao24] = (now, None, None)
        return None, None
    r.raise_for_status()
    flights = r.json() or []
    if not flights:
        _route_cache[icao24] = (now, None, None)
        return None, None

    # Prefer a flight entry that includes a destination, fall back to latest seen.
    with_dest = [f for f in flights if f.get("estArrivalAirport")]
    latest = max(with_dest or flights, key=lambda f: f.get("lastSeen", 0))
    origin = latest.get("estDepartureAirport")
    dest = latest.get("estArrivalAirport")
    _route_cache[icao24] = (now, origin, dest)
    return origin, dest

def format_flight_name(callsign: Optional[str], icao24: str, origin: Optional[str], dest: Optional[str]) -> str:
    # Often callsign is something like "DAL1234" or "SWA221"
    # If missing, fall back to ICAO24 identifier.
    cs = normalize_callsign(callsign)
    route = ""
    if origin and dest:
        route = f" from {origin} to {dest}"
    elif dest:
        route = f" to {dest}"
    elif origin:
        route = f" from {origin}, destination unknown"

    if cs:
        prefix, number = parse_callsign(cs)
        airline = AIRLINE_BY_ICAO.get(prefix)
        if airline and number:
            return f"{airline} flight {number}{route}"
        if airline:
            return f"{airline} flight {cs}{route}"
        return f"{cs}{route}"
    return f"aircraft {icao24}{route}"

# -----------------------------
# Main
# -----------------------------
def main():
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)

    announced: Dict[str, float] = {}  # key -> last_announce_time

    min_lat, max_lat, min_lon, max_lon = bbox_for_radius_km(HOME_LAT, HOME_LON, RADIUS_KM * 1.4)
    # bbox slightly larger than radius so you don't miss edge cases

    speak("Flight announcer started.", engine)

    while True:
        now = time.time()

        # Cleanup old TTL entries
        for k in list(announced.keys()):
            if now - announced[k] > ANNOUNCE_TTL_SEC:
                del announced[k]

        try:
            data = fetch_opensky_states(min_lat, max_lat, min_lon, max_lon)
            states = data.get("states") or []

            for s in states:
                # OpenSky "states" array format:
                # [0]=icao24, [1]=callsign, [2]=origin_country, [5]=lon, [6]=lat, [7]=baro_altitude, [9]=velocity ...
                icao24 = s[0]
                callsign = s[1]
                lon = s[5]
                lat = s[6]

                if lat is None or lon is None:
                    continue

                d_km = haversine_km(HOME_LAT, HOME_LON, lat, lon)
                if d_km <= RADIUS_KM:
                    key = icao24  # could also include callsign
                    if key not in announced:
                        origin, dest = fetch_route_for_aircraft(icao24)
                        if not dest and callsign:
                            cs = normalize_callsign(callsign)
                            if cs:
                                origin, dest = fetch_route_for_callsign(cs)
                        flight = format_flight_name(callsign, icao24, origin, dest)
                        speak(f"{flight} is overhead.", engine)
                        announced[key] = now

        except Exception as e:
            print(f"[warn] fetch failed: {e}")

        time.sleep(POLL_SEC)

if __name__ == "__main__":
    main()
